"""Grey shape study. Run from the repository root with Blender 4.5 in background."""
import bpy, numpy as np, math, os, sys, time
from mathutils import Vector
from pathlib import Path
start=time.time()
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
# Vary cell size along the body, keeping the fine grid local to the snout and eyes.
step=float(next((a[5:] for a in args if a.startswith('step=')),1.53))
xx=[-21.]
while xx[-1]<244:
    xx.append(xx[-1]+np.interp(xx[-1],[18,40],[1.09,1])*np.interp(xx[-1],[-16,-8,4,16,26,48,97,112,195,226],[.43,.49,.65,.58,.91,step,step,step,step,1.05]))
xg=np.array(xx,dtype='f')[:,None,None]
pitch=np.interp(xg,[-16,-9,5,15,23,46],[.42,.5,.6,.54,.82,step]).astype('f')
pitch*=np.interp(xg,[22,43],[1.105,1])
yg=np.arange(-75,76,dtype='f')[None,:,None]*pitch
iz=np.arange(-109,67,dtype='f')[None,None,:]
zg=94.29+iz*pitch+np.minimum(iz+54,0)*(step-pitch)
zg-=np.clip(16-zg,0,100)*(-.38)
# Add enough rows for the lowest cells under the extended forefoot.
field=np.full((len(xx),yg.shape[1],zg.shape[2]),1000,dtype='f')
def extent(mask):
    ii=np.flatnonzero(mask)
    return slice(ii[0],ii[-1]+1) if len(ii) else slice(0,0)
def block(c,r,k):
    a,b,h=c
    u,v,w=np.array(r)+abs(k)+step*2
    i=extent(abs(xg[:,0,0]-a)<u)
    j=extent(np.any(abs(yg[i,:,0]-b)<v,axis=0))
    l=extent(np.any(abs(zg[i,0,:]-h)<w,axis=0))
    return field[i,j,l],xg[i]-a,yg[i,j]-b,zg[i,:,l]-h


def blend(f,d,k):
    if k<0:
        f[:]=np.maximum(f,-d)+np.maximum(-k-np.abs(f+d),0)**2/(-4*k)
    else:
        f[:]=np.minimum(f,d)-np.maximum(k-np.abs(f-d),0)**2/(4*k)

# Axes along the long direction, across the animal, and perpendicular in profile.
def egg(c,r,k=3,angle=0,p=2,yaw=0,roll=0):
    a,b,t=np.radians([angle,yaw,roll])
    u=np.array([np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)])
    v=np.array([-np.sin(b),np.cos(b),0])
    w=np.cross(u,v)
    rot=np.array([u,v*np.cos(t)+w*np.sin(t),w*np.cos(t)-v*np.sin(t)])
    f,x,y,z=block(c,np.linalg.norm(rot*np.array(r)[:,None],axis=0)*(1.22 if p>2 else 1),k)
    q=[abs(x*i+y*j+z*l)/s for (i,j,l),s in zip(rot,r)]
    d=(sum(j**p for j in q)**(1/p)-1)*min(r)
    blend(f,d,k)

def tendon(A,B,ra,rb,k=2,wide=1):
    a,b=np.array(A),np.array(B)
    u=b-a
    f,x,y,z=block((a+b)/2,abs(u)/2+max(ra,rb)*max(wide,1),k)
    t=np.clip((x*u[0]+y*u[1]+z*u[2])/u.dot(u),-.5,.5)
    blend(f,np.sqrt((x-u[0]*t)**2+((y-u[1]*t)/wide)**2+(z-u[2]*t)**2)-(ra+rb)*.5-t*(rb-ra),k)

# Torso sections give dorsal line, sternum, and rib width independently.
def loft(data,k,p=2):
    data=np.array(data)
    xs=data[:,0]
    i,j=np.searchsorted(xg[:,0,0],[xs[0],xs[-1]])
    x=xg[i:j,0,0]
    v=data[:,1:]
    slope=np.gradient(v,xs,axis=0)
    idx=np.searchsorted(xs,x,side='right')-1
    h=(xs[idx+1]-xs[idx])[:,None]
    t=(x-xs[idx])[:,None]/h
    values=v[idx]+(v[idx+1]-v[idx])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*slope[idx]-t*slope[idx+1])
    top,bot,rad,cy=(a[:,None,None] for a in values.astype('f').T)
    ry=np.maximum(rad,.1)
    rz=np.maximum((top-bot)/2,.1)
    yy=abs(yg[i:j]-cy)/ry
    zz=abs(zg[i:j]-(top+bot)/2)/rz
    blend(field[i:j],((yy**p+zz**p)**(1/p)-1)*np.minimum(ry,rz),k)

