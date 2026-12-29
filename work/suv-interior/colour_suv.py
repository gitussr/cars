"""Blender 4.5, -- draft cockpit rear_seats or -- final cockpit rear_seats outside_front34"""
import sys, math, random, time
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
preview=args[0]=='draft'
bpy.ops.wm.open_mainfile(filepath=str(D/'suv_interior.blend'),load_ui=False)
s=bpy.context.scene
wide=True
driver=s.camera
for name,opacity in [('front',.35),('privacy',.65)]:
    m=bpy.data.materials['Smoke • '+name]
    m['Smoke']=opacity
    nodes=m.node_tree.nodes
    next(n for n in nodes if n.type=='MIX_SHADER').inputs[0].default_value=1-opacity
    next(n for n in nodes if n.type=='BSDF_TRANSPARENT').inputs[0].default_value=(.96,.987,1,1)
    b=nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=.095
    b.inputs['Metallic'].default_value=.105
    b.inputs[0].default_value=(.003,.005,.008,1)
lamps=bpy.data.collections.new('BH  /  Cabin lights')
s.collection.children.link(lamps)
lamps.hide_render=lamps.hide_viewport=True
def panel(name,loc,target,w,h,power,tint,group):
    a=bpy.data.lights.new(name,'AREA')
    a.shape='RECTANGLE'
    a.size=w
    a.size_y=h
    a.energy=power
    a.color=tint
    o=bpy.data.objects.new(name,a)
    group.objects.link(o)
    o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
panel('Map light',(0,-.125,1.801),(.17,-.40,1.03),.37,.16,12,(1,.81,.62),lamps)
panel('Second row',(0,.63,1.815),(0,1.14,1.15),.45,.19,14,(1,.84,.7),lamps)
panel('Footwell',(.29,-.52,.97),(.35,-.63,.54),.28,.08,1.4,(1,.78,.58),lamps)
rear=bpy.data.objects.new('Second row view',bpy.data.cameras.new('Second row view'))
driver.users_collection[0].objects.link(rear)
rear.location=(0,.219,1.417)
rear.rotation_euler=Vector((0,1,-.213)).to_track_quat('-Z','Y').to_euler()
rear.data.lens=12.9
rear.data.clip_start=.02
if not preview:
    assert lamps.hide_render and lamps.hide_viewport and len(lamps.objects)==3
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_colour.blend'),compress=True)
# The photography rig is temporary. Reuse the wet street, lamps and camera from hound/nightG.py.
for c in bpy.data.collections:
    if c.name.startswith('07 '): c.hide_render=True
bpy.context.view_layer.update()
ground=min((o.matrix_world@v.co).z for o in s.objects if o.type=="MESH" and any(g.name.startswith("05 ") for g in o.users_collection) for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)
print('CHECK',ground,driver.name,[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file][:8],flush=True)
s.render.engine='CYCLES'
s.cycles.samples=3 if preview else 14
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=3
s.cycles.transmission_bounces=3
s.cycles.sample_clamp_indirect=12
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False
s.render.resolution_x=1600
s.render.resolution_y=900
s.render.resolution_percentage=40 if preview else 100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.4
w=s.world=bpy.data.worlds.new('Midnight')
w.use_nodes=True
w.node_tree.nodes.get('Background').inputs[0].default_value=(.033,.057,.112,1)
r=random.Random(384)
def obj(name,data):
    o=bpy.data.objects.new(name,data)
    s.collection.objects.link(o)
    return o
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam=s.camera=obj('Portrait',bpy.data.cameras.new('Portrait'))
focus=Vector((0,-2.412,1.310))
cam.data.clip_start=.005
if wide:
    cam.location=(3.85,-10.7,1.43)
    cam.data.lens=74
    aim(cam,(0,-.45,.915))
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=9.9
    cam.data.dof.aperture_fstop=1.22
else:
    cam.location=focus+Vector((.762,-.372,.109))
    cam.data.lens=61
    aim(cam,focus)
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=(cam.location-Vector((0,-2.468,1.352))).length
    cam.data.dof.aperture_fstop=32
def strip(loc,target,sx,sy,power,tint,roll=0):
    a=bpy.data.lights.new('Softbox','AREA')
    a.shape='RECTANGLE'
    a.size=sx
    a.size_y=sy
    a.color=tint
    a.energy=power
    o=obj('Softbox',a)
    o.location=loc
    aim(o,target)
    o.rotation_euler.rotate_axis('Z',math.radians(roll))
