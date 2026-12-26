"""Run with Blender's bundled Python after the builder exits.
All image coordinates refer to the original PNGs. World axes here are
(station aft, right, up) in mm. No per-axis scaling or image warps.
"""
import os, sys, struct, math, tempfile, subprocess, json, zlib
from pathlib import Path
import numpy as np
from math import sin,cos,pi
base=Path(__file__).resolve().parent
os.chdir(base)
V=Path('views')
dims=dict(left=(2172,724),right=(2172,724),top=(1920,819),front=(1536,1024),rear=(1536,1024),front34=(1774,887),rear34=(1774,887))
import rails as tr
ortho={'left':1/tr.K,'right':2100/4760,'top':1/tr.P}
# Lower boundary of car in the narrow strip where contact shadows meet rubber.
# Coordinates traced independently of the model. Elsewhere use the actual ink.
contact={
'left':[(0,685),(412,685),(441,697),(478,707),(510,709),(548,707),(589,695),(609,685),(1512,685),(1554,694),(1600,699),(1651,708),(1691,709),(1734,701),(1771,685),(2172,685)],
'right':[(0,686),(447,686),(485,702),(520,709),(557,709),(612,699),(657,695),(689,686),(1608,686),(1653,705),(1696,709),(1733,706),(1788,686),(2172,686)],
'front':[(0,947),(57,947),(73,971),(96,978),(264,978),(291,968),(301,938),(1236,938),(1249,966),(1273,978),(1444,978),(1464,973),(1481,947),(1536,947)],
'rear':[(0,933),(96,933),(112,960),(138,970),(307,970),(337,963),(356,925),(369,895),(1167,895),(1184,930),(1200,962),(1233,970),(1400,970),(1425,960),(1441,933),(1536,933)],
'front34':[(0,794),(220,812),(495,839),(691,848),(848,825),(877,828),(924,847),(1006,856),(1054,856),(1102,841),(1155,787),(1196,728),(1460,647),(1491,647),(1522,661),(1617,665),(1653,656),(1694,612),(1774,605)],
'rear34':[(0,726),(215,726),(251,752),(300,772),(376,782),(435,781),(486,770),(521,739),(547,745),(629,753),(682,758),(778,748),(824,728),(871,719),(904,778),(936,804),(991,821),(1086,827),(1135,817),(1183,779),(1215,705),(1472,626),(1513,631),(1556,656),(1647,664),(1690,645),(1774,589)]}
def png(path,im):
    im=np.ascontiguousarray(im,dtype=np.uint8)
    h,w=im.shape[:2]
    def chunk(k,b):return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
    pixels=np.pad(im.reshape(h,-1),((0,0),(1,0)))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if im.ndim==3 else 0,0,0,0))+chunk(b'IDAT',zlib.compress(pixels.tobytes(),3))+chunk(b'IEND',b''))
def sample(src,w,h,scale):
    def interp(A,size,dim):
        f=(np.arange(size)+.5-size/2)/scale+A.shape[dim]/2-.5
        i=np.floor(f).astype(int)
        a=(f-i).astype('f')
        if dim==0:a=a[:,None]
        B=np.take(A,i,axis=dim,mode='clip')*(1-a)+np.take(A,i+1,axis=dim,mode='clip')*a
        if dim==0:B[(f<0)|(f>A.shape[0]-1)]=255
        else:B[:,(f<0)|(f>A.shape[1]-1)]=255
        return B
    return interp(interp(src,w,1),h,0).round().clip(0,255).astype('u1')
def boundary(ink):
    # Flood the exterior only. One-pixel closing bridges anti-alias gaps.
    def grow(a):
        b=a|np.roll(a,1,0)|np.roll(a,-1,0)
        return b|np.roll(b,1,1)|np.roll(b,-1,1)
    ink=~grow(~grow(np.pad(ink,4)))
    ext=np.zeros_like(ink)
    stack=[(0,0)]
    h,w=ink.shape
    # Only the region outside each scanline's first and last ink plus
    # reachable concavities is background.
    spans=[]
    for y,row in enumerate(ink):
        q=np.flatnonzero(np.diff(np.r_[True,row,True]))
        spans.append([(int(a),int(b)) for a,b in zip(q[::2],q[1::2])])
    while stack:
        y,x=stack.pop()
        if ext[y,x]:continue
        for a,b in spans[y]:
            if a<=x<b:break
        ext[y,a:b]=1
        for j in (y-1,y+1):
            if 0<=j<h:
                for c,d in spans[j]:
                    if d>a and c<b and not ext[j,c]:stack.append((j,c))
    y,x=np.nonzero((~ext)&(np.roll(ext,1,0)|np.roll(ext,-1,0)|np.roll(ext,1,1)|np.roll(ext,-1,1)))
    return np.column_stack((x-3.5,y-3.5))
def distances(A,B):
    # Exact Euclidean nearest samples using a sorted x range for pruning.
    B=B[B[:,0].argsort()]
    out=np.empty(len(A))
    for k in range(0,len(A),100):
        a=A[k:k+100];d=32
        while True:
            i,j=np.searchsorted(B[:,0],[a[:,0].min()-d,a[:,0].max()+d])
            if i<j:
                D=np.sqrt(((a[:,0,None]-B[None,i:j,0])**2+(a[:,1,None]-B[None,i:j,1])**2).min(1))
                if D.max()<d:break
            d*=2
        out[k:k+100]=D
    return out
