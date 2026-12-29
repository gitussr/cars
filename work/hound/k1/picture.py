import bpy,sys,math,json,struct
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
mode=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
sc=bpy.context.scene
cam=sc.camera
ob=bpy.data.objects['Hound']
def finish(color):
    import numpy as np
    me=ob.data
    slot=me.materials.find('Hound_'+color)
    indices=np.empty(len(me.polygons),'i')
    me.polygons.foreach_get('material_index',indices)
    indices[indices!=me.materials.find('Joint | graphite')]=slot
    me.polygons.foreach_set('material_index',indices)
    me.update()
    bpy.context.view_layer.update()
if mode=='inspect':
    for color in ['Silver','Gold']:
        finish(color)
        ob.hide_set(False)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        path=root/'_material_check.glb'
        bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_apply=True)
        buf=path.read_bytes()
        g=json.loads(buf[20:20+struct.unpack_from('<I',buf,12)[0]])
        print('GLB',g['materials'],g['meshes'][0]['primitives'][0]['attributes'])
        path.unlink()
        assert g['materials'][0]['name']=='Hound_'+color
        assert 'COLOR_0' in g['meshes'][0]['primitives'][0]['attributes']
        assert 'baseColorFactor' in g['materials'][0]['pbrMetallicRoughness']
    sys.exit(0)
if mode=='gold':
    finish('Gold')
if 'head' in mode or 'front' in mode:
    target,direction,width=(-88,0,97),(-1.34,-1,.155),110
    if 'front' in mode:direction=(-1,0,.015)
    cam.location=Vector(target)+Vector(direction)*500
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
if 'test' in mode:
    sc.render.resolution_percentage=60
    sc.cycles.samples=5
sc.render.filepath=str(root/(mode+'.png'))
bpy.ops.render.render(write_still=True)
