import runpy,sys,time,bpy,numpy as np,math,bmesh
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
start=time.time()
mode=sys.argv[-1]
sys.argv=['build_hound.py','--','metal']
data=runpy.run_path(str(root/'build_hound.py'))
obj=data['obj']
P=data['pos']
print('bounds',P.min(0),P.max(0))
for a in (-1,1):
    for b in (-1,1):
        foot=P[(P[:,0]*a>0)&(P[:,1]*b>0)&(P[:,2]<2)]
        print('foot',foot.min(0),foot.max(0))
scene=bpy.context.scene
for ob in list(scene.objects):
    if ob!=obj:bpy.data.objects.remove(ob,do_unlink=True)
obj.data.materials.clear()
obj.data.name='Hound | polished casting'
obj.name='Hound | Silver'
k=240/np.ptp(P[:,0])
P*=k
P[:,0]-=.5*(P[:,0].min()+P[:,0].max())
P[:,2]+=8.85
mesh=obj.data
# Taubin fairing of the sampling grid, preserving the low-frequency profile.
x,y,z=P.T
weight=np.clip((x+93)/28,0,1)*np.clip((z-15)/9,0,1)
weight=np.maximum(weight,.56*np.clip((-x-104)/6,0,1))
for _ in range(5):
    data['fair'](P,data['quads'],weight*.5,1)
    data['fair'](P,data['quads'],-weight*.43,1)
# Feather the transition from the orbital loops into the cheek and brow.
u=(x/k+96.206)*.63+(abs(y)/k-11.1)*.777
h=(z-8.85)/k-99.45-.22*u
w=np.clip((np.hypot(u/4.1,h/1.95)-1.02)*3,0,1)
w*=np.exp(-((x+93)/12)**4-((z-105)/10)**4)
for _ in range(13):
    data['fair'](P,data['quads'],w*.52,1)
for _ in range(6):
    data['fair'](P,data['quads'],weight*.49,1)
    data['fair'](P,data['quads'],-weight*.38,1)
mesh.vertices.foreach_set('co',P.astype('f').ravel())
mesh.update()
def paint(me,tint):
    col=me.color_attributes.new(name='AO',type='BYTE_COLOR',domain='POINT')
    rgba=np.ones((len(me.vertices),4),'f')
    rgba[:,:3]=np.asarray(tint).reshape(-1,1)
    col.data.foreach_set('color',rgba.ravel())
    me.color_attributes.active_color=col
# Cosine-weighted ambient visibility in the local tangent frame.
def visibility():
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(P.tolist(),data['quads'].tolist())
    normals=np.empty(P.shape,'f')
    mesh.vertices.foreach_get('normal',normals.ravel())
    U=np.cross(normals,np.where((abs(normals[:,2])<.92)[:,None],[0,0,1],[1,0,0]))
    U/=np.maximum(np.linalg.norm(U,axis=1)[:,None],1.e-7)
    V=np.cross(normals,U)
    O=list(map(Vector,P+normals*.035))
    ao=np.zeros(len(P))
    for i in range(20):
        a=i*2.399963
        r=(i+.5)/20
        ray=(np.cos(a)*U+np.sin(a)*V)*np.sqrt(r)+normals*np.sqrt(1-r)
        ao+=np.array([1-(tree.ray_cast(p,d,16)[3] or 16)/16 for p,d in zip(O,ray)])
    vals=(ao/20)[:,None]
    data['fair'](vals,data['quads'],np.full(len(P),.55),4)
    return np.clip(1-vals*1.13,.22,1)
