"""Run with Blender 4.5 in background factory mode. Generates all seven matching views.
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
sys.dont_write_bytecode=True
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

sys.path.insert(0,str(base))
import rails as tr
from rails import U,Z,X,Y,K,P,path,top,profile,resample,span,section
H=1.
LEAD=U(tr.x0);TRAIL=LEAD+4760
F,R=[U(tr.ellipse(n+'.rim')[0]) for n in ('front','rear')]
half_width=(tr.yb-tr.yt)*P/2
axles=[(u,c,half_width-w/2,tr.ellipse(n+'.tyre')[1],w,rw)
       for u,c,n,w,rw in [(F,'F','front',360,312),(R,'R','rear',400,348)]]
for u,c,x,z,w,rw in axles:
    for s,l in S:empty('Wheel_'+c+l,'WHEELS',(s*x/1000,-u/1000,z/1000))
U0=U(path('silhouette',(99,367),(131,323))[:,0].min())
U1=U(path('silhouette',(2054,285),(2106,424))[:,0].max())
# Each feature label records the chain on its mesh, including which side.
chains=defaultdict(list)
def mark(key,row):
    chains[key].append(np.asarray(row,float).tolist())
    return row
def line(key,row,r=3,n=6,closed=False):
    tube(mark(key,row),r,n,closed)
def lift(a):return np.column_stack((U(a[:,0]),Z(a[:,1])))
def rail(key,n,start=None,end=None):return lift(resample(path(key,start,end),n))
def fitted(key,*args):
    f=tr.fitted(key,*args)
    return lambda u:Z(float(f(X(u))))
bonnet=fitted('bonnet.edge',[147,202,306,480,625],(119,365),(795,255))
noseheight=fitted('silhouette',[112,155,192],(99,366),(208,295))
ridge=fitted('bonnet.shut',[177,250,365,495,720])
deckline=fitted('shoulder',[1460,1550,1690,1870])
taildeck=fitted('tail.deck',[1920,1990])
tailcurve=fitted('silhouette',[2078,2093,2102],(2054,285),(2106,424))
tailbottom=fitted('tail.lower',[1975,2040])
damline=fitted('dam',[216,246],(200,598),(277,537))
crease=fitted('crease')
rocker=fitted('rocker')
sill=fitted('door.sill')
doorhead=fitted('door.top')
doorcut=[profile('door.cut',(1372,582),(1381,270),True),profile('door.cut',(905,270),(847,587),True)]
shut=lambda front,z:doorcut[int(front)](z)
Wdoor=(np.max(top('door.near')[:,1])-np.min(top('door.far')[:,1]))*P/2
archw={n:tr.pair(n+'.arch.far.seam',n+'.arch.near.seam') for n in ('front','rear')}
bulge={n:tr.pair(n+'.arch.far.outer',n+'.arch.near.outer') for n in archw}
def width(u):
    n='front' if u<0 else 'rear'
    d=u-(F if u<0 else R)
    j=tr.plan['ellipse_guides'][n+'.rim']['fitted']['center'][0]+d/P
    w=mix(Wdoor,archw[n](j),1-smooth((abs(d)-350)/300))
    if u<U(840):
        # Carry the lamp surround into the upper arch, easing into the door.
        wing=892-25*smooth((X(u)-186)/235)
        return mix(wing,w,smooth((X(u)-542)/298))
    return w
def raw_high(u):
    x=X(u)
    if x<795:
        return mix(noseheight(u),bonnet(u)+26*(1-smooth((x-450)/336)),smooth((x-143)/65))
    if x<1540:
        z=mix(bonnet(U(795)),Z(270),smooth((x-795)/105))
        return mix(z,deckline(u)+24*exp(-((x-1442)/59)**2),smooth((x-1333)/95))
    if x<2054:return mix(deckline(u),taildeck(u),smooth((x-1770)/90))
    return mix(taildeck(u),tailcurve(deck_station(u)),smooth((x-2054)/15))

def deck_station(u):
    # Use the last few stations for the roll onto the lamp surround.
    return u-(U1-U(2092))*sat((u-U(2060))/(U1-U(2060)))**2

def side_station(u):
    # Redistribute end stations along the cheek, leaving both arches fixed.
    if u<U(276):return u+(U(219)-U0)*((U(276)-u)/(U(276)-U0))**1.28
    if u>U(1886):return u-(U1-U(2056))*((u-U(1886))/(U1-U(1886)))**2
    return u
def low(u):
    if u<U(300):return damline(side_station(u))
    if u<U(846):return rocker(u)
    if u<U(1446):return mix(sill(u)-55,tailbottom(U(1446)),smooth((X(u)-1370)/76))
    return tailbottom(side_station(u))
def raw_edge(u):
    x=X(u)
    if x<882:
        v=ridge(side_station(u))-26
        v=mix(Z(371),v,smooth((x-99)/110))
        # Follow the swept crown with a progressively deeper corner radius.
        lead=cap(u,700)-mix(13,47,smooth((x-99)/97))
        v=mix(lead,v,smooth((x-161)/149))
        return mix(v,doorhead(u)-29,smooth((x-748)/134))
    if x<1360:return doorhead(u)-29
    # A single smooth crest clears the upper corners of the quarter duct.
    blend=smooth((x-1360)/45)
    limit=deckline(u)-16+18*exp(-((x-1440)/62)**2)
    q=mix(doorhead(u)-29,limit,blend)
    return mix(q,Z(330),smooth((x-2010)/96))
def waist(u):return min(edge(u)-38,crease(u))
def fair_profile(fn,lo,hi,sigma):
    # Filter in elevation station, independently of irregular mesh spacing.
    # Blend to the original rails at both ends to retain the panel joins.
    r=3*sigma
    xs=np.arange(lo-r,hi+r+1)
    kernel=np.exp(-.5*(np.arange(-r,r+1)/sigma)**2)
    ys=np.convolve([fn(U(x)) for x in xs],kernel/kernel.sum(),'valid')
    def sample(u):
        x=X(u)
        if not lo<x<hi:return fn(u)
        w=smooth(min(x-lo,hi-x)/(1.6*sigma))
        return mix(fn(u),np.interp(x,xs[r:-r],ys),w)
    return sample

high=fair_profile(fair_profile(raw_high,240,970,32),1230,1690,23)
def wing_width(u):
    x=X(u)
    return width(u)+58*smooth((x-281)/181)*(1-smooth((x-562)/168))
fair_width=fair_profile(wing_width,205,875,38)
def flank(u,z):
    t=sat((z-low(u))/(edge(u)-low(u)))
    bow=smooth((U(296)-u)/(U(296)-U0))
    rear=smooth((u-U(1900))/(U1-U(1900)))
    if u<U(780):
        roll=mix(19,74,smooth((X(u)-356)/395))
        # Roll the cheek in below the lamp, following the chin in plan.
        cheek=12+27*(1-smooth((z-461)/143))+109*(1-smooth((z-255)/203))
        return fair_width(u)-roll*(1-t)**3-9*(2*t-1)**2+3*exp(-((z-waist(u))/22)**2)-bow*cheek
    swell=14*smooth((X(u)-1430)/156)*(1-smooth((X(u)-1815)/184))
    return fair_width(u)+swell*(.7+.3*t)-74*(1-t)**3-9*(2*t-1)**2+3*exp(-((z-waist(u))/22)**2)-bow*(16+25*(1-t))-rear*15
noseplan=tr.plan_nose('bonnet.lip')
tailplan=tr.plan_nose('tail.bumper')
def sweep(u,x):
    a=abs(x)
    off=mix(noseplan(min(a,520)),75+.36*(a-520)+.00015*(a-520)**2,smooth((a-390)/130))
    return deck_station(u)+off*smooth((U(270)-u)/(U(270)-U0))-35*(a/700)**3*smooth((u-U(1900))/(U1-U(1900)))
def hood_profile(u):
    z=high(u)
    if u<U(882):
        # The lip sweeps aft toward the wings. Use its actual station
        # for the rolled leading edge, fading to the side elevation.
        station=sweep(u,700)
        rim=bonnet(station)
        fall=(bonnet(sweep(U0,700))-high(U0))*exp(-(station-sweep(U0,700))/77)
        stop=rim-fall
        v=stop-12*smooth((X(u)-126)/115)
        # Blend out the hood channel before the windscreen. The old
        # channel dived to the shut line and ended abruptly at the A post.
        k=smooth((X(u)-560)/225)
        # Keep a shallow, continuous shut channel along the hood. Carry
        # its depth uniformly into the cowl without the local depression.
        v=mix(v-15*smooth((X(u)-108)/170),z-28,k)
        v=mix(v,z-5,smooth((X(u)-749)/133))
        stop=mix(stop,z-5,k)
        return v,stop
    return z-5,z-5

channel=fair_profile(lambda u:hood_profile(u)[0],205,958,35)
crest=fair_profile(lambda u:hood_profile(u)[1],205,958,37)
def cap(u,x):
    a=abs(x);z=high(u)
    if u<U(958):
        v=channel(u)
        # A single convex return from the shut line to the wing crown.
        section=z+(v-z)*min(1,a/600)**2+(1-(1-sat((a-600)/100))**2)*(crest(u)-v)
        return mix(section,z-5*(a/700)**2,smooth((X(u)-816)/142))
    return z-5*(a/700)**2
edge=fair_profile(fair_profile(raw_edge,230,975,38),1250,1650,21)
def crown(u,x):return sweep(u,x),x,cap(u,x)
def sidepoint(u,s,z):
    y=flank(u,z)
    j=side_station(u)
    return j,s*y,z
def shoulder(u,s,t):
    a=t*pi/2
    j,x,z=crown(u,700)
    q,y,h=sidepoint(u,1,edge(u))
    run=sin(a)
    if u>U(1886):
        run=mix(run,1-cos(a),smooth((X(u)-1886)/218))
    # Increase curvature towards the side and match the side tangent.
    fall=1-cos(a)
    slope=(flank(u,h-2)-y)*.5
    blend=smooth((X(u)-202)/135)*(1-smooth((X(u)-1930)/130))
    offset=blend*slope*(z-h)*fall*(1-fall)
    return mix(j,q,run),s*(mix(x,y,sin(a))-offset),mix(h,z,cos(a))

def arch_rows(u,c,s):
    n='front' if c=='F' else 'rear'
    outer=rail(n+'.arch.outer',56)
    inner=rail(n+'.arch.opening',56,(295,541) if u<0 else (1471,557),(699,591) if u<0 else (1861,569))
    # Fair the traced rails before constructing either the rolled lip or
    # the surrounding sheet, so their common border remains coincident.
    def fair_arch(path):
        p=np.array(path,float)
        for _ in range(5):
            p[1:-1]+=.23*(p[:-2]-2*p[1:-1]+p[2:])
        return p
    inner,outer=map(fair_arch,(inner,outer))
    rows=[]
    for i,((a,b),(j,h)) in enumerate(zip(inner,outer)):
        jplan=tr.plan['ellipse_guides'][n+'.rim']['fitted']['center'][0]+(j-u)/P
        lip=bulge[n](jplan)
        base=flank(j,h)
        # Section extrema are fixed by the paired plan silhouettes. Carry
        # the crown down over the shoulder of the tyre before turning in.
        peak=(939 if u<0 else 933)
        reach=mix(peak-4,lip,.22*smooth((b-525)/220))
        lip=mix(base+24,reach,smooth((b-193)/299)**.64)
        lip=max(base+24,lip)
        if c=='F':
            # Turn the lip back under the opening. The broad radius peaks
            # over the tyre and rolls into the apron at the leading end.
            rise=smooth((b-378)/346)
            lip=mix(889,977,rise) if a<u else mix(base+38,977,smooth((b-270)/425))
        else:
            # Carry the quarter over the tread and curl back under the lip.
            lip=mix(base+32,reach+16,smooth((b-252)/427))
        # Ease into the local wing tangent at the seam. The last few
        # stations have a much larger radius than the small rolled lip.
        section=[(0,.61),(0,.87),(.032,.967),(.108,1),(.20,.978),
                 (.32,.903),(.45,.756),(.58,.54),(.70,.307),(.81,.124),
                 (.89,.037),(.952,.006),(1,0)]
        row=[]
        for t,f in section:
            q=mix(a,j,t);z=mix(b,h,t)
            seat=mix(base,flank(q,z),smooth((t-.60)/.40))
            row.append((q,s*mix(seat,lip,f),z))
        rows.append(row)
    for label,k in [('outer',-1),('opening',1),('bulge',3)]:mark(n+'.arch.'+label,[r[k] for r in rows])
    return outer,rows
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
            outer,rows=arch_rows(u,c,s)
            def arch(i,dr):return outer[i+L]
            grid(rows,rev=s<0)
            for r in [rows[0],rows[-1]]:mark(('front' if u<0 else 'rear')+'.arch.opening',r)
            grid([[(j,s*mix(abs(x),569,t),h) for t in steps(9)] for j,x,h in [r[0] for r in rows]],rev=s>0)
            # Inner arch return, with a continuous lower hem behind the tyre.
            back=[(r[0][0],s*569,r[0][2]) for r in rows]
            def liner(i,p,t):
                side=-1 if i<len(back)/2 else 1
                a=abs(i-(len(back)-1)/2)/((len(back)-1)/2)
                # The ends curl up into the front apron and diffuser shields.
                h=Z(625 if u<0 and side<0 else 643)
                if u>0:h=Z(581 if side>0 else 601)
                h+=12*smooth((a-.72)/.28)
                j=u+(p[0]-u)*(.94+.05*a)
                return lerp(p,(j,s*(546+23*a*a),h),t)
            grid([[liner(i,p,t) for i,p in enumerate(back)] for t in steps(10)],rev=s>0)
            # Wheelhouse closing strips continue the exposed lower sill.
            for i in (0,len(back)-1):
                a=liner(i,back[i],1)
                j,x,h=rows[i][-1]
                b=(j+(-42 if i==0 else 42),s*696,a[2])
                if not i and u>0:
                    # Follow the entire lip, including its inner return, down
                    # into the rounded rocker instead of spanning it with a chord.
                    path=rows[0][::-1]+[lerp(rows[0][0],back[0],v) for v in steps(9)[1:]]
                    foot=np.array([(q,s*(abs(y)-17),252) for q,y,z in path])
                    for k,(q,y,z) in enumerate(path):
                        if k<=11:
                            foot[k]=[q,s*mix(730,760,(q-j)/(path[12][0]-j)),h-46]
                        else:
                            foot[k]=lerp(foot[11],(q,s*569,h-46),(k-11)/10)
                    def blendfoot(k,t):
                        q,y,z=lerp(path[k],foot[k],t)
                        offset=np.interp(t,[0,.17,.42,.67,.87,1],[0,17,29,25,14,0])
                        return q,y+s*offset*(1-smooth(k/13)),z
                    grid([[blendfoot(k,t) for k in range(len(path))] for t in [0,.17,.42,.67,.87,1]],rev=s<0)
                    continue
                if i and u>0:
                    b=(j,s*683,h-8)
                    a=(a[0],a[1],h-9)
                grid([[lerp(lerp(back[i],rows[i][-1],v),lerp(a,b,v),t) for v in steps(5)] for t in steps(5)])
            def upper(i):
                j,h=arch(i,87)
                top=j+(j-u)*.095+(65*smooth((u-j)/154) if u>0 else 0)
                return [lerp((j,h),(top,edge(top)),t) for t in steps(N)]
            for sign,I in [(-1,0),(1,4*M)]:
                v=[arch(I-sign*i,87) for i in range(-L,M)]
                cuts[u,sign]=v+upper(I-sign*M)
            mid=[upper(i) for i in range(M,3*M+1)]
            grid([[sidepoint(j,s,h) for j,h in col] for col in mid],rev=s<0)
            cuts[u,0]=[col[-1][0] for col in mid]
            part('Rivets_'+c+l)
            bolts=[]
            for j,h in lift(tr.raw('side_left',('front' if u<0 else 'rear')+'.rivet.centres')):
                # Interpolate along the arch between sampled sections.
                def closest(p,q):
                    v=np.subtract(q,p); d=np.subtract((j,0,h),p)
                    t=sat((d[0]*v[0]+d[2]*v[2])/max(.001,v[0]**2+v[2]**2))
                    a,b,c=lerp(p,q,t)
                    return (a-j)**2+(c-h)**2,b
                _,b=min(closest(p,q) for r,r1 in zip(rows,rows[1:]) for p,q in zip(r[-5:],r1[-5:]))
                b+=s*1.5
                bolts.append((j,b,h))
                mark(('front' if u<0 else 'rear')+'.rivet.centres',[(j,b,h)]*2)
                lathe((j,b,h),((j-u)/403,s,(h-z)/403),[(-10,11),(4,11),(7,8),(7,4),(6,2)],12,True)
            mark(('front' if u<0 else 'rear')+'.rivet.centres',bolts)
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
                    if name in ('Fender_F','Fender_R') and count in (15,16):
                        # Interpolate between lower and upper edges in local
                        # section height, with no cut plane at the lamps.
                        def fraction(pt):
                            v,z=pt
                            return (z-low(v))/(edge(v)-low(v))
                        h=mix(low(j),edge(j),mix(fraction(p),fraction(q),t))
                    if name=='Fender_R' and count==10 and k>=L+M:
                        h=mix(mix(waist(j),a[L+M][1],(1-t)**5),edge(j),(k-L-M)/N)
                        h+=t**6*(q[1]-mix(waist(q[0]),edge(q[0]),(k-L-M)/N))
                    col.append((j,h))
                cols.append(col)
            if name.startswith('Fender_') and count in (15,16):
                # Relax interior points in physical station, with the four
                # boundary rails unchanged, to remove the fan at the arch.
                net=np.array([[(side_station(j),h) for j,h in col] for col in cols])
                for _ in range(52):
                    net[1:-1,1:-1]=(net[1:-1,:-2]+net[1:-1,2:]+net[:-2,1:-1]+net[2:,1:-1])/4
                ticks=np.linspace(min(p[0] for p in a+b),max(p[0] for p in a+b),500)
                net[:,:,0]=np.interp(net[:,:,0],[side_station(j) for j in ticks],ticks)
                cols=net.tolist()
            append([col[-1][0] for col in cols])
            if name=='Door_':
                linepoints=[sidepoint(row[16][0],s,row[16][1]) for row in cols]
                part('Door_Trim_'+l)
                tube(linepoints,2.0,6)
                part(name+l)
                mark('crease',[sidepoint(*[row[16][0],s,row[16][1]]) for row in cols])
                mark('door.cut',[sidepoint(j,s,h) for j,h in a[::-1]]+[sidepoint(row[0][0],s,row[0][1]) for row in cols[1:-1]]+[sidepoint(j,s,h) for j,h in b])

            if name!='Fender_R' or count!=10:
                grid([[sidepoint(j,s,h) for j,h in col] for col in cols],rev=s<0)
                return
            k=L+M
            grid([[sidepoint(j,s,h) for j,h in col[:k+1]] for col in cols],rev=s<0)
            # The upper quarter-panel surrounds an actual duct. Its side rails
            # meet the door and the fender exactly, including the top seam.
            outer=[col[k] for col in cols[:-1]]+cols[-1][k:-1]+[col[-1] for col in cols[:0:-1]]+cols[0][:k:-1]
            # Each quadrant of the rolled lip corresponds to one panel edge.
            lower=[(1410,344),(1415,348),(1425,349),(1437,349),(1449,349),
                   (1461,348.7),(1473,348),(1484,347),(1492,346),(1497,344)]
            back=[(1500,340),(1503,329),(1505,316),(1507,302),(1510,288),(1510,276)]
            upper=[(1508,269),(1503,266),(1495,265.5),(1484,267),(1472,269.5),
                   (1460,272),(1448,275),(1436,278),(1424,282),(1414,287)]
            front=[(1407,293),(1404,299),(1403,306),(1404,315),(1406,326),(1408,337)]
            ring=lift(np.array(lower+back+upper+front))
            center=np.array((U(1456),Z(310)))
            def mouth(p,t,d):
                j,h=lerp(center,p,t)
                depth=d*(.72+.28*(j-center[0])/120) if d>=0 else d
                return side_station(j)+min(0,d)*.28,s*(flank(j,h)+depth),h
            rows=[[sidepoint(j,s,h) for j,h in (lerp(p,q,t) for p,q in zip(outer,ring))] for t in steps(3)]
            grid(rows,True,rev=s<0)
            mark('side.scoop',rows[-1]+rows[-1][:1])
            part('Side_Scoop_'+l)
            rows=[[mouth(p,f,d) for p in ring] for f,d in
                  [(1,0),(.972,2),(.94,6),(.905,8),(.875,7),(.852,3),(.84,-5),
                   (.825,-22),(.80,-47),(.77,-72),(.74,-91),(.705,-98),(.65,-101)]]
            grid(rows,True,rev=s<0)
            mark('side.scoop.inner',rows[3]+rows[3][:1])
            q=rows[-1]
            grid([[lerp(q[-k],q[10+k],t) for t in steps(10)] for k in range(7)],rev=s<0)
        A=column(-500,True);B=column(690,False)
        panel('Fender_F',column(U0),cuts[F,-1],15)
        append(cuts[F,0])
        panel('Fender_F',cuts[F,1],A,10)
        panel('Door_',A,B,36)
        panel('Fender_R',B,cuts[R,-1],10)
        append(cuts[R,0])
        panel('Fender_R',cuts[R,1],column(U1),16)
        part('Shoulder_'+l)
        grid([[shoulder(j,s,t) for t in steps(16)] for j in rail],rev=s>0)
        mark('shoulder',[shoulder(j,s,0) for j in rail if j>=U(1386)])
        mark('bonnet.edge',[shoulder(j,s,0) for j in rail if j<U(795)])
        mark('fender.ridge',[shoulder(j,s,.5) for j in rail if j<U(865)])
        for js in [[j for j in rail if U(635)<j<U(883)],[j for j in rail if U(1380)<j<U(1510)]]:
            # Pressed belt crease on the narrow returns between door and flares.
            part('Door_Trim_'+l)
            line('crease',[sidepoint(j,s,crease(j)) for j in js],2.4)
        part('Shoulder_'+l)
        # The lip turns into the pressed seam over the lamp bucket.
        lip=lift(resample(tr.path('bonnet.lip',(215,374),(375,367)),24))
        part('Door_Trim_'+l)
        skinrail=[]
        for j,z in lip:
            if j<U(219):continue
            station=np.interp(j,[side_station(v) for v in rail],rail)
            skinrail.append((j,s*(flank(station,z)+1),z))
        line('bonnet.lip',skinrail,2)
        part('Shoulder_'+l)
        mark('door.top',[shoulder(j,s,.625) for j in rail if U(883)<=j<=U(1389)])
        part('Door_Trim_'+l)
        for front,col in [(True,A),(False,B)]:
            path=[sidepoint(j,s,h) for j,h in col[2:]]
            for t in steps(16)[:-1][::-1]:
                j=shut(front,shoulder(col[-1][0],s,t)[2])
                path.append(shoulder(j,s,t))
            tube(path,4.3,8)
            mark('door.cut',path)
            mark('door.front.plan' if front else 'door.back.plan',path[-18:])
        line('door.sill',[sidepoint(j,s,sill(j)) for j in samples([shut(True,334),shut(False,335)],32)],3,8)
    for a,b,n in [(U0,U(770),'Hood'),(U(770),U(1867),'Belt'),(U(1867),U1,'Trunk')]:
        part(n)
        deck(n,a,b)

def finish():
    allv=[];allf=[];counts={};start=0
    for name,(vs,fs,g) in data.items():
        v=np.asarray(vs,dtype=float)[:,[1,0,2]]*[1,-1,1]
        if not g.startswith('Wheel_'):v[:,2]*=H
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
        if name.startswith('Tyre_'):
            assert len(q)<=24000
            zones=m.attributes.new('Rubber zone','INT','FACE')
            zones.data.foreach_set('value',np.array(tyre_zones[name],dtype=np.int32))
        ob.show_wire=True;ob.show_all_edges=True
        assert len(m.polygons)==len(q) and all(p.loop_total==4 for p in m.polygons)
        counts[name]=len(q)
        allv.append(v);allf.append(q+start);start+=len(v)
    # Share the lighting normal at the common rail of each independently
    # painted door, shoulder and quarter. Keep panel cuts and rivets separate.
    for s,l in S:
        names=['Shoulder_'+l,'Fender_F'+l,'Fender_R'+l,'Door_'+l]
        normals={}
        for name in names:
            mesh=bpy.data.objects[name].data
            for point in mesh.vertices:
                key=tuple(round(a,6) for a in point.co)
                if name==names[0]:normals[key]=point.normal.copy()
                elif key in normals:
                    n=point.normal.copy()
                    if n.dot(normals[key])<0:n.negate()
                    normals[key]=(normals[key]+n).normalized()
        for name in names:
            mesh=bpy.data.objects[name].data
            mesh.shade_smooth()
            adjusted=[]
            for point in mesh.vertices:
                n=normals.get(tuple(round(a,6) for a in point.co))
                adjusted.append((0,0,0) if n is None else tuple(n if n.dot(point.normal)>0 else -n))
            mesh.normals_split_custom_set_from_vertices(adjusted)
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
    sys.path.insert(0,str(base))
    import check_match
    import json
    Path('views/chains.json').write_text(json.dumps(chains))
    check_match.snapshot()
    
def build():
    body()
    cabin()
    ends()
    equipment()
    wheels()
    details()
    for name,(vs,fs,g) in data.items():
        if g=='ROLL_CAGE':vs[:]=[(j,x,z*1.08) for j,x,z in vs]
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
def lathe(o,axis,profile,n=16,caps=False,loop=False,key=None):
    w=Vector(axis).normalized();a=w.orthogonal().normalized();b=w.cross(a)
    rays=[a*cos(t)+b*sin(t) for t in angles(n)]
    rows=[[tuple(Vector(o)+w*d+v*r) for v in rays] for d,r in profile]
    if key:
        idx=max(range(len(rows)),key=lambda i:(profile[i][1],profile[i][0]))
        mark(key,rows[idx]+rows[idx][:1])
        if key.startswith('exhaust.') and key.endswith(('inlet','outlet')):mark(key+'.inner',rows[-1]+rows[-1][:1])
    if loop:grid(rows,True,True)
    else:skin(rows,caps)
def round_cap(loop,n,m,k,reverse=False):
    a,b=m+k,n+k
    def point(i):return np.array(loop[(i+k//2)%len(loop)])
    def patch(i,j):
        x,y=i/a,j/b
        l,r=point(-j),point(a+j)
        u,v=point(i),point(2*a+b-i)
        return (1-y)*u+y*v+(1-x)*(l-(1-y)*point(0)-y*point(-b))+x*(r-(1-y)*point(a)-y*point(a+b))
    grid([[patch(i,j) for i in range(a+1)] for j in range(b+1)],rev=reverse)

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

tyre_zones={}

def casing(u,x,z,W,B,s,code):
    # Each pitch shares its channel floor with both neighbouring lands.
    # Zone 0 is moulded sidewall, 1 is recessed rubber, 2 is road contact.
    zones=tyre_zones['Tyre_'+code]=[]
    pitch=2*pi*z/60
    phases=(1.6,10,pitch-10,pitch-1.6)
    def strip(rows,zone,wrap=False,reverse=False):
        start=len(faces)
        grid(rows,wrap,rev=(s*side>0)^reverse)
        zones.extend([zone]*(len(faces)-start))
    def point(y,r,t):
        a=t/z
        return u+r*cos(a),s*(x+side*y),z+r*sin(a)
    def ring(y,r,shift=0,lift=0):
        return [point(y+(lift if k in (1,2) else 0),r,i*pitch+t+shift)
                for i in range(60) for k,t in enumerate(phases)]
    def crown(y):return z-3*(y/(.6*W))**2
    inner,outer=.16*W,.50*W
    shoulder=[(outer+5,crown(outer+5),.05),(W-61,z-4,.16),(W-46,z-8,.32),
              (W-32,z-14,.48),(W-21,z-22,.67),(W-13,z-33,.84),
              (W-8,z-44,.94),(W-5,z-55,.98)]
    wall=[(W-4,z-61,0),(W-3,z-64,0),(W-4,325,0),(W-2,323,0),
          (W-1.6,320,1.35),(W-1.4,304,1.35),(W-1,301,0),(W,299,0),
          (W-1.5,297,0),(W,295,0),(W-3,284,0),(W-2,281,0),
          (W-2,276,0),(W-9,270,0),(B-8,251,0)]
    middle=[(y,crown(y),.03) for y in np.linspace(inner+5,outer-5,5)]
    for side in (-1,1):
        # The centre of each chevron leads as it enters the contact patch.
        def land(profile,start,sweep):
            last=len(profile)-1
            def sample(j,k,i,level=0):
                y,r,n=profile[j]
                m=sqrt(1-n*n)
                f=j/last
                shift=start-sweep*(.64*f+.36*f*f)
                depth=(8-3*f**4 if profile is shoulder else 8,1.25,0)[level]
                inset=(0,.85,2.05)[level]
                along=inset*((j==0)-(j==last))
                t=i*pitch+phases[k]+shift+inset*((k==0)-(k==3))
                return point(y-n*depth+m*along,r-m*depth-n*along,t)
            border=([(0,k) for k in range(4)]+[(j,3) for j in range(1,last+1)]
                    +[(last,k) for k in (2,1,0)]+[(j,0) for j in range(last-1,0,-1)])
            for i in range(60):
                strip([[sample(j,3,i),sample(j,0,(i+1)%60)] for j in range(last+1)],1)
                loops=[[sample(j,k,i,h) for j,k in border] for h in range(3)]
                strip(loops[:2],1,True)
                strip(loops[1:],2,True)
                strip([[sample(j,k,i,2) for k in range(4)] for j in range(last+1)],2)
            return [[sample(j,k,i) for i in range(60) for k in range(4)] for j in (0,last)]
        a,b=land(middle,0,25)
        c,d=land(shoulder,-25,10)
        e=inner-5
        rib=[ring(y,crown(y)-h) for y,h in [(0,0),(e*.53,0),(e-2,0),(e-.8,1.25),(e,8)]]
        strip(rib[:4],2,True)
        strip([rib[-2],rib[-1],a],1,True)
        strip([b,c],1,True)
        # Flat outer mould face for the raised white lettering. Keep the
        # inner sidewall, bead seat and shoulder transition as moulded.
        profile=wall if side<0 else [
            (W-4,z-61,0),(W-2,z-64,0),(W-1,327,0),(W-1,276,0),
            *wall[-2:]]
        strip([d]+[ring(y,r,-35,h) for y,r,h in profile],0,True)
        if side==1:strip([ring(B-8,251,-35),ring(-(B-8),251,-35)],0,True)
    return [(y,r) for y,r,h in wall[::-1]]+[(y,r) for y,r,n in shoulder[::-1]]+[(y,r) for y,r,n in middle[::-1]]

def wheels():
    for u,c,x,z,w,rw in axles:
        for s,l in S:
            code=c+l;par='Wheel_'+code
            def component(n):part(n+'_'+code,par)
            def axis(j,h,d,profile,N=24,caps=False,loop=False):
                lathe((u+j,s*(x+d),z+h),(0,s,0),profile,N,caps,loop)
            component('Tyre')
            W=w/2;B=rw/2
            half=casing(u,x,z,W,B,s,code)
            profile=[(-a,b) for a,b in half]+[(0,z)]+half[::-1]
            rows=[[(u+r*cos(a),s*(x+y),z+r*sin(a)) for a in angles(112)] for y,r in profile]
            n='front' if u<0 else 'rear'
            for j in [0,56]:
                mark(n+'.tyre.section',[r[j] for r in rows])
            mark(n+'.tyre',rows[len(rows)//2]+rows[len(rows)//2][:1])
            component('Rim')
            bead=190.5*np.mean(np.ptp(tr.raw('side_left',n+'.rim.inner'),axis=0))*K/2/tr.ellipse(n+'.rim')[1]
            barrel=[(-B,190.5),(-B+8,190.5),(-B+16,184),(-55,183),(-40,176),
                    (36,176),(50,183),(B-14,184),(B-8,190.5),(B,190.5),
                    (B+3,188),(B+3,183),(B,180),(B-7,179),(B-12,174),
                    (B-14,169),(B-20,166),(B-29,165),(B-36,161),
                    (B-38,bead+3),(B-42,bead),(B-57,bead),(B-63,bead+5),
                    (36,165),(-48,165),(-65,174),(-B,180)]
            axis(0,0,0,barrel,72,loop=True)
            # Cast webs, constant face plane, small corner fillets into the barrel.
            for t in angles(6):
                a=t+pi/2
                rows=[]
                for radius,width in [(60,29),(70,28),(82,26),(104,26),(127,26),(140,28),(148,32),(155,37)]:
                    rows.append([(u+radius*cos(a)-b*sin(a),s*(x+B-52+h),z+radius*sin(a)+b*cos(a))
                                 for b,h in rr(width,15,5,4,2,3)])
                grid(rows,True,rev=s>0)
            axis(0,0,B-81,[(0,62),(5,68),(39,68),(44,67),(47,63),(47,35),
                           (49,33),(53,32),(53,28),(56,28),(60,25),(61,20)],48,True)
            component('Lugs')
            for a in angles(5):
                j,h=49*sin(a),49*cos(a)
                axis(j,h,B-35,[(0,14),(3,14),(5,12),(5,9)],24,loop=True)
                axis(j,h,B-34,[(0,10),(12,10),(14,8),(14,6)],12,True)
            component('Disc')
            # Perforate two staggered tracks through both faces of the rotor.
            for track,(ri,ro) in enumerate([(100,121),(121,142)]):
                for angle in angles(20):
                    a=angle+track*pi/20
                    border=[(mix(ri,ro,t),-pi/20) for t in steps(2)[:-1]]
                    border+=[(ro,(2*t-1)*pi/20) for t in steps(4)[:-1]]
                    border+=[(mix(ro,ri,t),pi/20) for t in steps(2)[:-1]]
                    border+=[(ri,(1-2*t)*pi/20) for t in steps(4)[:-1]]
                    outer=[(r*cos(b),r*sin(b)) for r,b in border]
                    hole=[((ri+ro)/2+4*cos(b-pi*2/3),4*sin(b-pi*2/3)) for b in angles(12)]
                    def rotor(loop,d):
                        return [(u+j*cos(a)-h*sin(a),s*(x+d),z+j*sin(a)+h*cos(a)) for j,h in loop]
                    grid([rotor(outer,16),rotor(hole,16),rotor(hole,-12),rotor(outer,-12)],True,rev=s>0)
            axis(0,0,0,[(-12,142),(-12,146),(-9,149),(13,149),(16,146),(16,142)],80)
            axis(0,0,0,[(16,100),(16,76),(16,34),(-12,34),(-12,100)],80)
            component('Hub')
            axis(0,0,0,[(B-76,70),(B-70,70),(B-64,62),(B-64,30),(B-76,30)],48,loop=True)
            component('Caliper')
            rows=[]
            for t in steps(12):
                a=(t-.5)*.96
                rows.append([(u+(131+r)*cos(a),s*(x+d),z+(131+r)*sin(a)) for r,d in rr(29-7*(2*t-1)**4,36,10,2,2,2)])
            skin(rows,True,rev=s<0)
            for label in ['Rim','Lugs','Hub','Caliper','Disc']:
                points=data[label+'_'+code][0]
                scale=tr.ellipse(n+'.rim')[1]/190.5
                offset=B-91 if label in ('Disc','Caliper') else 0
                points[:]=[(u+(j-u)*scale,y+s*offset,z+(k-z)*scale) for j,y,k in points]

            for key,radius,d in [('rim',190.5,B),('rim.inner',bead,B-42),('hub',67,B-37),('hub.cap',28,B-25)]:
                r=radius*scale
                mark(n+'.'+key,[(u+r*cos(t),s*(x+d),z+r*sin(t)) for t in angles(36 if key.startswith('hub') else 72)+[0]])
            for k in (5,7,9):
                mark(n+'.tyre.section',[(u+half[k][1]*cos(t),s*(x+half[k][0]),z+half[k][1]*sin(t)) for t in angles(112)+[0]])
            mark(n+'.tyre.section',[(u,s*(x+d),z-r) for d,r in [*[(a,b) for a,b in half],(0,z)]])
            for d in (W,-W):
                mark(n+'.tyre.plan',[(u+307*cos(t),s*(x+d),z+307*sin(t)) for t in angles(112)+[0]])

# The roof is a loft between the traced spine, gutter, and the sill of
# the open quarter window. Window cutouts are part of the loft topology.
spine=fitted('roof.edge',[1010,1060,1170,1310,1410,1475,1518,1620])
frontsection=tr.section_shape('front','roof.edge')
backsection=tr.section_shape('rear','roof.edge')
gutter=fitted('gutter',[996,1046,1075,1140,1290,1380,1415],(891,277),(1480,233))
win=fitted('window.outer',[999,1044,1076,1130,1320,1380,1416],(904,270),(1476,236))
screen=fitted('screen.outer',[852,938],(792,253),(982,110))
screenSide=fitted('screen.outer',[942,1005],(884,265),(1032,117))
def gw(x):
    return mix(542,547,smooth((x-980)/225))
rw=span('rear.window.outer')
sw=span('screen.outer')
glassfoot=(top('roof.gutter.near')[:,1].max()-top('roof.gutter.far')[:,1].min())*P/2
def sidewidth(x):return glassfoot
planShoulder=tr.pair('shoulder.far','shoulder.near')
def hipwidth(x):
    return planShoulder(tr.tip+(U(x)-LEAD-97)/P)
def window_width(x):
    if x<1080:
        return mix(sw,gw(960),1-(1-sat((x-904)/176))**1.28)
    if x<1400:return gw(mix(960,1200,(x-1080)/320))
    return mix(gw(1200),sidewidth(1171),sat((x-1400)/77))
def sidewin(x):
    return U(x),window_width(x),win(U(x))
def roofrail(x):
    if x<982:
        t=(x-792)/190
        j=mix(884,1032,t)
        z=mix(screen(U(x)),spine(U(982)),smooth((x-971)/11))
        h=mix(screenSide(U(j)),Z(119),smooth((j-1004)/28))
        return z,j,h,mix(sw,window_width(1047)-12,t)
    j=x+50*(1-smooth((x-982)/160))
    z=spine(U(x))
    h=mix(Z(curve(j,[(1016,124),(1032,119),(1050,118),(1072,115),(1100,114)])),gutter(U(j)),smooth((j-1050)/50))
    if x<=1390:return z,j,h,window_width(j+15*(1-smooth((x-982)/80)))-12
    t=smooth((x-1390)/138)
    return z,j,mix(gutter(U(1390)),z-17,t),mix(window_width(1390)-12,rw+43+54*smooth((x-1500)/344),t)
def roof(u,f):
    x=X(u);a=abs(f)
    z,j,h,w=roofrail(x)
    shape=mix(frontsection(a),backsection(a),smooth((x-1100)/315))
    shape=mix(a*a,shape,smooth((x-950)/90))
    return mix(u,U(j),a*a),f*w,mix(z,h,shape)
def outerroof(x):return roof(U(x),1)
def sided(p,s):return p[0],s*p[1],p[2]
def cabin():
    fs=np.linspace(-1,1,37)
    part('Roof')
    xs=samples([982,1040,1220,1390,1487,1500],8)
    grid([[roof(U(x),f) for f in fs] for x in xs],rev=True)
    mark('roof.edge',[roof(U(x),0) for x in xs])
    mark('roof.section',[roof(U(1220),f) for f in fs])
    banks=[]
    for A,B,lo,hi,n in [(792,982,801,975,20),(1500,1844,1514,1829,32)]:
        name='screen' if A<900 else 'rear.window'
        outer=[(f,A) for f in fs[:-1]]+[(1,mix(A,B,t)) for t in steps(n)[:-1]]+[(f,B) for f in fs[::-1][:-1]]+[(-1,mix(B,A,t)) for t in steps(n)[:-1]]
        ring0=rr(445,(hi-lo)/2,14,32,n-4,4)
        ring0=ring0[-34:]+ring0[:-34]
        inner=[(x*(.955 if A<900 else .97)/445,(hi+lo)/2+v) for x,v in ring0]
        rows=[[roof(U(u),f) for f,u in [lerp(p,q,t) for p,q in zip(outer,inner)]] for t in steps(5)]
        part('Roof')
        grid(rows,True)
        mark(name+'.outer',rows[0]+rows[0][:1])
        if A>900:
            for i in (0,1):
                mark('roof.edge',[roof(U(mix(A,B,t)),1 if i else -1) for t in steps(n)])
        part('Window_Trim')
        mark(name+'.inner',rows[-1]+rows[-1][:1])
        rim(rows[-1],5)
        if A<900:
            # A transparent wire grid across the swept opening. Boundary
            # vertices are shared geometrically with the inner seal.
            part('Windscreen')
            loop=rows[-1]
            def glass(i,j):
                r=loop[(36+j)%len(loop)]
                l=loop[-j]
                q=lerp(l,r,i/36)
                t=j/n
                def bow(k):
                    pt=loop[i] if k==0 else loop[72+n-i]
                    mid=lerp(loop[-k],loop[36+k],i/36)
                    return np.subtract(pt,mid)
                return np.asarray(q)+mix(bow(0),bow(n),t)
            pane=[[glass(i,j) for i in range(37)] for j in range(n+1)]
            grid(pane,rev=True)
            mark('screen.meridian',[r[18] for r in pane])
        banks.append([mix(A,B,t) for t in steps(n)])
    # The sail patch below the glass has an independently sampled straight
    # upper and lower boundary for each slot. No inverse surface searches.
    for s,l in S:
        def strip(a,b,m=4):
            grid([[sided(lerp(p,q,t),s) for t in steps(m)] for p,q in zip(a,b)],rev=s<0)
        part('Roof')
        arc=banks[0][:-1]+[x for x in xs if x<=1390]
        start=[outerroof(x) for x in arc]
        end=[sidewin(mix(904,1047,(x-792)/190) if x<982 else X(outerroof(x)[0])+15*(1-smooth((x-982)/80))) for x in arc]
        # Round over the gutter into the window reveal, keeping both rails.
        def gutter_point(p,q,t):
            u,x,z=lerp(p,q,t)
            return sided((u,x+2.4*sin(pi*t),z+1.6*sin(pi*t)),s)
        grid([[gutter_point(p,q,t) for t in steps(7)] for p,q in zip(start,end)],rev=s<0)
        mark('window.outer', [sided(p,s) for p in end])
        mark('gutter',[sided(p,s) for p in start])
        mark('roof.plan',[sided(p,s) for p in start if X(p[0])>=1040])
        mark('pillar.A',[sided(p,s) for p in start if X(p[0])<=1040])
        # Build one continuous reveal from the very edges of the roof,
        # sail and sill. Use a common transverse section for its inner edge.
        left=[sidewin(x) for x in np.linspace(1390,1477,13)]
        lower=[(U(x),sidewidth(1171),Z(270-36.6*sat((x-1385)/92)**1.55)) for x in np.linspace(904,1477,42)]
        lower[0]=end[0];lower[-1]=left[-1]
        perimeter=end[:-1]+left[:-1]+lower[:0:-1]
        inner=[]
        for i,(j,w,h) in enumerate(perimeter):
            x=X(j)
            if i<len(end)-1:
                dx=22*(1-smooth((x-904)/165))
                y=Y(h)+mix(15,8,smooth((x-904)/166))
                if x<1100:
                    y=curve(x,[(904,264),(940,235),(985,196),(1025,157),
                               (1050,139),(1076,132),(1100,130)])
                dx-=7*smooth((x-1350)/40)
            elif i<len(end)+len(left)-2:
                dx=-7-9*smooth((x-1390)/87)
                y=Y(h)+8-10*smooth((x-1390)/87)
            else:
                dx=22*(1-smooth((x-904)/165))-16*smooth((x-1390)/87)
                y=mix(264,257,smooth((x-904)/166))-26*smooth((x-1385)/92)
            inner.append((U(x+dx),w-5,Z(y)))
        part('Window_Trim')
        rows=[[sided((mix(a[0],b[0],t),mix(a[1],b[1],t)+d,mix(a[2],b[2],t)),s)
               for a,b in zip(perimeter,inner)] for t,d in [(0,0),(.15,3),(.45,4),(.83,2),(1,-2),(1,-10)]]
        grid(rows,True,rev=s<0)
        mark('window.outer',rows[0]+rows[0][:1])
        mark('window.inner',rows[-1]+rows[-1][:1])
        # Continuous B-post, rolled section with both traced edges.
        a=rail('pillar.B',16,(1352,132),(1368,269))
        b=rail('pillar.B',16,(1385,135),(1399,266))
        rows=[]
        for i,(p,q) in enumerate(zip(a,b)):
            u,z=lerp(p,q,.5)
            z=mix(win(u)+4,Z(271),i/16)
            w=mix(window_width(X(u)),sidewidth(1171),i/16)
            rows.append([(u+abs(p[0]-q[0])*.5*r,s*(w-12+15*d),z) for r,d in oval(16,.54)])
        skin(rows,True)
        mark('pillar.B',[r[0] for r in rows]+rows[-1][:9]+[r[8] for r in rows[::-1]])
        mark('pillar.B.inner',[r[4] for r in rows])
        part('Roof')
        # Build a band between the window and shoulder. The C post sweeps
        # into the deck along the traced sloping rear edge.
        def foot(x):
            j=U(x)
            return crown(j,700)

        def aftfoot(x):
            if x<1477:return sidewin(x)
            w=mix(sidewidth(1171),hipwidth(x),smooth((x-1477)/62))
            z=mix(Z(236),cap(U(x),w)+6,smooth((x-1477)/207))
            return U(x),w,min(z,outerroof(x)[2]-9)
        def sailpoint(j,z):
            # XZ is the side trace, transverse section joins the rear
            # glass margin to the haunch, with a gentle convex shoulder.
            x=X(j);h=outerroof(x)
            b=aftfoot(max(1477,x))
            t=sat((h[2]-z)/max(1,h[2]-b[2]))
            return j,s*mix(h[1],b[1],t),z
        # Cut five cells at a common pitch in sheared side coordinates.
        pitch=23.8
        bounds=[1373.8+i*pitch for i in range(6)]
        def band(v,t):
            x=v+80
            for _ in range(10):
                y=mix(Y(outerroof(x)[2]),Y(aftfoot(max(1477,x))[2]),t)
                x=v+.55*y
            return U(x),Z(y)
        for i,(v,w) in enumerate(zip(bounds,bounds[1:])):
            part('Roof')
            border=[band(mix(v,w,t),0) for t in steps(4)[:-1]]+[band(w,t) for t in steps(12)[:-1]]+[band(mix(w,v,t),1) for t in steps(4)[:-1]]+[band(v,1-t) for t in steps(12)[:-1]]
            y0=[150,154,159,165,171][i]
            y1=224.5
            def slot(inset):
                h=(y1-y0)/2-inset
                r=5.4-.66*inset
                points=rr(10.35-inset,h,r,2,10,2)
                points=points[-3:]+points[:-3]
                return [(U((v+w)/2+a+.55*(b+(y0+y1)/2)),Z(b+(y0+y1)/2)) for a,b in points]
            loop=slot(0)
            rows=[[sailpoint(*lerp(p,q,t)) for p,q in zip(border,loop)] for t in steps(3)]
            grid(rows,True,rev=s<0)
            part('C_Louvres_'+l)
            mark('pillar.slot'+str(i+1),rows[-1]+rows[-1][:1])
            reveal=[]
            for inset,d in [(0,0),(.9,3),(2,4.5),(3.2,4),(4.1,1),(4.6,-5),(4.9,-16),(5.1,-32),(5.7,-37)]:
                row=[]
                for p in slot(inset):
                    j,x,z=sailpoint(*p)
                    row.append((j,x+s*d,z))
                reveal.append(row)
            grid(reveal,True,rev=s<0)
            q=reveal[-1]
            grid([[lerp(q[-k],q[4+k],t) for t in steps(4)] for k in range(13)],rev=s<0)
        part('Roof')
        # Bridge from the window post to the slot bank and then to the boot.
        def bridge(a,b,n):
            grid([[sided(lerp(p,q,t),s) for p,q in zip(a,b)] for t in steps(n)],rev=s>0)
        bank=[sided(sailpoint(*band(bounds[0],t)),s) for t in steps(12)]
        bridge([outerroof(1390)]+left, [bank[0]]+[lerp(bank[0],bank[1],.5)]+bank[1:],5)
        def aft(t,v):
            j,z=band(bounds[-1],t)
            x=mix(X(j),1844,v)
            return sailpoint(U(x),mix(outerroof(x)[2],aftfoot(x)[2],t))
        grid([[aft(t,v) for t in steps(12)] for v in steps(22)],rev=s>0)
        mark('pillar.C',[sided(outerroof(x),s) for x in banks[-1]])
        # Character line from the sail to the deck in the top drawing.
        mark('shoulder.plan',[aft(1,v) for v in steps(22)])
        # Sill shared with the side window reveal.
        mark('gutter',[sided(p,s) for p in left]+[sided(p,s) for p in lower[::-1] if X(p[0])>=1391])
        mark('roof.gutter.plan',[sided(p,s) for p in lower])
        strip(lower,[foot(X(p[0])) for p in lower],3)
        xp=np.linspace(1477,1844,29)
        strip([aftfoot(x) for x in xp],[(U(x),700,cap(U(x),700)) for x in xp],6)
        part('Trunk_Seam')
        corner=sided(outerroof(1844),s)
        line('shoulder.plan',[lerp(corner,crown(U(1867),corner[1]),t) for t in steps(4)],3)
        part('Roof')
        mark('shoulder.plan',[sided(aftfoot(x),s) for x in xp])
        for j,b in [(792,770),(1844,1867)]:
            row=[roof(U(j),f) for f in steps(18)]
            strip(row,[crown(U(b),p[1]) for p in row],4)
        # The full width cowl above already shares the screen base.
        # Close the short side of that patch to the door shoulder.
        corner=outerroof(792)
        strip([corner,sidewin(904)],[(U(858),696,corner[2]-22),foot(904)],4)

ramp_path=tr.path('bonnet.scoop')
ramp_lip=U(ramp_path[tr.pick(ramp_path,(495,224)),0])
ramp_start=ramp_lip-(336-top('bonnet.ramp')[:,0].min())*P
ramp_width=span('bonnet.ramp')
def pressed(u,x):
    j,x,h=crown(u,x)
    t=sat((u-ramp_start)/(ramp_lip-ramp_start))
    rise=t**3*(10-15*t+6*t*t)*(1-smooth((u-ramp_lip)/64))
    return j,x,h+6*rise*(1-min(1,abs(x)/200)**2)**3

def deck(n,a,b):
    if n=='Belt':
        for s,l in S:
            grid([[crown(j,s*x) for x in samples([455,700],30)] for j in samples([a,b],29)],rev=s>0)
        return
    hood=n=='Hood'
    shutwidth=tr.pair('bonnet.shut','bonnet.shut.near')
    cut=[]
    if hood:
        for i in (1,2):
            ar=top('bonnet.louvre%d.a'%i)
            mid=LEAD+P*((ar[:,0].min()+ar[:,0].max())/2-tr.tip)+14
            d=(np.ptp(ar[:,0])-9)*P/2
            cut.append((mid-d,mid+d))
    keys=[a]+[x for pair in cut for x in pair]+[b]
    if hood:
        # The ramp and bonnet tile a single sheet with identical boundary
        # vertices. Extend the press under the grille and fade to flat there.
        keys=sorted(keys+[ramp_start,ramp_lip+64])
        us=samples(keys,14)
        xs=samples([-600,-461,-308,-200,-65,0,65,200,308,461,600],9)
    else:
        us=samples(keys,29)
        xs=samples([-600,-461,-308,0,308,461,600],31)
    def surface(u,x):
        t=(u-a)/(b-a)
        if hood:
            w=shutwidth(mix(180,660,t))
            # Keep the cutouts registered with the unwarped louvre frames.
            j=u-(55-48*(x/600)**2)*smooth((u-cut[-1][1])/(b-cut[-1][1]))
        else:
            w=mix(outerroof(1844)[1],631,t)
            j=u
        if not hood:
            return j,x*w/600
        return j,x+math.copysign(1,x)*(w-600)*smooth((abs(x)-461)/139)
    for i,j in zip(us,us[1:]):
        gap=any(lo<=i<hi for lo,hi in cut)
        for row in ([xs[:xs.index(-461)+1],xs[xs.index(-308):xs.index(308)+1],xs[xs.index(461):]] if gap else [xs]):
            if hood and ramp_start<=i<ramp_lip+64 and 0 in row:
                l,r=row.index(-200),row.index(200)
                part('Scoop_Ramp','FRONT')
                grid([[pressed(*surface(u,x)) for x in row[l:r+1]] for u in [i,j]],rev=True)
                part(n)
                pieces=[row[:l+1],row[r:]]
            else:pieces=[row]
            for piece in pieces:
                grid([[crown(*surface(u,x)) for x in piece] for u in [i,j]],rev=True)
    part('Hood_Seam' if hood else 'Trunk_Seam')
    end=b if hood else a
    for s,l in S:
        if not hood:
            mark('tail.deck',[crown(j,0) for j in us])
            mark('shoulder.plan',[crown(*surface(j,600*s)) for j in us if j<=U(2018)])
        line('bonnet.shut' if hood else 'tail.shut',[crown(*surface(j,600*s)) for j in us])
    line('bonnet.rear' if hood else 'tail.seam',[crown(*surface(end,x)) for x in xs])
    if not hood:
        mark('boot.edge',[crown(*surface(b,x)) for x in xs])
        for s,l in S:
            mark('deck',[crown(*lerp(surface(j,600*s),(j,s*700),.2)) for j in us[:9]])
    part('Shoulder_Deck')
    for s,l in S:
        grid([[crown(*lerp(surface(j,600*s),(j,s*700),t)) for t in steps(12)] for j in us],rev=s>0)
    part('Cowl' if hood else 'Rear_Deck')
    grid([[crown(mix(j,end if hood else end-3,t),x) for j,x in [surface(end,x) for x in xs]] for t in steps(4)])
    if not hood:return
    part('Hood_Louvres','FRONT')
    for s,l in S:
        for k,(lo,hi) in enumerate(cut):
            def panel(v,y,h):
                j,x,z=crown((lo+hi)/2+v,s*(384.5+y))
                return j,x,z+h
            d=(hi-lo)/2
            rows=[[panel(a*f,b*f,h) for a,b in rr(d,76.5,10,6,4,3)] for f,h in [(1.06,-1),(1.02,5),(.94,5),(.89,1),(.89,-29)]]
            grid(rows,True,rev=s<0)
            mark('bonnet.louvre'+str(k+1),rows[1]+rows[1][:1])
            for v in np.linspace(-d+14,d-14,9):
                grid([[panel(v+t,y,h) for y in [-75,-34,0,34,75]] for t,h in [(-9,-17),(7,-2),(10,-2),(11,-7)]],rev=s<0)

def equipment():
    part('Hood_Scoop','FRONT')
    a=ramp_path
    ztop=tr.graph(a[:tr.pick(a,(731,258))+1])
    lip=ramp_lip
    back=U(a[:,0].max())
    w=span('bonnet.scoop')
    def intake(t):
        out=[]
        for i in range(-14,15):
            k=abs(i)
            f,h=[(k/10*.77,1-.056*(k/10)**2),(.87,.89),(.945,.66),(.985,.22),(1,0)][max(0,k-10)]
            f=math.copysign(f,i)
            u=mix(lip,back,t)-38*(1-h)*(1-t)**4-34*t**4*f**4
            x=w*f*(1-.07*(1-t)**4-.08*t**3)
            z=cap(u,x)
            H=Z(ztop(max(501,X(u))))
            out.append((u,x,mix(z,H,h*(1-t**29))))
        return out
    rows=[intake(t) for t in steps(26)]
    grid(rows,rev=True)
    mark('bonnet.scoop',[r[14] for r in rows]+[r[-1] for r in rows[::-1]]+rows[0])
    mark('scoop.plan',[r[0] for r in rows]+rows[-1]+[r[-1] for r in rows[::-1]])
    rimrows=[[(u+d,x*f,mix(cap(u,x),z,f)) for u,x,z in rows[0]] for d,f in [(0,1),(-5,.97),(-4,.88),(2,.82),(42,.82)]]
    grid(rimrows)
    mark('bonnet.mouth',rimrows[3])
    # The grille follows the inner rim and the raised ramp floor.
    topedge=np.array(rimrows[-1])
    def meshpoint(x,t):
        j=np.interp(x,topedge[:,1],topedge[:,0])
        h=np.interp(x,topedge[:,1],topedge[:,2])
        return j-8,x,mix(cap(j-8,x)+2,h+2,t)
    for j in range(-8,9):
        rod(meshpoint(j*20,0),meshpoint(j*20,1),1.7,6,4)
    for t in steps(6)[1:-1]:
        tube([meshpoint(x,t) for x in samples([-165,165],12)],1.7,6)
    part('Scoop_Ramp','FRONT')
    # Plan supplies the ramp length ahead of the scoop.
    lo=ramp_start
    def ramp(t,f):
        j=mix(lo,lip-5,t)+23*(1-t)**4*f**4
        return pressed(j,f*(ramp_width-6+5*t))
    for f in [-.90,-.33,0,.33,.90]:
        p=[ramp(t,f) for t in steps(35)]
        mark('bonnet.ramp',p)
        if abs(f)==.33:mark('bonnet.rib',p)
    for t in [0,.8,1]:
        q=[ramp(t,f) for f in samples([-1,-.91,-.52,-.43,0,.43,.52,.91,1],.15)]
        mark('bonnet.ramp',q)
        if t==.8:mark('bonnet.ramp.edge',q)
    for s,l in S:
        part('Hood_Pins','FRONT')
        u=U(227)
        pinx=(391-tr.plan['ellipse_guides']['bonnet.pin.a']['center'][1])*P
        p=crown(u,s*pinx)
        lathe(p,(-.21,0,1),[(-7,35),(8,35),(12,32),(12,15),(18,10),(31,9)],24,True,key='bonnet.pin')
        eye=[(p[0]+14*cos(t),s*pinx,p[2]+29+13*sin(t)) for t in angles(16)]
        rim(eye,4)
        mark('bonnet.eye',eye+eye[:1])
        cable=[]
        for t in steps(16):
            j,x,z=crown(mix(u,U0,t),s*mix(pinx,446,t))
            cable.append((j-6*t**8,x,z+5+24*(1-smooth(t/.34))))
        j,x,h=cable[-1]
        line('bonnet.tether',cable+[(j-4,x,h-26),(j+5,x,h-39),(j+62,x,h-41)],4,8)
        part('Wipers','FRONT')
        def wiper(t,d):
            j,x,z=roof(U(793)+35*t+d,s*(.18+.72*t))
            return j-22,x,z+7
        line('wiper',[wiper(t,0) for t in steps(12)],6,8)
        line('wiper',[wiper(t,16) for t in steps(12)[3:]],6,8)
        line('wiper',[(U(781),s*129,Z(265)),wiper(0,0),wiper(.36,16),wiper(.48,16)],6,8)
        lathe(wiper(0,0),(0,0,1),[(-34,15),(2,15),(7,10)],12,True,key='wiper')
        part('Mirror_'+l)
        W=(top('mirror.near')[:,1].max()-top('mirror.far')[:,1].min())*P/2
        m=tr.path('mirror')
        u0,u1=U(m[:,0].min()),U(m[:,0].max())
        j=(u0+u1)/2
        foot=shoulder(U(963),s,.42)
        p=(foot[0]+1,foot[1]+25,foot[2]-11)
        blob(p,(60,30,17),24,10,1)
        mark('mirror.base',[(p[0]+60*a,p[1],p[2]+16*b) for a,b in oval(24)])
        line('mirror.arm',[lerp((p[0]-27,p[1],p[2]+6),(j+18,s*(W-74),Z(261)),t) for t in steps(8)],11,16)
        # Elliptical shell with a rounded tail and inset rear glass.
        rows=[]
        for d,f in [(.002,.09),(.023,.25),(.077,.43),(.17,.59),(.29,.74),(.43,.87),
                    (.57,.955),(.68,.995),(.75,1),(.83,.973),(.89,.915),(.94,.80),
                    (.98,.64),(1,.51),(1,.45),(.967,.435),(.956,.40)]:
            rows.append([(mix(u0,u1,d),s*(W-73+73*f*a),Z(253-4*smooth(d))+56*f*b) for a,b in oval(28)])
        skin(rows,True,rev=s<0)
        mark('mirror',[r[7] for r in rows[:14]]+[r[21] for r in rows[13::-1]]+[rows[0][7]])
        mark('mirror.face',rows[14]+rows[14][:1])

def chin_station(x,z):
    # Common section for the valance and the upper face of the air dam.
    return U(139)+85*(abs(x)/660)**4+18+.08*(z-300)-.0016*(z-300)**2

def ends():
    for front,u,sign in [(True,U0,-1),(False,U1,1)]:
        view='front' if front else 'rear'
        group=view.upper()
        part('Nose' if front else 'Tail_Panel',group)
        # Convert sections using the local panel scale of the face drawing.
        def face_data(name):
            a=tr.raw(view,name)
            return (a.max(0)+a.min(0))/2,np.ptp(a,axis=0)
        face_key='bonnet.lip' if front else 'tail.panel'
        w=831 if front else 754
        scale=2*w/face_data(face_key)[1][0]
        mid=Z(tr.side['ellipse_guides']['lamp.rim']['fitted']['center'][1]) if front else 713
        h=Z(381)-mid if front else 120
        bottom=mid-h-30
        def face(x,z,d=0):
            a=abs(x)/w
            if front:
                # Carry the brow around both lamp boxes before sweeping
                # the quarter back to the side panel.
                j=U(122)+34*sat((mid+h-z)/(2*h))+60*a*a+125*a**15
            else:j=U(2103)-.125*(z-mid)-8*a*a-19*a**8-.00024*(z-mid)**2
            return j+sign*d,x,z
        def ring(W,H,r,d):
            return [face(x,mid+z,d) for x,z in rr(W,H,r,44,8,6)]
        opening=ring(w,h,48,0)
        outline=[]
        for j,x,z in opening:
            s=1 if x>0 else -1
            if z>=mid+h-.01:outline.append(crown(u,x*700/(w-48)))
            elif z<=mid-h+.01:outline.append(face(x*706/(w-48),bottom))
            elif abs(x)>=w-.01:
                t=.5+.5*(z-mid)/(h-48)
                outline.append(sidepoint(u,s,mix(bottom,edge(u),t)))
            else:
                t=atan2(abs(x)-w+48,abs(z-mid)-h+48)/(pi/2)
                outline.append(shoulder(u,s,t) if z>mid else lerp(face(706*s,bottom),sidepoint(u,s,bottom),sin(t*pi/2)))
        rows=[]
        for t in steps(6):
            row=[]
            for a,b in zip(outline,opening):
                j,x,z=lerp(a,b,t)
                f=smooth((b[2]-mid)/80)
                if front:
                    row.append((mix(j,mix(a[0],b[0],t**1.5),f),x,z-4*sin(t*pi)*f))
                else:
                    row.append((j+(9-6*f)*sin(t*pi),x,z))
            rows.append(row)
        depth=232 if front else 85
        if front:
            rows.extend(ring(w-q,h-v,r,-d) for q,v,r,d in
                        [(5,4,45,5),(8,7,43,12),(9,8,42,23),(9,8,42,62),
                         (10,9,41,143),(13,11,39,211),(20,16,36,depth)])
        else:
            rows+=[ring(w-4,h-3,46,-11),ring(w-8,h-6,43,-29),ring(w-10,h-7,41,-depth*.69),ring(w-13,h-10,39,-depth)]
        grid(rows,True,rev=front)
        mark('lamp.recess' if front else 'tail.panel',opening+opening[:1])
        mark('bonnet.lip.lower' if front else 'tail.corner',outline+outline[:1])
        mark('bonnet.lip' if front else 'tail.deck',[p for p in outline if p[2]>mid+45])
        # Close the deep return with its own boundary instead of a
        # freestanding backboard that pokes through the corners.
        back=rows[-1]
        # rr starts in the lower right, then runs up the right wall.
        # Straight runs are 44 x 8, with six more steps per quarter.
        def coons(i,k):
            n=50;m=14
            def point(index):return np.asarray(back[(index-47)%len(back)])
            bottom,top=point(i),point(2*n+m-i)
            l,r=point(-k),point(n+k)
            return lerp(bottom,top,k/m)+np.array(lerp(l,r,i/n))-np.array(lerp(lerp(point(0),point(n),i/n),lerp(point(-m),point(n+m),i/n),k/m))
        grid([[coons(i,k) for i in range(51)] for k in range(15)],rev=front)
        # Continue the panel below each lamp into the valance on a
        # common transverse ring, then roll it underneath the car.
        for s,l in S:
            stop=U(275.17 if front else 1885.77)
            stations=np.linspace(u,stop,16 if front else 17)
            def return_row(t):
                origin=sidepoint(u,s,mix(bottom,low(u),t))
                row=[]
                for f in steps(192 if front else 32):
                    # Match the rounded low corners of the face ring.
                    start=face(s*706*min(1,f*32/26),bottom)
                    if f>26/32:
                        start=lerp(start,sidepoint(u,s,bottom),sin((f*32-26)*pi/12))
                    v=mix(abs(start[1])/flank(u,bottom),f,smooth(t/.5)*.38)
                    if front:
                        # The pocket follows a rounded, tapered opening in
                        # the grille plane. Roll its lower edge into the chin.
                        z=mix(bottom,Z(594),t)
                        dz=z-Z(546)
                        y=abs(start[1])
                        a=min(y,706)
                        # Offset the same rounded rectangle as the grille bezel.
                        radius=39
                        dx=a/(1+.021*dz/46*(a/664)**4)-637
                        dh=abs(dz)-19
                        dist=sqrt(max(dx,0)**2+max(dh,0)**2)+min(max(dx,dh),0)-radius
                        pocket=86*(1-smooth((dist+17)/27))
                        j=chin_station(a,z)+pocket+max(0,279-z)*.45
                        if f>26/32:
                            # Tangent return into the side below the bumper.
                            angle=(f*32-26)*pi/12
                            out=sin(angle)
                            y=mix(706,abs(origin[1]),out)
                            z=mix(z,origin[2],1-cos(angle))
                            j=mix(j,origin[0],1-cos(angle))+17*out*(1-out)
                        row.append(lerp(start,(j,s*y,z),smooth(t/.17)) if t<.17 else (j,s*y,z))
                        continue
                    else:
                        x=s*v*flank(u,origin[2])
                        v=mix(v,f,smooth((f-.72)/.28)*smooth(t/.52))
                        x=s*v*flank(u,origin[2])
                        z=mix(bottom,386+13*smooth((v-.26)/.25),t)
                        # Roll under the bumper, maintaining the side cutback.
                        j=U(2108)-61*t-53*t*t-30*v**3
                        j-=116*smooth(t/.4)*(1-smooth((abs(x)-180)/48))
                    p=lerp((j,x,z),origin,f**4 if f<.75 else mix(.75**4,1,(f-.75)*4))
                    row.append(lerp(start,p,smooth(t/.28)) if t<.28 else p)
                return row
            patch=[return_row(t) for t in steps(72 if front else 14)]
            grid(patch,rev=front==(s<0))
            bottomrim=patch[-1]+[sidepoint(j,s,low(j)) for j in stations[1:]]
            def roll(p,t):
                j,x,z=p
                a=t*pi/2
                d=smooth((abs(j)-abs(stop))/235)
                taper=.035 if front else .15
                return j-sign*42*d*(1-cos(a)),x*(1-taper*(1-cos(a))),z-(12 if front else 9)*sin(a)
            hem=[[roll(p,t) for p in bottomrim] for t in steps(6)]
            grid(hem,rev=front==(s<0))
            target=[(j-sign*37,x*.91,z+(93-56*(1-smooth((abs(x)-550)/140)) if front else 93)) for j,x,z in hem[-1]]
            grid([[lerp(p,q,t) for p,q in zip(hem[-1],target)] for t in steps(4)],rev=front==(s<0))
            grid([[lerp(row[-1],(row[-1][0]-sign*37,row[-1][1]*.91,row[-1][2]+93),t) for row in hem] for t in steps(4)])
            mark('dam' if front else 'tail.lower',bottomrim)
            mark('dam' if front else 'tail.valance',hem[-1])
            if not front:mark('tail.lower',patch[-1])
        if front:
            part('Front_Bumper','FRONT')
            # Plan-view bow with swept, progressively smaller side returns.
            bow=tr.plan_nose('bumper.upper')
            ub=U(tr.raw('side_left','bumper.upper')[:,0].min())
            zb=Z(501)
            a=[(ub+44+bow(625*t),625*t,zb+11-4*t*t,0.) for t in steps(32)]
            p0=np.array(a[-1][:3]);p3=np.array([U(282),877,zb+2])
            p1=p0+[76,173,0];p2=p3-[147,-32,0]
            for t in steps(24)[1:]:
                a.append((*tuple(p0*(1-t)**3+3*p1*t*(1-t)**2+3*p2*t*t*(1-t)+p3*t**3),t))
            centres=[(j,-x,z,t) for j,x,z,t in a[:0:-1]]+a
            # Full D section. The crease follows the leading edge of the bow.
            blade=[(44,0),(42,5),(40,10),(35,24),(28,35),(17,43),(3,47),
                   (-14,47),(-28,44),(-36,38),(-40,28),(-41,14),(-41,0),
                   (-41,-14),(-40,-28),(-36,-38),(-27,-44),(-12,-47),(4,-47),
                   (18,-44),(30,-36),(37,-24),(40,-11),(42,-5)]
            rows=[]
            for i,(j,x,z,t) in enumerate(centres):
                v=np.array(centres[min(i+1,len(centres)-1)])-centres[max(0,i-1)]
                dx,dy=v[:2]/np.linalg.norm(v[:2])
                end=smooth((t-.79)/.21)
                rows.append([(j-dy*p*(1-.73*end),x+dx*p*(1-.73*end),z+q*(1-.72*end)*(1+.11*(1-smooth((t-.19)/.51)))) for p,q in blade])
            grid(rows,True)
            # Lay the end grids between the four radiused corners. A
            # centre split at the flat back would produce parallel edges.
            def closing_grid(ring,i0,n,m,rev):
                def pt(i):return np.asarray(ring[(i+i0)%len(ring)])
                def point(i,k):
                    a,b=i/n,k/m
                    return (1-b)*pt(i)+b*pt(2*n+m-i)+(1-a)*pt(-k)+a*pt(n+k)-(
                        (1-b)*((1-a)*pt(0)+a*pt(n))+b*((1-a)*pt(-m)+a*pt(n+m)))
                grid([[point(i,k) for i in range(n+1)] for k in range(m+1)],rev=rev)
            closing_grid(rows[0],3,6,6,True)
            closing_grid(rows[-1],3,6,6,False)
            for key,i in [('bumper.upper',6),('bumper.lower',18),('bumper.plan',0)]:mark(key,[r[i] for r in rows])
            part('Grille','FRONT')
            for W,H,z,d in [(504,h-31,mid,-6),(664,46,Z(546),14)]:
                def grille(x,y,o):
                    if H>60:return face(x*(1+.008*y/H),z+y,o)
                    v=x*(1+.021*y/H*(x/W)**4)
                    return (U(139)+85*(v/660)**4-o-.45*y,v,z+y)
                rim_shape=[(17,-63),(17,-9),(12,0),(4,0),(0,-5),(-2,-50)] if H>60 else [(12,-83),(12,-19),(10,-11),(5,-9),(0,-14),(-2,-68)]
                lip=[[grille(x,y,d+e) for x,y in rr(W+q,H+q,(31 if H>60 else 27)+q,34,4,5 if H>60 else 12)] for q,e in rim_shape]
                grid(lip,True,rev=True)
                if H<=60:
                    closing_grid(lip[-1],-40,46,16,False)
                    grid([lip[0],lip[-1]],True,rev=True)
                mark('grille.outer' if H>60 else 'intake',lip[1]+lip[1][:1])
                if H>60:mark('grille.inner',lip[4]+lip[4][:1])
                for j in range(-int((W-8)/38),int((W-8)/38)+1):
                    tube([grille(j*38,y,d-17) for y in [-H,0,H]],1.6,5)
                for j in range(-int((H-4)/18),int((H-4)/18)+1):
                    y=j*18
                    reach=W if H>60 else W-27+sqrt(27**2-max(0,abs(y)-H+27)**2)
                    tube([grille(x,y,d-16) for x in samples([-reach,reach],74 if H>60 else 25)],1.5,5)
            for s,l in S:
                part('Intake_Uprights','FRONT')
                posts=[[(U(141)+a-21*t,s*155+b,Z(574)+t*115) for a,b in rr(38,31,14,4,4,3)] for t in steps(6)]
                grid(posts,True)
                for i in (0,len(posts[0])//2):
                    mark('intake.divider',[r[i] for r in posts])
            empty('Headlights','FRONT')
            lampx=669
            lampz=mid
            for s,l in S:
                part('Bucket_'+l,'Headlights')
                origin=face(s*lampx,lampz,-105)
                profile=[(-98,104),(-93,110),(-57,111),(-23,111),(0,110),(10,108),(12,105)]
                lathe(origin,(-1,.21*s,0),profile,48)
                for d in range(-76,11,9):
                    lathe(origin,(-1,.21*s,0),[(d,111),(d+2,108),(d+5,111)],48)
                lathe(origin,(-1,.21*s,0),[(-58,111),(-50,115),(-26,115),(-21,112),(-18,110)],48)
                for x,z,r,d in [(lampx,lampz,102,-100),(567,Z(542),33,16)]:
                    part(('Headlamp_' if r>50 else 'Auxiliary_')+l,'Headlights')
                    origin=face(s*x,z,d) if r>50 else grille(s*x,0,d)
                    lathe(origin,(-1,(.38 if r>50 else .21)*s,0),[(a*r,b*r) for a,b in [(-1.09,1.02),(-.14,1.04),(-.07,1.04),(.01,1.01),(.03,.96),(.02,.9),(-.04,.88),(-.02,.82),(.06,.74),(.12,.62),(.16,.49),(.19,.35),(.245,.23),(.255,.12)]],40 if r>50 else 20,True,key='lamp.rim' if r>50 else 'fog.rim')
        else:
            empty('Taillights','REAR')
            for s,l in S:
                for index in range(3):
                    part('Taillight_'+l+str(index+1),'Taillights')
                    x0=s*(491+101*index)
                    # Deep reveal, double return on the bezel and a ribbed lens.
                    profile=[(0,-89),(0,-29),(2,-21),(6,-18),(12,-18),(16,-22),
                             (17,-31),(17,-50),(20,-52),(22,-59)]
                    rows=[[face(x0+x,mid+z,d) for x,z in rr(50-q,109-q,32-q*.68,4,8,5)] for q,d in profile]
                    grid(rows,True)
                    mark('tail'+str(index+1),rows[1]+rows[1][:1])
                    mark('lens'+str(index+1),rows[6]+rows[6][:1])
                    round_cap(rows[-1],4,8,5)
                    for offset in range(-20,21,5):
                        tube([face(x0+offset,mid+h,-56) for h in range(-81,82,18)],1.7,4)
            part('Fuel_Cap','REAR')
            lathe((U(2100),0,mid),(1,0,0),[(-90,83),(-32,83),(-25,80),(-25,71),(-21,68),(-23,57)],40,True,key='fuel.cap')
            block((u-60,0,mid+89),(23,23,13),.4)
            mark('fuel.hinge',[(u-42,x,mid+89) for x in range(-20,21,10)])
            rod((u-42,-20,mid+89),(u-42,20,mid+89),8,12,4)
            part('Rear_Bumper','REAR')
            rows=[]
            ub=U(tr.raw('side_left','tail.bumper')[:,0].max())
            # Rounded sections from the plate notch to the tapered corner.
            # Each control polygon runs from the inboard top to the lower heel.
            def section_at(x):
                a=abs(x)
                angle=min(pi/2,max(0,(a-653)/110))
                end=1-cos(angle)
                run=max(0,a-653-110*pi/2)
                cut=1-smooth((a-190)/45)
                inset=7*(min(a,653)/680)**2
                center=[(-123,636),(-65,640),(-12,637),(0,627),(0,606),
                        (-12,565),(-34,528),(-81,469),(-113,443),(-136,443)]
                notch=[(-123,636),(-65,640),(-12,637),(0,627),(0,604),
                       (-6,566),(-19,561),(-43,560),(-111,560),(-155,560)]
                tip=[(-48,634),(-26,634),(-7,630),(-1,624),(0,615),
                     (-2,601),(-7,585),(-18,563),(-32,552),(-46,553)]
                poly=[lerp(lerp(c,n,cut),e,end) for c,n,e in zip(center,notch,tip)]
                row=[]
                # Relief in the lower face for the recessed towing ring.
                relief=27*(1-smooth((abs(x-463)-20)/46))
                def surface(j,h):
                    # Drop the upper roll below the bezels, keeping the plate
                    # notch and the outer return at their traced heights.
                    h-=55*smooth((a-242)/180)*(1-smooth((a-760)/120))*sat((h-443)/197)
                    if a<=653:
                        return ub+j-inset-relief*(1-smooth((h-518)/59)),x,h
                    # Sweep the section about the quarter. Its lower edge
                    # follows the tumble of the body below the tail lamps.
                    radius=159+j
                    station=ub-inset-159+radius*cos(angle)-run
                    side=653+radius*sin(angle)-end*(.21*(617-h)+.58*run)
                    return station,math.copysign(side,x),h
                for i,p in enumerate(poly):
                    r=.12 if i in (4,5) else .36
                    a0=lerp(p,poly[i-1],r)
                    a1=lerp(p,poly[(i+1)%len(poly)],r)
                    for t in steps(3)[:-1]:
                        j,h=lerp(lerp(a0,p,t),lerp(p,a1,t),t)
                        row.append(surface(j,h))
                    j,h=lerp(a1,poly[(i+1)%len(poly)],.22)
                    row.append(surface(j,h))
                return row
            xs=samples([0,190,202,213,224,235,401,421,444,463,482,505,525,653,*np.linspace(660,826,25),834,842,851,860,870,880],17)
            rows=[section_at(x) for x in [-a for a in xs[:0:-1]]+xs]
            skin(rows,True)
            for key,d in [('tail.bumper',0),('rear.upper',1),('rear.lower',-1)]:
                mark(key,[max(row,key=lambda p:p[2]*d if d else p[0]) for row in rows])
            # Include the full-depth side profile before the swept return.
            full=rows[len(rows)//2+xs.index(401)]
            mark('tail.bumper',full+full[:1])
            mark('tail.bumper',rows[-4]+rows[-4][:1])
            part('Plate_Recess','REAR')
            def plate(x,z,d):
                return U(2062)+.49*(z+80)+d,x,455+z
            rows=[[plate(x,z,d) for x,z in rr(w,h,r,14,6,4)] for w,h,r,d in
                  [(228,94,37,-105),(228,94,37,-24),(223,91,34,-11),(213,88,31,-9),
                   (204,86,29,-15),(190,85,26,-31),(171,84,22,-31),(166,84,21,-21),
                   (155,77,15,-21),(150,72,12,-38)]]
            grid(rows,True)
            for i,key in [(1,'plate.recess'),(7,'plate.frame'),(9,'plate.inner')]:mark(key,rows[i]+rows[i][:1])
            fill(rows[-1])
            for x in (-89,89):
                for z in (-76,76):
                    lathe(plate(x,z,-19),(1,0,0),[(-34,10),(0,10),(3,7)],12,True,key='plate.bolt.centres')
            for s,l in S:
                part('Rear_Bumper','REAR')
                lathe((ub-42,557*s,519),(1,0,0),[(-17,22),(14,22),(16,18)],16,True,key='bumper.light')
                lathe((ub-78,557*s,583),(0,0,1),[(-15,11),(4,11),(6,8)],12,True,key='bumper.bolt.centres')
            eye=[(ub-50+23*sin(a),463+31*cos(a),488+31*sin(a)) for a in angles(24)]
            rim(eye,8)
            mark('tow.eye',eye+eye[:1])
            block((ub-42,463,529),(18,15,24))
            mark('tow.mount',[(ub-24,463,529+v) for v in (-19,0,19)])
    chin()
    diffuser()
    wing()

def chin():
    part('Splitter','FRONT')
    bow=tr.plan_nose('splitter')
    W=880
    rows=[]
    bottom=Z(tr.raw('side_left','splitter')[:,1].max())
    for t in samples([-1,-.986,-.94,-.8,0,.8,.94,.986,1],.021):
        a=abs(t)
        lead=LEAD+bow(a*813)*.82+39*a**24
        aft=U(267)-4*a**14
        rows.append([(mix(lead,aft,(p+1)/2),W*t,bottom+11+10*((1-p)/2)**6+6*a**12+z*220) for p,z in rr(1,.05,.032,12,2,3)])
    skin(rows,False,rev=True)
    # Keep the curled splitter cross section when closing the two ends.
    for idx in (0,-1):
        end=rows[idx]
        # 12 straight, 2 deep and three subdivision steps per corner.
        def cap_point(i,k):
            def point(n):return np.array(end[(n-14)%40])
            n,m=15,5
            a,b=point(i),point(2*n+m-i)
            l,r=point(-k),point(n+k)
            return np.array(lerp(a,b,k/m))+lerp(l,r,i/n)-lerp(lerp(point(0),point(n),i/n),lerp(point(-m),point(n+m),i/n),k/m)
        grid([[cap_point(i,j) for i in range(16)] for j in range(6)],rev=idx==0)
    mark('splitter',[min(row,key=lambda p:p[0]) for row in rows])
    for row in [rows[0],rows[-1],rows[len(rows)//2]]:
        mark('splitter.section',row+row[:1])
    part('Air_Dam','FRONT')
    def dam(t,f):
        a=abs(t)
        j=mix(LEAD+156+202*a**6,U(153)+230*a**6,f)+38*sin(pi*f)
        width=mix(W-17,718+135*a**6,smooth(f))
        x=t*width
        z=mix(bottom+20+6*a*a,Z(591)+118*a**10,f)
        weight=smooth((z-142)/100)*(1-smooth((abs(x)-707)/146))
        # Let the two skins cross once under the lip without coplanar faces.
        return mix(j,chin_station(x,z)+.19*(z-270),weight),x,z
    grid([[dam(t,f) for t in samples([-1,-.87,0,.87,1],.0125)] for f in steps(24)],rev=True)
    for s,l in S:
        # Run the side plate up to the same section as the arch lip.
        seam=sidepoint(U(275.17),s,Z(541))
        side=[]
        for f in steps(24):
            row=[]
            for t in steps(6):
                foot=lerp(dam(s,0),(U(264),s*857,bottom+25),t)
                top=lerp(dam(s,1),seam,2*t) if t<=.5 else lerp(seam,(U(294),s*887,Z(540)),2*t-1)
                offset=np.subtract(dam(s,f),lerp(dam(s,0),dam(s,1),f))
                row.append(tuple(lerp(foot,top,f)+(1-t)*offset))
            side.append(row)
        grid(side,rev=s<0)
        mark('splitter.side',[r[-1] for r in side]+side[-1][::-1])
        mark('splitter.side',[dam(s,f) for f in steps(24)])
        mark('splitter.side',[dam(s*t,1) for t in steps(31)])
        bolts=[]
        for i,k in [(6,2),(9,4)]:
            p=side[round(i*2.4)][k]
            lathe(p,(0,s,0),[(-8,10),(3,10),(5,6)],12,True)
            facebolt=dam(.967*s,i/10)
            lathe(facebolt,(-1,.28*s,0),[(-6,9),(3,9),(5,5)],12,True)
            bolts.append(p)
        mark('splitter.rivet.centres',bolts)
        def damcap(t,f):
            j,x,z=dam(s*t,1)
            return j+f*86,x*(1-.15*f),z+f*35
        grid([[damcap(t,f) for t in steps(31)] for f in steps(4)])
    part('Splitter_Stays','FRONT')
    for s,l in S:
        # Seat the foot on the curved splitter at the actual stay station.
        v=413/W
        front=LEAD+bow(v*813)*.82+39*v**24
        q=(U(73)-front)/(U(267)-4*v**14-front)
        surface=bottom+22+10*(1-q)**6+6*v**12
        a=(U(73),s*413,surface+21);b=(U(132),s*392,Z(537))
        lathe(b,(-1,0,0),[(-43,28),(1,28),(5,23)],16,True)
        line('stay.outer',[lerp(a,b,t) for t in steps(9)],10,12)
        mark('stay.outer',[(j-9,x,h+5) for j,x,h in [lerp(a,b,t) for t in steps(9)]])
        mark('stay.inner',[(j+9,x,z-5) for j,x,z in [lerp(a,b,t) for t in steps(9)]])
        mark('stay.foot',[(a[0]+20*r,a[1]+12,a[2]+20*q) for r,q in oval(12)])
        for p in [a,b]:lathe(p,(0,1,0),[(-19,15),(-12,20),(12,20),(19,15)],12,True,key='stay.foot' if p==a else 'stay.mount')
        block((a[0],s*413,a[2]-14),(25,25,8))

def diffuser():
    # Depth and kick angle of the rear edges from the side trace.
    face=tr.raw('rear','diffuser.box.a')
    w0,w1=sorted((768-face[:,0].min(),768-face[:,0].max()))
    w0*=1.37;w1*=1.37
    j1,z1=lift(tr.path('diffuser',(2060,538),(2027,597)))[[0,-1]].T
    for s,l in S:
        part('Diffuser_'+l,'REAR')
        for i,x in enumerate([w0,w0+.52*(w1-w0),w1]):
            rows=[]
            for t in steps(14):
                def fin(b,v):
                    k=(v+1)/2
                    end=mix(j1[1],j1[0],k)-15*i
                    base=Z(606)+20*t
                    return mix(U(1912),end,t),s*x+b,mix(base,z1[0]+6*t,k)
                rows.append([fin(b,v/78) for b,v in rr(10,78,7,2,6,2)])
            skin(rows)
            round_cap(rows[0],2,6,2,True)
            round_cap(rows[-1],2,6,2)
            mark('diffuser.fin'+str(i+1),rows[-1]+rows[-1][:1])
            mark('diffuser.fin',rows[-1]+rows[-1][:1])
            mark('diffuser',rows[-1]+rows[-1][:1])
            for k in [0,len(rows[0])//2]:
                mark('diffuser.fin'+str(i+1),[r[k] for r in rows])
                mark('diffuser',[r[k] for r in rows])
        def tunnel(t,f):
            return mix(U(1912),j1[0]-30*f,t),s*mix(w0,w1,f),z1[0]+6*t-4*(2*f-1)**8
        rows=[[tunnel(t,f) for f in steps(16)] for t in steps(12)]
        grid(rows,rev=s>0)
        roof=[[(j,x,z+24) for j,x,z in row] for row in rows]
        grid(roof,rev=s<0)
        for idx in [0,-1]:
            grid([rows[idx],roof[idx]])
            grid([[r[idx] for r in rows],[r[idx] for r in roof]])
        line('diffuser',[tunnel(1,f) for f in steps(16)],10,12)
        mark('diffuser',[r[0] for r in rows])
        for r in [rows[0],rows[-1]]:mark('diffuser',r)
        # Recess the tunnel floor above the three rounded lower edges.
        grid([[(U(1912),s*mix(w0,w1,f),258+(z1[0]-258)*g) for f in steps(16)] for g in steps(8)],rev=s<0)
        grid([[(mix(U(1912),j1[1]-30*f,t),s*mix(w0,w1,f),258+4*t) for f in steps(16)] for t in steps(12)],rev=s>0)
        mark('diffuser',[(U(1912),s*w1,z) for z in np.linspace(Z(606),z1[0],9)])

def wing():
    part('Spoiler','REAR')
    blade=tr.raw('top','wing.blade')
    chord=np.ptp(blade[:,0])*P
    w=(np.median(blade[blade[:,1]>680,1])-np.median(blade[blade[:,1]<100,1]))*P/2
    we=(top('wing.end.near')[:,1].max()-top('wing.end.far')[:,1].min())*P/2
    plate=rail('wing.end',64)[:-1]
    plate[:,0]+=TRAIL-plate[:,0].max()
    aft=TRAIL-(1886-1849)*P
    rows=[]
    for x in samples([-w-26,0,w+26],28):
        rows.append([(aft+chord*(a-1)/2,x,Z(153)+35*b*(1-.42*a)+18*a+5*a*a) for a,b in oval(48,.79)])
    skin(rows,True,rev=True)
    mark('wing.blade',[r[24] for r in rows]+[r[0] for r in rows[::-1]]+[rows[0][24]])
    mark('wing.trailing',[r[0] for r in rows])
    mark('wing.lip',[r[12] for r in rows])
    mark('wing.blade.front',[r[18] for r in rows])
    mark('wing.blade.back',[r[6] for r in rows])
    for s,l in S:
        part('Endplate_'+l,'REAR')
        rows=[]
        for d,f in [(0,.92),(3,.98),(8,1),(21,1),(25,.98),(27,.92)]:
            row=[]
            for j,z in plate:
                j,z=lerp(plate.mean(0),(j,z),f)
                row.append((j,s*(w+11+d+(we-w-38)*sat((j-TRAIL+373)/306)),z))
            rows.append(row)
        skin(rows,True,rev=s>0)
        mark('wing.end',rows[3]+rows[3][:1])
        bolts=lift(tr.raw('side_left','wing.bolt.centres'))
        mark('wing.bolt.centres',[(j,s*we,z) for j,z in bolts[:3]]+[(j,s*430,z) for j,z in bolts[3:]])
        for j,z in bolts[:3]:
            lathe((j,s*(w+38+(we-w-38)*sat((j-TRAIL+373)/306)),z),(0,s,0),[(-6,11),(4,11),(6,6)],12,True)
        part('Wing_Mount_'+l,'REAR')
        x=s*(393-tr.plan['ellipse_guides']['wing.bolt.a']['center'][1])*P
        def foot(j):return cap(j,x)+10
        base=rail('wing.base',32)[:-1]
        rows=[[(j,x+d,max(z,foot(j)-20)) for j,z in base] for d in [-34,-28,0,28,34]]
        grid(rows,True)
        # The mounting pad is long and thin. Span it across the short
        # dimension, using the two rounded ends as boundary rails.
        for end,reverse in [(rows[0],True),(rows[-1],False)]:
            def pad(i,k):
                def pt(n):return np.array(end[(2+n)%32])
                t=i/14;v=k/2
                return (np.array(lerp(pt(i),pt(30-i),v))+
                        (1-t)*(pt(-k)-lerp(pt(0),pt(-2),v))+
                        t*(pt(14+k)-lerp(pt(14),pt(16),v)))
            grid([[pad(i,k) for i in range(15)] for k in range(3)],rev=reverse)
        mark('wing.base',rows[0]+rows[0][:1])
        for j,z in bolts[3:]:
            lathe((j,x,foot(j)),(0,0,1),[(-17,21),(8,21),(13,15),(15,9)],16,True,key='wing.bolt')
            lathe((j,x,z),(0,s,0),[(-37,13),(36,13),(39,8)],16,True)
        # The two cut-outs share a cross member. Their border loops run
        # clockwise around each opening, including the pivot saddle.
        def pierced(corners,cut,key,upper):
            n=10
            border=[]
            for a,b in zip(corners,corners[1:]+corners[:1]):
                border.extend(lerp(a,b,t) for t in steps(n)[:-1])
            border=lift(np.array(border))
            centre=cut.mean(0)
            def theta(q):
                return np.arctan2(q[:,1]-centre[1],q[:,0]-centre[0])
            inner=np.stack([np.interp(theta(border),theta(cut),v,period=2*pi) for v in cut.T],1)
            rows=[]
            for t,d in [(0,-18),(.30,-18),(.72,-18),(.95,-18),(1,-13),(1,13),(.95,18),(.72,18),(.30,18),(0,18)]:
                rows.append([(j,x+d,z) for j,z in lerp(border,inner,t)])
            grid(rows,True)
            shared=2 if upper else 0
            for i in range(4):
                if i==shared:continue
                ids=[k%40 for k in range(i*n,i*n+n+1)]
                grid([[r[k] for k in ids] for r in (rows[-1],rows[0])])
                mark('wing.support',[rows[0][k] for k in ids])
            mark(key,rows[4]+rows[4][:1])
        p=(1980,210);q=(2020,210)
        pierced([p,q,(2008,270),(1942,262)],rail('wing.support.hole',48)[:-1],'wing.support.hole',False)
        inside=tr.path('wing.support.upper')
        inside=np.vstack((inside,[[2016,181],[2008,180]],inside[:1]))
        pierced([(1992,169),(2031,174),q,p],lift(inside),'wing.support.upper',True)
        for j in [U(1994),U(2020)]:
            lathe((j,x,1210),(0,s,0),[(-24,22),(24,22),(28,13)],16,True,key='wing.pivot')

def details():
    for s,l in S:
        part('Door_Trim_'+l)
        # Rounded pull with a solid, short return over each post.
        rows=[]
        q=tr.raw('side_left','handle')
        front,back=U(min(q[:,0])),U(max(q[:,0]))
        for t in steps(22):
            a=sin(pi*t)**.27 if 0<t<1 else .25
            rows.append([(mix(front,back,t),s*(833+15*sin(pi*t)+13*a*r),Z(305)+12*a*d) for r,d in oval(16,.72)])
        skin(rows,True)
        mark('handle',[r[4] for r in rows]+[r[12] for r in rows[::-1]])
        for j in [U(1315),U(1370)]:
            lathe((j,805*s,Z(306)),(0,s,0),[(0,16),(21,16),(37,14)],16,True,key='handle')
        lathe((U(1367),810*s,Z(334)),(0,s,0),[(0,13),(11,13),(16,10)],16,True,key='handle.lock')
        part('Rocker_'+l)
        jend,hend=rail('rear.arch.outer',56)[0]
        rows=[]
        for j in samples([U(725),jend],32):
            t=smooth((j-U(1370))/(jend-U(1370)))
            h=mix(low(j),hend,t)
            y=flank(jend,hend)
            section=[(730,-46),(765,-40),(776,-29),(780,-19),(767,-6),(741,2)]
            rows.append([(j,s*mix(x,mix(y,730,v)+d,t),h+mix(z,-46*v,t))
                         for (x,z),v,d in zip(section,[1,.87,.67,.42,.17,0],[0,14,25,29,17,0])])
        grid(rows,rev=s<0)
        mark('rocker',[r[-1] for r in rows])
        part('Side_Exhaust_'+l,'EXHAUST')
        po=[]
        for key in ('exhaust.inlet','exhaust.outlet'):
            x,y=tr.side['ellipse_guides'][key]['center']
            u,z=U(x),Z(y)
            w=(tr.plan['ellipse_guides'][key]['center'][1]-(tr.yb+tr.yt)/2)*P
            # Carry the bell just beyond the mouth centre to the rolled edge.
            lead=-6 if key.endswith('inlet') else 12
            po.append((u+lead,s*w,z-.45))
        a,b=po
        w=(np.median(top('exhaust.bottom')[:,1])+np.median(top('exhaust.top')[:,1])-tr.yt-tr.yb)*P/2
        def station(j):
            return j,s*w,mix(a[2],b[2],(j-a[0])/(b[0]-a[0]))
        # Sweep concentric sections along a 200 mm circular elbow.
        bend=b[0]-200
        radius_arc=200/math.radians(35)
        def section_at(i,d,r):
            if i:
                angle=(200-d)/radius_arc
                j=bend+radius_arc*sin(angle)
                y=w+radius_arc*(1-cos(angle))
                return [(j-r*co*sin(angle),s*(y+r*co*cos(angle)),station(j)[2]+r*si)
                        for co,si in oval(40)]
            sign=1-2*i
            j,y,h=po[i]
            f=1-smooth(d/144)
            angle=f*(.62 if i==0 else .94)
            center=mix(w,s*y,f)
            return [(j+sign*(d+r*co*sin(angle)),s*(center+r*co*cos(angle)),station(j+sign*d)[2]+r*si)
                    for co,si in oval(40)]
        middle=[mix(a[0]+144,bend,t) for t in steps(36)]
        path=[(j,s*w,station(j)[2]) for j in middle]
        for r in (69,59):
            grid([[(j,s*(w+r*co),h+r*si) for co,si in oval(40)] for j,_,h in path],True,rev=(s<0)^(r==59))
        for i in range(2):
            part(('Pipe_Front_' if i==0 else 'Pipe_Rear_')+l,'EXHAUST')
            key='exhaust.outlet' if i else 'exhaust.inlet'
            radius=72+7*i
            sections=[(144,69),(120,69),(96,69),(72,70),(48,radius-4 if i else 70),(25,radius-1),(9,radius),
                      (4,radius),(1,radius-1),(0,radius-4),(1,radius-8),(5,radius-10),
                      (12,radius-10),(25,radius-11),(48,radius-14 if i else 60),(72,60),(96,59),(120,59),(144,59)]
            if i:
                sections=[(200,69),(180,69),(162,69)]+sections+[(162,59),(180,59),(200,59)]
            rows=[section_at(i,d,r) for d,r in sections]
            grid(rows,True,rev=(s>0)^(i==1))
            if i:rows=rows[3:-3]
            mark(key,rows[8]+rows[8][:1])
            mark(key+'.inner',rows[11]+rows[11][:1])
            for idx,k in [(10,'exhaust.top'),(30,'exhaust.bottom')]:
                mark(k,[row[idx] for row in rows[:10]])
                mark(k+'.plan',[row[(idx+10)%40] for row in rows[:10]])
        for d,key in [(69,'exhaust.top'),(-69,'exhaust.bottom')]:
            mark(key+'.plan',[(j,x-s*d,z) for j,x,z in path])
            mark(key,[(j,x,z+d) for j,x,z in path])
        part('Side_Exhaust_'+l,'EXHAUST')
        for i in (1,2):
            key='exhaust.collar'+str(i)
            p=tr.path(key)
            j=U((p[:,0].min()+p[:,0].max())/2)
            j=min(j,bend-18)
            for d in [-15,15]:
                mark(key,[(j+d,s*w+73*r,station(j)[2]+73*q) for r,q in oval(32)])
            lathe(station(j),(1,0,0),[(-17,68),(-15,73),(-11,77),(12,77),(16,74),(17,68)],32,key=key)
            rod((j,s*(w-65),station(j)[2]),(j,s*753,low(j)-13),17,12,5)
            block((j,s*759,low(j)-15),(22,18,19))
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

build()