def camera(name,P,T,surface):
    # yaw, pitch, distance, focal scale at target, x/y shift
    w,h=dims[name]
    rear=name.startswith('rear')
    sign=-1 if rear else 1
    def project(p,X):
        a,b,d,k,c,y=p
        direction=np.array([-sign*cos(a)*cos(b),-sign*sin(a)*cos(b),sin(b)])
        right=np.array([sign*sin(a),-sign*cos(a),0])
        down=np.cross(right,direction)
        r=(X-[0,0,700])@np.array([right,down,direction]).T
        factor=d/(d-r[:,2])
        return np.column_stack((r[:,:2]*factor[:,None]*k+[c,y],r[:,2]*factor))
    angle='34' in name
    p=np.array([.82,.13,7600,.32,w/2,h/2] if angle else [0,.02,13100,.64,w/2,h/2],float)
    unit=np.array([.2,.1,5000,.15,200,100])
    lo=np.array([.38 if angle else 0,-.06,4600,.14,100,25])
    hi=np.array([1.28 if angle else 0,.36,60000,1.1,w-100,h-25])
    # In addition to joint landmarks constrain the four extremal rays.
    # Use a subsample of the same surface to fit the silhouette box.
    cloud=surface[::17]
    bounds={'front':[40,26,1495,979],'rear':[75,51,1461,970],
            'front34':[14,82,1758,856],'rear34':[24,91,1758,826]}[name]
    def residual(p):
        A=project(p,cloud)[:,:2]
        return np.r_[(project(p,P)[:,:2]-T).ravel(),
                     2.4*(np.r_[A.min(axis=0),A.max(axis=0)]-bounds)]
    for _ in range(14):
        f=residual(p)
        J=np.array([(residual(p+delta)-f)*1e5 for delta in np.diag(unit*1e-5)]).T
        if not angle:J[:,0]=0
        delta=np.linalg.lstsq(J,-f,rcond=None)[0]*unit
        for t in 2.**(-np.arange(12)):
            q=np.clip(p+t*delta,lo,hi)
            if np.linalg.norm(residual(q))<np.linalg.norm(f):p=q;break
        else:break
    a,b,d,k,c,y=p
    eye=np.array([-sign*cos(a)*cos(b),-sign*sin(a)*cos(b),sin(b)])*d+[0,0,700]
    return lambda X:project(p,X),dict(eye_mm=eye.tolist(),target_mm=[0,0,700],focal_px=d*k,principal_px=[c,y],yaw_deg=math.degrees(a),pitch_deg=math.degrees(b))

def landmarks(parts,edges):
    # Anchors are mesh extrema, centres of symmetric features, or named
    # section vertices. Hints identify which part of a loop to sample.
    pts={}
    def near(part,u,x,z):
        a=parts[part]
        return a[((a-[u,x,z])**2).sum(1).argmin()]
    def end(part,axis,sign=1):
        a=parts[part]
        return a[(a[:,axis]*sign).argmax()]
    def center(part):
        a=parts[part]
        return (a.min(0)+a.max(0))/2
    def meridian(part,j,z):return near(part,j,0,z)
    pts.update(roof=end('Roof',2),lip=end('Nose',0,-1),split=meridian('Splitter',-2408,128),
               bumper=end('Front_Bumper',0,-1),tail=meridian('Rear_Bumper',2323,531),cap=center('Fuel_Cap'),
               plate=center('Plate_Recess'),scoop=meridian('Hood_Scoop',-1351,1100),
               ramp=meridian('Scoop_Ramp',-2020,970),screen=meridian('Window_Trim',-635,1030),
               header=meridian('Window_Trim',-230,1360),backtop=meridian('Window_Trim',945,1310),
               backbase=meridian('Window_Trim',1667,1070),foil=meridian('Spoiler',1880,1240),
               foilback=meridian('Spoiler',2250,1240))
    for l,s in [('L',-1),('R',1)]:
        d={}
        for c in 'FR':
            ty='Tyre_'+c+l
            r='Rim_'+c+l
            u,x,z=center(ty)
            f=parts[r]
            # Project the visible centre cap, recessed within the barrel.
            cap=parts['Rim_'+c+l]
            centre=cap[(cap[:,0]-u)**2+(cap[:,2]-z)**2<45**2]
            d[c]=[u,s*np.max(abs(centre[:,1])),z]
            d[c+'tyre']=end(ty,2)
            d[c+'rim']=end(r,2)
            d[c+'foot']=[u,x,0]
            d[c+'track']=[u,s*np.max(abs(parts[ty][:,1])),z]
            d[c+'arch']=near('Fender_'+c+l,u,s*928,790 if c=='F' else 801)
            d[c+'flare']=near('Fender_'+c+l,u,s*975,854)
            for aKey,t in [('lead',-1),('trail',1)]:
                fender=parts['Fender_'+c+l]
                # Intersect the actual opening with the horizontal axle plane.
                ij=edges['Fender_'+c+l]
                a,b=fender[ij[:,0]],fender[ij[:,1]]
                keep=(a[:,2]>z)!=(b[:,2]>z)
                a,b=a[keep],b[keep]
                samples=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
                rings=chains[('front' if c=='F' else 'rear')+'.arch.opening']
                ring=np.array(max((r for r in rings if r[0][1]*s>0),key=len))
                a,b=ring[:-1],ring[1:]
                keep=(a[:,2]>z)!=(b[:,2]>z)
                band=a[keep]+(b[keep]-a[keep])*((z-a[keep,2])/(b[keep,2]-a[keep,2]))[:,None]
                band=band[(band[:,0]-u)*t>0]
                d[c+aKey]=band[((band[:,0]-u)*t).argmin()]
        for key,p,u,x,z in [
            ('Abase','Window_Trim',-410,700,987),('Atop','Window_Trim',-45,525,1303),
            ('Ctop','Window_Trim',680,530,1280),('Cbase','Window_Trim',853,683,1041),
            ('glass','Window_Trim',-235,488,1334),('glassbase','Window_Trim',-480,617,1020),
            ('back','Window_Trim',955,415,1310),('backfoot','Window_Trim',1650,437,1065),
            ('chin','Splitter',-2040,875,143),('stay','Splitter_Stays',-2321,413,150),
            ('grille','Grille',-2200,509,724),('grillelow','Grille',-2155,490,533),
            ('bumperend','Front_Bumper',-1810,851,465),('tip','Rear_Bumper',2130,830,609),
            ('diffuser','Diffuser_'+l,2080,650,153),('pin','Hood_Pins',-1953,468,938),
            ('scoopside','Hood_Scoop',-1395,181,990),('scoopend','Hood_Scoop',-850,150,1016),
            ('frontcut','Door_Trim_'+l,-480,810,948),('rearcut','Door_Trim_'+l,650,810,952),
            ('sillfront','Door_Trim_'+l,-552,785,333),('sillrear','Door_Trim_'+l,634,786,346),
            ('handle','Door_Trim_'+l,612,842,909),('lock','Door_Trim_'+l,613,831,845),
            ('outlet','Side_Exhaust_'+l,812,899,202),('inlet','Side_Exhaust_'+l,-775,916,193),
            ('wingtop','Endplate_'+l,2300,799,1380),('wingbase','Endplate_'+l,2275,799,1148),
            ('wingfront','Endplate_'+l,1965,790,1252),('wingend','Endplate_'+l,2352,790,1310),
            ('bracket','Wing_Mount_'+l,1812,432,996),('bracketAft','Wing_Mount_'+l,2069,432,1004),('vent1','Hood_Louvres',-1640,458,995),
            ('vent2','Hood_Louvres',-1252,318,1000)]:
            d[key]=near(p,u,x*s,z)
        for key,p in [('mirror','Mirror_'),('light','Headlamp_'),('fog','Auxiliary_')]:
            d[key]=center(p+l)
        d['mirrorEdge']=end('Mirror_'+l,1,s)
        for i in '123':d['tail'+i]=center('Taillight_'+l+i)
        for key,p,axis,sign in [('ventFront','Side_Scoop_',0,-1),('ventBack','Side_Scoop_',0,1),
            ('ventTop','Side_Scoop_',2,1),('ventBase','Side_Scoop_',2,-1),
            ('slot1','C_Louvres_',0,-1),('slot5','C_Louvres_',0,1)]:
            d[key]=end(p+l,axis,sign)
        d['ventFront']=near('Side_Scoop_'+l,675,s*814,940)
        d['ventBack']=near('Side_Scoop_'+l,943,s*817,959)
        d['ventBase']=near('Side_Scoop_'+l,785,s*820,803)
        d['inlet']=center('Pipe_Front_'+l) if 'Pipe_Front_'+l in parts else d['inlet']
        d['outlet']=center('Pipe_Rear_'+l) if 'Pipe_Rear_'+l in parts else d['outlet']
        pts.update({k+l:v for k,v in d.items()})
    return {k:np.array(v) for k,v in pts.items()}
