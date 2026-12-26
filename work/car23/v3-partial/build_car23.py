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

# Measured at the hubs of side_left (512, 1676.5) on a 2110 px silhouette.
F,R=-1313.5,1313.5
LEAD,TRAIL=-2407.5,2352.5
H=1428/1320
axles=[(F,'F',808,394,360,312),(R,'R',788,398,400,348)]
for u,c,x,z,w,rw in axles:
    for s,l in S:
        empty('Wheel_'+c+l,'WHEELS',(s*x/1000,-u/1000,z/1000))
U0,U1=-2248,2272
def width(u):
    return curve(u,[(U0,832),(-1960,842),(F,831),(-775,819),(0,811),(640,815),(1120,830),(R,835),(1830,832),(2070,824),(U1,807)])
def high(u):
    return curve(u,[(U0,715),(-2239,733),(-2211,767),(-2160,781),(-2070,817),(-1930,854),(-1760,879),(-1520,898),(-1120,913),(-657,927),(-410,919),(0,912),(615,917),(920,954),(1180,974),(1390,972),(1750,947),(2060,909),(2150,892),(2210,856),(2252,823),(U1,790)])
def low(u):
    return (238+18*smooth((u+600)/1550)+14*smooth((-u-1730)/200)
        +90*exp(-((u+1850)/117)**2)+28*exp(-((u-1827)/170)**2)
        +122*smooth((u-1825)/447))
def edge(u):return high(u)-63-21*smooth((u-1910)/362)+39*smooth((u-528)/330)*(1-smooth((u-941)/475))
def waist(u):return min(edge(u)-72,715+17*smooth((u+1520)/2750)-34*smooth((-u-1690)/450))
def flank(u,z):
    t=sat((z-low(u))/(edge(u)-low(u)))
    return width(u)-(88+54*smooth((-u-1820)/380))*(1-t)**4+10*sin(t*pi)-6*t+5*exp(-((z-waist(u))/19)**2)