paint(mesh,visibility())
print('AO',time.time()-start,flush=True)
def material(name,c,metal,rough,ao=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.metallic=metal
    mat.roughness=rough
    mat.diffuse_color=(*c,1)
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    for socket,val in [('Metallic',metal),('Roughness',rough),('Base Color',(*c,1))]:
        bs.inputs[socket].default_value=val
    if ao:
        rgb=nt.nodes.new('ShaderNodeVertexColor')
        rgb.layer_name='AO'
        rgb.location=(-720,320)
        mul=nt.nodes.new('ShaderNodeMix')
        mul.data_type='RGBA'
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        mul.inputs[6].default_value=(*c,1)
        mul.location=(-485,320)
        nt.links.new(rgb.outputs['Color'],mul.inputs[7])
        nt.links.new(mul.outputs[2],bs.inputs['Base Color'])
    return mat
silver=material('Hound_Silver',(.85,.889,.945),1,.188,True)
gold=material('Hound_Gold',(.96,.525,.155),1,.192,True)
black=material('Joint | graphite',(.009,.012,.016),.27,.35)
mesh.materials.append(silver)
sub=obj.modifiers.new('Polish','SUBSURF')
sub.levels=1
sub.render_levels=2
# Rounded rectangular footprint with a continuous shoulder bevel.
def plinth(name,profile,mat):
    verts=[]
    faces=[]
    m=128
    for z,l,w,r in profile:
        for j in range(m):
            side,jj=divmod(j,m//4)
            a=(side+jj/31)*math.pi/2
            verts.append((-9+(l-r)*(1 if side in (0,3) else -1)+r*math.cos(a),
                       (w-r)*(1 if side<2 else -1)+r*math.sin(a),z))
    for i in range(len(profile)-1):
        for j in range(m):
            a=i*m+j
            b=i*m+(j+1)%m
            faces.append((a,b,b+m,a+m))
    faces.extend([list(reversed(range(m))),list(range(len(verts)-m,len(verts)))])
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    me.polygons.foreach_set('use_smooth',np.array([True]*(len(faces)-2)+[False,False]))
    ob=bpy.data.objects.new(name,me)
    scene.collection.objects.link(ob)
    me.materials.append(mat)
    paint(me,1.)
    return ob
base=plinth('Plinth | Silver',[(1,99.3,33.45,16),(1.05,99.7,33.85,16.4),(1.32,99.96,34.11,16.66),
 (1.66,100,34.15,16.7),(2,99.94,34.11,16.64),(8.98,97.62,33.37,14.32),
 (9.4,97.38,33.22,14.08),(9.73,97,32.94,13.7),(9.94,96.56,32.54,13.26),(10,96.12,32.1,12.82)],silver)
joint=plinth('Joint',[(0,98.54,32.88,15.54),(.17,98.84,33.18,15.84),(.91,98.84,33.18,15.84),(1.1,98.66,33,15.66)],black)
# Fuse all four feet to the shoulder. Keep both finishes on the casting.
obj.name='Hound'
base.hide_render=True
base.hide_set(True)
union=obj.modifiers.new('Join paws','BOOLEAN')
union.operation='UNION'
union.solver='EXACT'
union.object=base
sub.render_levels=1
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bpy.context.view_layer.update()
bpy.ops.object.modifier_apply(modifier=sub.name)
bpy.ops.object.modifier_apply(modifier=union.name)
bpy.data.objects.remove(base,do_unlink=True)
mesh=obj.data
mesh.materials.append(gold)
bm=bmesh.new()
bm.from_mesh(mesh)
print('CONTACT',len(bm.faces),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'Euler',len(bm.verts)-len(bm.edges)+len(bm.faces), 'slots',list(mesh.materials),time.time()-start,flush=True)
bm.free()
stage=bpy.data.collections.new('Studio')
scene.collection.children.link(stage)
def place(name,d):
    ob=bpy.data.objects.new(name,d)
    stage.objects.link(ob)
    return ob
def aim(ob,pt):
    ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
def strip(name,loc,w,h,power,target=(0,0,65),roll=0,color=(1,1,1)):
    d=bpy.data.lights.new(name,'AREA')
    d.shape='RECTANGLE'
    d.energy=power
    d.size=w
    d.size_y=h
    d.color=color
    ob=place(name,d)
    ob.location=loc
    aim(ob,target)
    ob.rotation_euler.rotate_axis('Z',math.radians(roll))
world=bpy.data.worlds.new('Studio | slate')
scene.world=world
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.074,.087,.112,1)
floor=bpy.data.meshes.new('Ground')
floor.from_pydata([(-5000,-5000,0),(5000,-5000,0),(5000,5000,0),(-5000,5000,0)],[],[(0,1,2,3)])
floor.materials.append(material('Smoked slate',(.022,.026,.034),.38,.315))
place('Ground',floor)
strip('Silk | key',(-115,-200,280),400,125,1720000,roll=-15)
strip('Rim | high',(35,126,206),385,35,2100000,color=(.86,.92,1))
strip('Edge | face',(-233,19,129),52,225,880000,(-80,0,82),color=(1,.965,.91))
strip('Silk | side',(230,-96,92),64,230,870000)
strip('Line | low',(-42,-155,30),306,13,243000,roll=6)
strip('Ceiling',(40,8,335),245,106,690000,roll=65)
cam=place('Camera',bpy.data.cameras.new('Orthographic'))
cam.data.type='ORTHO'
cam.data.clip_end=6000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=1
scene.cycles.glossy_bounces=4
scene.cycles.sample_clamp_indirect=8
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.53
def frame(head=False,front=False):
    target,direction,width=((-88,0,97),(-1.34,-1,.155),110) if head else ((-7,0,66),(-.49,-1,.265),302)
    if front:target,direction,width=(-91,0,98),(-1,0,.015),105
    cam.location=Vector(target)+Vector(direction)*500
    aim(cam,target)
    cam.data.ortho_scale=width
frame()
scene.render.filepath='//silver.png'
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
stage.hide_viewport=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        region=area.spaces.active.region_3d
        region.view_distance=270
        region.view_location=(0,0,60)
        region.view_rotation=cam.rotation_euler.to_quaternion()
        area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'hound_metal.blend'))
if 'test' in mode:
    scene.render.resolution_percentage=60
    scene.cycles.samples=4
    frame('head' in mode,'front' in mode)
    scene.render.filepath=str(root/(mode+'.png'))
    bpy.ops.render.render(write_still=True)
print('Finished',time.time()-start)