def observations(name):
    if name=='left' or name=='right':
        pairs={
         'F':(512,534,1698,535),'R':(1676.5,532,539,535),'Ftyre':(512,361,1698,361),'Rtyre':(1676,355,539,358),
         'Frim':(512,421,1698,422),'Rrim':(1676,417,539,420),'Farch':(512,361,1698,360),'Rarch':(1676,353,539,354),
         'Flead':(307,534,1904,535),'Ftrail':(698,534,1512,535),'Rlead':(1480,532,736,535),'Rtrail':(1858,532,356,535),
         'Abase':(910,270,1285,270),'Atop':(1074,132,1122,134),'Ctop':(1397,136,803,139),'Cbase':(1474,242,739,244),
         'frontcut':(881,289,1316,289),'rearcut':(1382,287,818,287),'sillfront':(850,562,1350,563),'sillrear':(1375,558,822,558),
         'handle':(1370,307,838,309),'lock':(1367,333,839,334),'ventFront':(1394,290,805,290),'ventBack':(1511,282,698,282),
         'ventTop':(1493,266,713,266),'ventBase':(1441,351,763,351),'slot1':(1459,155,746,156),'slot5':(1610,221,587,221),
         'bumperend':(285,504,1912,504),'mirror':(974,252,1227,252),'outlet':(1455,617,747,617),'inlet':(756,624,1444,624),
         'wingtop':(2110,99,85,101),'wingbase':(2096,202,104,206),'wingfront':(1964,153,239,153),'wingend':(2137,127,60,130),
         'scoop':(496,221,1699,220),'lip':(99,367,2092,369),'bumper':(81,502,2111,502),'split':(27,651,2159,651),
         'tail':(2126,456,62,459),'roof':(1240,76,975,78)}
        i=0 if name=='left' else 2
        return {k+('' if k in ('scoop','lip','bumper','split','tail','roof') else ('L' if i==0 else 'R')):v[i:i+2] for k,v in pairs.items()}
    if name=='top':
        d=dict(split=(29,394),lip=(119,394),ramp=(175,394),scoop=(345,394),screen=(622,394),header=(840,394),
               backtop=(1338,394),backbase=(1634,394),foil=(1758,394),foilback=(1850,394),tail=(1886,394))
        pairs={'Ftrack':(401,794,397,20),'Rtrack':(1493,794,1492,20),'Fflare':(400,764,396,37),
           'Rflare':(1495,765,1494,36),'pin':(204,574,207,208),'vent1':(327,574,329,211),'vent2':(483,513,484,273),
           'scoopside':(308,457,310,327),'scoopend':(550,466,551,320),'glassbase':(689,653,689,130),'glass':(863,586,864,191),
           'Abase':(712,671,711,117),'Atop':(904,605,904,170),'Ctop':(1211,604,1210,175),'Cbase':(1266,659,1265,132),
           'back':(1352,565,1352,224),'backfoot':(1618,563,1618,227),'frontcut':(696,726,696,78),'rearcut':(1174,726,1171,78),
           'ventFront':(1190,699,1190,94),'ventBack':(1306,690,1305,104),'slot1':(1271,610,1271,168),'slot5':(1421,632,1421,158),
           'mirror':(766,718,755,53),'handle':(1148,717,1139,74),'inlet':(604,750,604,77),'outlet':(1246,758,1246,77),
           'wingfront':(1723,712,1723,84),'wingend':(1886,719,1886,72),'bracket':(1691,562,1691,223)}
        # The pipe on the far side is hidden in plan.
        for l,i in [('L',0),('R',2)]:
            d.update({k+l:v[i:i+2] for k,v in pairs.items() if i==0 or k not in ('inlet','outlet')})
        return d
    if name in ('front','rear'):
        front=name=='front'
        d=dict(roof=(768,26),split=(768,936),scoop=(768,268),lip=(768,482),bumper=(768,685)) if front else dict(roof=(768,51),cap=(768,552),plate=(768,747),foilback=(768,183))
        pairs=dict(light=(1269,565),fog=(1198,737),grille=(1156,504),grillelow=(1147,634),glass=(1127,108),
         glassbase=(1240,306),mirror=(1343,271),wingend=(1275,120),stay=(1088,903),Ftrack=(1492,708),Ffoot=(1351,979),
         pin=(1165,401),chin=(1426,906),Fflare=(1477,463)) if front else dict(tail1=(1115,550),tail2=(1188,550),tail3=(1262,550),tip=(1355,606),diffuser=(1227,889),
         back=(1081,136),backfoot=(1170,314),wingtop=(1353,123),wingbase=(1336,297),Rtrack=(1459,711),Rfoot=(1321,969),Rflare=(1441,507),bracketAft=(1072,417))
        for l,i in [('L',1 if front else -1),('R',-1 if front else 1)]:
            d.update({k+l:(768+(x-768)*i,y) for k,(x,y) in pairs.items()})
        return d
    if name=='front34':
        return dict(FL=(1047,649),RL=(1616,511),FfootL=(993,855),RfootL=(1574,664),lightL=(724,538),lightR=(138,505),
        grilleL=(620,473),grilleR=(164,454),grillelowL=(614,583),grillelowR=(209,561),fogL=(661,674),fogR=(157,645),
        stayL=(498,802),stayR=(151,772),chinL=(831,817),chinR=(21,766),split=(302,810),roof=(1080,82),
        glassL=(1190,143),glassR=(786,142),glassbaseL=(1160,294),glassbaseR=(666,272),mirrorL=(1291,281),mirrorR=(616,255),
        wingendL=(1731,158),scoop=(571,287),handleL=(1463,327),CtopL=(1394,153),CbaseL=(1466,255),outletL=(1540,601),
        inletL=(1200,697),pinL=(644,395),pinR=(196,375),FarchL=(1058,449),RarchL=(1610,356))
    return dict(FR=(1637,510),RR=(1095,624),RfootR=(1058,826),FfootR=(1610,663),tail1R=(585,504),tail2R=(634,505),tail3R=(686,508),
        tail1L=(180,488),tail2L=(139,487),tail3L=(97,485),cap=(380,503),plate=(381,641),diffuserR=(679,753),diffuserL=(119,716),
        tipR=(779,554),tipL=(29,526),wingfrontR=(784,255),wingendR=(666,212),wingendL=(53,209),bracketAftR=(576,407),bracketAftL=(188,400),
        roof=(1016,91),backR=(1030,158),backL=(649,158),backfootR=(778,305),backfootL=(397,300),mirrorR=(1447,270),
        handleR=(1244,342),CtopR=(1146,163),CbaseR=(1136,280),AbaseR=(1416,286),RarchR=(1090,430),FarchR=(1631,346),outletR=(1236,672))
