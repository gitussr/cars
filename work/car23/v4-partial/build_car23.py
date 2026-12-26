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
bonnet=profile('bonnet.edge',(119,365),(795,255))
ridge=profile('bonnet.shut')
deckline=profile('shoulder')
taildeck=profile('tail.deck')
tailcurve=profile('silhouette',(2054,285),(2106,424))
tailbottom=profile('tail.lower')
damline=profile('dam',(200,598),(277,537))
crease=profile('crease')
rocker=profile('rocker')
sill=profile('door.sill')
doorhead=profile('door.top')
doorcut=[profile('door.cut',(1372,582),(1381,270),True),profile('door.cut',(905,270),(847,587),True)]
shut=lambda front,z:doorcut[int(front)](z)
Wdoor=(np.max(top('door.near')[:,1])-np.min(top('door.far')[:,1]))*P/2
archw={n:tr.pair(n+'.arch.far.seam',n+'.arch.near.seam') for n in ('front','rear')}
bulge={n:tr.pair(n+'.arch.far.outer',n+'.arch.near.outer') for n in archw}
def width(u):
    n='front' if u<0 else 'rear'
    d=u-(F if u<0 else R)
    j=tr.plan['ellipse_guides'][n+'.rim']['fitted']['center'][0]+d/P
    return mix(Wdoor,archw[n](j),1-smooth((abs(d)-350)/300))
def high(u):
    # Bonnet and boot return to the side profiles at their respective lips.
    if u<U(795):
        return mix(Z(373),bonnet(u),smooth((X(u)-99)/30))+43*exp(-((X(u)-174)/75)**2)*smooth((X(u)-99)/25)
    if u<U(1386):return mix(bonnet(U(795)),Z(270),smooth((X(u)-795)/105))-32*smooth((X(u)-1360)/26)
    if u<U(2054):return mix(deckline(u),taildeck(u),smooth((X(u)-1790)/64))
    return mix(taildeck(u),max(Z(331),tailcurve(u)),smooth((X(u)-2054)/15))
def low(u):
    if u<U(300):return mix(Z(598),damline(u),smooth((X(u)-185)/30))
    if u<U(846):return rocker(u)
    if u<U(1446):return sill(u)-55
    return tailbottom(u)
def edge(u):
    if u<U(882):return mix(high(u)-15,ridge(u),smooth((X(u)-120)/48))-26*smooth((X(u)-148)/187)
    if u<U(1386):return doorhead(u)-25
    return mix(deckline(u)-24,high(u)-14,smooth((X(u)-2020)/48))
def waist(u):return min(edge(u)-38,crease(u))
def flank(u,z):
    t=sat((z-low(u))/(edge(u)-low(u)))
    return width(u)-(72+58*smooth((-u-1830)/375))*(1-t)**4-9*(2*t-1)**2+3*exp(-((z-waist(u))/22)**2)
noseplan=tr.plan_nose('bonnet.lip')
tailplan=tr.plan_nose('tail.bumper')
def sweep(u,x):
    a=abs(x)
    return u+(noseplan(min(a,568))+54*smooth((a-568)/248))*smooth((U(267)-u)/(U(267)-U0))+(tailplan(a)-70*smooth((a-530)/300))*smooth((u-U(1900))/(U1-U(1900)))
def cap(u,x):
    a=abs(x)
    z=high(u)
    if u<U(882):
        v=mix(z-3,ridge(u),smooth((X(u)-175)/150))
        v=mix(v,bonnet(u)-9,smooth((X(u)-715)/130))
        return mix(z,v,(min(1,a/600))**2)+smooth((a-600)/100)*min(12,max(0,z-v))
    return z-5*(a/700)**2
def crown(u,x):return sweep(u,x),x,cap(u,x)
def sidepoint(u,s,z):
    y=flank(u,z)
    return sweep(u,y),s*y,z
def shoulder(u,s,t):
    a=t*pi/2
    x=mix(700,flank(u,edge(u)),sin(a))
    h=mix(edge(u),cap(u,700),cos(a))
    return sweep(u,x),s*x,h

