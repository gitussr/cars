"""Supervisor preview: runs build_body.py unchanged, saves body.blend, renders through the solved photo cameras.
blender --background --factory-startup --python preview.py -- 1 03 17 13 19 18"""
import sys, time
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
argv = sys.argv[sys.argv.index('--') + 1:]
views = argv[1:]
src = here / 'build_body.py'
t = time.time()
ns = {'__file__': str(src), '__name__': 'build_body'}
exec(compile(src.read_text(encoding='utf-8-sig'), str(src), 'exec'), ns)
import bpy
from mathutils import Matrix
S = bpy.context.scene
bad = {}
quads = tris = ngons = 0
for o in S.objects:
    if o.type != 'MESH':
        continue
    for p in o.data.polygons:
        n = len(p.vertices)
        quads += n == 4; tris += n == 3; ngons += n > 4
print('BUILD ok %.1fs objects=%d cage quads=%d tris=%d ngons=%d' % (time.time() - t, len(S.objects), quads, tris, ngons))
bpy.ops.wm.save_as_mainfile(filepath=str(here / 'body.blend'))

S.render.engine = 'CYCLES'
S.cycles.device = 'CPU'
S.cycles.samples = 24
S.cycles.use_denoising = True
S.cycles.max_bounces = 5
S.view_settings.view_transform = 'AgX'
S.world = bpy.data.worlds.new('studio')
S.world.use_nodes = True
S.world.node_tree.nodes['Background'].inputs[0].default_value = (.9, .92, .95, 1)
S.world.node_tree.nodes['Background'].inputs[1].default_value = .75
bpy.ops.mesh.primitive_plane_add(size=60)
floor = bpy.context.object
m = bpy.data.materials.new('floor'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.8, .8, .82, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5
floor.data.materials.append(m)
bpy.ops.object.light_add(type='AREA', location=(0, 0, 5))
bpy.context.object.data.size = 5; bpy.context.object.data.energy = 500
S.render.resolution_percentage = 100
(here / 'compare').mkdir(exist_ok=True)
for v in views:
    c = ns['cams'][v]
    w, h = c['resolution']
    data = bpy.data.cameras.new(v); cam = bpy.data.objects.new(v, data)
    S.collection.objects.link(cam)
    data.sensor_fit = 'HORIZONTAL'; data.sensor_width = 36
    data.lens = c['f_px'] / w * 36
    data.shift_x = (w / 2 - c['cx']) / w
    data.shift_y = (c['cy'] - h / 2) / w
    cam.matrix_world = Matrix(c['matrix_world'])
    S.camera = cam
    S.render.resolution_x, S.render.resolution_y = w, h
    S.render.filepath = str(here / 'compare' / ('render_%s.png' % v))
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER %s %.1fs' % (v, time.time() - t), flush=True)