blue=(.38,.65,1)
ice=(.73,.87,1)
warm=(1,.48,.19)
white=(1,.955,.93)
strip((-3.4,-2.9,5.6),(0,0,1),6,.68,600,blue,85)
strip((3.3,2.7,3.8),(0,0,1),5.5,1.15,840,ice,-55)
strip((.4,-.65,6),(0,-1,1),5,.4,450,ice,7)
strip((4,-4.3,2.35),(0,-2,1),.6,3.8,310,white,-12)
strip((-3.9,-4.5,1.7),(0,-2,1),.27,3,170,warm,6)
strip(((-6,1.1,4.2) if wide else (-3.2,3.6,4.1)),(0,1,1),.31,2,230,warm)
if wide:
    strip((1,-5,5),(0,-1,1),4,.45,400,ice)
    strip((-3,-3,1.8),(0,-2,1),.14,2.5,90,ice)
    s.use_nodes=True
    nt=s.node_tree
    g=nt.nodes.new('CompositorNodeGlare')
    g.glare_type='FOG_GLOW'
    g.quality='HIGH'
    nt.links.new(nt.nodes.get('Render Layers').outputs[0],g.inputs[0])
    nt.links.new(g.outputs[0],nt.nodes.get('Composite').inputs[0])
if not wide:
    strip(focus+Vector((.13,-.25,.54)),focus,.84,.085,7,white,-25)
    strip(focus+Vector((-.39,-.31,.49)),focus,.75,.102,10,ice,25)
    strip(focus+Vector((.26,.38,.15)),focus,.045,.6,2.2,warm,20)
def surface(name,col,rough,metal=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return mat,bs
def mesh(name,V,F,mat):
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    me.update()
    me.materials.append(mat)
    return obj(name,me)
# Rain pooled in shallow hollows of the paving.
floor,bs=surface('Wet asphalt',(.018,.024,.033),.18,.18)
nt=floor.node_tree
def noise(scale,detail):
    co=nt.nodes.new('ShaderNodeTexCoord')
    n=nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    nt.links.new(co.outputs['Object'],n.inputs['Vector'])
    return n.outputs[0]
def bump(height,distance,strength):
    b=nt.nodes.new('ShaderNodeBump')
    b.inputs['Distance'].default_value=distance
    b.inputs['Strength'].default_value=strength
    nt.links.new(height,b.inputs['Height'])
    return b
patch=noise(1.7,5)
rough=nt.nodes.new('ShaderNodeValToRGB')
for e,pos,col in zip(rough.color_ramp.elements,[.44,.59],[.06,.4]):
    e.position=pos;e.color=(col,col,col,1)
nt.links.new(patch,rough.inputs[0])
nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
b1=bump(patch,.006,.5)
b2=bump(noise(75,3),.0018,.42)
nt.links.new(b1.outputs[0],b2.inputs['Normal'])
nt.links.new(b2.outputs[0],bs.inputs['Normal'])
print('GROUND',ground)
mesh('Rain',[(x,y,ground+.002) for x,y in [(-80,-80),(80,-80),(80,80),(-80,80)]],[(0,1,2,3)],floor)
# Out-of-focus windows and street lamps.
def lightmat(col,p):
    m,b=surface('Glass',col,.4)
    b.inputs['Emission Color'].default_value=(*col,1)
    b.inputs['Emission Strength'].default_value=p
    m.cycles.emission_sampling='NONE'
    return m
palette=[lightmat(c,p) for c,p in [(blue,.32),(ice,.65),(warm,1.6),(blue,5),(warm,14),(ice,22),((1,.05,.01),12)]]
def pane(loc,dx,dy,h,mat):
    x,y,z=loc
    mesh('City',[(x-dx,y-dy,z-h),(x+dx,y+dy,z-h),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h)],[(0,1,2,3)],mat)
for i in range(36):
    x=-28+i*1.3
    y=r.uniform(12,22)
    m=lightmat((.012,.026,.054),r.uniform(.16,.8))
    pane((x,y,5),.647,0,5,m)
    for j in range(8):
        if r.random()<.39:pane((x,y-.05,j*.98+.42),r.uniform(.06,.24),0,.096,r.choice(palette[:3]))
