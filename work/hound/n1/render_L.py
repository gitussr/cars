"""Render a single Part L plate. Pass the picture stem after --."""
import sys,bpy,time
from mathutils import Vector
from pathlib import Path
start=time.time()
root=Path(__file__).resolve().parent
mode=sys.argv[-1]
preview=mode.startswith('preview_')
plate=mode.removeprefix('preview_')
bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
scene=bpy.context.scene
cam=scene.camera
dog=bpy.data.objects['Hound']
eyes=bpy.data.objects['Emblem_Hound_Eyes']
glass=eyes.active_material.node_tree.nodes['Principled BSDF']
assert eyes.parent==dog and glass.inputs['Emission Strength'].default_value==0
def frame(target,direction,width):
    cam.location=Vector(target)+Vector(direction)*500
    cam.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
if plate=='gold':
    dog.data.materials[0]=bpy.data.materials['Hound_Gold']
elif plate=='legs_grey':
    clay=bpy.data.materials.new('Warm grey clay')
    clay.use_nodes=True
    clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.29,.29,.29,1)
    clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.72
    dog.data.materials[0]=clay
    for ob in scene.objects:
        if ob.type=='LIGHT':
            ob.data.energy*= {'Silk | key':1.12,'Rim | high':.77,'Edge | face':.6}.get(ob.name,.10)
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.16,.16,1)
    frame((-6,0,66),(-.36,-1,.21),305)
elif plate in ('eyes_on','eyes_front'):
    front=plate=='eyes_front'
    frame((-94,0,97),(-1,0,.012),97) if front else frame((-101,0,97),(-1.48,-1,.115),104)
    for ob in scene.objects:
        if ob.type=='LIGHT':
            ob.data.energy*=.22 if ob.name=='Rim | high' else .105
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.32
    glass.inputs['Emission Strength'].default_value=4.25
    for s in [-1,1]:
        light=bpy.data.lights.new('Muzzle strip','AREA')
        light.shape='RECTANGLE'
        light.size,light.size_y=21,85
        light.energy=12800
        lamp=bpy.data.objects.new(light.name,light)
        scene.collection.objects.link(lamp)
        lamp.location=(-144,s*97,68)
        lamp.rotation_euler=(Vector((-109,0,84))-lamp.location).to_track_quat('-Z','Y').to_euler()
    scene.cycles.samples=6
else:
    assert plate=='silver'
scene.render.resolution_percentage=54 if preview else 100
scene.cycles.glossy_bounces=3
if preview:scene.cycles.samples=2
scene.render.filepath=str(root/(mode+'.png'))
bpy.ops.render.render(write_still=True)
print('Rendered',plate,time.time()-start)