loft([(42,92,91,1,0),(46,104,73,11,0),(54,118,62,18,0),(65,128,56,22,0),
      (76,129,56,24,0),(90,125,60,24,0),(106,121,68,20,0),(123,119,79,15,0),
      (135,120,82,15,0),(149,122,79,19,0),(159,120,78,20,0),(170,112,85,14,0),
      (175,100,99,1,0)],3)
# Sternum, throat and paired neck muscles
egg((49,0,99),(38,18.5,19),6,22)
egg((44,0,91),(25,15,14),4,-23)
egg((57,0,79),(14,15,20),6,-16)
for s in [-1,1]:
    egg((48,s*14,105),(28,6.5,7.6),3,27,2,s*8)
    egg((44,s*13,94),(23,6.9,6),2,-23,2,s*11)
    egg((56,s*9,75),(12,9,16),3,-26)
    egg((91,s*18,92),(25,6.5,22),6,13)
    egg((123,s*11,111),(29,6,8),6,-2)
    egg((72,s*15,108),(30,12,12),6,-5)
    egg((147,s*14,105),(24,11,12),5,5)
# Cranial dome, masseter and chin
egg((24.5,0,98.4),(16.7,16.3,15.7),3,8,2.3)
egg((23,0,88),(16,15,12),3,15)
egg((8,0,77.2),(21,8.1,7.2),2,6,2.9)
egg((16,0,82),(15,12,9),3,21)
# Bridge, lip and nasal planum
egg((3,0,86.4),(16.2,9.2,9.0),2.4,7,3.25)
egg((5,0,91),(14,7.2,5.2),2.3,9,2.4)
for s in [-1,1]:
    egg((21,s*12.2,89.4),(11.8,6.1,11.7),2.4,17,2.15,s*12)
    egg((17,s*13.6,94),(10.8,4.1,4.6),1.7,12,2,s*19)
    egg((1,s*7.4,82.7),(14.9,3.3,7.6),1.8,-5,2.55,s*5)
    egg((10,s*9,82),(7,3,7),1.7,16,2,s*20)
    # Supraorbital ridge sweeps up and out from the stop
    tendon((9.2,s*4,101.75),(15.7,s*14,105.2),2.8,3.05,2.55)
    egg((15,s*10.2,105.9),(8,5.2,4.1),2.8,18,2,s*28)
    egg((11,s*11.5,96.6),(6.5,3.6,2.5),1.55,11,2,s*49)
    # Sculpt a tapered opening and seat the globe behind its rim.
    f,x,y,z=block((10.25,s*11.1,99.4),(9,9,7),2)
    y=y*s
    u=.61*x+.792*y
    n=-.792*x+.61*y
    h=z-.235*u
    edge=(abs(u/4.85)**1.68+abs(h/1.89)**1.38-1)*1.65
    blend(f,np.maximum(edge,abs(n-.45)-4.6),-.62)


    for side in (-1,1):
        t=np.clip(u/4.8,-1,1)
        rim=side*(2.08-1.46*t*t)
        ring=np.sqrt((n-.47+1.72*t*t+.19*z)**2+(h-rim)**2)
        blend(f,np.maximum(ring-(.94 if side<0 else 1.26),abs(u)-4.42),.56)
    opening=(abs(u/4.75)**1.66+abs((h+.07)/2.35)**1.42-1)*1.84
    blend(f,np.maximum(opening,abs(n-1.85)-4.12),-.41)
    blend(f,np.sqrt(u*u+z*z+(n+5.32)**2)-5.42,.24)
    # Pinna with curved outer margin, folded lower edge and recessed bowl
    f,x,y,z=block((35,s*18,114),(16,11,15),2)
    u=.81*x+.586*z
    h=.81*z-.586*x
    t=np.clip((u+13)/28,0,1)
    height=7.35*(1-t**1.55)**.83+.38
    h=h+.7+1.18*np.sin(4.6*t)
    n=s*y+3.85-10.2*t-1.4*np.sin(3*t)-.18*h-.048*h*h
    wall=1.28+2.25*(1-t)**3+.47*np.exp(-((h-.72*height)/1.6)**2)
    blend(f,np.maximum(np.maximum(-13-u,u-15),(np.sqrt((h/height)**2+(n/wall)**2)-1)*wall),1.52)
    tendon((25,14*s,106),(34,18*s,104),4.15,2.2,1.8)
    tendon((24,13*s,108),(31,16*s,113),4.35,2.48,2.1)
    egg((26.8,s*15.6,109.6),(6,3.2,3.3),1.65,32,2,s*23)

