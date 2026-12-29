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

def cabin_lamps(scene, receivers):
    """Set bpy.data.collections['Cabin_Light']['strength'] to 0 for off or 1 for on."""
    group = bpy.data.collections.new('Cabin_Light')
    scene.collection.children.link(group)
    group['strength'] = 1.0
    group.id_properties_ui('strength').update(min=0., soft_max=2., description='Cabin lamps and instrument backlight')

    def dimmer(owner, prop, power):
        setattr(owner, prop, power)
        driver = owner.driver_add(prop).driver
        v = driver.variables.new()
        v.name = 'strength'
        v.targets[0].id_type = 'COLLECTION'
        v.targets[0].id = group
        v.targets[0].data_path = '["strength"]'
        driver.expression = f'{power} * strength'

    def lit_copy(base, color, power):
        mat = base.copy()
        mat.name = 'Cabin | ' + base.name.split(' | ')[-1]
        bs = mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = (*color, 1)
        dimmer(bs.inputs['Emission Strength'], 'default_value', power)
        mat.cycles.emission_sampling = 'NONE'
        return mat

    # Leave all other white printing and red switches unlit.
    backlit = {}
    for o in receivers.objects:
        if not o.name.startswith(('D11 ', 'D12 ', 'X23 | 03  Tachometer')):
            continue
        for slot in o.material_slots:
            base = slot.material
            if base.name not in ('23 trim | white', '23 trim | needle'):
                continue
            if base not in backlit:
                red = base.name.endswith('needle')
                backlit[base] = lit_copy(base, (1,.024,.006) if red else (1,.86,.68), 3.6 if red else 2.1)
            slot.material = backlit[base]

    warm = (1., .505, .195)
    case = bpy.data.materials['23 trim | panel']
    diffuser = lit_copy(bpy.data.materials['23 trim | cream'], warm, 9.)

    def block(name, size, pos, rot, mat, bevel):
        mesh = bpy.data.meshes.new(name)
        verts = [(x*size[0]/2,y*size[1]/2,z*size[2]/2)
                 for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        faces = [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        mesh.from_pydata(verts,[],faces)
        obj = bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        obj.location, obj.rotation_euler = pos, rot.to_euler()
        mesh.materials.append(mat)
        edge = obj.modifiers.new('Rolled edges','BEVEL')
        edge.width, edge.segments = bevel, 4
        obj.modifiers.new('Flat faces','WEIGHTED_NORMAL')
        if mat == diffuser:
            obj.visible_diffuse = False

    def lamp(name, anchor, angle, w, h, power):
        from mathutils import Quaternion
        rot = Quaternion((1,0,0),math.radians(angle))
        def at(d):
            return Vector(anchor) + rot @ Vector((0,0,-d))
        block(name+' | surround',(w,h,.012),at(.004),rot,case,.003)
        block(name+' | opal lens',(w-.010,h-.008,.004),at(.010),rot,diffuser,.0018)
        data = bpy.data.lights.new(name,'AREA')
        data.shape, data.size, data.size_y = 'RECTANGLE', w, h
        data.color = warm
        dimmer(data,'energy',power)
        light = bpy.data.objects.new(name,data)
        group.objects.link(light)
        light.location, light.rotation_euler = at(.013), rot.to_euler()
        light.light_linking.receiver_collection = receivers
        data.specular_factor = .12

    # Radial mount on the 38 mm header tube, clear of the centre mirror stalk.
    lamp('Header lamp',(-.195,.049,1.258),-54,.222,.032,65.)
    for side,x in [('L',-.44),('R',.44)]:
        lamp('Footwell '+side,(x,.128,.613),0,.084,.025,2.4)
    bpy.context.view_layer.update()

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
        if o.name in exterior or o.name in ('Door_L','Door_R','Shoulder_L','Shoulder_R') or o.name.startswith(('Glass_', 'O  Sill','O  Hardware','O  Belt','O  Roof','O  Window_Trim','O  Jamb')): continue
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
    cabin_lamps(scene,cabin)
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
elif job in ('car_front34_open','car_front34_closed'):
    target = Vector((-.06,.02,.68))
    cam.location = target+Vector((-.96,1,.31)).normalized()*9.15
    cam.data.type = 'PERSP'
    cam.data.lens = 55
elif job=='cabin_night':
    cam.location = (-.228,-.72,1.09)
    target = Vector((-.112,.09,.757))
    cam.data.type = 'PERSP'
    cam.data.clip_start = .01
    cam.data.lens = 17
    scene.view_settings.exposure += .65
    scene.cycles.diffuse_bounces = 2
    scene.world.node_tree.nodes['Background'].inputs[1].default_value *= .2
    for obj in scene.objects:
        if obj.type=='LIGHT' and obj.name not in bpy.data.collections['Cabin_Light'].objects:
            obj.data.energy *= .34 if obj.name.startswith('Cabin softbox') else .18
else: raise ValueError(job)
cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
lights.face_camera(cam,cam.data.type=='ORTHO')
scene.cycles.samples = 48
scene.cycles.use_denoising = True
if 'draft' in args:
    scene.render.resolution_percentage = 45
    scene.cycles.samples = 6
    scene.cycles.adaptive_min_samples = 3
    job += '_draft'
scene.render.filepath = str(root/'interior'/(job+'.png'))
bpy.ops.render.render(write_still=True)