def sweep(u,x):
    a=abs(x)/830
    return u+(59*a*a+149*a**7)*smooth((-u-1830)/418)-(32*a*a+93*a**6)*smooth((u-1880)/392)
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
    return (-556+41*sat((z-300)/435)+50*smooth((z-715)/192)) if front else (626+64*sat((z-260)/460)-36*smooth((z-730)/180))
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
            def arch(i,dr,z=z):
                a=min(4*M,max(i,0))*pi/(4*M)
                drop=max(-i,i-4*M,0)/L
                foot= (350 if u<0 else 293) if i<0 else (242 if u<0 else 276)
                z=z/H
                r=z+5+dr*.93
                j=u-(r+39+20*drop**2)*cos(a)
                j-=(1-sin(a))*(1+cos(a))*(23 if u<0 else 12)
                h=z+(r-(30 if u<0 else 21)*dr/87)*sin(a)-(z-foot)*drop+14*(dr/87)*drop**2
                return j,h
            rows=[]
            for i in range(-L,4*M+L+1):
                row=[]
                for d,y in [(0,897),(0,929),(3,938),(9,944),(21,945),(36,938),(53,921),(68,892),(81,857),(87,None)]:
                    j,h=arch(i,d)
                    x=flank(j,h)
                    if y is not None:x=mix(x,y+16*sin(pi*sat((h-280)/536))-15*smooth((h-614)/170),.12+.88*smooth((h-167)/330))
                    row.append((j,s*x,h))
                rows.append(row)
            grid(rows,rev=s<0)
            grid([[(j,s*mix(abs(x),569,t),h) for t in steps(9)] for j,x,h in [r[0] for r in rows]],rev=s>0)
            # Inner arch return, with a continuous lower hem behind the tyre.
            back=[(r[0][0],s*569,r[0][2]) for r in rows]
            def liner(i,p,t):
                side=-1 if i<len(back)/2 else 1
                a=abs(i-(len(back)-1)/2)/((len(back)-1)/2)
                # The ends curl up into the front apron and diffuser shields.
                h=229
                if u<0 and side<0:h+=109*smooth((a-.65)/.35)
                if u>0 and side>0:h+=52*smooth((a-.63)/.37)
                if side*u<0:h+=4*smooth((a-.83)/.17)
                j=u+(p[0]-u)*(.94+.05*a)
                return lerp(p,(j,s*(546+23*a*a),h),t)
            grid([[liner(i,p,t) for i,p in enumerate(back)] for t in steps(10)],rev=s>0)
            if u<0:start,stop=-951,-724
            else:start,stop=735,969
            def closeout(j,t):
                z=134+7*(j/950)**2
                return (j,s*(638+36*sin(pi*t)),mix(z,low(j)+60,t))
            grid([[closeout(j,t) for j in samples([start,stop],21)] for t in steps(5)])
            for j in (start,stop):
                grid([[lerp(closeout(j,t),(j,s*567,closeout(j,t)[2]),f) for f in steps(6)] for t in steps(5)])
            for j in [start,stop]:
                if abs(j)<800:continue
                grid([[lerp(closeout(j,f),closeout(j+(-1 if u<0 else 1)*32,f),t) for t in steps(3)] for f in steps(5)])
            # Rounded splash shields between the arch feet and the air dam
            # or diffuser. The bottom of each return turns into the wheel well.
            if u<0:
                path=[(-1913,580,162),(-1870,571,171),(-1780,570,182),(-1675,573,182)]
                tube([(j,s*x,h) for j,x,h in path],25,16)
                grid([[(-1887+210*t,s*(565+118*f),mix(178+21*t,low(-1887+210*t)+59,f))
                       for t in steps(10)] for f in steps(5)])
            else:
                grid([[(1610+335*t,s*(575+85*f),mix(233+19*t,324,f))
                       for t in steps(12)] for f in steps(4)])
            def upper(i):
                j,h=arch(i,87)
                top=j+(j-u)*.13+(64*smooth((u-j)/260) if u>0 else 0)
                return [lerp((j,h),(top,edge(top)),t) for t in steps(N)]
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
                    if name=='Fender_R' and count==10 and k>=L+M:
                        h=mix(mix(waist(j),a[L+M][1],(1-t)**5),edge(j),(k-L-M)/N)
                        h+=t**6*(q[1]-mix(waist(q[0]),edge(q[0]),(k-L-M)/N))
                    col.append((j,h))
                cols.append(col)
            append([col[-1][0] for col in cols])
            if name!='Fender_R' or count!=10:
                grid([[sidepoint(j,s,h) for j,h in col] for col in cols],rev=s<0)
                return
            k=L+M
            grid([[sidepoint(j,s,h) for j,h in col[:k+1]] for col in cols],rev=s<0)
            # The upper quarter-panel surrounds an actual duct. Its side rails
            # meet the door and the fender exactly, including the top seam.
            outer=[col[k] for col in cols[:-1]]+cols[-1][k:-1]+[col[-1] for col in cols[:0:-1]]+cols[0][:k:-1]
            uv=rr(1,.8,.18,8,4,2)
            uv=uv[-9:]+uv[:-9]
            def duct(a,b,f=1):
                x=a*f;y=b*f/.8
                return (805+124*x+9*y+5*x*y-15*max(0,x)**4*max(0,y)**3,829+16*x+(76+10*x)*y)
            ring=[duct(a,b) for a,b in uv]
            grid([[sidepoint(j,s,h) for j,h in [lerp(p,q,t) for p,q in zip(outer,ring)]] for t in steps(3)],True,rev=s<0)
            part('Side_Scoop_'+l)
            rows=[]
            for f,d in [(1,0),(.98,4),(.94,8),(.89,9),(.84,6),(.815,-3),(.80,-18),(.78,-39),(.76,-63),(.73,-80),(.67,-88)]:
                row=[]
                for a,b in uv:
                    j,h=duct(a,b,f)
                    row.append((j+min(d,0)*.18,s*(flank(j,h)+d*(.65+.35*a)),h))
                rows.append(row)
            grid(rows,True,rev=s<0)
            fill(rows[-1],rev=s<0)
        A=column(-500,True);B=column(690,False)
        panel('Fender_F',column(U0),cuts[F,-1],15)
        append(cuts[F,0])
        panel('Fender_F',cuts[F,1],A,10)
        panel('Door_',A,B,36)
        panel('Fender_R',B,cuts[R,-1],10)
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
    for a,b,n in [(U0,-773,'Hood'),(-773,1800,'Belt'),(1800,U1,'Trunk')]:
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
        ob.show_wire=True;ob.show_all_edges=True
        assert len(m.polygons)==len(q) and all(p.loop_total==4 for p in m.polygons)
        counts[name]=len(q)
        allv.append(v);allf.append(q+start);start+=len(v)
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
    results,counts=check_match.measure()
    report(counts,v,results)
    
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
            # Wrap a staggered transverse tread across the four channels.
            # Channel walls and grooves are modelled, no texture or decals.
            half=[(B-6,255),(B+2,264),(W-4,278),(W,295),(W,316),
                  (W-1,z-56),(W-3,z-40),(W-7,z-27),(W-12,z-18),
                  (W-20,z-10),(W-29,z-5),(W-40,z-2)]
            for y in [.54*W,.18*W]:
                half.extend([(y+19,z),(y+6,z),(y+4,z-7),(y-4,z-7),(y-6,z),(y-19,z)])
            profile=[(-a,b) for a,b in half]+[(0,z)]+half[::-1]
            rows=[]
            for y,r in profile:
                row=[]
                shift=(12*sin(pi*y/W)+14*sin(2*pi*y/W))*smooth((r-310)/54)*smooth(abs(y)/(.18*W))
                cut=smooth((abs(y)-W*.22)/32)*smooth((r-z+39)/26)
                for a in angles(48):
                    # Offset the entire tread by a constant so both rolling
                    # radius extrema land on material between grooves.
                    phase=pi/48
                    for offset,dep in [(-4,0),(-1.4,4.6),(1.4,4.6),(4,0),(z*phase,0)]:
                        t=a+phase+(offset+shift)/z
                        b=r-cut*dep
                        row.append((u+b*cos(t),s*(x+y),z+b*sin(t)))
                rows.append(row)
            grid(rows,True,True,rev=s<0)
            component('Rim')
            profile=[(-B,190.5),(-B+7,190.5),(-B+14,185),(-54,182),(-41,172),(34,172),(46,183),(B-14,184),(B-7,190.5),(B,190.5),(B,184),(B-5,179),(B-16,178),(B-20,171),(45,167),(31,162),(-42,162),(-56,173),(-B,180)]
            axis(0,0,0,profile,72,loop=True)
            component('Tyre')
            for sidewall in [-1,1]:
                rim([(u+(z-48)*cos(t),s*(x+sidewall*(W-3)),z+(z-48)*sin(t)) for t in angles(80)],2,6)
                rim([(u+273*cos(t),s*(x+sidewall*(W-5)),z+273*sin(t)) for t in angles(80)],2,6)
            component('Rim')
            # Broad flared six-spoke centres with a recessed lip.
            for t in angles(6):
                a=t+pi/2
                rows=[]
                for radius,width,d in [(55,36,61),(70,30,63),(87,25,64),(111,24,63),(137,26,60),(151,30,53),(163,35,39),(172,42,29)]:
                    rows.append([(u+radius*cos(a)-b*sin(a),s*(x+B-d+h),z+radius*sin(a)+b*cos(a)) for b,h in rr(width,16,9,4,2,3)])
                grid(rows,True,rev=s>0)
            axis(0,0,B-88,[(0,65),(8,70),(23,70),(32,65),(34,57),(34,32.5),(42,32.5),(48,28),(49,20)],36,True)
            component('Lugs')
            for a in angles(5):
                j,h=49*sin(a),49*cos(a)
                axis(j,h,B-55,[(0,14),(3,14),(5,11),(15,11),(17,9),(17,4)],12,True)
            component('Disc')
            axis(0,0,0,[(-14,146),(-11,150),(11,150),(14,146),(14,125),(14,99),(14,76),(14,30),(-14,30)],56,loop=True)
            for a in angles(18):
                axis(134*cos(a),134*sin(a),14,[(0,6),(1,5),(1,3)],8)
            component('Hub')
            axis(0,0,0,[(14,70),(24,70),(B-88,65),(B-88,30),(14,30)],32,loop=True)
            component('Caliper')
            rows=[]
            for t in steps(10):
                a=(t-.5)*1.0
                rows.append([(u+(131+r)*cos(a),s*(x+d),z+(131+r)*sin(a)) for r,d in rr(29-7*(2*t-1)**4,35,10,2,2,2)])
            skin(rows,True,rev=s<0)
            for label in ['Rim','Lugs','Hub','Caliper','Disc']:
                points=data[label+'_'+code][0]
                scale=256/190.5
                points[:]=[(u+(j-u)*scale,y,z+(k-z)*scale) for j,y,k in points]