egg((-13.5,0,89.6),(3.6,8.1,4.7),1.08,10,2.6)
for s in [-1,1]:
    egg((-13.9,s*5.85,90.1),(2.9,2.95,3.65),.7,8)
    egg((-16.25,s*5.25,90.8),(2.85,1.93,1.56),-.4,-9,2,-s*24,s*21)
    tendon((-16.2,s*5.9,90.8),(-14.5,s*8.8,88.9),.97,.5,-.32)
tendon((-17,0,91),(-16.15,0,86),.55,.62,-.26)
tendon((-16.15,0,86),(-12.3,0,78),.62,.67,-.35)
# Hanging flews and the recess between jaw and upper lip
f,x,y,z=block((1,0,78),(20,20,9),1)
x=x+1
lip=76.3-1.02*np.exp(-((x-7)/5.7)**2)+.004*x+.019*np.maximum(x-9,0)**2+2.3*np.exp(-((x+7)/4.5)**2)
gap=1.01+1.06*np.exp(-((x+7)/4.7)**2)
d=np.maximum(abs(z+78-lip)-gap,np.minimum(x+10.8,6.6+.56*np.maximum(x-6,0)-abs(y)))
blend(f,np.maximum(d,x-17.9),-.61)
for s in [-1,1]:
    tendon((-6.6,s*8.1,82.6),(-6.1,s*8.1,77.8),1.92,.71,.41)
    tendon((13,s*12,76),(17.5,s*16,77.4),1.1,.78,-.62)
# Long low tail
loft([(154,111,108,1,0),(165,115,96,9.1,0),(179,107,91,7.7,1),(195,91,79,5.8,2),
      (214,76,68,3.9,3),(226,70,65,2.5,3),(231,67,64,1.6,3),(232.5,65.6,65.3,.2,3)],4)

def paw(x,y,size):
    egg((x+.1,y,5.1),(6.5*size,6*size,5.5),1.6,-12,2.3)
    egg((x+3,y,2.6),(4*size,5.5*size,3.1),1.25)
    for i in (-1.5,-.5,.5,1.5):
        a=x-(8.4-abs(i)*1.9)*size
        b=y+i*3.65*size
        egg((a,b,4.15),(5.45*size,2.08*size,5.6-abs(i)*.92),.75,22,2.25,i*-4)
        tendon((a-4*size,b,3.5),(a-7.25*size,b+i*.25,1.55),1.62,1.15,.42,.85)
    for i in (-1,0,1):
        tendon((x-13*size,y+3.65*i*size,2.5),(x-5*size,y+3.65*i*size,9.2),.85,.63,-.32)
