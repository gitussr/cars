# Render a magnified sub-frustum without allocating the full-size image.
from pathlib import Path
import bpy,sys,json,runpy,numpy as np
D=Path(__file__).resolve().parent
stage,key=sys.argv[sys.argv.index('--')+1:]
mode,v=key[:-2],key[-2:]
stripe=mode=='stripe'
x,y,w,h,k={
'03':(80,490,145,215,4),
'07':(315,525,155,195,4),
'17':(250,530,150,190,4),
'23':(230,470,190,255,3),
'20':(255,490,160,215,4.5)
}[v]
if v=='20':v='23'
if mode in ('clay','shell'):k-=1
S=bpy.context.scene
out=D/'compare'/('round'+stage)
out.mkdir(exist_ok=True)
S.camera=bpy.data.objects[v]
cam=S.camera.data
fit=json.loads((D/'cameras.json').read_text())[v]
cam.lens=fit['f_px']*36/w
cam.shift_x=(x+w/2-fit['cx'])/w
cam.shift_y=(fit['cy']-y-h/2)/w
S.render.resolution_x=int(w*k);S.render.resolution_y=int(h*k)
S.render.resolution_percentage=100
S.cycles.samples=18 if mode=="beauty" else 10
if mode in ('clay','shell'):
 if mode=='shell':
  # Inspect the final support structure with the glass and optical inserts lifted out.
  for o in S.objects:
   if o.name.startswith(('Guide ','Optic ','Projector ','Headlamp clear','Daylight guide','Blade glazing')):
    o.hide_render=True
 S.cycles.samples=5
 clay=bpy.data.materials.new('Clay')
 clay.use_nodes=True
 bs=clay.node_tree.nodes['Principled BSDF']
 bs.inputs[0].default_value=(.41,.41,.41,1)
 bs.inputs['Roughness'].default_value=.62
 for obj in S.objects:
  if obj.type=='MESH':
   for slot in obj.material_slots:slot.material=clay
if stripe:
 # Analytic distant stripe environment sampled in the reflected direction.
 # Replace every shader in this process only. No diffuse or light contribution.
 S.cycles.samples=4
 S.cycles.use_denoising=False
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  n=m.node_tree.nodes;link=m.node_tree.links.new
  n.clear()
  bs=n.new('ShaderNodeEmission')
  bs.inputs[0].default_value=(.074,.077,.085,1)
  link(bs.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
  if not m.name.startswith(('Obsidian','Polished black fascia','Graphite landing')): continue
  dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=(35,18,62)
  link(n.new('ShaderNodeTexCoord').outputs['Reflection'],dot.inputs[0])
  wave=n.new('ShaderNodeMath');wave.operation='SINE'
  link(dot.outputs[1],wave.inputs[0])
  ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
  r.elements[0].position=.02;r.elements[0].color=(.008,.009,.013,1)
  r.elements[1].position=.18;r.elements[1].color=(.93,.93,.93,1)
  link(wave.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs[0])
S.render.film_transparent=True
S.render.image_settings.color_mode='RGBA'
S.render.filepath=str(out/(key+'.png'))
bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(S.render.filepath,check_existing=False)
W,H=im.size
buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf)
a=buf.reshape(H,W,4)[::-1]
ref=np.fromfile(D/'compare'/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
photo=ref[y+(np.arange(H)*h//H)[:,None],x+np.arange(W)*w//W]
render=a[:,:,:3]*255*a[:,:,3:]+246*(1-a[:,:,3:])
np.save(out/(key+'.npy'),np.uint8(np.clip(render,0,255)))
runpy.run_path(str(D/'compare.py'))['png'](out/('detail_'+key+'.png'),np.concatenate((photo,render),1))

