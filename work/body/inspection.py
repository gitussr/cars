"""Single view clay or unmodified quad cage. Load body.blend first."""
import sys,bpy,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
name,*where=sys.argv[sys.argv.index('--')+1:]
out=D if not where else D/'compare'/('round'+str(int(where[0])))
out.mkdir(exist_ok=True)
wire=name=='wire_front34'
S=bpy.context.scene
S.cycles.samples=24 if wire else 8
S.cycles.max_bounces=2
S.cycles.use_denoising=not wire
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.135,.16,1)
for light in bpy.data.lights:
 light.energy*=.36
key=bpy.data.lights.new('Key','AREA')
key.energy=970;key.size=3.3
ob=bpy.data.objects.new('Key',key);S.collection.objects.link(ob)
ob.location=(3,-3.7,5.4) if name!='clay_rear34' else (-3,3.7,5.4)
ob.rotation_euler=(Vector((0,0,.8))-ob.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_percentage=100
S.render.resolution_x=736;S.render.resolution_y=512
S.render.filepath=str(out/(name+'.png'))
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
cam=S.camera;data=cam.data
data.shift_x=data.shift_y=0
target=Vector((0,0,.92))
if name in ('clay_17','clay_23','clay_03','plan'):
 if name=='plan':
  cam.location=(.785,-2.085,8);cam.rotation_euler=(0,0,0)
  data.type='ORTHO';data.ortho_scale=1.01
  S.render.resolution_y=736
 else:
  import json
  v=name[-2:];cam=S.camera=bpy.data.objects[v]
  data=cam.data
  c=json.loads((D/'cameras.json').read_text())[v]
  x,y,w,h,k={'17':(222,451,345,310,2),'23':(110,385,365,365,2),'03':(43,402,650,348,1)}[v]
  data.lens=c['f_px']*36/w
  data.shift_x=(x+w/2-c['cx'])/w
  data.shift_y=(c['cy']-y-h/2)/w
  S.render.resolution_x=w*k;S.render.resolution_y=h*k
  if v=='23':ob.location.x=-3;ob.rotation_euler=(Vector((0,0,.8))-ob.location).to_track_quat('-Z','Y').to_euler()
 S.cycles.samples=4
elif name=='clay_top':
 cam.location=(0,0,10);cam.rotation_euler=(0,0,0)
 data.type='ORTHO';data.ortho_scale=3.55
 S.render.resolution_x=560;S.render.resolution_y=960
else:
 cam.location={'clay_side':(18,0,1.92),'clay_rear34':(-7,8,3.55)}.get(name,(7,-8,3.55))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='clay_side':
  data.type='ORTHO';data.ortho_scale=6.14
  S.render.resolution_y=395
 else:data.lens=66
def matte(name,color):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 b=mat.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*color,1)
 b.inputs['Roughness'].default_value=.49
 return mat
clay=matte('Porcelain',(.32,.35,.39))
if wire:
 # Give each original quad its own 0..1 UV square. Use the UV perimeter
 # to draw all four edges on the visible faces without a triangulation diagonal.
 nodes=clay.node_tree.nodes;link=clay.node_tree.links.new
 uv=nodes.new('ShaderNodeTexCoord').outputs['UV']
 split=nodes.new('ShaderNodeSeparateXYZ');link(uv,split.inputs[0])
 def op(kind,a,b):
  node=nodes.new('ShaderNodeMath');node.operation=kind
  for i,p in enumerate([a,b]):
   if isinstance(p,float):node.inputs[i].default_value=p
   else:link(p,node.inputs[i])
  return node.outputs[0]
 edges=[op('MINIMUM',p,op('SUBTRACT',1.,p)) for p in split.outputs[:2]]
 dist=op('MINIMUM',*edges)
 col=nodes.new('ShaderNodeMixRGB');link(op('LESS_THAN',dist,.044),col.inputs[0])
 col.inputs[1].default_value=(.59,.73,.78,1);col.inputs[2].default_value=(.003,.013,.024,1)
 facing=nodes.new('ShaderNodeLayerWeight').outputs['Facing']
 emit=nodes.new('ShaderNodeEmission')
 link(col.outputs[0],emit.inputs[0])
 link(op('SUBTRACT',1.,op('MULTIPLY',facing,.81)),emit.inputs[1])
 link(emit.outputs[0],nodes['Material Output'].inputs[0])
 S.cycles.max_bounces=0
 S.world.node_tree.nodes['Background'].inputs[0].default_value=(1.7,1.7,1.7,1)
for obj in S.objects:
 if obj.type!='MESH':continue
 if wire:
  obj.modifiers.clear()
  layer=obj.data.uv_layers.new()
  layer.data.foreach_set('uv',[0.,0.,1.,0.,1.,1.,0.,1.]*len(obj.data.polygons))
 obj.data.materials.clear();obj.data.materials.append(clay)
if not wire:
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.003))
 bpy.context.object.data.materials.append(matte('Stage',(.82,.835,.85)))
bpy.ops.render.render(write_still=True)

if name in ('clay_17','clay_23','clay_03'):
 import runpy,numpy as np
 im=bpy.data.images.load(S.render.filepath)
 W,H=im.size
 buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf)
 rgb=buf.reshape(H,W,4)[::-1,:,:3]*255
 ref=np.fromfile(D/'compare'/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
 ref=ref[y:y+h,x:x+w].repeat(k,0).repeat(k,1)
 runpy.run_path(str(D/'compare.py'))['png'](out/('match_'+v+'.png'),np.hstack([ref,rgb]))