# Longitudinal roof sections: centre station, centre height, half-span,
# station and height on the outer glass rail, then side window coordinates.
C=[(-756,cap(-756,0),692,-626,cap(-626,652),-416,700,cap(-416,700)),
   (-695,1007,673,-591,966,-363,680,948),
   (-518,1135,599,-445,1101,-224,599,1090),
   (-315,1227,514,-293,1209,-124,546,1186),
   (-222,1261,489,-218,1243,-77,526,1209),
   (-157,1286,451,-159,1262,-15,511,1219),
   (-40,1305,422,-46,1270,58,502,1224),
   (154,1317,402,173,1282,199,497,1226),
   (330,1320,399,330,1285,330,496,1227),
   (531,1316,402,516,1281,507,498,1224),
   (687,1306,416,656,1271,628,506,1214),
   (786,1290,429,764,1260,685,522,1194),
   (889,1260,454,891,1247,741,565,1111),
   (968,1234,462,975,1225,798,614,1024),
   (1057,1202,466,1061,1192,848,663,976),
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
    a=mix(t,sin(t*pi/2),b*.83)
    d=mix(t,1-cos(t*pi/2),b*.68)
    return mix(j,q,t),s*mix(w,x,a),mix(z,k,d)+sin(pi*t)*((1-b)*6+9*smooth((u-823)/270))*(1-smooth((u-1430)/360))
def cabin():
    # Central crown with two actual holes. Map rounded rings to the curved
    # section grid, spreading their corners back out to the four outer rails.
    fs=[2*t-1 for t in steps(36)]
    part('Roof')
    mid=samples([-157,330,786],30)
    grid([[roof(u,f) for f in fs] for u in mid],rev=True)
    allu=[]
    for A,B,lo,hi,width0,n in [(-756,-157,-739,-253,.961,20),(786,1790,938,1667,.913,34)]:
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
        opening=[u for u in allu if 806<=u<=1480]
        for seq in [[u for u in allu if u<=opening[0]],[u for u in allu if u>=opening[-1]]]:
            grid([[sail(u,s,t) for t in steps(12)] for u in seq],rev=s>0)
        for back in (False,True):
            j=1790 if back else -756
            end=1800 if back else -773
            row=[roof(j,f*s) for f in steps(18)[:-1]]+[sail(j,s,t) for t in steps(12)]
            grid([[lerp(p,crown(end,p[1]),t) for p in row] for t in steps(4)],rev=back==(s>0))
        part('Window_Trim')
        rail=[sail(u,s,1) for u in samples([-756,-310,210,760,1060,1130],27)]
        # Lower corners round into the belt moulding.
        rail+= [crown(j,s*700) for j in samples([-380,29,852],37)[::-1]]
        rim(rail,8)
        rod((588,s*506,1216),(627,s*700,910),19,12,10)
        # Five sloping slots with closed backs. Split the sail into bays
        # following the slot rake, then blend the borders into rounded lips.
        def solve(j,t):
            lo,hi=780,1510
            for _ in range(14):
                u=(lo+hi)/2
                if sail(u,s,t)[0]<j:lo=u
                else:hi=u
            return (lo+hi)/2
        def line(i,t):
            goal=816+58*i
            u=solve(goal+100*t,t)
            for _ in range(3):
                z=sail(u,s,t)[2]
                u=solve(goal+79*sat((1164-11*i-z)/(148-11*i)),t)
            return u
        rails=[[line(i,t) for t in steps(12)] for i in range(6)]
        for i in range(5):
            part('Roof')
            a,b=rails[i:i+2]
            outer=[(mix(a[0],b[0],t),0) for t in steps(4)[:-1]]+[(u,t) for u,t in zip(b[:-1],steps(12))]+[(mix(b[-1],a[-1],t),1) for t in steps(4)[:-1]]+[(u,t) for u,t in zip(a[:0:-1],steps(12)[::-1])]
            inner=[]
            for co,si in oval(32,.49)[-10:]+oval(32,.49)[:-10]:
                y=(si+1)/2
                goal=845+58*i+22*co+79*y
                height=mix(1164-11*i,1016,y)
                lo=0;hi=1
                for _ in range(12):
                    t=(lo+hi)/2
                    u=solve(goal,t)
                    if sail(u,s,t)[2]>height:lo=t
                    else:hi=t
                inner.append((u,t))
            grid([[sail(u,s,t) for u,t in [lerp(p,q,g) for p,q in zip(outer,inner)]] for g in steps(3)],True,rev=s<0)
            part('C_Louvres_'+l)
            center=np.mean(inner,axis=0)
            rows=[]
            for f,d in [(1,0),(.96,4),(.88,7),(.79,6),(.73,1),(.70,-10),(.67,-24),(.61,-33)]:
                row=[]
                for p in inner:
                    u,t=lerp(center,p,f)
                    j,x,z=sail(u,s,t)
                    row.append((j,x+s*.78*d,z+.626*d))
                rows.append(row)
            grid(rows,True,rev=s<0)
            fill(rows[-1],rev=s<0)
        part('Roof')
        for end,rail in [(opening[0],rails[0]),(opening[-1],rails[-1])]:
            grid([[sail(mix(end,u,f),s,t) for u,t in zip(rail,steps(12))] for f in steps(5)],rev=(s>0)==(end==opening[0]))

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
            w,h=[(k/10*.77,1-.056*(k/10)**2),(.87,.89),(.945,.66),(.985,.22),(1,0)][max(0,k-10)]
            f=math.copysign(w,a)
            u=mix(-1351,-831,t)-46*(1-h)*(1-t)**4-56*t**3*f**4
            x=(194+14*sin(t*pi)-15*t**2)*f
            z=cap(u,x)
            out.append((u,x,z+(1017-8*t-cap(u,0))*h*(1-smooth((t-.74)/.26))))
        return out
    grid([intake(t) for t in steps(23)],rev=True)
    grid([[(u+d,x*f,mix(cap(u,x),z,f)) for u,x,z in intake(0)] for d,f in [(0,1),(-5,.97),(-4,.88),(2,.82),(42,.82)]])
    for j in range(-7,8):rod((-1337,j*20,924),(-1337,j*20,993-7*(j/7)**2),2,6,2)
    for j in range(4):rod((-1337,-152,938+j*17),(-1337,152,938+j*17),2,6,7)
    part('Scoop_Ramp','FRONT')
    def ramp(t,f):
        j=-2035+648*t+38*(1-t)**4*f**4
        x=f*(176+19*t+8*sin(t*pi))
        u,x,h=crown(j,x)
        return u,x,h+smooth(t/.14)*(9+8*(1-smooth((abs(f)-.42)/.11)))*(1-smooth((abs(f)-.87)/.13))
    grid([[ramp(t,f) for f in samples([-1,-.91,-.52,-.43,0,.43,.52,.91,1],.15)] for t in steps(20)],rev=True)
    for f in [-.90,-.49,0,.49,.90]:
        tube([ramp(t,f) for t in steps(23)],3,8)
    for s,l in S:
        part('Hood_Pins','FRONT')
        u=-1954
        p=crown(u,s*468)
        lathe(p,(-.21,0,1),[(-7,35),(8,35),(12,32),(12,15),(18,10),(31,9)],20,True)
        rim([(p[0]+14*cos(t),s*468,p[2]+29+13*sin(t)) for t in angles(16)],4)
        path=[]
        for t in steps(16):
            j,x,z=crown(mix(u,U0,t),s*mix(468,446,t))
            path.append((j-17*t**4,x,z+29-19*t))
        j,x,h=path[-1]
        tube(path+[(j-4,x,h-26),(j+5,x,h-39),(j+62,x,h-41)],4,8)
        part('Wipers','FRONT')
        def wiper(t,d):
            j,x,z=roof(-735+19*t+d,s*(.18+.72*t))
            return j-29,x,z+1
        tube([wiper(t,0) for t in steps(12)],6,8)
        tube([wiper(t,16) for t in steps(12)[3:]],7,8)
        lathe(wiper(0,0),(0,0,1),[(-34,15),(2,15),(7,10)],12,True)
        part('Mirror_'+l)
        p=shoulder(-298,s,.38)
        blob(p,(51,23,10),20,8)
        rod(p,(-273,s*829,951),10,10,5)
        rows=[]
        for d,f in [(-76,.21),(-71,.44),(-58,.65),(-36,.83),(-9,.95),(18,1),(39,.99),(53,.95),(60,.87),(60,.79),(53,.78)]:
            rows.append([(-264+d,s*(842+73*f*a),956+49*f*b) for a,b in oval(24,.88)])
        skin(rows,True,rev=s<0)

def ends():
    for front,u,sign in [(True,U0,-1),(False,U1,1)]:
        group='FRONT' if front else 'REAR'
        part('Nose' if front else 'Tail_Panel',group)
        mid,h,w,bottom=(584,104,789,451) if front else (654,108,751,505)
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
                row.append((j-(17 if front else -5)*sin(t*pi)*k,x,z-4*sin(t*pi)*k))
            rows.append(row)
        depth=126 if front else 51
        rows+=[ring(w-4,h-3,46,-11),ring(w-8,h-6,43,-29),ring(w-10,h-7,41,-depth*.69),ring(w-17,h-12,38,-depth)]
        grid(rows,True,rev=front)
        grid([[face(x,mid+z,-depth-1) for x in samples([-w+10,0,w-10],34)] for z in samples([-h+5,h-5],23)],rev=front)
        for s,l in S:
            # Close lower corners with a single tangent return. The last
            # column is shared with the side panel at every elevation.
            def apron(t,f):
                z=mix(low(u),bottom,f)
                x=t*flank(u,z)
                j=face(x,z)[0]
                side=sidepoint(u,1,z)[0]
                recess=(92+15*sin(pi*f)) if front else 30
                j+=(-sign)*recess*(1-smooth((f-.65)/.35))
                j=mix(j,side,t**6)
                return j,s*x,z
            grid([[apron(t,f) for t in steps(30)] for f in steps(12)],rev=front==(s>0))
            # Curl the hem under the corner, continuing the curve onto the wing.
            def hem(v,t):
                j,x,z=v
                a=t*pi/2
                return (j-sign*(48 if front else 31)*(1-cos(a))*smooth((abs(j)-1800)/280),
                        x*(1-(.16 if front else .10)*(1-cos(a))),z-(9 if front else 37)*sin(a))
            strip=[apron(t,0) for t in steps(30)]
            strip += [sidepoint(j,s,low(j)) for j in np.linspace(u,-1834 if front else 1830,16)[1:]]
            grid([[hem(v,t) for v in strip] for t in steps(6)],rev=front==(s<0))
            # Close the underside of the hem into the intake and diffuser.
            def underside(v,t):
                j,x,z=hem(v,1)
                return (j-sign*t*37,x*(1-.17*t),z+t*38)
            grid([[underside(v,t) for v in strip] for t in steps(4)],rev=front==(s<0))

        if front:
            part('Front_Bumper','FRONT')
            half=[(-2249+48*t**2,712*t,431) for t in steps(23)]
            half+=[(-2040-161*cos(a),712+122*sin(a),431+7*sin(a)) for a in [t*pi/2 for t in steps(11)[1:]]]
            half+=[(-2040+192*t,834+9*t,438-9*t) for t in steps(8)[1:]]
            path=[(j,-x,z) for j,x,z in half[::-1][:-1]]+half
            tube(path,[41-8*smooth((j+1910)/76) for j,x,z in path],20)
            for s,l in S:blob((-1848,s*843,429),(26,33,33),20,8)
            part('Grille','FRONT')
            for W,H,z,d in [(508,90,584,7),(662,44,354,14)]:
                def grille(x,y,o):
                    if H>60:return face(x*(1+.028*y/H),z+y,o)
                    return (-2139+85*(x/660)**4-o-.21*y,x,z+y)
                grid([[grille(x,y,d+e) for x,y in rr(W+q,H+q,24+q,34,4,4)] for q,e in [(14,-70),(14,-8),(10,0),(3,0),(0,-4),(-1,-29)]],True,rev=True)
                for j in range(-int((W-8)/36),int((W-8)/36)+1):
                    tube([grille(j*36,y,d-17) for y in [-H,0,H]],1.7,5)
                for j in range(-int((H-4)/17),int((H-4)/17)+1):
                    tube([grille(x,j*17,d-16) for x in samples([-W,W],74)],1.6,5)
            for s,l in S:
                part('Intake_Uprights','FRONT')
                grid([[(-2138+a-21*t,s*155+b,289+t*113) for a,b in rr(38,31,14,4,4,3)] for t in steps(6)],True)
            empty('Headlights','FRONT')
            for s,l in S:
                part('Bucket_'+l,'Headlights')
                origin=face(s*663,584,-53)
                profile=[(-81,104),(-78,118),(-57,119),(-23,117),(0,115),(14,111),(15,108)]
                lathe(origin,(-1,-.32*s,0),profile,48)
                # Closely ribbed inset surrounds the dome.
                for d in range(-55,11,9):
                    lathe(origin,(-1,-.32*s,0),[(d,114),(d+2,110),(d+5,114)],48)
            for s,l in S:
                for x,z,r,d in [(663,584,101,-53),(578,354,33,25)]:
                    part(('Headlamp_' if r>50 else 'Auxiliary_')+l,'Headlights')
                    origin=face(s*x,z,d) if r>50 else grille(s*x,0,d)
                    lathe(origin,(-1,-.32*s,0),[(a*r,b*r) for a,b in [(-1.09,1.02),(-.14,1.04),(-.07,1.04),(.01,1.01),(.03,.96),(.02,.9),(-.04,.88),(-.02,.82),(.06,.74),(.12,.62),(.16,.49),(.19,.35),(.245,.23),(.255,.12)]],40 if r>50 else 20,True)

        else:
            empty('Taillights','REAR')
            for s,l in S:
                for index in range(3):
                    part('Taillight_'+l+str(index+1),'Taillights')
                    x0=s*(488+index*99)
                    rows=[[face(x0+x,mid+z,d) for x,z in rr(48-q,101-q,27-q*.5,4,8,4)] for q,d in [(0,-55),(0,-16),(3,-8),(10,-7),(14,-12),(14,-28),(20,-27),(21,-38)]]
                    grid(rows,True)
                    fill(rows[-1])
                    for offset in range(-20,21,5):
                        tube([face(x0+offset,mid+h,-35) for h in range(-73,74,18)],1.7,4)
            part('Fuel_Cap','REAR')
            lathe((u,0,mid),(1,0,0),[(-60,83),(-32,83),(-25,80),(-25,71),(-21,68),(-23,57)],40,True)
            block((u-31,0,mid+89),(23,23,13),.4)
            rod((u-16,-20,mid+89),(u-16,20,mid+89),8,12,4)
            part('Rear_Bumper','REAR')
            rows=[]
            # Vary section height above the number plate and wrap the tips
            # into the haunches. Lower return leaves the centre of the diffuser open.
            for t in samples([-1,-.98,-.94,-.86,-.32,-.24,0,.24,.32,.86,.94,.98,1],.023):
                a=abs(t)
                x=827*t
                cut=1-smooth((abs(x)-191)/53)
                r=1-.20*smooth((a-.91)/.09)
                j=2266-40*a*a-59*a**8-89*a**26
                row=[]
                for v,h in rr(65,73,39,4,6,4):
                    row.append((j+v*(1-.85*a**15),x+.61*t**15*v-21*t**17,491+65*a**11+r*(h*(1-.69*cut)+50*cut)))
                rows.append(row)
            # Roll the open section around each raised tip before capping.
            for idx,sgn in [(0,-1),(-1,1)]:
                P=np.array(rows[idx]);C=P.mean(0)
                more=[C+(P-C)*r+[-d,sgn*d*.10,d*.09] for d,r in [(8,.96),(15,.82),(20,.58),(22,.25)]]
                if idx==0:rows=more[::-1]+rows
                else:rows+=more
            skin([list(r) for r in rows],True,rev=False)
            part('Plate_Recess','REAR')
            rows=[[(u+d-36*smooth((-z-57)/62),x,395+z) for x,z in rr(230-q,121-q,38-q*.47,14,6,3)] for q,d in [(0,-118),(0,-35),(7,3),(15,8),(23,2),(32,-18),(55,-18),(61,-8),(68,-8),(73,-23)]]
            grid(rows,True)
            fill(rows[-1])
            for s,l in S:
                part('Rear_Bumper','REAR')
                lathe((2301,557*s,448),(1,0,0),[(-17,22),(14,22),(16,18)],16,True)
            rim([(2323,463+35*cos(a),411+35*sin(a)) for a in angles(24)],8)
            block((2305,463,446),(24,15,27))

    part('Splitter','FRONT')
    # Rolled chin below the three intake bays.
    rows=[]
    for t in samples([-1,-.93,-.79,0,.79,.93,1],.035):
        v=abs(t)
        rows.append([(-2111+186*v**4+a*(1-.68*v**8),t*(723+45*v**4),269+141*v**8+b*(1-.15*v**6)) for a,b in rr(67,33,30,5,1,3)])
    skin(rows,True,rev=True)
    rows=[]
    for t in samples([-1,-.986,-.94,-.8,0,.8,.94,.986,1],.029):
        a=abs(t)
        lead=LEAD+103*a*a+155*a**6+163*(1-sqrt(max(0,1-a**10)))
        aft=-1884+15*a*a-22*a**18
        rows.append([(mix(lead,aft,(p+1)/2),875*t,(95*1320/1428+11)+17*(1-(p+1)/2)**4+11*a**12+z*220) for p,z in rr(1,.05,.032,12,2,3)])
    skin(rows,True,rev=True)
    def dam(t,f):
        a=abs(t)
        j=mix(-2252+319*a**5,-2124+244*a**6,f)+27*sin(pi*f)
        return j,t*mix(864,681+143*a**7,f),108+14*a**12+f*(150+118*a**7)
    grid([[dam(t,f) for t in samples([-1,-.87,0,.87,1],.033)] for f in steps(10)],rev=True)
    for s,l in S:
        grid([[lerp(dam(s,f),(-1886+55*f,s*(865-38*f),124+238*f),t) for t in steps(4)] for f in steps(10)],rev=s<0)
    # Swept dam lip at the top of the upturned splitter.
    for s,l in S:
        def damcap(t,f):
            j,x,z=dam(s*t,1)
            return j+f*108,x*(1-.16*f),z+f*25
        grid([[damcap(t,f) for t in steps(31)] for f in steps(4)])
    part('Splitter_Stays','FRONT')
    for s,l in S:
        a=(-2321,s*413,130);b=(-2158,s*392,342)
        lathe(b,(-1,0,0),[(-43,28),(1,28),(5,23)],16,True)
        rod(a,b,9,12,9)
        for p in [a,b]:
            lathe(p,(0,1,0),[(-19,15),(-12,20),(12,20),(19,15)],12,True)
        block((-2321,s*413,116),(25,25,8))

    # Two independent tunnels. Each roof rolls down at its outer lips.
    for s,l in S:
        part('Diffuser_'+l,'REAR')
        for index,x in enumerate([258,453,648]):
            rows=[]
            for t in steps(14):
                j=mix(1816,2154-26*index,t)
                rows.append([(j+v*.48,s*x+b,281+12*t+v*.97) for b,v in rr(10,73,7,2,6,2)])
            skin(rows,True)
        def tunnel(t,f):
            return (mix(1816,2189-52*f,t),s*(258+390*f),341+18*t*t-8*(2*f-1)**8)
        grid([[tunnel(t,f) for f in steps(14)] for t in steps(12)],rev=s>0)
        tube([tunnel(1,f) for f in steps(14)],9,10)
        for f in [0,.5,1]:
            j,x,z=tunnel(1,f)
            rod((j,x,z),(j-70,x,218),9,10,6)
        # Forward face of the recess, visible between the blades.
        grid([[(1816+15*g,s*(258+390*f),216+124*g) for f in steps(44)] for g in steps(13)],rev=s<0)
    part('Spoiler','REAR')
    # The airfoil shortens towards the tips, where the endplates take over.
    rows=[]
    for x in samples([-797,0,797],29):
        t=(x/797)**4
        rows.append([(2108+6*t+(118-6*t)*a,x,1149+36*b*(1-.33*a)+19*a+5*a*a-4*t) for a,b in oval(48,.79)])
    skin(rows,True,rev=True)
    for s,l in S:
        part('Endplate_'+l,'REAR')
        rows=[]
        for d,f in [(781,.90),(782,.97),(790,1),(804,1),(810,.98),(811,.89)]:
            rows.append([(TRAIL-192+j*f,s*d,1161+z*f*(1+.27*j/192)+9*j/192) for j,z in rr(192,91,53,8,4,5)])
        skin(rows,True,rev=s>0)
        for j,z in [(-120,0),(115,52),(100,-51)]:
            lathe((2160+j,s*811,1161+z),(0,s,0),[(0,11),(5,11),(7,6)],12,True)
        part('Wing_Mount_'+l,'REAR')
        x=432*s
        def foot(j):return cap(j,x)+11
        grid([[(j,x+p,foot(j)+q) for p,q in rr(37,17,11,4,2,3)] for j in samples([1791,2093],24)],True)
        for j in [1814,2069]:
            lathe((j,x,foot(j)),(0,0,1),[(0,17),(19,17),(23,11)],16,True)
        for a,b,d in [(1866,2014,-12),(2052,2117,-24)]:
            path=[]
            for t in steps(12):
                j=mix(a,b,t)+d*sin(pi*t)
                h=mix(foot(a)+13,1122,t)
                path.append((j,x,h))
            grid([[(j+p,x+q,h) for p,q in rr(16+12*(2*t-1)**4,14,8,3,3,2)] for (j,x,h),t in zip(path,steps(12))],True)
            for o in [path[0],path[-1]]:
                lathe(o,(0,s,0),[(-21,23),(20,23),(24,20),(24,11),(29,11)],16,True)
        tube([(mix(1935,2088,t),x,mix(1059,1068,t)+6*sin(pi*t)) for t in steps(9)],14,12)
        rod((1999,x,1118),(2113,x,1122),16,12,7)

def details():
    for s,l in S:
        part('Door_Trim_'+l)
        block((554,s*837,839),(83,15,11),.55)
        for j in [492,617]:
            lathe((j,811*s,839),(0,s,0),[(0,21),(21,20),(37,15)],16,True)
        lathe((613,811*s,783),(0,s,0),[(0,12),(11,12),(14,7)],12,True)
        part('Rocker_'+l)
        grid([[(j,s*x,z+j*.009+23*smooth((abs(j)-761)/68)) for x,z in [(733,218),(776,227),(787,241),(789,250),(780,260),(754,267)]] for j in samples([-837,827],38)],rev=s<0)
        part('Side_Exhaust_'+l,'EXHAUST')
        path=[(-763,868),(-733,849),(-702,841)]+[(j,841) for j in samples([-660,662],43)]+[(716,845),(762,861),(817,908)]
        path=[(j,x*s,185+j*.009) for j,x in path]
        tube(path,64,32)
        tube(path[::-1],55,32)
        for a,b in [(path[0],path[1]),(path[-1],path[-2])]:
            part(('Pipe_Front_' if a[0]<0 else 'Pipe_Rear_')+l,'EXHAUST')
            lathe(a,Vector(a)-Vector(b),[(-12,66),(-2,66),(1,64),(1,59),(-8,55),(-13,55)],32)
        part('Side_Exhaust_'+l,'EXHAUST')
        for u in [-601,614]:
            lathe((u,s*841,185+u*.009),(1,0,0),[(-13,63),(-12,70),(-8,72),(9,72),(13,69),(13,63)],32)
            rod((u,s*841,210),(u,s*754,240),15,10,4)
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

def report(counts,v,results):
    assert np.allclose(np.ptp(v,axis=0),[1976,4760,1428],atol=.05)
    assert abs(v[:,2].min())<.01
    assert 100000<=sum(counts.values())<=180000
    for u,c,x,z,w,rw in axles:
        for side,l in S:
            assert np.allclose(np.array(objects['Wheel_'+c+l].location)*1000,[side*x,-u,z],atol=.01)
            assert np.allclose(np.ptp(data['Tyre_'+c+l][0],axis=0),[2*z,w,2*z],atol=.01)
    clearance=min(np.min(np.array(pts)[:,2])*H for pts,_,parent in data.values() if not parent.startswith('Wheel_'))
    print("Verified ground clearance",round(clearance,2),"mm")
    assert abs(clearance-95)<.05
    write_report(results,counts,v,clearance)


