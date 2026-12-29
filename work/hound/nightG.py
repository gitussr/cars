import sys,math,random,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
from mathutils import Matrix
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
wide=mode=='car'
preview='test' in args
body=load(root/'turbobreak-suv-garage-hound.glb')
em=bpy.data.objects['Emblem_Hound']
if mode=='gold':
    bs=em.data.materials[0].node_tree.nodes.get('Principled BSDF')
    nt=em.data.materials[0].node_tree
    for node in nt.nodes:
        if node.type in ('MIX','MIX_RGB'):
            for inp in node.inputs:
                if inp.type=='RGBA' and not inp.is_linked:inp.default_value=(.96,.525,.155,1)
    bs.inputs['Roughness'].default_value=.192
    print('GOLD',[(n.type,[tuple(i.default_value)[:3] for i in n.inputs if i.type=='RGBA' and not i.is_linked]) for n in nt.nodes])
s=bpy.context.scene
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
s.render.filepath=str(root/(('proof_' if preview else 'night_')+mode+'.png'))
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
ground=min((o.matrix_world@Vector(c)).z for o in s.objects if o.name.startswith('Wheel_') for c in o.bound_box)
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
if not wide:
    water,bs=surface('Rain beads',(.042,.065,.092),.075,.26)
    bs.inputs['Coat Weight'].default_value=1
    bs.inputs['Coat Roughness'].default_value=.048
    V=[];F=[]
    for i in range(3200):
        x=r.uniform(-.42,.35); y=r.uniform(-2.54,-2.05)
        if abs(x)<.046 and abs(y+2.406)<.132:continue
        ok,p,n,idx=body.ray_cast((x,y,2),(0,0,-1))
        if not ok or n.z<.8:continue
        size=.0002+.00125*r.random()**4
        v=len(V)
        u=Vector((1,0,0)).cross(n).normalized()
        w=n.cross(u)
        for h,rad in [(-.08,1),(.34,.81),(.54,.415)]:
            for j in range(9):
                a=2*math.pi*j/9
                V.append(p+size*(n*h+rad*(u*1.09*math.cos(a)+w*math.sin(a))))
        V.append(p+size*.597*n)
        for j in range(9):
            b=(j+1)%9
            for a in (v,v+9):F.append((a+j,a+b,a+b+9,a+j+9))
            F.append((v+18+j,v+18+b,v+27))
    rain=mesh('Beads',V,F,water)
    rain.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
# Apply the ignition effect only in the render scene.
eyes=bpy.data.objects['Emblem_Hound_Eyes']
glass=eyes.active_material.node_tree
bs=glass.nodes.get('Principled BSDF')
bs.inputs['Emission Strength'].default_value=5.5
bs.inputs['Emission Color'].default_value=(1,0,0,1)
a=np.load(root/'garageG.npz')
centres=[Vector((-p[1],p[0]+9,p[2]))*(.004/3) for p in a['ep'][[625,1251]]]
heat=eyes.data.color_attributes.new(name='Ember',type='FLOAT_COLOR',domain='POINT')
for v in eyes.data.vertices:
    dist=min((v.co-centre).length for centre in centres)
    heat.data[v.index].color=(.065+.935*max(0,1-(dist/.00121)**2)**1.45,0,0,1)
attr=glass.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Ember'
glass.links.new(attr.outputs['Color'],bs.inputs['Emission Color'])
if mode=='eyes':
    s.view_settings.exposure=-1.18
    target=em.matrix_world@Vector((0,-.119,.129))
    cam.location=target+Vector((.114,-.184,.004))
    aim(cam,target)
    cam.data.lens=56
    cam.data.dof.focus_distance=(cam.location-em.matrix_world@Vector((.004,-.119,.134))).length
    cam.data.dof.aperture_fstop=42
    for o in s.objects:
        if o.type=='LIGHT':o.data.energy*=.145
    strip(target+Vector((-.12,-.2,.045)),target,.016,.16,.068,ice,8)
    strip(target+Vector((.16,-.11,.058)),target,.013,.13,.055,white,-9)
    s.cycles.samples=20 if not preview else 3
    s.use_nodes=True
    nt=s.node_tree
    g=nt.nodes.new('CompositorNodeGlare')
    g.glare_type='FOG_GLOW'
    g.quality='HIGH'
    g.inputs['Threshold'].default_value=.75
    nt.links.new(nt.nodes.get('Render Layers').outputs[0],g.inputs[0])
    blend=nt.nodes.new('CompositorNodeMixRGB')
    blend.inputs[0].default_value=.13
    nt.links.new(nt.nodes.get('Render Layers').outputs[0],blend.inputs[1])
    nt.links.new(g.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],nt.nodes.get('Composite').inputs[0])
bpy.ops.render.render(write_still=True)








