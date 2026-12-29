"""Grey shape study. Run from the repository root with Blender 4.5 in background."""
import bpy, numpy as np, math, os, sys, time
from mathutils import Vector
from pathlib import Path
start=time.time()
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
step=1.155
axes=[np.arange(lo,hi,step,dtype=np.float32) for lo,hi in [(-18,249),(-45,46),(-7,143)]]
field=np.full(tuple(map(len,axes)),1000,dtype=np.float32)

def block(c,r,k):
    pad=abs(k)+step*2
    sl=tuple(slice(np.searchsorted(a,v-w-pad),np.searchsorted(a,v+w+pad)) for a,v,w in zip(axes,c,r))
    return (field[sl],*[a[s].reshape(tuple(-1 if j==i else 1 for j in range(3)))-v for i,(a,s,v) in enumerate(zip(axes,sl,c))])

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
    i,j=np.searchsorted(axes[0],[xs[0],xs[-1]])
    x=axes[0][i:j]
    v=data[:,1:]
    slope=np.gradient(v,xs,axis=0)
    idx=np.searchsorted(xs,x,side='right')-1
    h=(xs[idx+1]-xs[idx])[:,None]
    t=(x-xs[idx])[:,None]/h
    values=v[idx]+(v[idx+1]-v[idx])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*slope[idx]-t*slope[idx+1])
    top,bot,rad,cy=(a[:,None,None] for a in values.astype('f').T)
    ry=np.maximum(rad,.1)
    rz=np.maximum((top-bot)/2,.1)
    yy=abs(axes[1][None,:,None]-cy)/ry
    zz=abs(axes[2][None,None,:]-(top+bot)/2)/rz
    blend(field[i:j],((yy**p+zz**p)**(1/p)-1)*np.minimum(ry,rz),k)

loft([(42,92,91,1,0),(46,104,73,11,0),(54,118,62,18,0),(65,128,56,22,0),
      (76,129,56,24,0),(90,125,60,24,0),(106,121,68,20,0),(123,119,79,15,0),
      (135,120,82,15,0),(149,122,79,19,0),(159,120,78,20,0),(170,112,85,14,0),
      (175,100,99,1,0)],3)
# Neck rises into withers
egg((51,0,99),(34,16,18),5,23)
egg((44,0,91),(25,13,14),4,-27)
egg((56,0,78),(15,17,21),5,-16)
for s in [-1,1]:
    egg((48,s*13,105),(26,5.6,7),2.6,29,2,s*6)
    egg((44,s*13,93),(22,5.6,6),2,-27,2,s*10)
    egg((57,s*10,74),(12,10,18),2.6,-28)
    egg((91,s*18,92),(25,6.5,22),5,13)
    egg((123,s*11,111),(29,6,8),5,-2)
axes[0]+=10
# Skull and long rectangular muzzle
egg((34,0,98),(17,16,15),4,11,2.3)
egg((31,0,88),(15,16,13),4,12)
egg((18,0,87),(16,11,9.6),2,11,3.6)
egg((19,0,78),(16,11,7.5),2,9,3)
egg((4.3,0,88.5),(5.2,11,5.5),.7,13,3.3)
for s in [-1,1]:
    egg((30,s*12,89),(11,6,11),2,12,2.4)
    egg((13,s*10,82.5),(11,5.1,8),1.6,8,2.7)
    # Eye socket, lid and supraorbital ridge
    egg((21,s*12,98),(6.5,5.5,4.6),-1.6,9)
    egg((23,s*12,102.6),(8,5,3.1),1.3,23,2.3,s*20)
    egg((19.6,s*11.6,98),(4.9,4.6,3.8),.9)
    egg((23,s*13,94),(6,3.4,2.8),1.4,12,2,s*14)
    egg((0,s*6.5,88.5),(2.6,2.6,1.8),-.7,19,2,s*12)
    # Swept ears
    tendon((33,s*13,105),(52,s*23,120),7.6,1.55,1.6,.65)
    egg((41,s*18,111),(13,3.6,6),1.5,36,2,s*31)
    egg((40,s*21,112),(10,2.9,4),-1,36,2,s*31)
    # Lip seam
    tendon((3,s*9,75.7),(15,s*14.3,76.7),1.25,1.5,-.7,2.5)
    tendon((15,s*14.3,76.7),(29,s*17,83),1.5,1.1,-.7,2.5)
tendon((3,10,75.7),(3,-10,75.7),1.7,1.7,-.75)
axes[0]-=10
# Tail
loft([(156,111,108,1,0),(165,115,99,8,0),(179,108,94,6.8,1),(195,93,82,5.4,2),
      (215,78,70,4,3),(224,72,66,3,3),(229,68,65,1.6,3),(230.5,67,66.8,.1,3)],4)

