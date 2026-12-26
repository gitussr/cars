"""Run with Blender 4.5 in background factory mode. Optional -- check (three views).
All construction coordinates are (station aft, lateral right, height) in mm.
The saved model and local wheel pivots use Blender metres.
"""
import bpy, os, math, sys, struct, subprocess, tempfile
from math import sin,cos,pi,sqrt,atan2,exp
from pathlib import Path
import numpy as np
from mathutils import Vector
from collections import defaultdict
base=Path(__file__).resolve().parent
os.chdir(base)
Path('views').mkdir(exist_ok=True)
quick='check' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
objects={}
def empty(n,parent=None,loc=(0,0,0)):
    ob=bpy.data.objects.new(n,None)
    scene.collection.objects.link(ob)
    ob.empty_display_size=.028
    ob.location=loc
    if parent: ob.parent=objects[parent]
    objects[n]=ob
empty('CAR_23')
for n in 'BODY FRONT REAR WHEELS ENGINE TRANSMISSION SUSPENSION EXHAUST CHASSIS INTERIOR ROLL_CAGE'.split():empty(n,'CAR_23')
data={}
def part(n,g='BODY'):
    global verts,faces
    if n not in data:data[n]=([],[],g)
    verts,faces,_=data[n]
def grid(rows,wrap=False,loop=False,rev=False):
    a=len(verts)
    rows=[list(row) for row in rows]
    m,n=len(rows),len(rows[0])
    for row in rows:
        assert len(row)==n
        verts.extend(row)
    for j in range(m-1+loop):
        k=a+j*n;l=a+(j+1)%m*n
        for i in range(n-1+wrap):
            h=(i+1)%n
            q=(k+i,k+h,l+h,l+i)
            faces.append(q[::-1] if rev else q)