import rails as tr
# Part translations are independent observations from trace/links.md.
# No transformation depends on a model residual.
def register(key):
    for prefix,dx,mid in [
        ('front.tyre',142,407),('rear.tyre',22,407),('front.rim',142,407),('rear.rim',22,407),
        ('front.arch',142,397),('rear.arch',22,397),('front.rivet',142,397),('rear.rivet',22,397),
        ('splitter',0,409),('bumper',36,402.5),('bonnet.pin',2,391),('bonnet.tether',2,391),
        ('bonnet.louvre1',14,393),('bonnet.louvre2',14,393),('bonnet.scoop',273,393),
        ('bonnet.ramp',273,393),('bonnet.rear',226,393),('bonnet',-66,393),('screen',226,394),('wiper',226,394),
        ('window',236,393),('roof',88,386.5),('pillar.B',152,394),('door.rear',152,401.5),
        ('door',236,401.5),('handle',189,395),('mirror',263,384.5),('side.scoop',97,398),
        ('rear.window',88,392.5),('deck',15,392.5),('shoulder',97,398),('wing.base',116,393),('wing.support',116,393),
        ('wing.bolt',116,393),('wing',38,395.5),('tail',15,399),('exhaust.collar1',183,407),
        ('exhaust.collar2',122,407),('exhaust.outlet',118,407),('exhaust.inner',118,407),
        ('exhaust',191,407)]:
        if key.startswith(prefix):return dx,(406.985-mid)*tr.P
    if key.startswith('pillar.slot'):
        return 76-(int(key[11])-1)*11.25,(406.985-395)*tr.P
    return 0.,0.