for i in range(48):
    x=r.uniform(-21,9)
    y=r.uniform(6,11)
    pane((x,y,r.choice([.6,1,2.5,3.3])),.075,0,.052,r.choice(palette[3:]))
for i in range(16):
    pane((-4.2,r.uniform(-5,3),r.uniform(.75,2.6)),0,r.uniform(.025,.11),r.uniform(.02,.12),r.choice(palette[3:]))
# Individual beads of rain on the clear coat.
# Extend the street ahead of the driver and along the passenger side.
backdrop=set(s.objects)
for i in range(29):
    x=-19+1.25*i
    y=-r.uniform(10,19)
    pane((x,y,4),.616,0,4,lightmat((.014,.028,.056),r.uniform(.3,1.1)))
    for j in range(6):
        if r.random()<.52:pane((x,y+.06,.5+j*.9),.11,0,.084,r.choice(palette[:3]))
for i in range(27):
    pane((r.uniform(-12,10),r.uniform(-10,-6),r.choice([1.1,1.65,2.85,4])),.05,0,.045,r.choice(palette[3:]))
for i in range(18):
    pane((5,r.uniform(-5,5),r.uniform(.85,3)),0,.05,.04,r.choice(palette[3:]))
extra=set(s.objects)-backdrop
s.render.resolution_percentage=40 if preview else 100
s.render.image_settings.color_mode='RGB'
s.render.use_border=False
s.render.use_compositing=True
s.render.film_transparent=False
s.cycles.samples=3 if preview else 16
s.cycles.max_bounces=5
s.cycles.transparent_max_bounces=10
lamps.hide_render=False
rig=bpy.data.collections.new('Cabin photography')
s.collection.children.link(rig)
panel('Door bounce',(.78,-.05,1.55),(.14,-.5,1.15),.65,.42,15,ice,rig)
panel('Right bounce',(-.77,.12,1.5),(-.16,-.52,1.07),.53,.37,10,ice,rig)
panel('Console return',(0,.19,1.21),(0,-.6,.84),.65,.38,9,white,rig)
panel('Left edge',(.755,.77,1.59),(0,1.23,1.33),.38,.28,7,blue,rig)
panel('Right edge',(-.755,.71,1.6),(0,1.2,1.33),.48,.39,9,ice,rig)
panel('Seat fill',(0,.28,1.31),(0,1.15,1.1),.55,.66,12,white,rig)
def exterior_model():
    # The night reference uses the finished Hound exterior, including Badge_Front.
    for c in bpy.data.collections:
        if c.name[:2] in ('01','02','03','04','05') or c.name.endswith('Ornament'):
            c.hide_render=True
    for o in extra:
        o.hide_render=True
    old=set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(D.parent/'hound/turbobreak-suv-garage-hound.glb'))
    body=next(o for o in s.objects if o not in old and o.name.split('.')[0]=='Body')
    for label in ('front','privacy'):
        slot=next(slot for slot in body.material_slots if slot.name.startswith('Smoke_'+label))
        slot.material=bpy.data.materials['Smoke • '+label]
    print('CHECK',body.name,body.matrix_world.translation[:],flush=True)

for shot in sorted(args[1:],key=lambda x:x=='outside_front34'):
    print('SHOT',shot,flush=True)
    exterior=shot=='outside_front34'
    if exterior:
        exterior_model()
        panel('Dashboard bounce',(0,-.39,1.52),(0,.23,1.46),.84,.12,5.5,ice,s.collection)
    s.camera={'cockpit':driver,'rear_seats':rear,'outside_front34':cam}[shot]
    if not exterior:
        c=s.camera.data
        c.dof.use_dof=True
        c.dof.focus_distance=.92 if shot=="cockpit" else .84
        c.dof.aperture_fstop=1.5
    rig.hide_render=exterior
    s.view_settings.exposure=-.4 if exterior else -.12
    s.render.filepath=str(D/(('draft_' if preview else '')+shot+'.png'))
    bpy.ops.render.render(write_still=True)
    import struct
    with open(s.render.filepath,'rb') as png:
        png.seek(16)
        dims=struct.unpack('>II',png.read(8))
    print('CHECK',shot,dims,flush=True)
    assert dims==((640,360) if preview else (1600,900))