for s in [-1,1]:
    near=s==-1
    def L(x,y,z):return (x,s*y,z)
    d=-3 if near else 5
    sh=L(56+d,21,87)
    el=L(67+2*d,22,58)
    egg(L(66+d,21,102),(26,10.5,13),5,55)
    egg(L(59+d,25,91),(12,8,15),3,42)
    egg(L(72+d,22,82),(13,9.7,24),4,-12+d*2)
    tendon(sh,el,12,7.5,4,.86)
    egg(L(63+1.4*d,26,74),(19,6,8),2.3,-63+d*2)
    wr=L(31 if near else 81,25,22)
    foot=L(25 if near else 81,26,8)
    tendon(el,wr,7.8,3.93,2.9,.81)
    tendon(L(el[0]-3,22,63),L(wr[0]+(5 if near else -1),24,30),6.6,3.7,2.45,.87)
    tendon(L(el[0]-3,26.5,59),L(wr[0]-.6,27,22),3.1,1.43,1.5,.83)
    egg(L(el[0]+2.6,21,60),(6,5,6.2),1.7)
    egg(wr,(4.9,4.2,5.3),1.4,12)
    tendon(wr,foot,3.88,4.47,1.65,.94)
    paw(foot[0],foot[1],1.02)
    hip=L(154 if near else 148,17,98)
    knee=L(141 if near else 122,17,62)
    hock=L(184 if near else 149,15,33)
    heel=L(179 if near else 139,14,8)
    egg(hip,(20,12,21),6,16)
    tendon(hip,knee,18,10,5,.75)
    egg(L(146 if near else 136,22,84),(26,9,13),3,61 if near else 52)
    tendon(L(164 if near else 158,16,96),L(knee[0]+13,20,62),12,7,3,.81)
    tendon(knee,L(hock[0]-2,15,31),8.8,3.4,2.4,.82)
    tendon(L(knee[0]+10,18,65),L(hock[0]-11,16,41),8.1,3.6,1.85,.77)
    tendon(L(knee[0]+17,16,64),L(hock[0]+2.7,15,35),3.9,2.1,1.15,.86)
    if not near:
        tendon(L(134,16,59),L(148,15,36),4.2,2.6,1.35,.72)
    egg(hock,(5,4.2,5.1),1.4)
    tendon(hock,heel,3.7,4.16,1.8,.93)
    paw(heel[0],heel[1],.96)
    tendon(L(165 if near else 156,21,101),L(knee[0]+13,22,69),7,4.5,2,.9)
    egg(L(42,16,95),(16,4.3,4.4),2,-29,2,s*13)
    egg(L(56+d,27,94),(16,6.6,6.5),2.3,58)
    egg(L(74+d,27,86),(19,5.6,7),2.5,78)
    egg(L(157 if near else 148,25,87),(20,6,7.4),2.2,69 if near else 48)
field[:]=np.maximum(field,-zg)

# Dual surface nets. Each crossing contributes to four neighbouring cells.
def mesh_field(f):
    inside=f<0
    # Suppress isolated pockets in the lips, ears and toe creases.
    for rep in range(3):
        density=sum(np.roll(inside,shift,axis=axis).astype('i1') for axis in range(3) for shift in (-1,1))
        f[(density>=5)&~inside]=-.15
        f[(density<=1)&inside]=.15
        inside=f<0
    # Resolve ambiguous checkerboard faces at the grid scale.
    for _ in range(4):
        for axis in range(3):
            v=np.moveaxis(inside,axis,0)
            a,b,c,d=v[:,:-1,:-1],v[:,1:,:-1],v[:,1:,1:],v[:,:-1,1:]
            ids=np.where((a==c)&(b==d)&(a!=b))
            A=np.moveaxis(f,axis,0)
            for i,j,l in zip(*ids):
                tile=A[i,j:j+2,l:l+2]
                m=np.unravel_index(abs(tile).argmin(),tile.shape)
                tile[tile>0]=-.12
            inside=f<0
        # Repair diagonally opposed corners in a cube.
        import itertools
        cubes=[inside[i:i+inside.shape[0]-1,j:j+inside.shape[1]-1,l:l+inside.shape[2]-1] for i,j,l in itertools.product(range(2),repeat=3)]
        count=sum(c.astype('i1') for c in cubes)
        for i in range(4):
            m=((count==2)&cubes[i]&cubes[7-i])|((count==6)&~cubes[i]&~cubes[7-i])
            for x,y,z in zip(*np.where(m)):
                tile=f[x:x+2,y:y+2,z:z+2]
                if count[x,y,z]==6:tile[tile>0]=-.15
                else:tile[tile<0]=.15
        inside=f<0
    faces=[]; points=[]
    for axis in range(3):
        u,v,w=np.roll(np.eye(3,dtype=int),-axis,axis=0)
        inds=np.stack(np.nonzero(np.diff(inside,axis=axis)),axis=1)
        da=f[tuple(inds.T)]
        db=f[tuple((inds+u).T)]
        points.append(inds+(da/(da-db))[:,None]*u)
        quad=inds[:,None,:]-np.array([[0,0,0],v,v+w,w])
        quad[da>0]=quad[da>0,::-1]
        faces.append(np.ravel_multi_index(quad.transpose(2,0,1),f.shape))
    _,idx=np.unique(np.concatenate(faces),return_inverse=True)
    quads=idx.reshape(-1,4)
    idx=idx.ravel()
    counts=np.bincount(idx)
    pos=np.array([np.bincount(idx,np.repeat(q,4))/counts for q in np.concatenate(points).T]).T
    adj=np.roll(quads,1,axis=1).ravel()
    for a in [.47,.47,.46,.43,-.38,.45,-.38]:
        pos+=a*(np.array([np.bincount(idx,q[adj])/counts for q in pos.T]).T-pos)
    a,b,c=pos.T
    i,j,l=pos.astype(int).T
    def mix(q,t):return q[0]+(q[1]-q[0])*t
    def interp(g,J,L,t):
        return mix([mix([g[I,J[0],L[0]],g[I,J[1],L[1]]],t) for I in (i,i+1)],a-i)
    return np.column_stack((mix([xg[i,0,0],xg[i+1,0,0]],a-i),interp(yg,[j,j+1],[0,0],b-j),interp(zg,[0,0],[l,l+1],c-l))),quads