def landmark_shift(tag):
    # Same translations as the named edges, including transverse symmetry.
    name=tag[:-1] if tag.endswith(('L','R')) else tag
    curve={
        'split':'splitter','lip':'bonnet.lip','ramp':'bonnet.ramp','scoop':'bonnet.scoop',
        'scoopside':'bonnet.scoop','scoopend':'bonnet.scoop','screen':'screen','header':'roof',
        'backtop':'rear.window','backbase':'rear.window','back':'rear.window','backfoot':'rear.window',
        'foil':'wing','foilback':'wing','tail':'tail','Ftrack':'front.tyre','Rtrack':'rear.tyre',
        'Fflare':'front.arch','Rflare':'rear.arch','pin':'bonnet.pin','vent1':'bonnet.louvre1',
        'vent2':'bonnet.louvre2','glassbase':'screen','glass':'roof','Abase':'window','Atop':'roof',
        'Ctop':'roof','Cbase':'door.rear','frontcut':'door','rearcut':'door.rear','ventFront':'side.scoop',
        'ventBack':'side.scoop','slot1':'pillar.slot1','slot5':'pillar.slot5','inlet':'exhaust.inlet',
        'outlet':'exhaust.outlet','bracket':'wing.base'
    }.get(name,name)
    return np.array(register(curve))

def feature_index(X,Q):
    # Snap the builder's named section samples to actual mesh vertices.
    # Include only mesh edges, never a chord across an opening or a hidden
    # portion of a stamped part. Tube guides select the nearest skin loop.
    from collections import defaultdict
    buckets=defaultdict(list)
    for i,c in enumerate(np.floor(X/24).astype(int)):buckets[tuple(c)].append(i)
    adj=defaultdict(set)
    for a,b,c,d in Q:
        for i,j in ((a,b),(b,c),(c,d),(d,a)):
            adj[i].add(j);adj[j].add(i)
    offsets=[(x,y,z) for x in range(-1,2) for y in range(-1,2) for z in range(-1,2)]
    def snap(p):
        a,b,c=np.floor(np.asarray(p)/24).astype(int)
        ids=[i for x,y,z in offsets for i in buckets.get((a+x,b+y,c+z),())]
        if not ids:return -1
        return ids[np.argmin(np.sum((X[ids]-p)**2,axis=1))]
    lines={}
    for key,rows in chains.items():
        lines[key]=[]
        for row in rows:
            idx=[snap(p) for p in row]
            pairs=[]
            for i,j in zip(idx,idx[1:]):
                if i<0 or j<0:continue
                if j in adj[i]:pairs.append((i,j))
                elif i!=j and not key.endswith('centres'):
                    common=adj[i]&adj[j]
                    if common:
                        h=next(iter(common))
                        pairs.extend([(i,h),(h,j)])
                    else:pairs.extend([(i,i),(j,j)])
                else:pairs.extend([(i,i),(j,j)])
            if pairs:lines[key].append((np.mean(row,0)[1],np.array(pairs)))
    # Several traces continue around more than one edge of a part.
    for key,parts in {
        'roof.gutter.full':['gutter','roof.gutter.plan'],
        'arch.front':['front.arch.bulge','front.arch.outer'],
        'arch.rear':['rear.arch.bulge','rear.arch.outer'],
        'side.splitter':['splitter.section','splitter'],
        'tail.cluster':['tail1','tail2','tail3'],
        'tail.bottom':['tail.valance','tail.lower'],
        'diffuser.box':['diffuser','diffuser.fin1','diffuser.fin3'],
        'rear.pillar':['pillar.C','rear.window.outer'],
        'side.pin':['bonnet.pin','bonnet.eye'],
        'side.lip':['bonnet.lip','bonnet.lip.lower','lamp.recess'],
        'diffuser.panel1':['diffuser.fin1','diffuser.fin2'],
        'diffuser.panel2':['diffuser.fin2','diffuser.fin3'],
        'side.bumper':['tail.bumper','rear.upper','rear.lower'],
        'wing.fasteners':['wing.bolt.centres','wing.pivot','wing.bolt'],
        'screen.gutter':['screen.outer','gutter'],
        'rear.gutter':['rear.window.outer','gutter'],
        'side.screen.outer':['screen.outer','screen.meridian'],
        'side.screen.inner':['screen.inner','screen.meridian'],
        'wing.aperture':['wing.blade','rear.window.outer','wing.support'],
        'rear.lower.valance':['tail.lower','tail.valance','plate.recess'],
    }.items():lines[key]=[p for k in parts for p in lines.get(k,[])]
    return lines