def steps(n):return [i/n for i in range(n+1)]
def angles(n):return [2*pi*i/n for i in range(n)]
def mix(a,b,t):return a+(b-a)*t
def lerp(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def sat(x):return min(1,max(x,0))
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def curve(x,P):
    if x<=P[0][0]:return P[0][1]
    for i,((a,b),(c,d)) in enumerate(zip(P,P[1:])):
        if x<=c:
            t=(x-a)/(c-a);h=c-a
            u,v=P[max(0,i-1)];w,y=P[min(len(P)-1,i+2)]
            return mix(b,d,smooth(t))+h*t*(1-t)*((1-t)*(d-v)/(c-u)-t*(y-b)/(w-a))
    return P[-1][1]
def samples(keys,d):
    out=[keys[0]]
    for a,b in zip(keys,keys[1:]):
        out.extend(mix(a,b,t) for t in steps(max(1,round((b-a)/d)))[1:])
    return out
def sp(x,p):return math.copysign(abs(x)**p,x)
def oval(n,p=1):return [(sp(cos(t),p),sp(sin(t),p)) for t in angles(n)]
def blob(center,r,n=20,m=8,p=.8):
    u,x,z=center;a,b,c=r
    grid([[(u+a*co*sp(cos(t),p),x+b*si*sp(cos(t),p),z+c*sp(sin(t),p)) for co,si in oval(n,p)] for t in [mix(-1.54,1.54,i) for i in steps(m)]],True)
def tube(path,r,n=10,closed=False):
    path=[Vector(p) for p in path]
    rows=[];v=None
    for i,o in enumerate(path):
        t=(path[(i+1)%len(path) if closed else min(i+1,len(path)-1)]-path[i-1 if closed or i else 0]).normalized()
        if v is None:v=t.orthogonal().normalized()
        w=t.cross(v).normalized();v=w.cross(t).normalized()
        rr=r[i] if isinstance(r,list) else r
        rows.append([tuple(o+rr*(v*cos(a)+w*sin(a))) for a in angles(n)])
    grid(rows,True,closed)
def rod(a,b,r,n=10,k=5):tube([lerp(a,b,t) for t in steps(k)],r,n)
S=[(-1,'L'),(1,'R')]

# Measured at the hubs of side_left (512, 1676.5) on a 2110 px silhouette.
F,R=-1313.5,1313.5
LEAD,TRAIL=-2407.5,2352.5
axles=[(F,'F',783,370,346,302),(R,'R',766,374,386,332)]
for u,c,x,z,w,rw in axles:
    for s,l in S:
        empty('Wheel_'+c+l,'WHEELS',(s*x/1000,-u/1000,z/1000))
D=33
U0,U1=-2248,2272
def width(u):
    return curve(u,[(U0,832),(-1960,842),(F,831),(-775,819),(0,811),(640,815),(1120,830),(R,835),(1830,832),(2070,824),(U1,802)])
def high(u):
    return curve(u,[(U0,710),(-2239,733),(-2211,767),(-2160,804),(-2070,844),(-1930,888),(-1760,901),(-1520,914),(-1120,934),(-657,943),(-410,919),(0,912),(615,917),(920,954),(1180,974),(1390,972),(1750,947),(2060,909),(2150,892),(2210,856),(2252,803),(U1,746)])
def low(u):return 238+18*smooth((u+600)/1550)+32*smooth((-u-1730)/350)+117*smooth((u-1780)/492)
def edge(u):return high(u)-63-21*smooth((u-1910)/362)
def waist(u):return min(edge(u)-72,715+17*smooth((u+1520)/2750)-34*smooth((-u-1690)/450))
def flank(u,z):
    t=sat((z-low(u))/(edge(u)-low(u)))
    return width(u)-88*(1-t)**4+10*sin(t*pi)-6*t+5*exp(-((z-waist(u))/19)**2)
def sweep(u,x):
    a=abs(x)/830
    return u+(51*a*a+155*a**7)*smooth((-u-1830)/418)-(32*a*a+93*a**6)*smooth((u-1880)/392)
def cap(u,x):
    a=abs(x)
    wing=exp(-((u+1320)/660)**2)
    return high(u)-23*(a/700)**2+(13+25*wing)*smooth((a-596)/111)
def crown(u,x):return sweep(u,x),x,cap(u,x)
def sidepoint(u,s,z):
    y=flank(u,z)
    return sweep(u,y),s*y,z
def shoulder(u,s,t):
    a=t*pi/2
    x=mix(700,flank(u,edge(u)),sin(a))
    h=mix(edge(u),cap(u,700),cos(a))
    return sweep(u,x),s*x,h
def shut(front,z):
    return (-556+41*sat((z-300)/435)+58*smooth((z-715)/192)) if front else (626+64*sat((z-260)/460)-36*smooth((z-730)/180))
def body():
    for s,l in S:
        rail=[]
        def append(row):
            for y in row:
                if not rail or abs(y-rail[-1])>.001:rail.append(y)
        # A continuous horseshoe of quad loops, with two valence changes at
        # 45 degrees. The side runs fan horizontally and the crown runs up.
        cuts={}
        L=4;M=12;N=6
        for u,c,_,z,*rest in axles:
            part('Fender_'+c+l)
            def arch(i,dr):
                a=min(4*M,max(i,0))*pi/(4*M)
                drop=max(-i,i-4*M,0)/L
                foot= (350 if u<0 else 290) if i<0 else (245 if u<0 else 278)
                r=z+18+dr*.85
                j=u-(r+12+30*drop**2)*cos(a)
                h=z+(r+(-5 if u<0 else 10))*sin(a)-(z-foot)*drop+14*(dr/87)*drop**2
                return j,h
            rows=[]
            for i in range(-L,4*M+L+1):
                row=[]
                for d,y in [(0,899),(0,946),(4,961),(11,970),(25,965),(43,951),(61,925),(74,890),(82,857),(87,None)]:
                    j,h=arch(i,d)
                    x=flank(j,h)
                    if y is not None:x=mix(x,y,.36+.64*smooth((h-201)/226))
                    row.append((j,s*x,h))
                rows.append(row)
            grid(rows,rev=s<0)
            grid([[(j,s*mix(abs(x),569,t),h) for t in steps(9)] for j,x,h in [r[0] for r in rows]],rev=s>0)
            def upper(i):
                j,h=arch(i,87)
                return [lerp((j,h),(j+(j-u)*.13,edge(j+(j-u)*.13)),t) for t in steps(N)]
            for sign,I in [(-1,0),(1,4*M)]:
                v=[arch(I-sign*i,87) for i in range(-L,M)]
                cuts[u,sign]=v+upper(I-sign*M)
            mid=[upper(i) for i in range(M,3*M+1)]
            grid([[sidepoint(j,s,h) for j,h in col] for col in mid],rev=s<0)
            cuts[u,0]=[col[-1][0] for col in mid]
            part('Rivets_'+c+l)
            for i in np.linspace(2,len(rows)-3,14).round().astype(int):
                j,b,h=rows[i][6]
                lathe((j,b,h),((j-u)/403,s,(h-z)/403),[(-6,11),(4,11),(7,8),(7,4),(6,2)],12,True)
        def column(u,door=None):
            out=[]
            for t in [0,.075,.15,.225,.3,.37,.44,.51,.58,.65,.72,.79,.86,.92,.96,.985,1,1.10,1.27,1.46,1.65,1.84,2]:
                j=u
                for _ in range(4):
                    z=mix(low(j),waist(j),t) if t<=1 else mix(waist(j),edge(j),t-1)
                    if door!=None:j=shut(door,z)
                out.append((j,z))
            return out
        def panel(name,a,b,count):
            part(name+l)
            cols=[]
            for t in steps(count):
                col=[]
                for k,(p,q) in enumerate(zip(a,b)):
                    j,h=lerp(p,q,t)
                    # Curve the top row into the wing crown and taper the sill.
                    if k==len(a)-1:h=edge(j)
                    elif k>L+M:h+=((k-L-M)/N)*(edge(j)-mix(edge(p[0]),edge(q[0]),t))
                    elif k<L:h+=(1-k/L)*(low(j)-mix(low(p[0]),low(q[0]),t))
                    col.append((j,h))
                cols.append(col)
            append([col[-1][0] for col in cols])
            grid([[sidepoint(j,s,h) for j,h in col] for col in cols],rev=s<0)
        A=column(-500,True);B=column(690,False)
        panel('Fender_F',column(U0),cuts[F,-1],15)
        append(cuts[F,0])
        panel('Fender_F',cuts[F,1],A,10)
        panel('Door_',A,B,36)
        panel('Fender_R',B,cuts[R,-1],7)
        append(cuts[R,0])
        panel('Fender_R',cuts[R,1],column(U1),16)
        part('Shoulder_'+l)
        grid([[shoulder(j,s,t) for t in steps(8)] for j in rail],rev=s>0)
        part('Door_Trim_'+l)
        for front,col in [(True,A),(False,B)]:
            path=[sidepoint(j,s,h) for j,h in col[2:]]
            for t in steps(8)[:-1][::-1]:
                j=shut(front,shoulder(col[-1][0],s,t)[2])
                path.append(shoulder(j,s,t))
            tube(path,4.3,8)
        tube([sidepoint(j,s,mix(low(j),waist(j),.15)) for j in samples([A[2][0],B[2][0]],32)],4.2,8)
    for a,b,n in [(U0,-690,'Hood'),(-690,1800,'Belt'),(1800,U1,'Trunk')]:
        part(n)
        deck(n,a,b)

def finish():
    allv=[];allf=[];weights=[];counts={};start=0
    for name,(vs,fs,g) in data.items():
        v=np.asarray(vs,dtype=float)[:,[1,0,2]]*[1,-1,1]
        q=np.array(fs,np.int32)
        m=bpy.data.meshes.new(name)
        ob=bpy.data.objects.new(name,m)
        scene.collection.objects.link(ob)
        ob.parent=objects[g]
        # Weld coincident section boundaries within each named part only.
        _,take,remap=np.unique(v.round(5),axis=0,return_index=True,return_inverse=True)
        v=v[take]
        q=remap.reshape(-1)[q].astype(np.int32)
        assert (np.diff(np.sort(q,axis=1),axis=1)>0).all(),name
        m.from_pydata((v*.001-np.array(ob.parent.location)).tolist(),[],q.tolist())
        m.update()
        assert not m.validate(verbose=False),name
        ob.show_wire=True;ob.show_all_edges=True
        assert len(m.polygons)==len(q) and all(p.loop_total==4 for p in m.polygons)
        counts[name]=len(q)
        allv.append(v);allf.append(q+start);start+=len(v)
        # Creases and open boundaries get an extra pen weight.
        edges=np.empty((len(m.edges),2),np.int32)
        m.edges.foreach_get('vertices',edges.ravel())
        indices=np.empty(q.size,np.int32)
        m.loops.foreach_get('edge_index',indices)
        normal=np.empty((len(q),3),np.float32)
        m.polygons.foreach_get('normal',normal.ravel())
        sums=np.zeros((len(edges),3))
        np.add.at(sums,indices,np.repeat(normal,4,axis=0))
        length=np.linalg.norm(sums,axis=1)
        line=np.where(length[indices]<1.2,2,(length[indices]<1.94)*1).astype('u1')
        if name.startswith(('Fender_','Shoulder_','Belt','Sill_')):
            line=np.minimum(line,1)
        weights.append(line)
    v=np.vstack(allv);q=np.vstack(allf)
    print(len(q),'quads',len(counts),'meshes',v.min(0),v.max(0),flush=True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                spc=area.spaces.active
                spc.region_3d.view_distance=6.25;spc.region_3d.view_location=(0,0,.63)
                spc.overlay.show_floor=False;spc.overlay.show_extras=False
                spc.overlay.show_axis_x=spc.overlay.show_axis_y=False
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'car23.blend'))
    if not quick:report(counts,v)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        exe=tmp+'/plot.exe'
        subprocess.run([os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/optimize','/out:'+exe,'HiddenLines.cs'],check=True)
        with open(tmp+'/mesh.bin','wb') as f:
            f.write(struct.pack('ii',len(v),len(q)));q.tofile(f);np.concatenate(weights).tofile(f)
            for name,eye,h in [('left',(-1,0,0),534),('top',(0,0,1),690),('front',(0,1,0),1104),('rear',(0,-1,0),1104),('right',(1,0,0),534),('front34',(-1,1.13,.28),840),('rear34',(1,-1.19,.30),840)]:
                if quick and name not in ['left','top','front']:continue
                dz=Vector(eye).normalized()
                dx=Vector((0,-1,0)) if name=='top' else Vector((0,0,1)).cross(dz).normalized()
                dy=dz.cross(dx)
                p=(v-[0,27.5,660])@np.array([dx,-dy,dz]).T
                if '34' in name:
                    dist=9000
                    p[:,:2]*=dist/(dist-p[:,2:3])
                    p[:,2]=dist*dist/(dist-p[:,2])-dist
                    p[:,:2]-=(p[:,:2].max(0)+p[:,:2].min(0))/2
                    scale=min(1490/np.ptp(p[:,0]),(h-70)/np.ptp(p[:,1]))
                else:scale=1490/(1940 if name in ('front','rear') else 4760)
                p[:,:2]=p[:,:2]*scale+[800,h/2]
                rh=round(scale*(1940 if name=='top' else 1320))
                f.write(bytes([len(name)])+name.encode()+struct.pack('iii',h,1490 if name in ('left','front','rear','top') else 0,rh))
                p.astype('f').tofile(f)
        subprocess.run([exe,tmp+'/mesh.bin'],check=True)
def build():
    body()
    cabin()
    ends()
    equipment()
    wheels()
    details()
    finish()

# Production surfaces. All section sweeps and end patches use quadrilateral strips.
def fill(ring,rev=False):
    n=len(ring)//4
    assert n*4==len(ring)
    r=np.array(ring+[ring[0]])
    a=r[:n+1];b=r[n:2*n+1];c=r[2*n:3*n+1][::-1];d=r[3*n:][::-1]
    T=np.linspace(0,1,n+1)[:,None]
    grid([a*(1-t)+c*t+(1-T)*(d[i]-a[0]*(1-t)-c[0]*t)+T*(b[i]-a[-1]*(1-t)-c[-1]*t) for i,t in enumerate(steps(n))],rev=rev)
def skin(rows,caps=False,rev=False):
    grid(rows,True,rev=rev)
    if caps:
        fill(rows[0],not rev);fill(rows[-1],rev)
def lathe(o,axis,profile,n=16,caps=False,loop=False):
    w=Vector(axis).normalized();a=w.orthogonal().normalized();b=w.cross(a)
    rays=[a*cos(t)+b*sin(t) for t in angles(n)]
    rows=[[tuple(Vector(o)+w*d+v*r) for v in rays] for d,r in profile]
    if loop:grid(rows,True,True)
    else:skin(rows,caps)
def rr(w,h,r,n=4,m=2,k=3):
    # clockwise from bottom left as viewed along the positive extrusion axis
    pts=[]
    for (x,y,t,l,d,dx,dy) in [(w-r,-h+r,-pi/2,m,h-r,0,1),(w-r,h-r,0,n,w-r,-1,0),(-w+r,h-r,pi/2,m,h-r,0,-1),(-w+r,-h+r,pi,n,w-r,1,0)]:
        pts.extend((x+r*cos(t+q*pi/2),y+r*sin(t+q*pi/2)) for q in steps(k)[:-1])
        pts.extend((x+r*cos(t+pi/2)+2*d*dx*q,y+r*sin(t+pi/2)+2*d*dy*q) for q in steps(l)[:-1])
    return pts
def block(o,r,bevel=.24,n=16):
    u,x,z=o;a,b,c=r
    rows=[]
    for t,f in [(-1,.87),(-.92,.97),(-.7,1),(.7,1),(.92,.97),(1,.87)]:
        rows.append([(u+a*co*f,x+b*si*f,z+c*t) for co,si in oval(n,bevel)])
    skin(rows,True)
def rim(path,r=4,n=8):tube(path,r,n,True)

def wheels():
    for u,c,x,z,w,rw in axles:
        for s,l in S:
            code=c+l;par='Wheel_'+code
            def component(n):part(n+'_'+code,par)
            def axis(j,h,d,profile,N=24,caps=False,loop=False):
                lathe((u+j,s*(x+d),z+h),(0,s,0),profile,N,caps,loop)
            component('Tyre')
            W=w/2;B=rw/2
            half=[(B-6,237),(B+2,244),(W-4,257),(W,276),(W-1,z-62),(W-4,z-40),(W-11,z-21),(W-21,z-9),(W-33,z-3),(W-43,z-1)]
            for y in [.57*W,.19*W]:
                half.extend([(y+5,z),(y+3,z-6),(y-3,z-6),(y-5,z)])
            profile=[(-a,b) for a,b in half]+half[::-1]
            axis(0,0,0,profile,128,loop=True)
            component('Rim')
            profile=[(-B,190.5),(-B+7,190.5),(-B+14,185),(-54,182),(-41,172),(34,172),(46,183),(B-14,184),(B-7,190.5),(B,190.5),(B,184),(B-5,179),(B-16,178),(B-20,171),(45,167),(31,162),(-42,162),(-56,173),(-B,180)]
            axis(0,0,0,profile,72,loop=True)
            component('Tyre')
            for sidewall in [-1,1]:
                rim([(u+(z-48)*cos(t),s*(x+sidewall*(W-3)),z+(z-48)*sin(t)) for t in angles(80)],2,6)
                rim([(u+253*cos(t),s*(x+sidewall*(W-5)),z+253*sin(t)) for t in angles(80)],2,6)
            component('Rim')
            # Broad flared six-spoke centres with a recessed lip.
            for t in angles(6):
                a=t+pi/2
                rows=[]
                for radius,width,d in [(55,32,35),(70,27,39),(87,22,42),(111,22,47),(137,25,48),(151,28,46),(163,32,44),(172,41,43)]:
                    rows.append([(u+radius*cos(a)-b*sin(a),s*(x+B-d+h),z+radius*sin(a)+b*cos(a)) for b,h in rr(width,13,7,3,1,2)])
                grid(rows,True,rev=s>0)
            axis(0,0,B-62,[(0,65),(8,70),(23,70),(32,65),(34,57),(34,32.5),(42,32.5),(48,28),(49,20)],36,True)
            component('Lugs')
            for a in angles(5):
                j,h=49*sin(a),49*cos(a)
                axis(j,h,B-29,[(0,14),(3,14),(5,11),(15,11),(17,9),(17,4)],12,True)
            component('Disc')
            axis(0,0,0,[(-14,146),(-11,150),(11,150),(14,146),(14,125),(14,99),(14,76),(14,30),(-14,30)],56,loop=True)
            for a in angles(18):
                axis(134*cos(a),134*sin(a),14,[(0,6),(1,5),(1,3)],8)
            component('Hub')
            axis(0,0,0,[(14,70),(24,70),(B-62,65),(B-62,30),(14,30)],32,loop=True)
            component('Caliper')
            rows=[]
            for t in steps(10):
                a=(t-.5)*1.0
                rows.append([(u+(131+r)*cos(a),s*(x+d),z+(131+r)*sin(a)) for r,d in rr(29-7*(2*t-1)**4,35,10,2,2,2)])
            skin(rows,True,rev=s<0)
            for label in ['Rim','Lugs','Hub','Caliper','Disc']:
                points=data[label+'_'+code][0]
                scale=237/190.5
                points[:]=[(u+(j-u)*scale,y,z+(k-z)*scale) for j,y,k in points]

# Longitudinal roof sections: centre station, centre height, half-span,
# station and height on the outer glass rail, then side window coordinates.
C=[(-630,cap(-630,0),647,-506,cap(-506,632),-416,700,cap(-416,700)),
   (-571,989,635,-479,963,-363,680,948),
   (-405,1123,575,-335,1098,-224,599,1090),
   (-274,1227,515,-251,1208,-124,546,1186),
   (-222,1261,498,-218,1243,-77,526,1209),
   (-157,1286,480,-159,1262,-15,511,1219),
   (-40,1305,465,-46,1270,58,502,1224),
   (154,1317,444,173,1282,199,497,1226),
   (330,1320,442,330,1285,330,496,1227),
   (531,1316,444,516,1281,507,498,1224),
   (687,1306,447,656,1271,628,506,1214),
   (786,1290,452,764,1260,685,522,1182),
   (889,1260,458,891,1247,741,565,1111),
   (968,1234,462,975,1225,798,614,1024),
   (1057,1202,466,1061,1192,843,663,968),
   (1130,1177,468,1129,1166,890,700,cap(890,700)),
   (1260,1132,470,1247,1117,1018,700,cap(1018,700)),
   (1470,1059,473,1452,1043,1277,700,cap(1277,700)),
   (1660,992,478,1637,978,1547,700,cap(1547,700)),
   (1740,963,480,1708,950,1665,700,cap(1665,700)),
   (1790,cap(1790,0),481,1768,cap(1768,481),1735,700,cap(1735,700))]
profiles=[[(row[0],row[k]) for row in C] for k in range(1,8)]
def sect(u):return [curve(u,P) for P in profiles]
def roof(u,f):
    h,w,j,z,*_=sect(u)
    return mix(u,j,f*f),w*f,mix(h,z,.61*f*f+.39*f**4)
def sail(u,s,t):
    h,w,j,z,q,x,k=sect(u)
    # Quarter-ellipse gutter eases out into the almost straight A-post and sail.
    b=smooth((u+362)/268)*(1-smooth((u-652)/520))
    a=mix(t,sin(t*pi/2),b*.89)
    d=mix(t,1-cos(t*pi/2),b*.86)
    return mix(j,q,t),s*mix(w,x,a),mix(z,k,d)+sin(pi*t)*(6+9*smooth((u-823)/270))*(1-smooth((u-1430)/360))
def cabin():
    # Central crown with two actual holes. Map rounded rings to the curved
    # section grid, spreading their corners back out to the four outer rails.
    fs=[2*t-1 for t in steps(36)]
    part('Roof')
    mid=samples([-157,330,786],30)
    grid([[roof(u,f) for f in fs] for u in mid],rev=True)
    allu=[]
    for A,B,lo,hi,width0,n in [(-630,-157,-608,-232,.951,20),(786,1790,938,1667,.913,34)]:
        outer=[(f,A) for f in fs[:-1]]+[(1,mix(A,B,t)) for t in steps(n)[:-1]]+[(f,B) for f in fs[::-1][:-1]]+[(-1,mix(B,A,t)) for t in steps(n)[:-1]]
        # rr starts at the rightmost end of the bottom straight.
        ring0=rr(445,(hi-lo)/2,42,32,n-4,4)
        ring0=ring0[-34:]+ring0[:-34]
        inner=[(x*width0/445,(hi+lo)/2+v) for x,v in ring0]
        part('Roof')
        grid([[roof(u,f) for f,u in [lerp(p,q,t) for p,q in zip(outer,inner)]] for t in steps(4 if A<0 else 6)],True)
        part('Window_Trim')
        rim([roof(u,f) for f,u in inner],4.7)
        allu+=samples([A,B],(B-A)/n)[:-1]
        if A<0:allu+=mid[:-1]
    allu+=[1790]
    for s,l in S:
        part('Roof')
        grid([[sail(u,s,t) for t in steps(12)] for u in allu],rev=s>0)
        for back in (False,True):
            j=1790 if back else -630
            end=1800 if back else -690
            row=[roof(j,f*s) for f in steps(18)[:-1]]+[sail(j,s,t) for t in steps(12)]
            grid([[lerp(p,crown(end,p[1]),t) for p in row] for t in steps(4)],rev=back==(s>0))
        part('Window_Trim')
        rail=[sail(u,s,1) for u in samples([-630,-310,210,760,1060,1130],27)]
        # Lower corners round into the belt moulding.
        rail+= [crown(j,s*700) for j in samples([-380,29,852],37)[::-1]]
        rim(rail,8)
        rod((588,s*506,1216),(627,s*700,910),19,12,10)
        part('C_Louvres_'+l)
        for i in range(5):
            def slit(a,b,d):
                y=(b+1)*.5
                goal=848+58*i+23*a+79*y
                # Find the lateral fraction at a given station/height on the sail.
                height=mix(1164-11*i,1016,y)
                lo=0.;hi=1.
                for _ in range(12):
                    t=(lo+hi)/2
                    p=780.;q=1590.
                    for _ in range(14):
                        u=(p+q)/2
                        if sail(u,s,t)[0]<goal:p=u
                        else:q=u
                    j,x,z=sail(u,s,t)
                    if z>height:lo=t
                    else:hi=t
                return j,s*(abs(x)+.8*d),z+.65*d
            # Rolled lips follow the curvature of the sail.
            rings=[]
            for f,d in [(1,-2),(.99,6),(.86,11),(.74,8),(.7,0)]:
                rings.append([slit(a*f,b*f,d) for a,b in oval(24,.46)])
            grid(rings,True,rev=s>0)

def deck(n,a,b):
    if n=='Belt':
        for s,l in S:
            grid([[crown(j,s*x) for x in samples([467,700],33)] for j in samples([a,b],34)],rev=s>0)
        return
    hood=n=='Hood'
    us=samples([a,-2238,-2210,-2160,-1640,-1470,-1422,-1252,b] if hood else [a,2130,2210,2252,b],32)
    xs=samples([-600,-461,-318,0,318,461,600],31)
    def surface(u,x):
        r=abs(x)/600
        if hood:
            w=596-25*smooth((-u-1570)/630)-55*(1-sat((u-a)/128)**.5)**2-17*smooth((u+1000)/310)
            j=u+(-66+49*r*r-36*(1-smooth((abs(x)-177)/51)))*smooth((u+1100)/410)
        else:
            w=553+61*smooth((u-a)/(b-a))-31*smooth((u-2180)/92)
            j=u+(74-51*r*r)*(1-smooth((u-a)/210))
        return j,x+math.copysign(1,x)*(w-600)*smooth((abs(x)-465)/135)
    for i,j in zip(us,us[1:]):
        cut=-1640<=i<-1470 or -1422<=i<-1252
        for row in ([xs[:xs.index(-461)+1],xs[xs.index(-318):xs.index(318)+1],xs[xs.index(461):]] if cut else [xs]):
            grid([[crown(*surface(u,x)) for x in row] for u in [i,j]],rev=True)
    part('Hood_Seam' if hood else 'Trunk_Seam')
    end=b if hood else a
    path=[crown(*surface(j,-600)) for j in (us if hood else us[::-1])[:-1]]
    path+=[crown(*surface(end,x)) for x in xs]
    path+=[crown(*surface(j,600)) for j in (us[::-1] if hood else us)[1:]]
    tube(path,3.4,6)
    part('Shoulder_Deck')
    def outer(j):return j+(-8 if hood else 8)*(1-smooth(abs(j-end)/80))
    for s,l in S:
        grid([[crown(*lerp(surface(j,600*s),(outer(j),s*700),t)) for t in steps(5)] for j in us],rev=s>0)
    # Curved cowl and boot cut meet the straight station beneath the glass.
    part('Cowl' if hood else 'Rear_Deck')
    for s,l in S:
        ends=[surface(end,s*x) for x in xs if x>=0]
        ends+=[lerp(ends[-1],(outer(end),700*s),t) for t in steps(5)[1:]]
        for p,q in zip(ends,ends[1:]):
            if max(abs(p[0]-end),abs(q[0]-end))<.01:continue
            # Offset the inboard edge so the closing strips never collapse.
            base=end
            grid([[crown(mix(u,base,t),x) for u,x in [p,q]] for t in steps(3)],rev=hood==(s>0))
    if not hood:return
    part('Hood_Louvres','FRONT')
    for s,l in S:
        for u in [-1555,-1337]:
            def panel(v,y,h):
                j,x,z=crown(u+v,s*(389.5+y))
                return j,x,z+h
            grid([[panel(a*f,b*f,h) for a,b in rr(85,71.5,10,4,4,3)] for f,h in [(1.06,-1),(1.02,5),(.94,5),(.89,1),(.89,-29)]],True,rev=s<0)
            for v in range(-70,73,20):
                grid([[panel(v+t,y,h) for y in [-67,-34,0,34,67]] for t,h in [(-9,-17),(7,-2),(10,-2),(11,-7)]],rev=s<0)

def equipment():
    part('Hood_Scoop','FRONT')
    # Flared lower edge, arched lip and tail that rolls down into the bonnet.
    def intake(t):
        out=[]
        for a in range(-14,15):
            k=abs(a)
            w,h=[(k/10*.77,1-.056*(k/10)**2),(.86,.88),(.92,.71),(.98,.19),(1,0)][max(0,k-10)]
            f=math.copysign(w,a)
            u=mix(-1361,-815,t)-46*(1-h)*(1-t)**4-56*t**3*f**4
            x=(194+14*sin(t*pi)-15*t**2)*f
            z=cap(u,x)
            out.append((u,x,z+(1020-8*t-cap(u,0))*h*(1-smooth((t-.74)/.26))))
        return out
    grid([intake(t) for t in steps(23)],rev=True)
    grid([[(u+d,x*f,mix(cap(u,x),z,f)) for u,x,z in intake(0)] for d,f in [(0,1),(-5,.97),(-4,.88),(2,.82),(42,.82)]])
    for j in range(-7,8):rod((-1347,j*20,924),(-1347,j*20,993-7*(j/7)**2),2,6,2)
    for j in range(4):rod((-1347,-152,938+j*17),(-1347,152,938+j*17),2,6,7)
    part('Scoop_Ramp','FRONT')
    def ramp(t,f):
        j=-2010+623*t+38*(1-t)**4*f**4
        x=f*(176+19*t+8*sin(t*pi))
        u,x,h=crown(j,x)
        return u,x,h+smooth(t/.14)*(9+8*(1-smooth((abs(f)-.42)/.11)))*(1-smooth((abs(f)-.87)/.13))
    grid([[ramp(t,f) for f in samples([-1,-.91,-.52,-.43,0,.43,.52,.91,1],.15)] for t in steps(20)],rev=True)
    for s,l in S:
        part('Hood_Pins','FRONT')
        u=-1954
        p=crown(u,s*480)
        lathe(p,(-.21,0,1),[(-7,35),(8,35),(12,32),(12,15),(18,10),(31,9)],20,True)
        rim([(p[0]+14*cos(t),s*480,p[2]+29+13*sin(t)) for t in angles(16)],4)
        path=[]
        for t in steps(16):
            j,x,z=crown(mix(u,U0,t),s*mix(480,446,t))
            path.append((j-17*t**4,x,z+29-19*t))
        j,x,h=path[-1]
        tube(path+[(j-4,x,h-26),(j+5,x,h-39),(j+62,x,h-41)],4,8)
        part('Wipers','FRONT')
        def wiper(t,d):
            j,x,z=roof(-601+24*t+d,s*(.18+.72*t))
            return j-14,x,z+8
        tube([wiper(t,0) for t in steps(12)],6,8)
        tube([wiper(t,16) for t in steps(12)[3:]],7,8)
        lathe(wiper(0,0),(0,0,1),[(-34,15),(2,15),(7,10)],12,True)
        part('Mirror_'+l)
        p=shoulder(-298,s,.38)
        blob(p,(51,23,10),20,8)
        rod(p,(-273,s*791,951),10,10,5)
        rows=[]
        for d,f in [(-76,.21),(-71,.44),(-58,.65),(-36,.83),(-9,.95),(18,1),(39,.99),(53,.95),(60,.87),(60,.79),(53,.78)]:
            rows.append([(-266+d,s*(797+64*f*a),966+47*f*b) for a,b in oval(24,.88)])
        skin(rows,True,rev=s<0)

def ends():
    for front,u,sign in [(True,U0,-1),(False,U1,1)]:
        group='FRONT' if front else 'REAR'
        part('Nose' if front else 'Tail_Panel',group)
        mid,h,w,bottom=(584,102,789,451) if front else (602,108,751,463)
        def face(x,z,d=0):
            rake=(41+32*sat((685-z)/205)) if front else -10-16*((z-593)/147)**2
            return sweep(u,x)+rake+sign*d,x,z
        def ring(W,H,r,d):
            return [face(x,mid+z,d) for x,z in rr(W,H,r,44,8,6)]
        # The bonnet rolls forward over the lamp buckets and turns underneath.
        opening=ring(w,h,48,0)
        outline=[]
        for j,x,z in opening:
            s=1 if x>0 else -1
            if z>=mid+h-.01:
                outline.append(crown(u,x*700/(w-48)))
            elif z<=mid-h+.01:
                outline.append(face(x*706/(w-48),bottom))
            elif abs(x)>=w-.01:
                t=.5+.5*(z-mid)/(h-48)
                outline.append(sidepoint(u,s,mix(bottom,edge(u),t)))
            else:
                t=abs(atan2(abs(x)-w+48,abs(z-mid)-h+48))/(pi/2)
                outline.append(shoulder(u,s,t) if z>mid else lerp(face(706*s,bottom),sidepoint(u,s,bottom),sin(t*pi/2)))
        rows=[]
        for t in steps(6):
            row=[]
            for a,b in zip(outline,opening):
                j,x,z=lerp(a,b,t)
                k=smooth((b[2]-mid)/80)
                row.append((j-(17 if front else -5)*sin(t*pi)*k,x,z-6*sin(t*pi)*k))
            rows.append(row)
        depth=86 if front else 51
        rows+=[ring(w-4,h-3,46,-11),ring(w-8,h-6,43,-29),ring(w-10,h-7,41,-depth*.69),ring(w-17,h-12,38,-depth)]
        grid(rows,True,rev=front)
        grid([[face(x,mid+z,-depth-1) for x in samples([-w+10,0,w-10],34)] for z in samples([-h+5,h-5],23)],rev=front)
        for s,l in S:
            grid([[(mix(face(t*s*flank(u,z),z,-(48+58*(1-f)**2) if front else -68*(1-f))[0],sidepoint(u,s,z)[0],t**8),s*t*flank(u,z),z)
                    for t in steps(26)] for f in steps(10) for z in [mix(low(u),bottom,f)]],rev=front==(s>0))

        if front:
            part('Front_Bumper','FRONT')
            # A swept circular bumper with short returns back to the flares.
            path=[]
            half=[(-2244+48*t**2,712*t,433) for t in steps(23)]
            half+=[(-2040-156*cos(a),712+127*sin(a),433+7*sin(a)) for a in [t*pi/2 for t in steps(11)[1:]]]
            half+=[(-2040+206*t,839+12*t,440-9*t) for t in steps(8)[1:]]
            path=[(j,-x,z) for j,x,z in half[::-1][:-1]]+half
            tube(path,[41-8*smooth((j+1910)/76) for j,x,z in path],20)
            for s,l in S:blob((-1834,s*851,431),(26,33,33),20,8)
            # Rounded cheeks continuing from the lower lip to the bumper ends.
            part('Nose','FRONT')
            for s,l in S:
                grid([[(-2064+209*t+21*sin(pi*f),s*(748+77*t+17*sin(pi*f)),mix(255+90*t,414,f)) for t in steps(9)] for f in steps(7)],rev=s>0)
            part('Grille','FRONT')
            for W,H,z,d in [(508,90,584,7),(646,44,344,14)]:
                def grille(x,y,o):
                    if H>60:return face(x*(1+.028*y/H),z+y,o)
                    return (-2139+85*(x/660)**4-o-.21*y,x,z+y)
                grid([[grille(x,y,d+e) for x,y in rr(W+q,H+q,24+q,34,4,4)] for q,e in [(14,-70),(14,-8),(10,0),(3,0),(0,-4),(-1,-29)]],True,rev=True)
                for j in range(-int((W-8)/36),int((W-8)/36)+1):
                    tube([grille(j*36,y,d-17) for y in [-H,0,H]],2.7,6)
                for j in range(-int((H-4)/17),int((H-4)/17)+1):
                    tube([grille(x,j*17,d-16) for x in samples([-W,W],74)],2.5,6)
            for s,l in S:
                part('Intake_Uprights','FRONT')
                grid([[(-2138+a-21*t,s*155+b,289+t*113) for a,b in rr(38,31,14,4,4,3)] for t in steps(6)],True)
            empty('Headlights','FRONT')
            for s,l in S:
                for x,z,r,d in [(658,584,101,-26),(555,343,33,25)]:
                    part(('Headlamp_' if r>50 else 'Auxiliary_')+l,'Headlights')
                    origin=face(s*x,z,d) if r>50 else grille(s*x,0,d)
                    lathe(origin,(-1,-.24*s,0),[(a*r,b*r) for a,b in [(-.73,1.02),(-.14,1.04),(-.07,1.04),(.01,1.01),(.03,.96),(.02,.9),(-.04,.88),(-.02,.82),(.06,.74),(.12,.62),(.16,.49),(.19,.35),(.21,.29)]],40 if r>50 else 20,True)

        else:
            empty('Taillights','REAR')
            for s,l in S:
                for index in range(3):
                    part('Taillight_'+l+str(index+1),'Taillights')
                    x0=s*(477+index*99)
                    rows=[[face(x0+x,mid+z,d) for x,z in rr(48-q,101-q,27-q*.5,4,8,4)] for q,d in [(0,-55),(0,-16),(3,-8),(10,-7),(14,-12),(14,-28),(20,-27)]]
                    grid(rows,True)
                    fill(rows[-1])
            part('Fuel_Cap','REAR')
            lathe((u,0,mid),(1,0,0),[(-60,83),(-32,83),(-25,80),(-25,71),(-21,68),(-23,57)],40,True)
            part('Rear_Bumper','REAR')
            rows=[]
            # Vary section height above the number plate and wrap the tips
            # into the haunches. Lower return leaves the centre of the diffuser open.
            for t in samples([-1,-.98,-.94,-.86,-.32,-.24,0,.24,.32,.86,.94,.98,1],.023):
                a=abs(t)
                x=812*t
                cut=1-smooth((abs(x)-184)/62)
                r=1-.66*smooth((a-.87)/.13)
                j=2258-50*a*a-77*a**8-91*a**20
                row=[]
                for v,h in rr(65,73,39,4,6,4):
                    row.append((j+v*(1-.9*a**14),x+.54*t**13*v-45*t**17,423+68*a**10+r*(h*(1-.69*cut)+50*cut)))
                rows.append(row)
            skin(rows,True,rev=False)
            part('Plate_Recess','REAR')
            rows=[[(u+d,x,329+z) for x,z in rr(230-q,124-q,38-q*.47,14,6,3)] for q,d in [(0,-118),(0,-35),(7,3),(15,8),(23,2),(32,-18),(55,-18),(61,-8),(68,-8),(73,-23)]]
            grid(rows,True)
            fill(rows[-1])
            for s,l in S:
                part('Rear_Bumper','REAR')
                lathe((2280,557*s,401),(1,0,0),[(-17,22),(14,22),(16,18)],16,True)
                # The rear skin curls under to the roof of each diffuser.
                # Carry the same turn forward to the foot of the rear flare.
                def turn(t,f):
                    a=t*pi*.5
                    j=U1
                    x=flank(j,low(j))
                    v=sin(a)
                    u=mix(mix(2180,2253,v),mix(2106,sweep(j,x),v),f**4)
                    y=s*mix(204,672+v*(x-672),f)
                    h=mix(277+11*f*f,low(j),1-cos(a))
                    return (u,y,h)
                grid([[turn(t,f) for f in steps(17)] for t in steps(7)],rev=s<0)
                def curl(j,t):
                    z=low(j)
                    q=sidepoint(j,s,z)
                    x=abs(q[1])
                    f=smooth((j-1830)/(U1-1830))
                    a=t*pi/2
                    return (mix(q[0],mix(j,2106,f),1-cos(a)),s*mix(x,672,1-cos(a)),z-((z-288)*f+8*(1-f))*sin(a))
                grid([[curl(j,t) for t in steps(7)] for j in samples([1830,U1],29)],rev=s<0)
            rim([(2323,463+35*cos(a),362+35*sin(a)) for a in angles(24)],8)
            block((2305,463,397),(24,15,27))

    part('Splitter','FRONT')
    # Rolled chin below the three intake bays.
    rows=[]
    for t in samples([-1,-.93,-.79,0,.79,.93,1],.035):
        v=abs(t)
        rows.append([(-2084+119*v**4+a*(1-.56*v**8),t*(756+41*v**4),269+134*v**8+b*(1-.15*v**6)) for a,b in rr(67,33,30,5,1,3)])
    skin(rows,True,rev=True)
    rows=[]
    for t in samples([-1,-.986,-.94,-.8,0,.8,.94,.986,1],.029):
        a=abs(t)
        lead=LEAD+53*a*a+98*a**6+177*(1-sqrt(max(0,1-a**16)))
        aft=-1890+15*a*a-22*a**18
        rows.append([(mix(lead,aft,(p+1)/2),875*t,121+15*a**12+z*220) for p,z in rr(1,.05,.032,12,2,3)])
    skin(rows,True,rev=True)
    def dam(t,f):
        a=abs(t)
        j=mix(-2248+317*a**5,-2060+216*a**6,f)+44*sin(pi*f)
        return j,t*mix(864,753+76*a**8,f),131+17*a**12+f*(127+99*a**8)
    grid([[dam(t,f) for t in samples([-1,-.87,0,.87,1],.033)] for f in steps(10)],rev=True)
    for s,l in S:
        grid([[lerp(dam(s,f),(-1886+86*f,s*(865-30*f),139+216*f),t) for t in steps(4)] for f in steps(10)],rev=s<0)
    part('Splitter_Stays','FRONT')
    for s,l in S:
        a=(-2321,s*413,150);b=(-2158,s*392,342)
        lathe(b,(-1,0,0),[(-43,28),(1,28),(5,23)],16,True)
        rod(a,b,9,12,9)
        for p in [a,b]:
            lathe(p,(0,1,0),[(-19,15),(-12,20),(12,20),(19,15)],12,True)
        block((-2321,s*413,136),(25,25,8))

    # Two independent tunnels. Each roof rolls down at its outer lips.
    for s,l in S:
        part('Diffuser_'+l,'REAR')
        for index,x in enumerate([258,453,648]):
            rows=[]
            for t in steps(14):
                j=mix(1820,2122-26*index,t)
                rows.append([(j+v*.48,s*x+b,185+18*t+v) for b,v in rr(10,73,7,2,6,2)])
            skin(rows,True)
        def tunnel(t,f):
            return (mix(1820,2160-52*f,t),s*(258+390*f),245+34*t*t-8*(2*f-1)**8)
        grid([[tunnel(t,f) for f in steps(14)] for t in steps(12)],rev=s>0)
        tube([tunnel(1,f) for f in steps(14)],9,10)
        for f in [0,.5,1]:
            j,x,z=tunnel(1,f)
            rod((j,x,z),(j-67,x,134),9,10,6)
        # Forward face of the recess, visible between the blades.
        grid([[(1850+40*g,s*(258+390*f),152+99*g) for f in steps(14)] for g in steps(5)],rev=s<0)
    part('Spoiler','REAR')
    # The airfoil shortens towards the tips, where the endplates take over.
    rows=[]
    for x in samples([-788,0,788],29):
        t=(x/788)**4
        rows.append([(1970+50*t+(307-70*t)*a,x,1143+42*b*(1-.4*a)+24*a+7*a*a-4*t) for a,b in oval(48,.79)])
    skin(rows,True,rev=True)
    for s,l in S:
        part('Endplate_'+l,'REAR')
        rows=[]
        for d,f in [(779,.90),(780,.97),(784,1),(790,1),(794,.98),(795,.89)]:
            rows.append([(TRAIL-192+j*f,s*d,1161+z*f*(1+.27*j/192)+9*j/192) for j,z in rr(192,91,53,8,4,5)])
        skin(rows,True,rev=s>0)
        for j,z in [(-120,0),(115,52),(100,-51)]:
            lathe((2160+j,s*795,1161+z),(0,s,0),[(0,11),(5,11),(7,6)],12,True)
        part('Wing_Mount_'+l,'REAR')
        x=418*s
        def foot(j):return cap(j,x)+16
        grid([[(j,x+p,foot(j)+q) for p,q in rr(37,17,11,4,2,3)] for j in samples([1791,2053],24)],True)
        for j in [1814,2028]:
            lathe((j,x,foot(j)),(0,0,1),[(0,17),(19,17),(23,11)],16,True)
        for a,b,d in [(1847,1965,-15),(1999,2092,-33)]:
            path=[]
            for t in steps(12):
                j=mix(a,b,t)+d*sin(pi*t)
                h=mix(foot(a)+18,1103,t)
                path.append((j,x,h))
            grid([[(j+p,x+q,h) for p,q in rr(16+12*(2*t-1)**4,14,8,3,3,2)] for (j,x,h),t in zip(path,steps(12))],True)
            for o in [path[0],path[-1]]:
                lathe(o,(0,s,0),[(-21,23),(20,23),(24,20),(24,11),(29,11)],16,True)
        tube([(mix(1893,2065,t),x,mix(1043,1101,t)+16*sin(pi*t)) for t in steps(9)],14,12)
        rod((1954,x,1095),(2097,x,1104),16,12,7)

def details():
    for s,l in S:
        part('Door_Trim_'+l)
        block((554,s*821,839),(83,15,11),.55)
        for j in [492,614]:
            lathe((j,800*s,839),(0,s,0),[(0,21),(21,20),(37,15)],16,True)
        lathe((613,811*s,783),(0,s,0),[(0,12),(11,12),(14,7)],12,True)
        part('Side_Scoop_'+l)
        rows=[]
        for f,d in [(1,-6),(.96,5),(.91,10),(.85,9),(.78,0),(.72,-3)]:
            row=[]
            for a,b in rr(117,81,30,6,4,4):
                j=810+f*a+10*b/81
                z=819+f*(b*(1+.15*a/117)+17*a/117)
                y=flank(j,z)-44*sat((z-edge(j))/93)**2
                row.append((j,(y+d+(a+117)*.117)*s,z))
            rows.append(row)
        grid(rows,True,rev=s>0)
        fill(rows[-1],rev=s>0)
        part('Rocker_'+l)
        grid([[(j,s*x,z+j*.009+23*smooth((abs(j)-761)/68)) for x,z in [(733,218),(776,227),(787,241),(789,250),(780,260),(754,267)]] for j in samples([-837,827],38)],rev=s<0)
        part('Side_Exhaust_'+l,'EXHAUST')
        path=[(-773,910),(-740,893),(-702,878)]+[(j,874) for j in samples([-660,662],43)]+[(716,878),(762,882),(817,908)]
        path=[(j,x*s,188+j*.009) for j,x in path]
        tube(path,65,32)
        tube(path[::-1],55,32)
        for a,b in [(path[0],path[1]),(path[-1],path[-2])]:
            lathe(a,Vector(a)-Vector(b),[(-12,66),(-2,66),(1,64),(1,59),(-8,55),(-42,55)],32)
        for u in [-601,614]:
            lathe((u,s*874,188+u*.009),(1,0,0),[(-13,63),(-12,70),(-8,72),(9,72),(13,69),(13,63)],32)
            rod((u,s*874,210),(u,s*754,240),15,10,4)
        part('Roll_Cage','ROLL_CAGE')
        path=[(-489,640,530),(-459,632,864),(-402,615,938),(-109,502,1160),(-69,476,1182),(551,474,1181),(600,489,1152),(644,610,888),(649,634,376)]
        tube([(j,s*x,z) for j,x,z in path],19,12)
        rod((860,457*s,1150),(1674,-426*s,853),19,12,25)
        rod((553,469*s,1173),(1655,422*s,833),19,12,25)
        rod((905,394*s,1110),(1612,384*s,887),17,12,20)
        rod((416,467*s,1186),(866,462*s,819),21,12,14)
        rod((557,467*s,1175),(655,-580*s,633),19,12,25)
    for u,h,b in [(946,1090,408),(-74,1182,472),(561,1172,474),(1530,857,426),(-441,884,634)]:
        rod((u,-b,h),(u,b,h),19,12,17)

def report(counts,v):
    span=np.ptp(v,axis=0)
    def bounds(n):
        ob=bpy.data.objects[n]
        coords=np.array([p.co[:] for p in ob.data.vertices])*1000
        return np.ptp(coords,axis=0),coords[:,2].min()
    pivot=lambda code:np.array(objects['Wheel_'+code].location)*1000
    clearance=min(bounds(n)[1] for n in counts if not data[n][2].startswith('Wheel_'))
    assert np.allclose(span,[1940,4760,1320],atol=.01)
    assert abs(clearance-110)<.01,clearance
    assert abs(v[:,2].min())<.01
    assert 60000<=sum(counts.values())<=150000
    track=[];tyres=[];rims=[]
    for u,c,x,z,w,rw in axles:
        track.append(abs(pivot(c+'R')[0]-pivot(c+'L')[0]))
        tyres.append(bounds('Tyre_'+c+'L')[0])
        rims.append(bounds('Rim_'+c+'L')[0])
        for s,l in S:
            assert np.allclose(pivot(c+l),[s*x,-u,z],atol=.01)
            assert np.allclose(bounds('Tyre_'+c+l)[0],[w,z*2,z*2],atol=.01)
    def dimensions(vals):return ' / '.join(f'{v[1]:.0f} × {v[0]:.0f}' for v in vals)
    print('Verified overall dimensions, clearance, wheel pivots and tyre bounds.',flush=True)
    lines=['# Car 23 · Exterior wireframe correction','',
        f'{sum(counts.values()):,} quads across {len(counts)} meshes. Every mesh has zero triangles and zero n-gons.',
        '','## Measurements in millimetres','','| Dimension | measurements.md | Model |','|---|---:|---:|',
        f'| Length × width × height | 4760 × 1940 × 1320 | {span[1]:.1f} × {span[0]:.1f} × {span[2]:.1f} |',
        f'| Front / rear overhang | 850 / 1167 | {v[:,1].max()+F:.1f} / {-v[:,1].min()-R:.1f} |',
        f'| Wheelbase | 2743 | {R-F:.1f} |',f'| Front / rear track | 1600 / 1580 | {track[0]:.0f} / {track[1]:.0f} |',
        f'| Front / rear tyre diameter × width | 680 × 275 / 700 × 305 | {dimensions(tyres)} |',
        f'| Front / rear rim diameter × width | 381 × 254 / 381 × 279 | {dimensions(rims)} |',
        f'| Ground clearance excluding wheels | 110 | {clearance:.1f} |','',
        'Blender wheel centres in mm (X, Y, Z) are front (±783, +1313.5, 370) and rear (±766, −1313.5, 374). Left is negative X. The origin is midway between axles at ground level.','',
        '## Drawing conflicts','',
        '- At 4760 mm overall, side_left gives hub centres at about 512 and 1676.5 px between ends at 27 and 2137 px. Mirrored side_right gives about 1699 and 539 px between 2159 and 60 px. Both give about 2627 mm spacing. The left view sets the overhangs.',
        '- The drawings stretch differently with each axis scaled to the fixed envelope. The wheels stay circular, with diameters between the side and end estimates. Six spokes and five lugs per wheel follow the brief.',
        '- Side view controls the screen, scoop and wing chord. Plan controls the panel taper and open rear window. The rear drawing sets the two banks of three fins, overriding the five in the table.',
        '','## Visible differences, largest first','',
        '- The wing extends farther forward over the boot than in plan, to show the long chord in profile. The endplates are closer to the side drawing than the narrower front view.',
        '- The lower nose and rear bumper returns still show pointed edges in three-quarter views. The rear fins hang lower than in profile to match the rear drawing. The splitter and wing brackets have simpler sections.',
        '- The windscreen is shorter in plan. The header corners are thicker and the open windows reveal fewer tubes than the drawings. The side scoops and pillar vents are shallow.',
        '- The arch feet turn down more abruptly, and grid spacing tightens at the shoulders. Tread, fasteners and lamp lenses have less detail.',
        '- Separate quad surfaces have open boundaries and some overlaps where trim meets bodywork.',
        '- The open windows show cage tubes only. Interior, underbody, lettering, numbers, emblems and plate text are intentionally absent.',
        '','## Mesh census','',
        'Counts are quads / triangles / n-gons per named mesh. Each mesh in a group has the stated count.','']
    bycount=defaultdict(list)
    for n,q in counts.items():bycount[q].append(n)
    entries=[f"{', '.join(names)} **{q}/0/0**" for q,names in bycount.items()]
    for j in range(0,len(entries),3):lines.append('- '+' · '.join(entries[j:j+3]))
    assert len(lines)<60
    print('Report lines',len(lines))
    Path('report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

build()