pos,quads=mesh_field(field)
# Shallow sculpted separations, faded before the ends of each muscle.
x,y,z=pos.T
for s in [-1,1]:
    def line(a,b,width,depth,limit,bend=0):
        u,v=np.subtract(b,a)
        t=((x-a[0])*u+(z-a[1])*v)/(u*u+v*v)
        h=((z-a[1])*u-(x-a[0])*v)/np.hypot(u,v)-4*bend*t*(1-t)
        y[:]-=s*depth*np.sin(np.pi*np.clip(t,0,1))**1.4*np.exp(-(h/width)**2)*np.clip((s*y-limit)/5,0,1)
    d=-3 if s<0 else 5
    line((49+d,91),(74+d,121),3.2,-1.26,19,-2)
    line((55+d,66),(61+d,90),2,1.16,22,-3)
    line((53+d,79),(81+d,118),2.4,2.15,23,-2)
    line((56+d,87),(71+d,61),1.9,1.54,22,1.6)
    line((67+d,71),(84+d,109),2.4,1.6,22,2)
    line((31,105),(47,84),1.75,1.52,12,-2.4)
    line((39,109),(52,88),1.72,1.38,13,-2.7)
    line((93,72),(108,111),2.45,.56,14,-3)
    line((100,75),(114,110),2.45,.61,13,-2.3)
    line((107,78),(120,109),2.45,.53,12,-2)
    line((117,85),(143,105),3.1,-1.25,12,2)
    r=0 if s<0 else -14
    line((139+r,60),(156+r*.6,110),2.75,1.68,20,-3)
    line((150+r,61),(168+r*.6,103),2.75,1.48,19,-1)
    line((134+r,63),(148+r*.6,106),4,-.97,21,-2)

    a=141 if s<0 else 122
    b=184 if s<0 else 149
    line((a+9,62),(b-1,34),1.8,1.42,14,-2)
    line((a+6,56),(b-3,33),2.2,-.97,14,-.8)
    line((58 if s<0 else 73,58),(31 if s<0 else 81,23),1.7,1.09,22,-1.3)
# Taper raised ear tips away from the neck and feather out the brisket.
x+=1.36*np.exp(-(y/1.35)**2-((x-10)/6)**2-((z-106)/5.2)**2)
z+=3.85*np.clip((abs(y)-16)/6,0,1)*np.clip((z-109)/12,0,1)*np.exp(-((x-42)/11)**2)
x+=3.65*np.exp(-((x-45)/8)**2-((z-65)/9)**2)
# Discard any disconnected sub-voxel pieces left inside the toe cuts.
links=[[] for v in pos]
for i,j in zip(quads.ravel(),np.roll(quads,1,axis=1).ravel()):links[i].append(j)
keep=np.zeros(len(pos),bool)
stack=[int(x.argmin())]
while stack:
    i=stack.pop()
    if not keep[i]:
        keep[i]=True
        stack.extend(links[i])
quads=(keep.cumsum()-1)[quads[keep[quads[:,0]]]]
pos=pos[keep]
pos[:,2]-=pos[:,2].min()
pos[:,0]-=106
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
mesh=bpy.data.meshes.new('Hound clay')
mesh.from_pydata(pos.tolist(),[],quads.tolist())
mesh.update()
mesh.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype=bool))
obj=bpy.data.objects.new('Emblem_Hound',mesh)
scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
import bmesh
bm=bmesh.new()
bm.from_mesh(mesh)
print('Geometry',len(quads),pos.ptp(axis=0) if hasattr(pos,'ptp') else np.ptp(pos,axis=0),'nonmanifold',sum(not v.is_manifold for v in bm.verts),'Euler',len(bm.verts)-len(bm.edges)+len(bm.faces),time.time()-start,flush=True)
bm.verts.ensure_lookup_table()
seen=set()
for v in bm.verts:
    if v.index in seen:continue
    stack=[v]; seen.add(v.index); n=0
    while stack:
        cur=stack.pop(); n+=1
        for e in cur.link_edges:
            w=e.other_vert(cur)
            if w.index not in seen:seen.add(w.index);stack.append(w)
    print('Geometry shell',n,tuple(round(x,1) for x in v.co))
