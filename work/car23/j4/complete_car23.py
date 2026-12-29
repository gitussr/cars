"""Chocolate 23 assembly. Run with -- car_closed build, then -- car_doors_open or -- car_front34_open."""
import bpy, sys, math
from mathutils import Vector
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
args = sys.argv[sys.argv.index('--')+1:]
job = args[0]
output = root/'car23_complete.blend'
objects = bpy.data.objects

def glazing(m):
    m.name = 'Clear laminated windows'
    tree = m.node_tree
    nodes = tree.nodes
    p = nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (0,0,0,1)
    p.inputs['Roughness'].default_value = .055
    p.inputs['Coat Weight'].default_value = 0
    p.inputs['Metallic'].default_value = 0
    p.inputs['Specular IOR Level'].default_value = .5
    clear = nodes.new('ShaderNodeBsdfTransparent')
    clear.inputs[0].default_value = (.944,.968,.98,1)
    clear.location = (0,280)
    mix = nodes.new('ShaderNodeMixShader')
    mix.location = (340,200)
    mix.inputs[0].default_value = .20
    out = nodes.get('Material Output')
    out.location = (600,200)
    tree.links.new(clear.outputs[0],mix.inputs[1])
    tree.links.new(p.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])

def assemble():
    # Reuse the existing projection, optics, lettering and studio without
    # running the exterior-only file loader, opaque filler or render loop.
    source = root/'paint_car23.py'
    code = source.read_text(encoding='utf-8')
    env = {'__file__': str(source), '__name__': 'exterior'}
    def section(start, end):
        a = code.index(start)
        b = code.index(end,a)
        exec(compile(code[a:b],str(source),'exec'),env)
    old = sys.argv
    sys.argv = old[:old.index('--')]+['--','--livery','chocolate']
    section('import argparse','inputs=[Path(')
    sys.argv = old
    bpy.ops.wm.open_mainfile(filepath=str(root/'car23_interior.blend'))
    objects = bpy.data.objects
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    section('scene=bpy.context.scene','    # Opaque insert')
    section('def screen_print','for o in list(scene.objects):')
    # The original continuous weatherstrip gives the intact window perimeter.
    with bpy.data.libraries.load(str(root/'car23.blend')) as (src,dst):
        exterior = set(src.objects)
        dst.objects = ['Window_Trim']
    donor = dst.objects[0]
    trim = objects['Window_Trim']
    split = trim.data
    trim.data = donor.data
    env['fit_windows']()
    trim.data = split
    bpy.data.objects.remove(donor,do_unlink=True)
    glazing(env['glass'])
    for o in list(scene.objects):
        o.show_wire = o.show_all_edges = False
        if o.type != 'MESH': continue
        n = o.name
        if n in exterior or n in ('Door_L','Door_R','Shoulder_L','Shoulder_R'):
            env['assign'](o)
            if n in ('Door_L','Door_R'):
                # part_o builds the 38 by 37 skin grid first, then the
                # pressing and six rows of faces around each edge.
                mesh = o.data
                count = 37*36
                assert len(mesh.polygons)==2*count+12*(37+36)
                mesh.materials.append(env['body'])
                for face in mesh.polygons:
                    face.material_index = int(face.index>=count)
        elif n.startswith(('O  Sill skin','O  Hardware','O  Belt','O  Roof','O  Window_Trim')):
            alias = {'Sill':'Shoulder_','Hardware':'Door_Trim_','Belt':'Belt','Roof':'Roof','Window_Trim':'Window_Trim'}[n.split()[1]]
            o.name = alias+'Moving_'+n[-1] if alias.endswith('_') else alias
            env['assign'](o)
            if alias in ('Belt','Roof'):
                o.data.materials[0] = env['body']
            o.name = n
        elif n.startswith('O  Jamb'):
            env['smooth'](o,44)
            o.data.materials.clear()
            o.data.materials.append(env['body'])
    section('def fair_reflections','\nfit_windows()')
    from paint_interior import apply_interior
    from detail_interior import add_details
    apply_interior()
    add_details()
    bpy.context.view_layer.update()
    cabin = bpy.data.collections.new('Cabin lighting receivers')
    for o in scene.objects:
        if o.type not in {'MESH','CURVE','FONT'}: continue
        if o.name in exterior or o.name.startswith(('Glass_', 'O  Sill','O  Hardware','O  Belt','O  Roof','O  Window_Trim','O  Jamb')): continue
        cabin.objects.link(o)
    section('carpts=[','args=opts.views_pos')
    for i,(pos,aim,power,w,h) in enumerate([
        ((0,.52,1.46),(0,-.62,.74),64,1.25,.48),
        ((0,-1.24,1.42),(0,.17,.74),52,1.17,.48),
        ((-2.1,.15,1.68),(-.1,-.22,.76),108,1.65,1.16),
        ((1.95,-.12,1.45),(.2,-.25,.73),76,1.45,1.08)]):
        light = env['area']('Cabin softbox',pos,power,w,h,(1,.96,.91),aim)
        light.light_linking.receiver_collection = cabin
        light.visible_glossy = False
    for o,axis in env['lights'].cards:
        o['billboard_axis'] = list(axis) if axis else [0.,0.,0.]
    for o in scene.objects:
        o.show_wire = o.show_all_edges = False
    print('Cabin parts',len(cabin.objects),'unpainted', [o.name for o in scene.objects if o.type=='MESH' and not o.data.materials][:12],flush=True)
    env['compose']('front34')
    scene.render.filepath = '//interior/car_closed.png'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = objects['Door_L']
    bpy.ops.wm.save_as_mainfile(filepath=str(output))

if 'build' in args:
    assemble()
else:
    bpy.ops.wm.open_mainfile(filepath=str(output))

objects = bpy.data.objects
import lights_car23 as lights
scene = bpy.context.scene
cam = scene.camera
lights.cards = []
for o in scene.objects:
    if 'billboard_axis' in o:
        v = Vector(o['billboard_axis'])
        lights.cards.append((o,v if v.length else None))
for side,sign in [('L',-1),('R',1)]:
    opened = job=='car_doors_open' or (side=='L' and job=='car_front34_open')
    objects['Door_'+side].rotation_euler.z = math.radians(65*sign if opened else 0)
    objects['Glass_Door_'+side].hide_render = opened
bpy.context.view_layer.update()
cam.data.shift_x = cam.data.shift_y = 0
cam.data.type = 'ORTHO'
if job=='car_doors_open':
    cam.location = (-3.3,-6.5,4.16)
    target = Vector((0,-.39,.529))
    cam.data.ortho_scale = 5.48
elif job=='car_closed':
    cam.location = (-10,.02,.72)
    target = Vector((0,.02,.72))
    cam.data.ortho_scale = 5.28
elif job=='car_front34_open':
    target = Vector((-.06,.02,.68))
    cam.location = target+Vector((-.96,1,.31)).normalized()*9.15
    cam.data.type = 'PERSP'
    cam.data.lens = 55
else: raise ValueError(job)
cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
lights.face_camera(cam,cam.data.type=='ORTHO')
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.filepath = str(root/'interior'/(job+'.png'))
bpy.ops.render.render(write_still=True)