def correspondence(view,name):
    key=name
    near=1 if view=='rear34' else -1
    if view=='top':
        near=-1 if '.near' in key or key.endswith('.b') else 1 if '.far' in key or key.endswith('.a') else 0
        if key=='bonnet.shut':near=1
        if key.startswith('exhaust'):near=-1
    if view in ('front','rear'):
        near=(1 if view=='front' else -1)*(1 if name.endswith('.a') else -1 if name.endswith('.b') else 0)
        if name.startswith('arch.'):key=view+'.'+name.replace('arch.rivet.centres','rivet.centres')
        if key=='roof.edge':key='roof.section'
        if key=='mirror.a' or key=='mirror.b':key='mirror.face'
        if view=='rear':
            if key.startswith('window.'):key='rear.'+key
            if key.startswith('bumper.'):key=key.replace('bumper.','rear.')
            if key.startswith('lamp'):
                key=('lens' if '.lens' in key else 'tail')+str(4-int(key[4]))
        if key.startswith('wing.end.inner'):key='wing.end'
    if view.endswith('34') and '.far' in name:near=-near
    if view=='rear34' and name.startswith('lamp') and name[4].isdigit():
        i=int(name[4])
        near=1 if i>=3 else -1
        key=('lens' if 'lens' in name else 'tail')+str(i-2 if i>=3 else 3-i)
    if view=='rear34':
        if key.startswith('bumper.'):key=key.replace('bumper.','rear.')
        if key.startswith('diffuser.'):
            near=1 if '.right' in key else -1
            key=key.replace('.left','').replace('.right','')
    key=key.replace('.near','').replace('.far','')
    if key.endswith(('.a','.b')):key=key[:-2]
    if view=='top':
        key={'bumper.upper':'bumper.plan','bonnet.scoop':'scoop.plan','bonnet.scoop.mouth':'bonnet.mouth',
             'roof.gutter':'gutter','door':'door.cut','door.rear':'door.cut',
             'exhaust.inner':'exhaust.outlet.inner','window.inner':'window.inner'}.get(key,key)
        for c in ['front','rear']:
            if key==c+'.tyre':key+='.plan'
            if key==c+'.arch.outer':key=c+'.arch.bulge'
            if key==c+'.arch.seam':key=c+'.arch.outer'
    if view=='left':
        key={'tail.bumper':'side.bumper','bonnet.pin':'side.pin','bonnet.lip':'side.lip',
             'splitter':'side.splitter','screen.outer':'side.screen.outer','screen.inner':'side.screen.inner'}.get(key,key)
    if view=='top':
        key={'roof.edge':'roof.plan','gutter':'roof.gutter.full','exhaust.top':'exhaust.top.plan',
             'exhaust.bottom':'exhaust.bottom.plan','shoulder':'shoulder.plan','wing.trailing':'wing.blade.back',
             'tail.bumper.inner':'rear.upper','tail.plate':'plate.recess','bonnet.ramp.rib1':'bonnet.rib',
             'bonnet.ramp.rib2':'bonnet.rib','bumper.joint':'bumper.plan'}.get(key,key)
        if name.startswith('door.'):key='door.back.plan' if 'rear' in name else 'door.front.plan'
    if view in ('front','rear'):
        key={'arch.rivet.centres':view+'.rivet.centres','tyre.outer':'front.tyre.section','tyre':'rear.tyre.section',
            view+'.arch.outer':'arch.'+view,'gutter':'screen.gutter' if view=='front' else 'rear.gutter',
            'pillar':'rear.pillar','pillar.inner':'rear.window.inner','boot.shut':'tail.shut',
            'bonnet.louvre1':'bonnet.louvre2','bonnet.louvre2':'bonnet.louvre1',
            'splitter.flare.right':'splitter.side','splitter.flare':'splitter.side',
            'splitter.upper':'splitter','splitter.lower':'splitter','lamp.recess.outer':'lamp.recess',
            'tail.lower.right':'tail.lower','diffuser.inside':'diffuser.box',
            'diffuser.back1':'diffuser.panel2','diffuser.back2':'diffuser.panel1',
            'diffuser.fin1':'diffuser.fin3','diffuser.fin3':'diffuser.fin1',
            'boot.edge':'tail.seam','rear.crease':'rear.upper','rear.light':'bumper.light','rear.bolt.centres':'bumper.bolt.centres'}.get(key,key)
        if key=='splitter.side':near=-1 if name.endswith('right') else 1
    if view=='front34':
        if key=='splitter.flare':near=1
        if name in ('wing.far','wing.base.far'):near=-1
        if key in ('bonnet.louvre3','bonnet.louvre4'):
            near=1
            key='bonnet.louvre'+str(int(key[-1])-2)
        if key in ('intake.divider1','intake.divider2'):
            near=1 if key.endswith('1') else -1
            key='intake.divider'
        key={'bonnet.lower':'bonnet.lip.lower','bonnet.ridge':'fender.ridge','splitter.flare':'splitter.side',
             'exhaust.inner':'exhaust.inlet.inner','wing':'wing.support'}.get(key,key)
    if view=='rear34':
        if name=='wing.cutout':key='wing.aperture'
        if key=='tail.lower':
            near=-1
            key='rear.lower.valance'
        if key=='lamp.recess':key='tail.cluster'
        if key.startswith('pillar.slot'):key='pillar.slot'+str(6-int(key[-1]))
        if key.startswith('exhaust.collar'):key='exhaust.collar'+str(3-int(key[-1]))
        if name.startswith('diffuser.left.fin'):key='diffuser.fin'+str(4-int(key[-1]))
        if key in ('tail.shut.left','tail.shut.right'):
            near=1 if key.endswith('right') else -1
            key='tail.shut'
        elif key=='tail.shut':key='tail.seam'
        if key in ('rear.light1','rear.light2'):
            near=-1 if key.endswith('1') else 1
            key='bumper.light'
        if key=='wing.bolt.centres' or key=='rear.bolt.centres':near=0
        key={'rear.bolt.centres':'bumper.bolt.centres','rear.crease':'rear.upper','wing.edge':'wing.lip',
            'front.bumper':'bumper.upper','mirror.glass':'mirror.face','wing.outer':'wing.support',
            'wing.bolt.centres':'wing.fasteners','wing.cutout':'wing.support.hole'}.get(key,key)
    return {'lamp.lens':'lamp.rim','lamp.glass':'lamp.rim','fuel.rim':'fuel.cap','wing.mount':'wing.pivot',
            'handle.lock.centres':'handle.lock','wing.support.edge':'wing.support',
            'intake.rim':'intake','stay.edge':'stay.inner','grille':'grille.outer','wing.hole':'wing.support.hole','wing.leading':'wing.blade',
            'stay':'stay.outer','splitter.lip':'splitter','exhaust.lower':'exhaust.bottom',
            'exhaust.mouth':'exhaust.outlet','exhaust.inner':'exhaust.outlet.inner',
            'bonnet.mouth.rim':'bonnet.mouth','pin':'bonnet.pin','tether':'bonnet.tether',
            'fog':'fog.rim','front.tyre.face':'front.tyre','rear.tyre.face':'rear.tyre',
            'front.cap':'front.hub.cap','rear.cap':'rear.hub.cap'}.get(key,key),near

