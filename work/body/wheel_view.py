"""One true camera crop in a fresh background process. No scene writes."""
from pathlib import Path
import bpy,sys,json,runpy,numpy as np
from mathutils import Matrix
D=Path(__file__).resolve().parent
stage,mode,v=sys.argv[sys.argv.index('--')+1:]
assert int(stage)>=39
out=D/'compare'/('round'+stage)
out.mkdir(exist_ok=True)
x,y,w,h,k={
 '18':(220,573,296,284,2.4),'23':(51,515,300,330,2.25),
 '17':(315,545,210,252,3),'13':(152,547,240,224,3),
 '07':(174,540,236,263,3),'20':(111,252,520,570,1.4)
}[v]
S=bpy.context.scene
if v=='20':
 fit=json.loads((D/'wheel20.json').read_text())
 S.camera=bpy.data.objects['23']
 S.camera.matrix_world=Matrix(fit['matrix_world'])
else:
 fit=json.loads((D/'cameras.json').read_text())[v]
 S.camera=bpy.data.objects[v]
cam=S.camera.data
cam.lens=fit['f_px']*36/w
cam.shift_x=(x+w/2-fit['cx'])/w
cam.shift_y=(fit['cy']-y-h/2)/w
S.render.resolution_x=round(w*k);S.render.resolution_y=round(h*k)
S.render.resolution_percentage=100
S.cycles.samples=10
if mode=='clay':
 clay=bpy.data.materials.new('Clay');clay.use_nodes=True
 clay.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.31,.31,.31,1)
 S.view_layers[0].material_override=clay
 S.cycles.samples=6
if mode=='stripe':
 S.cycles.samples=4
 S.cycles.use_denoising=False
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  n=m.node_tree.nodes;link=m.node_tree.links.new
  n.clear()
  bs=n.new('ShaderNodeEmission')
  bs.inputs[0].default_value=(.044,.045,.051,1)
  link(bs.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
  if not m.name.startswith('Forged'):continue
  dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=(13,24,38)
  link(n.new('ShaderNodeTexCoord').outputs['Reflection'],dot.inputs[0])
  wave=n.new('ShaderNodeMath');wave.operation='SINE'
  link(dot.outputs[1],wave.inputs[0])
  ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
  r.elements[0].position=.02;r.elements[0].color=(.008,.009,.013,1)
  r.elements[1].position=.18;r.elements[1].color=(.93,.93,.93,1)
  link(wave.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs[0])
key=mode+v
S.render.film_transparent=True
S.render.image_settings.color_mode='RGBA'
S.render.filepath=str(out/(key+'.png'))
bpy.ops.render.render(write_still=True)
def read(path):
 im=bpy.data.images.load(str(path),check_existing=False)
 W,H=im.size
 buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf)
 return buf.reshape(H,W,4)[::-1]
a=read(S.render.filepath);H,W=a.shape[:2]
ref=read(D.parents[1]/fit['file'])
photo=np.uint8(255*ref[y+(np.arange(H)*h//H)[:,None],x+np.arange(W)*w//W,:3]+.5)
render=np.uint8(np.clip(a[:,:,:3]*255*a[:,:,3:]+246*(1-a[:,:,3:])+.5,0,255))
np.save(out/(key+'.npy'),render)
cols=[photo]
if mode=='wheel' and stage!='39':
 cols.append(np.load(D/'compare/round39'/('wheel'+v+'.npy')))
cols.append(render)
runpy.run_path(str(D/'compare.py'))['png'](out/('review_'+key+'.png'),np.concatenate(cols,1))