def paw(x,y,size):
    # x is the centre of the carpal pad
    egg((x,y,6),(9*size,8*size,6.5),1.9,-5,2.5)
    for i in (-1.5,-.5,.5,1.5):
        egg((x-(10-abs(i)*2)*size,y+i*4*size,4.5),(6.9*size,2.65*size,5.2),1.05,10,2.4)
    for i in (-1,0,1):
        egg((x-13*size,y+4*i*size,7),(5,.7,4),-.42,17)

for s in [-1,1]:
    near=s==-1
    def L(x,y,z):return (x,s*y,z)
    # Scapula, deltoid, triceps and point of elbow
    d=-3 if near else 5
    sh=L(56+d,21,87)
    el=L(67+2*d,22,58)
    egg(L(66+d,22,102),(26,10.5,13),3,55)
    egg(L(59+d,26,91),(12,8,15),2,42)
    egg(L(72+d,23,82),(13,9,24),2.7,-12+d*2)
    tendon(sh,el,12,8,4,.86)
    egg(L(63+1.4*d,27,74),(19,6,8),1.8,-63+d*2)
    wr=L(31 if near else 81,25,22)
    foot=L(25 if near else 81,26,9)
    tendon(el,wr,7.4,4.5,2.5,.85)
    tendon(L(el[0]-4,22,62),L(wr[0]-1,23,30),6.8,3.8,2,.84)
    egg(wr,(5.4,5,6.4),1.6,12)
    tendon(wr,foot,4.8,5.7,1.6,.94)
    paw(foot[0],foot[1],1.04)
    # Pelvis, stifle, hock and metatarsals
    hip=L(154 if near else 148,17,98)
    knee=L(141 if near else 122,17,62)
    hock=L(184 if near else 149,15,33)
    heel=L(179 if near else 139,14,9)
    egg(hip,(20,12,21),5,16)
    tendon(hip,knee,18,10,4,.75)
    egg(L(146 if near else 136,22,84),(26,9,13),2,61 if near else 52)
    tendon(L(164 if near else 158,16,96),L(knee[0]+13,20,62),12,7,2,.81)
    tendon(knee,hock,9,4.3,2.7,.81)
    tendon(L(knee[0]+12,18,65),L(hock[0]-5,20,38),9,4,2,.79)
    egg(hock,(5.6,4.5,6),1.6)
    tendon(hock,heel,4.5,4.8,1.6,.92)
    paw(heel[0],heel[1],.94)
    tendon(L(165 if near else 156,21,101),L(knee[0]+13,22,69),7,4.5,2,.9)
    egg(L(42,16,95),(16,4.3,4.4),1.8,-29,2,s*13)
    egg(L(56+d,28,94),(16,6,6.5),1.8,58)
    egg(L(74+d,28,86),(19,4.9,7),2.1,78)
    egg(L(157 if near else 148,25,87),(20,5.8,7.4),2.2,69 if near else 48)
    egg(L(54,10,74),(9,7,15),2,-24)
field[:]=np.maximum(field,-axes[2][None,None,:])
# Dual surface nets. Each crossing contributes to four neighbouring cells.
def mesh_field(f):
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
    for a in [.47,.47,.45,-.38,.45,-.38]:
        pos+=a*(np.array([np.bincount(idx,q[adj])/counts for q in pos.T]).T-pos)
    return pos*step+[a[0] for a in axes],quads

# Close only sub-grid pinholes, avoiding tunnels in shallow incisions.
# Diffuse local features that fall below the grid resolution.
best=None
smooth=field.copy()
for iteration in range(12):
    if iteration:
        for axis in range(3):
            section=np.moveaxis(smooth,axis,0)
            section[1:-1]=.18*(section[:-2]+section[2:])+.64*section[1:-1]
    pos,quads=mesh_field(smooth.copy())
    edges=np.sort(np.stack((quads.ravel(),np.roll(quads,1,axis=1).ravel()),axis=1),axis=1)
    err=abs(len(pos)-len(quads)-2)+abs(np.unique(edges,axis=0).shape[0]-2*len(quads))
    if best is None or err<best[0]: best=(err,pos,quads,iteration)
    if not err: break
_,pos,quads,iteration=best
print('Geometry smoothing',iteration,flush=True)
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
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-.04))
floor=bpy.context.object
floor.name='Studio floor'
mat(floor,.64)
world=bpy.data.worlds.new('Soft fill')
scene.world=world
world.color=(.4,)*3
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
light('Softbox',(-230,-135,310),155,2160000)
light('Strip',(120,135,200),110,1600000)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_end=2000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=4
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
views={'left':((4,0,65),(0,-1,0),270),'front':((-40,0,65),(-1,0,0),269),
       'three-quarter':((-9,0,61),(-.49,-1,.27),292),'top':((4,0,0),(0,0,1),270)}
for name,(target,direction,width) in views.items():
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
    bpy.ops.render.render(write_still=True)
    print('Done',name,time.time()-start,flush=True)