print('Geometry issues',[(tuple(round(x,1) for x in v.co),len(v.link_faces)) for v in bm.verts if not v.is_manifold][:12],flush=True)
from mathutils.bvhtree import BVHTree
bm.faces.ensure_lookup_table()
tree=BVHTree.FromBMesh(bm)
print('Geometry intersections',sum(1 for i,j in tree.overlap(tree) if not set(bm.faces[i].verts).intersection(bm.faces[j].verts)),flush=True)
bm.free()

def mat(ob,g):
    m=bpy.data.materials.new(ob.name+' grey')
    m.diffuse_color=(g,g,g,1)
    m.roughness=.66
    ob.data.materials.append(m)
mat(obj,.21)
stage=bpy.data.curves.new('Backdrop','CURVE')
stage.dimensions='2D'
stage.fill_mode='BOTH'
border=stage.splines.new('POLY')
border.points.add(3)
for point,(a,b) in zip(border.points,[(-1500,-1500),(1500,-1500),(1500,1500),(-1500,1500)]):
    point.co=(a,b,0,1)
border.use_cyclic_u=True
floor=bpy.data.objects.new('Studio floor',stage)
floor.location.z=-.04
scene.collection.objects.link(floor)
floor.hide_set(True)
mat(floor,.64)
world=bpy.data.worlds.new('Soft fill')
scene.world=world
world.color=(.52,)*3
def aim(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,size,power):
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object
    l.name=name
    l.data.energy=power
    l.data.shape='DISK'
    l.data.size=size
    aim(l,(0,0,60))
light('Softbox',(-145,-210,276),110,1980000)
light('Strip',(135,96,195),85,1820000)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_end=2000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=2 if draft else 3
scene.cycles.use_denoising=True
scene.cycles.max_bounces=1
scene.cycles.use_fast_gi=True
scene.cycles.ao_bounces=1
world.light_settings.distance=55
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=50 if draft else 100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
views={'left':((2,0,65),(0,-1,0),274),'front':((-40,0,65),(-1,0,0),269),
       'three-quarter':((-9,0,61),(-.49,-1,.27),292),'top':((2,0,0),(0,0,1),270),
       'head':((-91,0,98.5),(-.87,-1,.14),122),'head_front':((-91,0,97.8),(-1,0,.015),117),
       'profile':((-91,0,97.8),(0,-1,0),117)}
for name,(target,direction,width) in views.items():
    if name=='profile' and name not in args:continue
    scene.render.resolution_percentage=50 if draft or name=='profile' else 100
    if args and name not in args and 'all' not in args:continue
    cam.location=Vector(target)+Vector(direction)*500
    aim(cam,target)
    cam.data.ortho_scale=width
    scene.render.filepath='//'+name+'.png' if name=='three-quarter' and not draft else str(root/(name+'.png'))
    if name=='three-quarter' and not draft:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                region=area.spaces.active.region_3d
                region.view_distance=270
                region.view_location=(0,0,60)
                region.view_rotation=cam.rotation_euler.to_quaternion()
                area.spaces.active.overlay.show_overlays=False
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'hound.blend'))
    scene.render.filepath=str(root/(name+'.png'))
    if time.time()-start>65:break
    bpy.ops.render.render(write_still=True)
    print('Done',name,time.time()-start,flush=True)


if not args or 'left' in args or 'all' in args:
    target,direction,width=views['left']
    cam.location=Vector(target)+Vector(direction)*500
    aim(cam,target)
    cam.data.ortho_scale=width
    scene.render.resolution_percentage=45
    floor.hide_render=True
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    world.color=(1,)*3
    obj.data.materials[0].use_nodes=True
    nt=obj.data.materials[0].node_tree
    nt.links.new(nt.nodes.new('ShaderNodeEmission').outputs[0],nt.nodes.get('Material Output').inputs[0])
    next(n for n in nt.nodes if n.type=='EMISSION').inputs[1].default_value=0
    scene.cycles.samples=1
    scene.cycles.use_denoising=False
    scene.render.filepath=str(root/'silhouette.png')
    bpy.ops.render.render(write_still=True)