def curve_errors(name,p,lines,k):
    if name=='right':return {},[]  # No independent right-hand trace was supplied.
    view='side_left' if name=='left' else name
    out={};skip=[]
    for label,ref in tr.source(view)['curves'].items():
        if label.startswith('cage') or label=='silhouette' or (name=='left' and label.startswith(('wing.far','wing.blade','wing.trailing','wing.support.far'))):continue
        if name=='top' and label=='wiper.arm':continue
        key,near=correspondence(name,label)
        groups=lines.get(key,[])
        if not groups:
            skip.append(label)
            continue
        signed=[pair for y,pair in groups if near*y>=-50]
        pairs=np.vstack(signed or [pair for y,pair in groups])
        a,b=p[pairs, :2].transpose(1,0,2)
        count=np.maximum(1,np.ceil(np.linalg.norm(a-b,axis=1)*2).astype(int))
        pts=np.concatenate([np.linspace(x,y,n+1) for x,y,n in zip(a,b,count)])
        d=np.delete(np.array(ref['points']),ref.get('inferred',[]),axis=0)
        if not len(d):continue
        shift=register(label) if name=='top' else (0,0)
        D=d+np.array(shift)*k
        e=distances(D,pts)/k
        mean=float(e.mean());peak=float(e.max())
        m,h=(5,15) if name=='left' else (8,20) if name=='top' else (.01*dims[name][0],None)
        out[label]=dict(mesh_curve=key,mean=round(mean,3),maximum=round(peak,3),samples=len(e),
            worst_px=d[e.argmax()].tolist(),passed=bool(mean<=m and (h is None or peak<=h)))
        if name=='top':out[label].update(shift_mm=np.round(shift,3).tolist(),raw_mean=round(float(distances(d,pts).mean()/k),3))
    return out,skip