def arch_rows(u,c,s):
    n='front' if c=='F' else 'rear'
    outer=rail(n+'.arch.outer',56)
    inner=rail(n+'.arch.opening',56,(295,541) if u<0 else (1471,557),(699,591) if u<0 else (1861,569))
    rows=[]
    for i,((a,b),(j,h)) in enumerate(zip(inner,outer)):
        jplan=tr.plan['ellipse_guides'][n+'.rim']['fitted']['center'][0]+(j-u)/P
        lip=bulge[n](jplan)
        base=flank(j,h)
        lip=mix(base,max(868,lip),.38+.62*smooth((b-235)/270))
        row=[]
        for t,f in [(0,.73),(0,.94),(.045,.994),(.12,1),(.26,.98),(.46,.89),(.67,.72),(.84,.46),(.95,.20),(1,0)]:
            row.append((mix(a,j,t),s*mix(base,lip,f),mix(b,h,t)))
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
            def upper(i):
                j,h=arch(i,87)
                top=j+(j-u)*.095+(65 if u>0 and j<u else 0)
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
                point=min((p for r in rows for p in r),key=lambda p:(p[0]-j)**2+(p[2]-h)**2)
                b=point[1]
                bolts.append((j,b,h))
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
                    if name=='Fender_R' and count==10 and k>=L+M:
                        h=mix(mix(waist(j),a[L+M][1],(1-t)**5),edge(j),(k-L-M)/N)
                        h+=t**6*(q[1]-mix(waist(q[0]),edge(q[0]),(k-L-M)/N))
                    col.append((j,h))
                cols.append(col)
            append([col[-1][0] for col in cols])
            if name=='Door_':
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
            # Traverse the four spans of the duct in panel order.
            corners=[(1431,350),(1499,345),(1511,271),(1394,288),(1431,350)]
            ring=[]
            for k,(a,b) in enumerate(zip(corners,corners[1:])):
                seg=section(tr.path('side.scoop'),a,b) if k<3 else np.array([a,(1401,340),b])
                ring.extend(lift(resample(seg,10 if k%2==0 else 6))[:-1])
            center=np.mean(ring,0)
            mark('side.scoop',[sidepoint(j,s,h) for j,h in ring])
            grid([[sidepoint(j,s,h) for j,h in [lerp(p,q,t) for p,q in zip(outer,ring)]] for t in steps(3)],True,rev=s<0)
            part('Side_Scoop_'+l)
            rows=[]
            for f,d in [(1,0),(.98,4),(.94,8),(.89,9),(.84,6),(.815,-3),(.80,-18),(.78,-39),(.76,-63),(.73,-80),(.67,-88)]:
                row=[]
                for p in ring:
                    j,h=lerp(center,p,f)
                    a=(j-center[0])/142
                    row.append((j+min(d,0)*.18,s*(flank(j,h)+d*(.65+.35*a)),h))
                rows.append(row)
            grid(rows,True,rev=s<0)
            mark('side.scoop.inner',rows[3])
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
        mark('shoulder',[shoulder(j,s,0) for j in rail if j>=U(1386)])
        mark('bonnet.edge',[shoulder(j,s,0) for j in rail if j<U(795)])
        mark('door.top',[shoulder(j,s,.43) for j in rail if U(883)<=j<=U(1389)])
        part('Door_Trim_'+l)
        for front,col in [(True,A),(False,B)]:
            path=[sidepoint(j,s,h) for j,h in col[2:]]
            for t in steps(8)[:-1][::-1]:
                j=shut(front,shoulder(col[-1][0],s,t)[2])
                path.append(shoulder(j,s,t))
            tube(path,4.3,8)
        line('door.sill',[sidepoint(j,s,sill(j)) for j in samples([shut(True,334),shut(False,335)],32)],4.2,8)
    for a,b,n in [(U0,U(770),'Hood'),(U(770),U(1820),'Belt'),(U(1820),U1,'Trunk')]:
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
            half=[(B-6,255),(B+2,264),(W-4,278),(W,295),(W,316),
                  (W-1,z-56),(W-3,z-40),(W-7,z-27),(W-12,z-18),
                  (W-20,z-10),(W-29,z-5),(W-40,z-2)]
            for y in [.54*W,.18*W]:
                half.extend([(y+19,z),(y+6,z),(y+4,z-7),(y-4,z-7),(y-6,z),(y-19,z)])
            profile=[(-a,b) for a,b in half]+[(0,z)]+half[::-1]
            # Continuous grooves with rounded shoulders.
            rows=[[(u+r*cos(a),s*(x+y),z+r*sin(a)) for a in angles(112)] for y,r in profile]
            grid(rows,True,True,rev=s<0)
            n='front' if u<0 else 'rear'
            mark(n+'.tyre',rows[len(rows)//2]+rows[len(rows)//2][:1])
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
                scale=tr.ellipse(n+'.rim')[1]/190.5
                points[:]=[(u+(j-u)*scale,y,z+(k-z)*scale) for j,y,k in points]

            for key,radius,d in [('rim',190.5,B),('rim.inner',162,31),('hub',70,B-65),('hub.cap',32.5,B-46)]:
                r=radius*scale
                mark(n+'.'+key,[(u+r*cos(t),s*(x+d),z+r*sin(t)) for t in angles(72)+[0]])
            for d in (W,-W):
                mark(n+'.tyre.plan',[(u+307*cos(t),s*(x+d),z+307*sin(t)) for t in angles(112)+[0]])

# The roof is a loft between the traced spine, gutter, and the sill of
# the open quarter window. Window cutouts are part of the loft topology.
spine=profile('roof.edge')
frontsection=tr.section_shape('front','roof.edge')
backsection=tr.section_shape('rear','roof.edge')
gutter=profile('gutter',(891,277),(1480,233))
win=profile('window.outer',(904,270),(1477,236))
screen=profile('screen.outer',(792,253),(982,110))
screenSide=profile('screen.outer',(884,265),(1032,117))
gw=tr.pair('roof.edge.far','roof.edge.near')
rw=span('rear.window.outer')
sw=span('screen.outer')
sidewidth=tr.pair('roof.gutter.far','roof.gutter.near')
def window_width(x):
    if x<1080:
        return mix(sw,gw(960),sat((x-904)/176))
    if x<1405:return gw(mix(960,1200,(x-1080)/325))
    return mix(gw(1200),sidewidth(1171),sat((x-1405)/72))
def sidewin(x):
    return U(x),window_width(x),win(U(x))
def roofrail(x):
    # Centre station, station at outside edge, height there and half-width.
    if x<982:
        t=(x-792)/190
        j=mix(884,1032,t)
        return screen(U(x)),j,screenSide(U(j)),mix(sw,window_width(1047),t)
    j=x+50*(1-smooth((x-982)/160))
    if x<=1390:return spine(U(x)),j,gutter(U(j)),window_width(j)-12
    t=sat((x-1390)/156)
    return spine(U(x)),j,mix(gutter(U(1390)),spine(U(x))-17,t),mix(window_width(1390)-12,rw+17,t)
def roof(u,f):
    x=X(u);a=abs(f)
    z,j,h,w=roofrail(x)
    shape=mix(frontsection(a),backsection(a),smooth((x-1100)/315))
    if x<982:shape=.75*a*a+.25*shape
    return mix(u,U(j),a*a),f*w,mix(z,h,shape)
def outerroof(x):return roof(U(x),1)
def sided(p,s):return p[0],s*p[1],p[2]
def cabin():
    fs=np.linspace(-1,1,37)
    part('Roof')
    xs=samples([982,1040,1220,1390,1487,1500],13)
    grid([[roof(U(x),f) for f in fs] for x in xs],rev=True)
    mark('roof.edge',[roof(U(x),0) for x in xs+samples([1500,1844],12)[1:]])
    mark('roof.section',[roof(U(1220),f) for f in fs])
    banks=[]
    for A,B,lo,hi,n in [(792,982,800,974,20),(1500,1844,1514,1829,32)]:
        name='screen' if A<900 else 'rear.window'
        outer=[(f,A) for f in fs[:-1]]+[(1,mix(A,B,t)) for t in steps(n)[:-1]]+[(f,B) for f in fs[::-1][:-1]]+[(-1,mix(B,A,t)) for t in steps(n)[:-1]]
        ring0=rr(445,(hi-lo)/2,14,32,n-4,4)
        ring0=ring0[-34:]+ring0[:-34]
        inner=[(x*(.955 if A<900 else .896)/445,(hi+lo)/2+v) for x,v in ring0]
        rows=[[roof(U(u),f) for f,u in [lerp(p,q,t) for p,q in zip(outer,inner)]] for t in steps(5)]
        part('Roof')
        grid(rows,True)
        mark(name+'.outer',rows[0]+rows[0][:1])
        part('Window_Trim')
        mark(name+'.inner',rows[-1]+rows[-1][:1])
        rim(rows[-1],5)
        banks.append([mix(A,B,t) for t in steps(n)])
    # The sail patch below the glass has an independently sampled straight
    # upper and lower boundary for each slot. No inverse surface searches.
    for s,l in S:
        def strip(a,b,m=4):
            grid([[sided(lerp(p,q,t),s) for t in steps(m)] for p,q in zip(a,b)],rev=s<0)
        part('Roof')
        arc=banks[0][:-1]+[x for x in xs if x<=1390]
        start=[outerroof(x) for x in arc]
        end=[sidewin(mix(904,1047,(x-792)/190) if x<982 else X(outerroof(x)[0])) for x in arc]
        strip(start,end)
        mark('gutter',[sided(p,s) for p in start])
        # Window perimeter, inner reveal and B pillar.
        window=rail('window.outer',112)
        def window_xyz(a):
            j,z=a
            if X(j)>1390 and z<Z(235):w=sidewidth(1171)
            else:w=mix(sidewidth(1171),window_width(X(j)),sat((z-Z(270))/max(20,win(j)-Z(270))))
            return j,s*w,z
        ring=[window_xyz(p) for p in window[:-1]]
        part('Window_Trim')
        mark('window.outer',ring+ring[:1])
        rim(ring,7)
        inner=[window_xyz(p) for p in rail('window.inner',112)[:-1]]
        mark('window.inner',inner+inner[:1])
        rim(inner,4)
        for key,a,b in [('pillar.B',(1352,132),(1368,269)),('pillar.B.inner',None,None)]:
            p=[window_xyz(v) for v in rail(key,13,a,b)]
            line(key,p,17,12)
        part('Roof')
        # Build a band between the window and shoulder. The C post sweeps
        # into the deck along the traced sloping rear edge.
        def foot(x):
            j=U(x)
            return crown(j,700)

        def aftfoot(x):
            if x<1477:return sidewin(x)
            w=mix(sidewidth(1171),700,smooth((x-1477)/367))
            return U(x),w,mix(Z(236),cap(U(x),700),smooth((x-1477)/235))
        def sailpoint(j,z):
            # XZ is the side trace, transverse section joins the rear
            # glass margin to the haunch, with a gentle convex shoulder.
            x=X(j);h=outerroof(x)
            b=aftfoot(max(1477,x))
            t=sat((h[2]-z)/max(1,h[2]-b[2]))
            return j,s*mix(h[1],b[1],t**.84),z
        slotends=[]
        for i in range(5):
            key='pillar.slot'+str(i+1)
            a=path(key,tol=.75)
            v=a[:,0]-.55*a[:,1]
            mid=(v.min()+v.max())/2
            y0,y1=a[:,1].min(),a[:,1].max()
            slotends.append((mid,y0,y1,a))
        bounds=[slotends[0][0]-14]+[(a[0]+b[0])/2 for a,b in zip(slotends,slotends[1:])]+[slotends[-1][0]+13]
        def band(v,t):
            x=v+80
            for _ in range(3):
                y=mix(Y(outerroof(x)[2]),Y(aftfoot(max(1477,x))[2]),t)
                x=v+.55*y
            return U(x),Z(y)
        for i,(mid,y0,y1,a) in enumerate(slotends):
            part('Roof')
            v,w=bounds[i:i+2]
            border=[band(mix(v,w,t),0) for t in steps(4)[:-1]]+[band(w,t) for t in steps(12)[:-1]]+[band(mix(w,v,t),1) for t in steps(4)[:-1]]+[band(v,t) for t in steps(12)[:-1]]
            # Split the loop into its head, right wall, foot and left wall.
            points=[]
            for y,vv in [(y0+3,mid-8),(y0+3,mid+8),(y1-3,mid+8),(y1-3,mid-8)]:
                points.append(tr.pick(a,(vv+.55*y,y)))
            loop=[]
            for k,(p,q) in enumerate(zip(points,points[1:]+points[:1])):
                seg=a[p:q+1] if p<q else np.vstack((a[p:],a[:q+1]))
                loop.extend(lift(resample(seg,4 if k%2==0 else 12))[:-1])
            rows=[[sailpoint(*lerp(p,q,t)) for p,q in zip(border,loop)] for t in steps(3)]
            grid(rows,True,rev=s<0)
            part('C_Louvres_'+l)
            mark('pillar.slot'+str(i+1),rows[-1]+rows[-1][:1])
            ctr=np.mean(loop,0)
            reveal=[]
            for f,d in [(1,0),(.95,3),(.83,4),(.76,0),(.74,-12),(.70,-32)]:
                row=[]
                for p in loop:
                    j,x,z=sailpoint(*lerp(ctr,p,f))
                    row.append((j,x+s*d,z))
                reveal.append(row)
            grid(reveal,True,rev=s<0)
            fill(reveal[-1],rev=s<0)
        part('Roof')
        # Bridge from the window post to the slot bank and then to the boot.
        def bridge(a,b,n):
            grid([[sided(lerp(p,q,t),s) for p,q in zip(a,b)] for t in steps(n)],rev=s>0)
        left=[sidewin(x) for x in np.linspace(1390,1477,13)]
        for i in range(13):
            p=left[i]
            left[i]=lerp(p,outerroof(1390),max(0,1-i/3))
        bridge(left,[sided(sailpoint(*band(bounds[0],t)),s) for t in steps(12)],4)
        bridge([sided(sailpoint(*band(bounds[-1],t)),s) for t in steps(12)],[lerp(outerroof(1844),foot(1844),t) for t in steps(12)],16)
        lower=[(U(x),sidewidth(1171),Z(mix(270,236,smooth((x-1391)/86)))) for x in np.linspace(904,1477,42)]
        strip(lower,[foot(X(p[0])) for p in lower],3)
        xp=np.linspace(1477,1844,29)
        strip([aftfoot(x) for x in xp],[(U(x),706,cap(U(x),700)-3) for x in xp],4)
        for j,b in [(792,770),(1844,1820)]:
            row=[roof(U(j),f) for f in steps(18)]
            strip(row,[crown(U(b),p[1]) for p in row],4)
        strip([outerroof(792),sidewin(904)],[foot(861),foot(904)],4)
        # Bridge the swept windscreen base to the short upper wing rail.
        arc=[roof(U(792),f) for f in np.linspace(.64,1,10)]
        strip(arc,[(j,x,cap(j,x)-2) for j,x,z in arc],4)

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
            mid=U((path('bonnet.louvre%d'%i)[:,0].min()+path('bonnet.louvre%d'%i)[:,0].max())/2)
            d=np.ptp(ar[:,0])*P/2
            cut.append((mid-d,mid+d))
    us=samples([a]+[x for pair in cut for x in pair]+[b],29)
    xs=samples([-600,-461,-308,0,308,461,600],31)
    def surface(u,x):
        t=(u-a)/(b-a)
        if hood:
            w=shutwidth(mix(180,660,t))
            j=u-(55-48*(x/600)**2)*t**9
        else:
            w=span('tail.seam')+116*t
            j=u+39*(1-(x/600)**2)*(1-t)**4
        return j,x+math.copysign(1,x)*(w-600)*smooth((abs(x)-461)/139)
    for i,j in zip(us,us[1:]):
        gap=any(lo<=i<hi for lo,hi in cut)
        for row in ([xs[:xs.index(-461)+1],xs[xs.index(-308):xs.index(308)+1],xs[xs.index(461):]] if gap else [xs]):
            grid([[crown(*surface(u,x)) for x in row] for u in [i,j]],rev=True)
    part('Hood_Seam' if hood else 'Trunk_Seam')
    end=b if hood else a
    for s,l in S:
        line('bonnet.shut' if hood else 'tail.shut',[crown(*surface(j,600*s)) for j in us])
    line('bonnet.rear' if hood else 'tail.seam',[crown(*surface(end,x)) for x in xs])
    part('Shoulder_Deck')
    for s,l in S:
        grid([[crown(*lerp(surface(j,600*s),(j,s*700),t)) for t in steps(5)] for j in us],rev=s>0)
    part('Cowl' if hood else 'Rear_Deck')
    grid([[crown(mix(j,end+(3 if hood else -3),t),x) for j,x in [surface(end,x) for x in xs]] for t in steps(3)])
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
    a=tr.path('bonnet.scoop')
    ztop=tr.graph(a[:tr.pick(a,(731,258))+1])
    lip=U(a[tr.pick(a,(495,224)),0])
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
    for j in range(-8,9):rod((lip+23,j*20,1018),(lip+23,j*20,1088-7*(j/8)**2),1.7,6,2)
    for j in range(4):rod((lip+23,-162,1029+j*17),(lip+23,162,1029+j*17),1.8,6,7)
    part('Scoop_Ramp','FRONT')
    # Plan supplies the ramp length ahead of the scoop.
    lo=lip-(336-top('bonnet.ramp')[:,0].min())*P
    def ramp(t,f):
        j=mix(lo,lip-5,t)+23*(1-t)**4*f**4
        x=f*(span('bonnet.ramp')-6+5*t)
        u,x,h=crown(j,x)
        return u,x,h+smooth(t/.14)*(8+6*(1-smooth((abs(f)-.42)/.11)))*(1-smooth((abs(f)-.87)/.13))
    grid([[ramp(t,f) for f in samples([-1,-.91,-.52,-.43,0,.43,.52,.91,1],.15)] for t in steps(20)],rev=True)
    for f in [-.90,-.49,0,.49,.90]:line('bonnet.ramp',[ramp(t,f) for t in steps(23)],2,6)
    for s,l in S:
        part('Hood_Pins','FRONT')
        u=U(227)
        pinx=(391-tr.plan['ellipse_guides']['bonnet.pin.a']['center'][1])*P
        p=crown(u,s*pinx)
        lathe(p,(-.21,0,1),[(-7,35),(8,35),(12,32),(12,15),(18,10),(31,9)],24,True,key='bonnet.pin')
        rim([(p[0]+14*cos(t),s*pinx,p[2]+29+13*sin(t)) for t in angles(16)],4)
        cable=[]
        for t in steps(16):
            j,x,z=crown(mix(u,U0,t),s*mix(pinx,446,t))
            cable.append((j-17*t**4,x,z+29-19*t))
        j,x,h=cable[-1]
        line('bonnet.tether',cable+[(j-4,x,h-26),(j+5,x,h-39),(j+62,x,h-41)],4,8)
        part('Wipers','FRONT')
        def wiper(t,d):
            j,x,z=roof(U(797)+19*t+d,s*(.18+.72*t))
            return j-23,x,z+1
        line('wiper',[wiper(t,0) for t in steps(12)],6,8)
        tube([wiper(t,16) for t in steps(12)[3:]],7,8)
        lathe(wiper(0,0),(0,0,1),[(-34,15),(2,15),(7,10)],12,True)
        part('Mirror_'+l)
        W=(top('mirror.near')[:,1].max()-top('mirror.far')[:,1].min())*P/2
        m=tr.path('mirror')
        u0,u1=U(m[:,0].min()),U(m[:,0].max())
        j=(u0+u1)/2
        p=shoulder(j-18,s,.45)
        blob(p,(51,23,10),20,8)
        line('mirror.arm',[lerp(p,(j,s*(W-64),Z(258)),t) for t in steps(5)],13,10)
        rows=[]
        for d,f in [(.01,.21),(.04,.44),(.13,.65),(.28,.83),(.49,.95),(.69,1),(.84,.99),(.95,.95),(1,.87),(1,.79),(.95,.78)]:
            rows.append([(mix(u0,u1,d),s*(W-72+72*f*a),Z(252)+54*f*b) for a,b in oval(24,.88)])
        skin(rows,True,rev=s<0)
        for i in (0,6):mark('mirror',[r[i] for r in rows[:9]]+[r[i+12] for r in rows[8::-1]]+[rows[0][i]])
        mark('mirror.face',rows[7]+rows[7][:1])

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
        w=790 if front else 748
        scale=2*w/face_data(face_key)[1][0]
        mid=Z(tr.side['ellipse_guides']['lamp.rim']['fitted']['center'][1]) if front else 695
        h=face_data('grille.outer' if front else 'lamp1.outer.a')[1][1]*scale/2+8
        bottom=mid-h-30
        def face(x,z,d=0):
            a=abs(x)/w
            if front:
                j=U(122)+43*sat((mid+h-z)/(2*h))+95*a*a+53*a**8
            else:j=u-8-46*a*a-63*a**8-14*((z-mid)/125)**2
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
        for t in steps(5):
            row=[]
            for a,b in zip(outline,opening):
                j,x,z=lerp(a,b,t)
                f=smooth((b[2]-mid)/80)
                row.append((mix(j,mix(a[0],b[0],t*t),f),x,z-5*sin(t*pi)*f))
            rows.append(row)
        depth=151 if front else 60
        rows+=[ring(w-4,h-3,46,-11),ring(w-8,h-6,43,-29),ring(w-10,h-7,41,-depth*.69),ring(w-17,h-12,38,-depth)]
        grid(rows,True,rev=front)
        mark('lamp.recess' if front else 'tail.panel',opening+opening[:1])
        mark('bonnet.lip' if front else 'tail.deck',[p for p in outline if p[2]>mid+45])
        grid([[face(x,mid+z,-depth-1) for x in samples([-w+10,0,w-10],34)] for z in samples([-h+5,h-5],23)],rev=front)
        # The lower surface is a single wrapped U, with common vertices at
        # the two tangencies and closed cheek returns into the wheel wells.
        for s,l in S:
            stop=U(276 if front else 1886)
            stations=np.linspace(u,stop,19)
            def return_row(t):
                z=mix(bottom,low(u),t)
                origin=sidepoint(u,s,z)
                row=[]
                for f in steps(30):
                    x=origin[1]*f
                    j=face(x,z)[0]
                    if front:j+=135*smooth(t/.37)-48*smooth((t-.54)/.42)
                    else:j-=28*t+106*t*t
                    j=mix(j,origin[0],f**5)
                    row.append((j,x,z-(0 if front else 115)*t*(1-f**6)))
                return row
            patch=[return_row(t) for t in steps(12)]
            grid(patch,rev=front==(s<0))
            bottomrim=patch[-1]+[sidepoint(j,s,low(j)) for j in stations[1:]]
            def roll(p,t):
                j,x,z=p
                a=t*pi/2
                d=smooth((abs(j)-abs(stop))/260)
                return j-sign*48*d*(1-cos(a)),x*(1-.19*(1-cos(a))),z-(10 if front else 23)*sin(a)
            hem=[[roll(p,t) for p in bottomrim] for t in steps(6)]
            grid(hem,rev=front==(s<0))
            # The inner wall and end cap join along the exact rolled edge.
            target=[(j-sign*26,x*.95,z+96) for j,x,z in hem[-1]]
            grid([[lerp(p,q,t) for p,q in zip(hem[-1],target)] for t in steps(4)],rev=front==(s<0))
            grid([[lerp(row[-1],(row[-1][0]-sign*26,row[-1][1]*.95,row[-1][2]+96),t) for row in hem] for t in steps(4)])
            mark('dam' if front else 'tail.lower',bottomrim)
        if front:
            part('Front_Bumper','FRONT')
            # Plan-view bow with swept, progressively smaller side returns.
            bow=tr.plan_nose('bumper.upper')
            ub=U(tr.raw('side_left','bumper.upper')[:,0].min())
            wb=span('bumper.upper')
            zb=Z(502)
            a=[(ub+43+bow(wb*t),wb*t,zb+9*t**8) for t in steps(38)]
            a.extend([(mix(a[-1][0],U(269),t),mix(wb,828,t),zb+9*(1-t)) for t in steps(6)[1:]])
            centres=[(j,-x,z) for j,x,z in a[:0:-1]]+a
            rows=[]
            for i,(j,x,z) in enumerate(centres):
                v=np.array(centres[min(i+1,len(centres)-1)])-centres[max(0,i-1)]
                dx,dy=v[:2]/np.linalg.norm(v[:2])
                r=1-.28*smooth((j-U(210))/138)
                rows.append([(j-43*dy*p*r,x+43*dx*p*r,z+42*q*r) for p,q in oval(24,.85)])
            for idx in (0,-1):
                o=np.array(centres[idx])
                ext=[list(o+(np.array(rows[idx])-o)*f+[d,0,0]) for f,d in [(.88,17),(.58,28),(.26,34)]]
                rows=ext[::-1]+rows if idx==0 else rows+ext
            skin(rows,True)
            for key,i in [('bumper.upper',6),('bumper.lower',18),('bumper.plan',0)]:mark(key,[r[i] for r in rows])
            part('Grille','FRONT')
            for W,H,z,d in [(face_data('grille.outer')[1][0]*scale/2-7,h-14,mid,8),(face_data('intake')[1][0]*scale/2,41,Z(548),14)]:
                def grille(x,y,o):
                    if H>60:return face(x*(1+.029*y/H),z+y,o)
                    return (U(139)+73*(x/660)**4-o-.21*y,x,z+y)
                lip=[[grille(x,y,d+e) for x,y in rr(W+q,H+q,24+q,34,4,4)] for q,e in [(14,-70),(14,-8),(10,0),(3,0),(0,-4),(-1,-29)]]
                grid(lip,True,rev=True)
                mark('grille.outer' if H>60 else 'intake',lip[1]+lip[1][:1])
                if H>60:mark('grille.inner',lip[4]+lip[4][:1])
                for j in range(-int((W-8)/38),int((W-8)/38)+1):
                    tube([grille(j*38,y,d-17) for y in [-H,0,H]],1.6,5)
                for j in range(-int((H-4)/18),int((H-4)/18)+1):
                    tube([grille(x,j*18,d-16) for x in samples([-W,W],74)],1.5,5)
            for s,l in S:
                part('Intake_Uprights','FRONT')
                grid([[(U(141)+a-21*t,s*155+b,Z(574)+t*115) for a,b in rr(38,31,14,4,4,3)] for t in steps(6)],True)
            empty('Headlights','FRONT')
            lampx=(768-face_data('lamp.rim.a')[0][0])*scale
            lampz=mid
            for s,l in S:
                part('Bucket_'+l,'Headlights')
                origin=face(s*lampx,lampz,-53)
                profile=[(-81,104),(-78,118),(-57,119),(-23,117),(0,115),(14,111),(15,108)]
                lathe(origin,(-1,-.32*s,0),profile,48)
                for d in range(-55,11,9):
                    lathe(origin,(-1,-.32*s,0),[(d,114),(d+2,110),(d+5,114)],48)
                for x,z,r,d in [(lampx,lampz,np.mean(face_data('lamp.rim.a')[1])*scale/2,-53),(550,Z(548),33,25)]:
                    part(('Headlamp_' if r>50 else 'Auxiliary_')+l,'Headlights')
                    origin=face(s*x,z,d) if r>50 else grille(s*x,0,d)
                    lathe(origin,(-1,-.32*s,0),[(a*r,b*r) for a,b in [(-1.09,1.02),(-.14,1.04),(-.07,1.04),(.01,1.01),(.03,.96),(.02,.9),(-.04,.88),(-.02,.82),(.06,.74),(.12,.62),(.16,.49),(.19,.35),(.245,.23),(.255,.12)]],40 if r>50 else 20,True,key='lamp.rim' if r>50 else 'fog.rim')
        else:
            empty('Taillights','REAR')
            for s,l in S:
                for index in range(3):
                    part('Taillight_'+l+str(index+1),'Taillights')
                    pos,size=face_data('lamp%d.outer.a'%(3-index))
                    x0=s*(768-pos[0])*scale
                    rows=[[face(x0+x,mid+z,d) for x,z in rr(48-q,101-q,27-q*.5,4,8,4)] for q,d in [(0,-55),(0,-16),(3,-8),(10,-7),(14,-12),(14,-28),(20,-27),(21,-38)]]
                    grid(rows,True)
                    mark('tail'+str(index+1),rows[1]+rows[1][:1])
                    mark('lens'+str(index+1),rows[5]+rows[5][:1])
                    fill(rows[-1])
                    for offset in range(-20,21,5):
                        tube([face(x0+offset,mid+h,-35) for h in range(-73,74,18)],1.7,4)
            part('Fuel_Cap','REAR')
            lathe((u,0,mid),(1,0,0),[(-60,83),(-32,83),(-25,80),(-25,71),(-21,68),(-23,57)],40,True,key='fuel.cap')
            block((u-31,0,mid+89),(23,23,13),.4)
            rod((u-16,-20,mid+89),(u-16,20,mid+89),8,12,4)
            part('Rear_Bumper','REAR')
            rows=[]
            ub=U(tr.raw('side_left','tail.bumper')[:,0].max())
            topEdge=tr.graph(tr.path('bumper.upper',view='rear'))
            for t in samples([-1,-.98,-.94,-.86,-.32,-.24,0,.24,.32,.86,.94,.98,1],.021):
                a=abs(t);x=815*t
                cut=1-smooth((abs(x)-191)/53)
                r=1-.20*smooth((a-.91)/.09)
                j=ub-55+tailplan(x)-63*a**14
                raise_tip=(topEdge(768)-topEdge(768+590*t))*scale
                row=[]
                for v,h0 in rr(55,64,36,4,6,4):
                    row.append((j+v*(1-.85*a**15),x+.61*t**15*v-21*t**17,520+raise_tip+r*(h0*(1-.69*cut)+44*cut)))
                rows.append(row)
            for idx,sgn in [(0,-1),(-1,1)]:
                A=np.array(rows[idx]);C=A.mean(0)
                more=[list(C+(A-C)*r+[-d,sgn*d*.10,d*.09]) for d,r in [(8,.96),(15,.82),(20,.58),(22,.25)]]
                rows=more[::-1]+rows if idx==0 else rows+more
            skin(rows,True)
            for key,d in [('tail.bumper',0),('rear.upper',1),('rear.lower',-1)]:
                mark(key,[max(row,key=lambda p:p[2]*d if d else p[0]) for row in rows])
            part('Plate_Recess','REAR')
            rows=[[(ub+d-36*smooth((-z-57)/62),x,418+z) for x,z in rr(230-q,121-q,38-q*.47,14,6,3)] for q,d in [(0,-118),(0,-35),(7,3),(15,8),(23,2),(32,-18),(55,-18),(61,-8),(68,-8),(73,-23)]]
            grid(rows,True)
            for i,key in [(1,'plate.recess'),(7,'plate.frame'),(9,'plate.inner')]:mark(key,rows[i]+rows[i][:1])
            fill(rows[-1])
            for s,l in S:
                part('Rear_Bumper','REAR')
                lathe((ub-57,557*s,492),(1,0,0),[(-17,22),(14,22),(16,18)],16,True)
            rim([(ub-21,463+35*cos(a),465+35*sin(a)) for a in angles(24)],8)
            block((ub-40,463,500),(24,15,27))
    chin()
    diffuser()
    wing()

def chin():
    part('Splitter','FRONT')
    bow=tr.plan_nose('splitter')
    W=span('splitter')
    damsection=tr.section_shape('front','dam')
    rows=[]
    for t in samples([-1,-.93,-.79,0,.79,.93,1],.026):
        v=abs(t)
        rows.append([(U(154)+264*v**5+a*(1-.65*v**8),t*(723+45*v**4),Z(584)+119*v**8+b*(1-.15*v**6)) for a,b in rr(61,33,30,5,1,3)])
    skin(rows,True,rev=True)
    rows=[]
    bottom=Z(tr.raw('side_left','splitter')[:,1].max())
    for t in samples([-1,-.986,-.94,-.8,0,.8,.94,.986,1],.021):
        a=abs(t)
        lead=LEAD+bow(a*W)
        aft=U(265)-10*a**14
        rows.append([(mix(lead,aft,(p+1)/2),W*t,bottom+12+24*((1-p)/2)**6+8*a**12+z*240) for p,z in rr(1,.05,.032,12,2,3)])
    skin(rows,True,rev=True)
    mark('splitter',[min(row,key=lambda p:p[0]) for row in rows])
    def dam(t,f):
        a=abs(t)
        j=mix(LEAD+bow(W*a)+68,U(156)+266*a**6,f)+21*sin(pi*f)
        return j,t*mix(W-12,669+111*a**7,f),mix(bottom+22+17*(1-a*a),Z(596)+125*a**8,f)
    grid([[dam(t,f) for t in samples([-1,-.87,0,.87,1],.025)] for f in steps(10)],rev=True)
    for s,l in S:
        side=[[lerp(dam(s,f),(U(mix(264,298,f)),s*(W-12-41*f),mix(Z(651),Z(543),f)),t) for t in steps(6)] for f in steps(10)]
        grid(side,rev=s<0)
        mark('splitter.side',[r[-1] for r in side])
        def damcap(t,f):
            j,x,z=dam(s*t,1)
            return j+f*86,x*(1-.15*f),z+f*35
        grid([[damcap(t,f) for t in steps(31)] for f in steps(4)])
    part('Splitter_Stays','FRONT')
    for s,l in S:
        a=(U(77),s*413,Z(638));b=(U(134),s*392,Z(537))
        lathe(b,(-1,0,0),[(-43,28),(1,28),(5,23)],16,True)
        line('stay.outer',[lerp(a,b,t) for t in steps(9)],10,12)
        for p in [a,b]:lathe(p,(0,1,0),[(-19,15),(-12,20),(12,20),(19,15)],12,True)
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
                    return (mix(U(1912),mix(j1[1],j1[0],k)-15*i,t),s*x+b,mix(Z(606),z1[0],k)+7*t)
                rows.append([fin(b,v/78) for b,v in rr(10,78,7,2,6,2)])
            skin(rows,True)
            mark('diffuser.fin'+str(i+1),rows[-1]+rows[-1][:1])
        def tunnel(t,f):
            return mix(U(1912),j1[0]-30*f,t),s*mix(w0,w1,f),z1[0]+7*t*t-8*(2*f-1)**8
        grid([[tunnel(t,f) for f in steps(16)] for t in steps(12)],rev=s>0)
        line('diffuser',[tunnel(1,f) for f in steps(16)],10,12)
        grid([[(U(1912)+15*g,s*mix(w0,w1,f),234+150*g) for f in steps(38)] for g in steps(12)],rev=s<0)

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
        for j,z in bolts[:3]:
            lathe((j,s*(w+38+(we-w-38)*sat((j-TRAIL+373)/306)),z),(0,s,0),[(-6,11),(4,11),(6,6)],12,True)
        part('Wing_Mount_'+l,'REAR')
        x=s*(393-tr.plan['ellipse_guides']['wing.bolt.a']['center'][1])*P
        def foot(j):return cap(j,x)+10
        base=rail('wing.base',32)[:-1]
        rows=[[(j,x+d,max(z,foot(j)-20)) for j,z in base] for d in [-34,-28,0,28,34]]
        skin(rows,True)
        mark('wing.base',rows[0]+rows[0][:1])
        for j,z in bolts[3:]:
            lathe((j,x,z),(0,s,0),[(-37,13),(36,13),(39,8)],16,True)
        # Pierced web around the curved triangular lightening hole.
        hole=rail('wing.support.hole',32)[:-1]
        web=lift(tr.path('wing.support'))
        web=np.vstack([web,[web[-1,0],foot(web[-1,0])],[web[0,0],foot(web[0,0])],web[:1]])
        web[:,1]+=32*np.clip((web[:,1]-1060)/98,0,1)
        outside=resample(web,32)[:-1]
        # Align points by polar angle around the cutout for a regular flow.
        ctr=hole.mean(0)
        def radial(loop):
            a=np.arctan2(*(loop-ctr).T[::-1])
            return np.stack([np.interp(angles(40),a,k,period=2*pi) for k in loop.T],1)
        outer,inner=radial(outside),radial(hole)
        rows=[]
        for t,d in [(0,-12),(.04,-18),(.32,-18),(.68,-18),(.96,-18),(1,-13),(1,13),(.96,18),(.68,18),(.32,18),(.04,18),(0,12)]:
            rows.append([(j,x+d,z) for j,z in lerp(outer,inner,t)])
        grid(rows,True,True)
        for k,i in [('wing.support',0),('wing.support.hole',5)]:mark(k,rows[i]+rows[i][:1])
        for j in [U(1994),U(2020)]:
            lathe((j,x,1210),(0,s,0),[(-24,22),(24,22),(28,13)],16,True)

def details():
    for s,l in S:
        part('Door_Trim_'+l)
        def trim(key,w,b):
            outline=rail(key,32)[:-1]
            ctr=outline.mean(0)
            rows=[[(j,s*(w+d),z) for j,z in [lerp(ctr,p,t) for p in outline]] for d,t in [(-b,.82),(-b+4,1),(b-4,1),(b,.9)]]
            skin(rows,True)
            mark(key,rows[2]+rows[2][:1])
        trim('handle',844,14)
        for j in [U(1315),U(1370)]:
            lathe((j,805*s,Z(306)),(0,s,0),[(0,16),(21,16),(37,14)],16,True)
        lathe((U(1367),810*s,Z(334)),(0,s,0),[(0,13),(11,13),(16,10)],16,True,key='handle.lock')
        part('Rocker_'+l)
        rows=[[(j,s*x,low(j)+z) for x,z in [(730,-46),(765,-40),(776,-29),(780,-19),(767,-6),(741,2)]] for j in samples([U(725),U(1447)],32)]
        grid(rows,rev=s<0)
        mark('rocker',[r[-1] for r in rows])
        part('Side_Exhaust_'+l,'EXHAUST')
        po=[]
        for key in ('exhaust.inlet','exhaust.outlet'):
            x,y=tr.side['ellipse_guides'][key]['center']
            u,z=U(x),Z(y)
            w=(tr.plan['ellipse_guides'][key]['center'][1]-(tr.yb+tr.yt)/2)*P
            po.append((u,s*w,z))
        a,b=po
        w=(np.median(top('exhaust.bottom')[:,1])+np.median(top('exhaust.top')[:,1])-tr.yt-tr.yb)*P/2
        def station(j):
            return j,s*w,mix(a[2],b[2],(j-a[0])/(b[0]-a[0]))
        path=[a,(a[0]+25,s*(w+5),a[2]),station(a[0]+55)]+[station(j) for j in samples([a[0]+93,b[0]-140],40)]+[station(b[0]-99),(b[0]-55,s*(w+6),b[2]),b]
        tube(path,69,36)
        tube(path[::-1],59,36)
        for d,key in [(69,'exhaust.top'),(-69,'exhaust.bottom')]:
            mark(key,[(j,x,z+d) for j,x,z in path])
        for i,(a,b) in enumerate([(path[0],path[1]),(path[-1],path[-2])]):
            part(('Pipe_Front_' if i==0 else 'Pipe_Rear_')+l,'EXHAUST')
            lathe(a,Vector(a)-Vector(b),[(-12,71),(-2,71),(1,69),(1,63),(-8,59),(-13,59)],40,key='exhaust.outlet' if i else 'exhaust.inlet')
        part('Side_Exhaust_'+l,'EXHAUST')
        for i in (1,2):
            key='exhaust.collar'+str(i)
            p=tr.path(key)
            j=U((p[:,0].min()+p[:,0].max())/2)
            lathe(station(j),(1,0,0),[(-17,68),(-15,73),(-11,77),(12,77),(16,74),(17,68)],32,key=key)
            rod(station(j),(j,s*754,251),15,10,4)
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
