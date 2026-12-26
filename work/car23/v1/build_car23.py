"""Run with Blender 4.5 in background factory mode. Optional -- rough.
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
rough='rough' in sys.argv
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
F=-1371.5;R=1371.5
axles=[(F,'F',800,340,275,254),(R,'R',790,350,305,279)]
for u,c,x,z,w,rw in axles:
    for s,l in S:
        empty('Wheel_'+c+l,'WHEELS',(s*x/1000,-u/1000,z/1000))
def width(u):
    return curve(u,[(-2090,790),(-1980,831),(F,854),(-790,838),(-200,829),(610,835),(1120,850),(R,855),(1900,840),(2210,820),(2390,776)])
def high(u):
    return curve(u,[(-2090,703),(-2030,785),(-1890,854),(-1620,903),(-1120,929),(-610,923),(90,915),(640,919),(960,966),(1250,977),(1570,965),(2050,927),(2325,890),(2390,851)])
def low(u):return 215+31*smooth((-u-1800)/280)+92*smooth((u-1850)/550)+51*smooth((u-2230)/160)
def edge(u):return high(u)-125+109*smooth((-u-1790)/300)+43*smooth((u-1990)/400)
def flank(u,z):
    t=sat((z-low(u))/(edge(u)-low(u)))
    return width(u)-97*(1-t)**4+14*sin(t*pi)-6*t+9*exp(-((z-717)/23)**2)
def side(u,s,t):
    z=mix(low(u),edge(u),t)
    return (sweep(u,flank(u,z)),s*flank(u,z),z)
def sweep(u,x):
    return u+(148*smooth((-u-1907)/183)-114*smooth((u-2110)/280))*(abs(x)/845)**4
def cap(u,x):
    a=abs(x); y=sat((a-610)/(width(u)-616))
    return high(u)+15*(1-(a/610)**2) if a<610 else high(u)+4*sin(y*pi)-5*y
def crown(u,x):return sweep(u,x),x,cap(u,x)
T=[0,.04,.1,.18,.27,.36,.45,.54,.63,.72,.79,.83,.85,.88,.93,1] if not rough else [0,.2,.4,.6,.8,1]
D=70 if rough else 36
U0=-2090;U1=2390
def body():
    for s,l in S:
        us=[U0]
        for u,c,_,z,*rest in axles:
            part('Fender_'+c+l)
            A=u-535;B=u+535
            us+=samples([us[-1],A],D)[1:]
            cross=samples([A,u,B],D)
            us+=cross[1:]
            ends=[side(A,s,t) for t in T[:-1]]+[side(v,s,1) for v in cross]+[side(B,s,t) for t in T[::-1][1:]]
            # Radial topology at the lip relaxes to straight rows at the shoulder.
            rows=[]
            for v,b,h in ends:
                a=atan2(h-z,v-u)
                if a< -pi/2:a+=2*pi
                taper=smooth((h-low(v))/170)
                outer=abs(b)
                row=[]
                for dr,x in [(0,856+66*taper),(1,902+62*taper),(6,904+66*taper),(18,905+63*taper),(42,895+48*taper),(65,880+30*taper),(77,870+9*taper),(81,867)]:
                    r=z+35+dr
                    j=u+r*cos(a);k=z+r*sin(a)
                    y=flank(j,k)
                    row.append((j,s*mix(y,x,sat((82-dr)/13)),k))
                for t in steps(3 if rough else 7)[1:]:
                    j,_,k=lerp(row[7],(v,b,h),t)
                    row.append((j,s*flank(j,k),k))
                rows.append(row)
            grid(rows,rev=s<0)
            if not rough:
                # Inner lip and wheelhouse return, kept clear of the tyre tread.
                grid([[(j,s*mix(abs(x),616,t),h) for t in steps(7)] for j,x,h in [r[0] for r in rows]],rev=s>0)
                part('Rivets_'+c+l)
                for i in np.linspace(2,len(rows)-3,12).round().astype(int):
                    j,b,h=rows[i][5]
                    lathe((j,b,h),((j-u)/370,s,(h-z)/370),[(-5,11),(3,11),(7,8),(7,4),(6,2)],12,True)
        us+=samples([us[-1],U1],D)[1:]
        for a,b,n in [(U0,F-535,'Fender_F'+l),(F+535,-582,'Fender_F'+l),(-582,686,'Door_'+l),(686,R-535,'Fender_R'+l),(R+535,U1,'Fender_R'+l)]:
            part(n)
            def move(j,t):return j+(56 if j==-582 else 53 if j==686 else 0)*t
            grid([[side(mix(move(a,t),move(b,t),k),s,t) for t in T] for k in steps(max(2,round((b-a)/D)))],rev=s<0)
        part('Shoulder_'+l)
        def shoulder(u):
            p=side(u,s,1)
            h=high(u)
            b=abs(p[1])
            out=[p]
            for f,t in [(.025,.33),(.08,.61),(.15,.81),(.24,.93),(.34,.975),(.46,1),(.62,1),(.8,1),(1,1)]:
                x=mix(b,610,f)
                out.append((sweep(u,x),s*x,mix(p[2],cap(u,x),t)))
            return out
        grid([shoulder(u) for u in us],rev=s<0)
    for a,b,n in [(U0,-680,'Hood'),(-680,1850,'Belt'),(1850,U1,'Trunk')]:
        part(n)
        if not rough:
            deck(n,a,b)
        else:
            for s,l in S:
                xs=samples([0,610],D) if n!='Belt' else [565,610]
                grid([[crown(u,x*s) for x in xs] for u in samples([a,b],D)],rev=s>0)
def rough_cabin():
    part('Roof')
    def roof(u,x):
        return u,x,1320-28*(x/540)**2-30*((u-252)/602)**2
    grid([[roof(u,x) for x in samples([-544,0,544],D)] for u in samples([-338,252,842],D)])
    for s,l in S:
        grid([[(u,s*(544+54*sin(t*pi/2)),roof(u,544)[2]-55*(1-cos(t*pi/2))) for t in steps(6)] for u in samples([-338,842],D)],rev=s>0)
    for back in [False,True]:
        a,b,wi,wo=(842,1850,457,490) if back else (-338,-680,496,660)
        def pane(x,t):
            u=mix(a,b,t)
            y=x*mix(wi,wo,t)
            return u,y,mix(roof(a,x*wi)[2],cap(b,y),t)+14*sin(t*pi)
        for aa,bb in [(0,.055),(.95,1)]:
            grid([[pane(2*x-1,t) for x in steps(28)] for t in [aa,(aa+bb)*.5,bb]],rev=back)
        for s,l in S:
            def post(t):
                pt=pane(s,t)
                end=lerp((a,s*598,roof(a,544)[2]-55),(1020 if back else -485,s*720,cap(1020 if back else -485,720)),t)
                row=[]
                for f in steps(14 if back else 6):
                    j,x,h=lerp(pt,end,f)
                    row.append((j,x+s*10*sin(pi*f),h+(43 if back else 22)*sin(pi*f)*(1-t)+17*sin(pi*f)*t))
                return row
            grid([post(t) for t in steps(20)],rev=back==(s>0))
    for s,l in S:
        part('Sill_'+l)
        grid([[crown(u,x*s) for x in [534,610,710,747]] for u in samples([-680,1850],D)])
def rough_ends():
    for u,front in [(U0,True),(U1,False)]:
        part('Front_Bumper' if front else 'Rear_Bumper')
        z=428 if front else 503
        grid([[(sweep(u,x),x,mix(low(u),cap(u,x)-4,t)) for x in samples([-780,0,780],D)] for t in steps(10)])
        blob((u,0,z),(68,873,50),32,8,.44)
    part('Splitter','FRONT')
    blob((-1940,0,123),(281.5,925,13),40,8,.36)
    part('Spoiler','REAR')
    blob((2375,0,1150),(125,812,45),40,8,.48)
    for s,l in S:blob((2358.5,817.5*s,1154),(180,7.5,103),24,8,.45)
def rough_wheels():
    for u,c,x,z,w,rw in axles:
        for s,l in S:
            part('Tyre_'+c+l,'Wheel_'+c+l)
            grid([[(u+r*cos(a),s*(x+y),z+r*sin(a)) for a in angles(48)] for y,r in [(w/2,191),(w/2,z-40),(.43*w,z),(0,z),(-.43*w,z),(-w/2,z-40),(-w/2,191)]],True)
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
    if not rough:report(counts,v)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        exe=tmp+'/plot.exe'
        subprocess.run([os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/optimize','/out:'+exe,'HiddenLines.cs'],check=True)
        with open(tmp+'/mesh.bin','wb') as f:
            f.write(struct.pack('ii',len(v),len(q)));q.tofile(f);np.concatenate(weights).tofile(f)
            for name,eye,h in [('left',(-1,0,0),534),('top',(0,0,1),690),('front',(0,1,0),1104),('rear',(0,-1,0),1104),('right',(1,0,0),534),('front34',(-1,1.13,.28),840),('rear34',(-1,-1.19,.30),840)]:
                if rough and name not in ['left','top','front']:continue
                dz=Vector(eye).normalized()
                dx=Vector((0,-1,0)) if name=='top' else Vector((0,0,1)).cross(dz).normalized()
                dy=dz.cross(dx)
                p=(v-[0,-158.5,660])@np.array([dx,-dy,dz]).T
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
    if rough:rough_cabin();rough_ends();rough_wheels()
    else:cabin();ends();wheels();details()
    finish()
if rough:build()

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
            half=[(B-6,190.5),(B+2,200),(W-2,219),(W,242),(W-1,z-62),(W-4,z-40),(W-11,z-21),(W-21,z-9),(W-33,z-3),(W-43,z-1)]
            for y in [.57*W,.19*W]:
                half.extend([(y+5,z),(y+3,z-6),(y-3,z-6),(y-5,z)])
            profile=[(-a,b) for a,b in half]+half[::-1]
            axis(0,0,0,profile,96,loop=True)
            component('Rim')
            profile=[(-B,190.5),(-B+7,190.5),(-B+14,185),(-54,182),(-41,172),(34,172),(46,183),(B-14,184),(B-7,190.5),(B,190.5),(B,184),(B-5,179),(B-16,178),(B-20,171),(45,167),(31,162),(-42,162),(-56,173),(-B,180)]
            axis(0,0,0,profile,72,loop=True)
            component('Tyre')
            for sidewall in [-1,1]:
                rim([(u+(z-48)*cos(t),s*(x+sidewall*(W-3)),z+(z-48)*sin(t)) for t in angles(80)],2,6)
                rim([(u+207*cos(t),s*(x+sidewall*(W-5)),z+207*sin(t)) for t in angles(80)],2,6)
            component('Rim')
            # Broad flared six-spoke centres with a recessed lip.
            for t in angles(6):
                a=t+pi/2
                rows=[]
                for radius,width,d in [(55,32,35),(70,27,39),(87,21,42),(111,18,47),(137,19,48),(151,23,46),(163,32,44),(172,41,43)]:
                    rows.append([(u+radius*cos(a)-b*sin(a),s*(x+B-d+h),z+radius*sin(a)+b*cos(a)) for b,h in rr(width,13,7,3,1,2)])
                grid(rows,True,rev=s>0)
            axis(0,0,B-62,[(0,65),(8,70),(23,70),(32,65),(34,57),(34,32.5),(42,32.5),(48,28),(49,20)],36,True)
            component('Lugs')
            for a in angles(5):
                j,h=49*sin(a),49*cos(a)
                axis(j,h,B-29,[(0,14),(3,14),(5,11),(15,11),(17,9),(17,4)],12,True)
            component('Disc')
            axis(0,0,0,[(-14,146),(-11,150),(11,150),(14,146),(14,125),(14,99),(14,76),(14,30),(-14,30)],56,loop=True)
            component('Hub')
            axis(0,0,0,[(14,70),(24,70),(B-62,65),(B-62,30),(14,30)],32,loop=True)
            component('Caliper')
            rows=[]
            for t in steps(10):
                a=(t-.5)*1.0
                rows.append([(u+(131+r)*cos(a),s*(x+d),z+(131+r)*sin(a)) for r,d in rr(29-7*(2*t-1)**4,35,10,2,2,2)])
            skin(rows,True,rev=s<0)
def deck(n,a,b):
    if n=='Belt':
        for s,l in S:
            grid([[crown(u,x*s) for x in [529,570,610]] for u in samples([a,b],D)],rev=s>0)
        return
    if n=='Hood':
        us=samples([a,-1570,-1400,-1350,-1180,b],D)
        xs=samples([-610,-468,-319,0,319,468,610],D)
        for i,j in zip(us,us[1:]):
            cut=-1570<=i<-1400 or -1350<=i<-1180
            for xrow in ([xs[:xs.index(-468)+1],xs[xs.index(-319):xs.index(319)+1],xs[xs.index(468):]] if cut else [xs]):
                grid([[crown(u,x) for x in xrow] for u in [i,j]],rev=True)
        part('Hood_Louvres','FRONT')
        for s,l in S:
            for u in [-1485,-1265]:
                def panel(v,y,h):
                    j,x,z=crown(u+v,s*(393.5+y))
                    return j,x,z+h
                grid([[panel(a*f,b*f,h) for a,b in rr(85,74.5,8,4,4,2)] for f,h in [(1.06,0),(1.02,5),(.94,5),(.89,1),(.89,-30)]],True,rev=s<0)
                for v in range(-70,73,20):
                    grid([[panel(v+t,y,h) for y in [-69,-35,0,35,69]] for t,h in [(-9,-17),(7,-2),(10,-2),(11,-7)]],rev=s<0)
    else:
        grid([[crown(u,x) for x in samples([-610,0,610],D)] for u in samples([a,b],D)],rev=True)
def cabin():
    part('Roof')
    # Crown, curved headers, A-posts and tapered sail panels share section endpoints.
    def roof(u,x):
        return u,x,1320-30*(x/531)**2-24*((u-233)/590)**2
    def header(back,f):
        x=abs(f)
        return roof((823-48*x*x) if back else (-357+61*x*x),531*f)
    def glass(back,f,t):
        p=header(back,f)
        x=(479 if back else 647)*f
        u=1850-80*f*f if back else -680+95*f*f
        j,b,h=lerp(p,crown(u,x),t)
        return j,b,h+(16 if back else 21)*sin(pi*t)
    fs=[2*t-1 for t in steps(36)]
    grid([[roof(mix(header(False,f)[0],header(True,f)[0],t),531*f) for f in fs] for t in steps(34)],rev=True)
    for s,l in S:
        def gutter(u,t):
            return u,s*(531+62*sin(pi*t/2)),roof(u,531)[2]-57*(1-cos(pi*t/2))
        grid([[gutter(u,t) for t in steps(6)] for u in samples([-296,775],D)],rev=s>0)
    for back in [False,True]:
        part('Roof')
        k=.958 if back else .935
        fx=[k*f for f in fs]
        for lo,hi in [(0,.077),(.93,1)]:
            grid([[glass(back,f,t) for f in fx] for t in [lo,mix(lo,hi,.25),mix(lo,hi,.75),hi]],rev=back)
        for s,l in S:
            grid([[glass(back,s*f,t) for f in [k,(1+k)/2,1]] for t in steps(24)],rev=back==(s>0))
            def sail(t,f):
                p=glass(back,s,t)
                q=gutter(775 if back else -296,f)
                j= (1770-43*f) if back else -585+108*f
                x= (479+237*f) if back else (647+68*f)
                b=crown(j,x*s)
                if not back:
                    v,y,h=lerp(q,b,t)
                    return v,y,h+21*sin(pi*t)
                # Sweep from roof edge into the shoulder behind the quarter light.
                j=mix(q[0],b[0],t)-f**1.45*751*t
                y=mix(q[1],b[1],t)
                h=mix(q[2],cap(1770-794*f,x),t)+16*sin(pi*t)
                return j,y,h
            grid([[sail(t,f) for f in steps(18 if back else 6)] for t in steps(24)],rev=back==(s>0))
            # Bottom infill from curved window base to deck
            def base_pt(f):
                x=f*(479 if back else 647)
                return crown(1850 if back else -680,s*x)
            grid([[lerp(glass(back,s*f,1),base_pt(f),t) for f in steps(18)[1:]] for t in steps(3)],rev=back==(s>0))
            if back:
                grid([[crown(mix(1770-794*f,1850,t),s*(479+237*f)) for f in steps(14)] for t in steps(14)],rev=s>0)
        part('Window_Trim','BODY')
        for t in [.077,.93]:tube([glass(back,f,t) for f in fx],8,8)
        for s,l in S:
            tube([glass(back,s*k,.077+.853*t) for t in steps(23)],8,8)
            for m in [-1,1]:
                t=.077 if m==1 else .93
                path=[glass(back,s*k*(1-.081*(1-sin(a*pi/2))),t+.09*m*(1-cos(a*pi/2))) for a in steps(5)]
                tube(path,8,8)
    for s,l in S:
        part('Window_Trim')
        tube([gutter(u,1) for u in samples([-296,775],43)],8,8)
        tube([crown(u,s*711) for u in samples([-486,984],42)],7,8)
        rod((632,s*590,1230),(695,s*714,919),18,12,11)
        # Radiused transitions at the upper corners of the side aperture.
        for backcorner in [False,True]:
            j=775 if backcorner else -296
            path=[]
            for t in steps(7):
                u=j+(1 if backcorner else -1)*(-64*(1-sin(t*pi/2))+32*(1-cos(t*pi/2)))
                path.append((u,s*(593+25*(1-cos(t*pi/2))),roof(j,531)[2]-57-57*(1-cos(t*pi/2))))
            tube(path,12,8)
        part('C_Louvres_'+l)
        # Follow the actual sail surface so each slot has its own recessed rim.
        for i in range(5):
            def slit(a,b,h):
                # Solve for the sail coordinate at the required slot station.
                y=(b+1)*.5
                t=mix(.31+.046*i,.86,y)
                goal=951+60*i+22*a+88*y
                lo=0.;hi=1.
                for _ in range(14):
                    f=(lo+hi)/2
                    if sail(t,f)[0]>goal:lo=f
                    else:hi=f
                u,x,z=sail(t,f)
                return u,x+s*h*.73,z+h*.75
            grid([[slit(a*d,b*d,h) for a,b in oval(24,.44)] for d,h in [(1,-1),(.98,7),(.86,12),(.74,10),(.7,1)]],True,rev=s>0)


def ends():
    for front,u,sign in [(True,U0,-1),(False,U1,1)]:
        group='FRONT' if front else 'REAR'
        part('Nose' if front else 'Tail_Panel',group)
        mid=561 if front else 704
        w=772 if front else 739
        h=115 if front else 120
        bottom=low(u)
        def face(x,z,d=0):
            return sweep(u,x)+sign*d,x,z
        # Cross-car returns around the light panel, with rounded inside corners.
        def ring(W,H,r,d):
            return [face(x,mid+z,d) for x,z in rr(W,H,r,40,6,4)]
        opening=ring(w+15,h+15,66,0)
        outline=[]
        extent=width(u)-7
        for j,x,z in opening:
            if z>=mid+h+14:
                y=x/(w+15-66)*(extent-84)
                outline.append(crown(u,y))
            elif z<=mid-h-14:
                y=x/(w+15-66)*(extent-84)
                outline.append(face(y,mid-h-32))
            elif abs(x)>w+14:
                v=(z-mid)/(h+15-66)
                a=mix(mid-h-32,edge(u),.5+.5*v)
                outline.append(face(math.copysign(flank(u,a),x),a))
            else:
                y=(abs(x)-(w+15-66))/66
                b=math.copysign(extent-84+82*y,x)
                outline.append(face(b,mix(cap(u,b),edge(u),y**4) if z>mid else mid-h-32))
        rows=[[lerp(a,b,t) for a,b in zip(outline,opening)] for t in steps(4)]
        rows+=[ring(w+5,h+5,58,2),ring(w,h,53,-5),ring(w-4,h-4,50,-23),ring(w-12,h-12,48,-42),ring(w-24,h-21,42,-50)]
        grid(rows,True,rev=front)
        # Recessed backing between light buckets
        grid([[face(x,mid+z,-53) for x in samples([-w+12,0,w-12],35)] for z in samples([-h+10,h-10],27)],rev=front)
        top=mid-h-32
        for s,l in S:
            grid([[face(s*mix(0,flank(u,z),t),z,-17*(1-f)**2) for t in steps(23)] for f in steps(9) for z in [mix(bottom,top,f)]],rev=front==(s>0))
        part('Front_Bumper' if front else 'Rear_Bumper')
        cz,dh=(423,40) if front else (529,68)
        # Full-width rolled bumper curving into the quarters.
        rows=[]
        for t in samples([-1,-.96,-.9,-.8,0,.8,.9,.96,1],.027):
            y=abs(t)
            fac=1-.66*smooth((y-.945)/.055)
            x=(856 if front else 835)*sin(t*pi/2)
            row=[]
            for a,b in rr(47,dh,26,4,4,3):
                scale=1 if front else 1-.55*smooth((251-abs(x))/50)
                row.append((u+sign*(52+fac*a*(1-y**5)-246*y**4),x+fac*a*.93*t**5,cz+fac*b*scale+dh*(1-scale)+17*y**8))
            rows.append(row)
        skin(rows,True,rev=front)
        if front:
            part('Grille','FRONT')
            for W,H,z,d in [(492,103,560,11),(660,54,345,13)]:
                def grille(x,y,o):return face(x*(1+.036*y/H),z+y,o)
                grid([[grille(x,y,d+e) for x,y in rr(W+q,H+q,24+q,28,4,3)] for q,e in [(14,-43),(14,-7),(11,0),(3,0),(0,-4),(-1,-24)]],True,rev=front)
                for j in range(-int((W-9)/38),int((W-9)/38)+1):
                    x=j*38
                    tube([grille(x,y,d-17 if H>60 else d-6) for y in [-H,0,H]],2.7,6)
                for j in range(-int((H-4)/19),int((H-4)/19)+1):
                    tube([grille(x,j*19,d-16 if H>60 else d-5) for x in samples([-W,W],95)],2.5,6)
            empty('Headlights','FRONT')
            for s,l in S:
                for x,z,r,d in [(632,561,100,1),(548,340,32,30)]:
                    part(('Headlamp_' if r>50 else 'Auxiliary_')+l,'Headlights')
                    origin=face(s*x,z,d)
                    lathe(origin,(-1,0,0),[(-56,r),(-12,r+2),(-5,r+2),(0,r-3),(0,r-9),(-6,r-13),(-6,r-20),(-2,r*.61),(1,r*.43)],40 if r>50 else 20,True)
        else:
            empty('Taillights','REAR')
            for s,l in S:
                for index in range(3):
                    part('Taillight_'+l+str(index+1),'Taillights')
                    x0=s*(461+index*99)
                    rows=[[face(x0+x,mid+z,d) for x,z in rr(49-q,104-q,26-q*.5,4,8,4)] for q,d in [(0,-55),(0,-20),(3,-12),(10,-10),(13,-14),(13,-28),(20,-27)]]
                    grid(rows,True)
                    fill(rows[-1])
            part('Fuel_Cap','REAR')
            lathe((u,0,mid),(1,0,0),[(-55,84),(-18,84),(-13,80),(-13,71),(-9,68),(-10,57)],40,True)
            part('Plate_Recess','REAR')
            rows=[[face(x,416+z,d) for x,z in rr(201-q,106-q,31-q*.45,12,6,3)] for q,d in [(0,-18),(0,20),(7,31),(15,31),(23,14),(35,14),(41,22),(48,22),(52,13)]]
            grid(rows,True)
            fill(rows[-1])
            for s,l in S:
                lathe((u+87,545*s,514),(1,0,0),[(0,22),(14,22),(16,18)],16,True)
            rim([(u+111,444+37*cos(a),458+37*sin(a)) for a in angles(20)],8)
            block((u+108,444,499),(17,15,27))
    part('Splitter','FRONT')
    rows=[]
    for t in samples([-1,-.98,-.92,-.8,-.5,0,.5,.8,.92,.98,1],.04):
        a=abs(t)
        lead=-2221.5+109*a**4+65*a**24
        aft=-1858+43*a**2
        rows.append([(mix(lead,aft,(x+1)/2),925*t,122+z) for x,z in rr(1,.075,.035,10,2,2) for z in [z*160]])
    skin(rows,True,rev=True)
    grid([[(mix(-2123+203*t**4,-2069+203*t**4,f)+29*sin(pi*f),t*mix(904,836,f),134+f*(138+115*t**6)) for t in samples([-1,0,1],.04)] for f in steps(9)],rev=True)
    for s,l in S:
        grid([[(mix(-1920,-1866,f)+29*sin(pi*f)+t*(107-6*f),s*(mix(904,836,f)-43*t),134+f*(253-117*t)) for t in steps(6)] for f in steps(9)],rev=s<0)
    part('Splitter_Stays','FRONT')
    for s,l in S:
        a=(-2192,s*413,147);b=(-2097,s*391,342)
        lathe(b,(-1,0,0),[(-43,28),(1,28),(5,23)],16,True)
        rod(a,b,9,12,9)
        for p in [a,b]:
            lathe(p,(0,1,0),[(-19,15),(-12,20),(12,20),(19,15)],12,True)
        block((-2179,s*413,138),(25,25,7))
    part('Diffuser','REAR')
    grid([[(j,x,245+33*t) for x in samples([-750,750],50)] for t in steps(10) for j in [1940+450*t]],rev=True)
    grid([[(2390-t*(41+65*(x/750)**4),x,278+89*t) for x in samples([-750,750],50)] for t in steps(4)])
    for s,l in S:
        grid([[(j-62*f*t**3,s*(749-73*f),245+33*t+f*max(12,low(j)+14-245-33*t)) for t in steps(16) for j in [1940+450*t]] for f in steps(4)],rev=s>0)
    for x in [-742,-464,0,464,742]:
        skin([[(1960+400*t+y,x+b,188+t*34+z) for b,z in rr(8,60,5,2,6,2) for y in [z*.38]] for t in steps(10)],True)
    part('Spoiler','REAR')
    grid([[(2355+125*a,x,1155+31*b+18*a-7*a*a) for a,b in oval(32,.66)] for x in samples([-818,0,818],34)],True,rev=True)
    for s,l in S:
        part('Endplate_'+l,'REAR')
        rows=[]
        for d,f in [(810,.92),(811,.98),(815,1),(821,1),(825,.97),(825,.88)]:
            rows.append([(2358.5+j*f,s*d,1160+z*f*(1+.22*j/180)) for j,z in rr(180,99,54,8,4,4)])
        skin(rows,True,rev=s>0)
        for j,z in [(-113,0),(98,50),(98,-49)]:
            lathe((2358+j,s*825,1160+z),(0,s,0),[(0,10),(4,10),(6,6)],12,True)
        part('Wing_Mount_'+l,'REAR')
        x=425*s
        block((2204,x,915),(143,34,16))
        for a,b in [(2097,2234),(2270,2350)]:
            p=(a,x,925);q=(b,x,1134)
            rod(p,q,19,12,8)
            for o in [p,q]:
                lathe(o,(0,s,0),[(-24,23),(20,23),(24,20),(24,11),(29,11)],12,True)
        rod((2197,x,1074),(2341,x,1115),12)
        for j in [2097,2270]:
            lathe((j,x,894),(0,0,1),[(0,24),(30,24),(38,20)],16,True)


def details():
    part('Hood_Scoop','FRONT')
    def scoop(t,f):
        u=-1595+t*650
        w=196-19*t*t
        z=cap(u,0)
        return u,w*f,z+(98-8*f*f)*(1-smooth((t-.70)/.30))+2
    def sect(t):
        u,b,h=scoop(t,1)
        return [(u,-b-6,cap(u,b)),(u,-b,cap(u,b)+11),(u,-b+13,h-12*(1-t)),(u,-b+25,h-2*(1-t))]+[scoop(t,.78*(2*i-1)) for i in steps(12)]+[(u,b-25,h-2*(1-t)),(u,b-13,h-12*(1-t)),(u,b,cap(u,b)+11),(u,b+6,cap(u,b))]
    grid([sect(t) for t in steps(22)],rev=True)
    # Raised bonnet pressing continuing forward from the intake.
    grid([[(u,x,cap(u,x)+f*smooth((u+1990)/126)) for x,f in [(-198,0),(-185,6),(-110,10),(-92,15),(-49,16),(0,17),(49,16),(92,15),(110,10),(185,6),(198,0)]] for u in samples([-1988,-1595],32)],rev=True)
    grid([[(u+d,x*f,mix(cap(u,x),z,f)) for u,x,z in sect(0)] for d,f in [(0,1),(-4,.97),(-4,.89),(0,.83),(38,.83)]])
    for j in range(-7,8):rod((-1577,j*20,910),(-1577,j*20,985),2,6,2)
    for j in range(4):rod((-1577,-161,925+j*17),(-1577,161,925+j*17),2,6,6)
    for s,l in S:
        part('Hood_Pins','FRONT')
        p=crown(-1850,s*472)
        lathe(p,(.29,0,1),[(-6,38),(9,38),(12,33),(12,14),(18,10),(31,9)],20,True)
        rim([(-1850+13*cos(t),s*472,p[2]+29+13*sin(t)) for t in angles(16)],4)
        tube([(-1850,s*472,p[2]+25),(-1889,s*469,890),(-1980,s*460,846),(-2059,s*450,779),(-2097,s*446,720),(-2097,s*446,693),(-2086,s*446,685)],4,8)
        part('Wipers','FRONT')
        a=(-678,s*153,956);b=(-619,s*514,967)
        rod(a,b,6,8,8);rod((-655,s*302,968),(-598,s*585,966),7,8,8)
        lathe(a,(0,0,1),[(-20,16),(2,15),(7,10)],12,True)
        part('Mirror_'+l)
        p=(-363,s*767,913)
        block(p,(54,21,8))
        rod(p,(-334,s*852,1005),13)
        rows=[]
        for d,f in [(-78,.24),(-71,.48),(-54,.71),(-25,.91),(20,1),(46,1),(57,.97),(58,.89),(52,.85)]:
            rows.append([(-315+d,s*(857+88*f*a),1000+49*f*b) for a,b in oval(24,.80)])
        skin(rows,True,rev=s<0)
        part('Door_Trim_'+l)
        # Continuous shut line from the window rail down past the waist crease.
        for v,m in [(-582,56),(686,53)]:
            points=[side(v+m*t,s,t) for t in T[2:]]
            points.extend([(v+m,s*(width(v+m)-15),high(v+m)-47),(v+m,s*(width(v+m)-40),high(v+m)-12),(v+m,s*755,cap(v+m,755))])
            tube(points,4,8)
        tube([side(u,s,.1) for u in samples([-576,691],38)],4,8)
        block((592,s*843,847),(81,17,11),.46)
        for j in [533,651]:
            lathe((j,818*s,847),(0,s,0),[(0,21),(25,20),(36,15)],12,True)
        lathe((645,837*s,807),(0,s,0),[(0,11),(10,11),(11,6)],12,True)
        part('Side_Scoop_'+l)
        rows=[]
        for f,d in [(1,-5),(.95,8),(.89,13),(.80,9),(.73,5)]:
            row=[]
            for a,b in rr(111,87,26,6,4,3):
                j=886+f*a+15*b/87
                z=841+f*(b+17*a/111)
                y=flank(j,z)-41*smooth((z-edge(j))/108)
                row.append((j,(y+d+(a+111)*.125)*s,z))
            rows.append(row)
        grid(rows,True,rev=s>0)
        fill(rows[-1],rev=s>0)
        part('Rocker_'+l)
        grid([[(j,s*x,z) for x,z in [(763,208),(805,223),(820,233),(820,246),(813,253),(797,258)]] for j in samples([-878,883],38)],rev=s<0)
        part('Side_Exhaust_'+l,'EXHAUST')
        path=[(-803,906,179),(-776,889,180),(-727,876,181)]+[(u,875,181+8*(u+705)/1400) for u in samples([-705,693],58)]+[(743,878,189),(790,892,189),(827,914,189)]
        path=[(u,x*s,z) for u,x,z in path]
        tube(path,65,32)
        tube(path[::-1],55,32)
        for a,b in [(path[0],path[1]),(path[-1],path[-2])]:
            lathe(a,Vector(a)-Vector(b),[(-12,66),(-2,66),(1,64),(1,59),(-8,55),(-42,55)],32)
        for u in [-619,606]:
            lathe((u,s*875,186+u*.0057),(1,0,0),[(-13,63),(-12,70),(-8,72),(9,72),(13,69),(13,63)],32)
            rod((u,s*875,210),(u,s*754,240),15,10,4)
        part('Roll_Cage','ROLL_CAGE')
        path=[(-640,656,554),(-592,643,860),(-557,632,937),(-309,545,1178),(-250,536,1203),(538,534,1202),(600,546,1174),(648,632,900),(651,680,375)]
        tube([(j,s*x,z) for j,x,z in path],19,12)
        rod((558,530*s,1190),(1630,-465*s,853),19,12,21)
        rod((602,521*s,1150),(1650,477*s,807),19,12,19)
        rod((550,529*s,1196),(655,-641*s,600),19,12,21)
    for u,h,b in [(-273,1201,536),(553,1192,537),(1530,839,480),(-549,885,655)]:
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
    for u,c,x,z,w,rw in axles:
        for s,l in S:
            assert np.allclose(pivot(c+l),[s*x,-u,z],atol=.01)
            for mesh,dim in [('Tyre',[w,z*2,z*2]),('Rim',[rw,381,381]),('Disc',[28,300,300])]:
                value=bounds(mesh+'_'+c+l)[0]
                assert np.allclose(value,dim,atol=.01),(mesh,c+l,value)
    print('All wheel dimensions, pivots and clearance checked.',flush=True)
    lines=['# Car 23 · Stage 1 exterior wireframe','',
        f'{sum(counts.values()):,} quads across {len(counts)} meshes. Every mesh has zero triangles and zero n-gons.',
        '','## Measurements in millimetres','','| Dimension | Target | Model |','|---|---:|---:|',
        f'| Length × width × height | 4760 × 1940 × 1320 | {span[1]:.1f} × {span[0]:.1f} × {span[2]:.1f} |',
        f'| Front / rear overhang | 850 / 1167 | {v[:,1].max()+F:.1f} / {-v[:,1].min()-R:.1f} |',
        '| Wheelbase | 2743 | 2743 |','| Front / rear track | 1600 / 1580 | 1600 / 1580 |',
        '| Front / rear tyre diameter × width | 680 × 275 / 700 × 305 | 680 × 275 / 700 × 305 |',
        '| Front / rear rim diameter × width | 381 × 254 / 381 × 279 | 381 × 254 / 381 × 279 |',
        '| Ground clearance excluding wheels | 110 | 110 |','',
        'Wheel pivots in Blender mm are (±800, 1371.5, 340) and (±790, −1371.5, 350). Left is negative X.','',
        '## Drawing conflicts','',
        '- The fixed overhangs move both axles forward relative to the scaled side silhouette. The overall envelope takes priority.',
        '- Wheel artwork varies in spoke and fastener count. Each corner uses six spokes and five lugs, with 300 × 28 discs.',
        '- The open backlight follows the plan and rear perspective. The wing uses a 1650 mm endplate span and a 250 mm chord. The longer side plates follow the side silhouette.',
        '- The body and arches share the 1940 mm width limit. Bumpers taper inside it. Five diffuser fins follow the table.',
        '- The 650 × 400 mm nominal scoop footprint follows the size table. Its rise is about 100 mm to match the drawing. The screen openings follow the roof and beltline instead of the approximate glass sizes.',
        '','## Visible differences, largest first','',
        '- The fixed wheel stations and tyre diameters change the lengths of the nose and tail around the wheels.',
        '- The roof headers, window corners and lower rear valance are squarer. The front splitter and side pipes have simpler end profiles.',
        '- Wheel tread grooves, spokes, lamp recesses, fasteners and wing brackets have less fine detail. The side scoop and sail vents are shallow.',
        '- Individual panel sizes follow the silhouettes where the approximate panel table conflicts. The body uses separate surface patches with open edges and some overlaps at trim joints.',
        '- Open windows show the cage only. The interior, underbody, markings, badges and plate text are intentionally absent.',
        '- The comparison sheets scale the drawing bounds separately on each axis to the fixed dimensions. Drawing annotations appear only in their reference halves.',
        '','## Mesh census','',
        'Entries give quads / triangles / n-gons per named object. A shared count applies to each listed mesh.','']
    bycount=defaultdict(list)
    for n,q in counts.items():bycount[q].append(n)
    entries=[f"{', '.join(names)} **{q}/0/0**" for q,names in bycount.items()]
    for j in range(0,len(entries),3):lines.append('- '+' · '.join(entries[j:j+3]))
    assert len(lines)<60
    print('Report lines',len(lines))
    Path('report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if not rough:build()