def evaluate(parts,q,weights,edges):
    X=np.vstack(list(parts.values()))
    lines=feature_index(X,q)
    markers=landmarks(parts,edges)
    results={}
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        exe=tmp+'/plot.exe'
        subprocess.run([os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/optimize','/out:'+exe,'HiddenLines.cs'],check=True)
        with open(tmp+'/mesh.bin','wb') as f:
            f.write(struct.pack('ii',len(X),len(q)));q.astype('i').tofile(f);weights.astype('u1').tofile(f)
            for name,(w,h) in dims.items():
                target=observations(name)
                P=np.array([markers[k] for k in target]);T=np.array(list(target.values()))
                mm=name in ortho
                if mm:
                    k=ortho[name]
                    if name=='top':
                        project=lambda a:np.column_stack((tr.tip+(a[:,0]-tr.U(tr.x0))*k,406.985-a[:,1]*k,a[:,2]))
                    else:
                        s=1 if name=='left' else -1
                        project=lambda a:np.column_stack(((tr.origin if s==1 else 1118.5)+s*a[:,0]*k,(tr.ground if s==1 else 709)-a[:,2]*k,-s*a[:,1]))
                    cam={'px_per_mm':k,'origin_px':project(np.zeros((1,3)))[0,:2].tolist()}
                else:
                    project,cam=camera(name,P,T,X);k=1.
                predicted=project(P)[:,:2]
                curves,unchecked=curve_errors(name,project(X),lines,k)
                misses=[key for key in curves if not curves[key]['passed']]
                result=dict(camera=cam,curves=curves,
                    trace_source={'left':'side_left','right':None}.get(name,name),
                    curve_limits=[5,15] if name in ('left','right') else [8,20] if name=='top' else [.01*w,None],
                    unchecked=unchecked,missed_curves=misses,unit='mm' if mm else 'px',limits=[8,25,15] if mm else [.01*w,None,.015*w],landmarks={})
                for key,a,b,p in zip(target,T,predicted,P):
                    result['landmarks'][key]=dict(drawing_px=a.tolist(),model_px=b.round(2).tolist(),model_mm=p.round(2).tolist(),error=round(float(np.linalg.norm(a-b)/k),3))
                if name=='top':
                    for key,v in result['landmarks'].items():
                        shift=landmark_shift(key)
                        registered=(np.array(v['model_px'])-v['drawing_px'])/k-shift
                        v.update(shift_mm=shift.round(3).tolist(),
                                 registered_error=round(float(np.linalg.norm(registered)),3))
                    result['registered_missed_landmarks']=[key for key,v in result['landmarks'].items() if v['registered_error']>15]
                if name in ['left','right']:
                    l='L' if name=='left' else 'R'
                    for c,ty,ri in [('F',347.4,229.23),('R',349.7,230.99)]:
                        for item,size in [('Tyre',ty),('Rim',ri)]:
                            val=float(np.ptp(parts[item+'_'+c+l][:,2]))
                            result['landmarks'][item+c+'Diameter']=dict(drawing_px=size,model_mm=round(val,2),error=round(abs(val-size/k),3))
                p=project(X)
                # One scale for both images, padded to keep every edge on canvas.
                factor=min(.996, .988/np.max(abs((p[:,:2]-[w/2,h/2])/[w/2,h/2])))
                scale=1600/w*factor;H=round(1600*h/w)
                p[:,:2]=(p[:,:2]-[w/2,h/2])*scale+[800,H/2]
                result.update(canvas_scale=scale,canvas_height=H)
                result['measurement']='direct traced samples to projected named mesh edges' if name!='right' else 'outline and landmarks only, no side_right trace'
                if curves:
                    result['curve_summary']={'count':len(curves),'met':len(curves)-len(misses),
                        'mean':round(float(np.average([u['mean'] for u in curves.values()],weights=[u['samples'] for u in curves.values()])),3),
                        'maximum':max(u['maximum'] for u in curves.values())}
                results[name]=result
                f.write(bytes([len(name)])+name.encode()+struct.pack('iii',H,0,0));p.astype('f').tofile(f)
        subprocess.run([exe,tmp+'/mesh.bin',tmp],check=True)
        for name,r in results.items():
            w,h=dims[name];scale=r['canvas_scale'];H=r['canvas_height']
            buf=np.fromfile(tmp+'/'+name+'.raw',dtype='u1')
            A=buf[:-w*h].reshape(H,1600,3);src=buf[-w*h:].reshape(h,w)
            drawing=sample(src,1600,H,scale)
            png(V/('compare_'+name+'.png'),np.vstack((drawing,255-A[:,:,2])))
            bg=255-(255-drawing).astype('f')*.38
            alpha=np.minimum(1,A[:,:,0].astype('f')/192)
            png(V/('overlay_'+name+'.png'),np.stack([bg*(1-alpha)+c*alpha for c in [215,13,25]],axis=2))
            mask=src<96
            if name in contact:
                xx,yy=zip(*contact[name])
                mask &= np.arange(h)[:,None]<=np.interp(np.arange(w),xx,yy)
            D=boundary(mask)
            M=(boundary(A[:,:,1]>0)-[800,H/2])/scale+[w/2,h/2]
            k=ortho.get(name,1.)
            if name in ('left','right'):
                # The drawing projects the opposite wing plate and support
                # into the empty span ahead of the near one.
                def visible(A):
                    x,y=A.T
                    return A[~(((x>1814)&(x<1963)&(y<236)) if name=='left' else ((x>239)&(x<373)&(y<236)))]
                D,M=visible(D),visible(M)
            e1=distances(D,M)/k;e2=distances(M,D)/k
            r['outline_samples']={'reference':len(D),'mesh':len(M)}
            r['outline_directional_means']=[round(float(e.mean()),4) for e in (e1,e2)]
            E=max(e1.max(),e2.max())
            worst=D[e1.argmax()] if e1.max()>e2.max() else M[e2.argmax()]
            avg=(e1.mean()+e2.mean())/2
            marks=sorted(r['landmarks'],key=lambda n:-r['landmarks'][n]['error'])
            a,b,c=r['limits']
            if name in ortho:
                # Diagnostics by station for modelling only.
                info=[]
                for x in np.arange(0,w,200):
                    m=(D[:,0]>=x)&(D[:,0]<x+200)
                    if m.any():
                        d=e1[m]
                        info.append([round(float(d.mean())),round(float(d.max())),*map(int,D[m][d.argmax()])])
                r['outline_by_200px']=info
            r.update(outline_mean=round(float(avg),3),outline_max=round(float(E),3),worst_location_px=worst.round(2).tolist(),
                     outline_pass=bool(avg<=a and (b is None or E<=b)),missed_landmarks=[n for n in marks if r['landmarks'][n]['error']>c])
            print(name,round(avg,2),round(E,2),worst.round(),len(r['missed_landmarks']),'misses',[(n,round(r['landmarks'][n]['error'])) for n in marks[:5]],flush=True)
    Path('match.json').write_text(json.dumps(results,indent=2)+'\n')
    return results
def snapshot():
    import bpy
    parts={};weights=[];counts={};allf=[];start=0;edges={}
    bpy.context.view_layer.update()
    for ob in sorted(bpy.context.scene.objects,key=lambda ob:ob.name):
        if ob.type!='MESH':continue
        m=ob.data;name=ob.name
        v=np.array([p.co[:] for p in m.vertices])
        mat=np.array(ob.matrix_world)
        v=(v@mat[:3,:3].T+mat[:3,3])*1000
        parts[name]=v[:,[1,0,2]]*[-1,1,1]
        q=np.array([p.vertices[:] for p in m.polygons],np.int32)
        assert q.shape[1]==4
        counts[name]=len(q)
        if name.startswith('Fender_'):
            edges[name]=np.empty((len(m.edges),2),np.int32)
            m.edges.foreach_get('vertices',edges[name].ravel())
        allf.append(q+start);start+=len(v)
        indices=np.empty(q.size,np.int32)
        m.loops.foreach_get('edge_index',indices)
        normal=np.empty((len(q),3),np.float32)
        m.polygons.foreach_get('normal',normal.ravel())
        sums=np.zeros((len(m.edges),3))
        np.add.at(sums,indices,np.repeat(normal,4,axis=0))
        length=np.linalg.norm(sums,axis=1)
        line=np.where(length[indices]<1.2,2,(length[indices]<1.94)*1).astype('u1')
        if name.startswith(('Fender_','Shoulder_','Belt','Sill_')):line=np.minimum(line,1)
        if name=='Roll_Cage':line[:]=0
        weights.append(line)
    np.savez('views/mesh.npz',q=np.vstack(allf),weights=np.concatenate(weights),names=list(parts),counts=list(counts.values()),**parts,**{'e_'+k:v for k,v in edges.items()})
if __name__=='__main__':
    chains=json.loads(Path('views/chains.json').read_text())
    with np.load('views/mesh.npz') as f:
        parts={str(k):f[k] for k in f['names']}
        counts=dict(zip(parts,map(int,f['counts'])))
        edges={k:f['e_'+k] for k in parts if k.startswith('Fender_')}
        weights=f['weights']
        start=0
        for part,n in counts.items():
            if part=='Windscreen':weights[start:start+4*n]=3
            start+=4*n
        results=evaluate(parts,f['q'],weights,edges)
