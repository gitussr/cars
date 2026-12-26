# Render a magnified sub-frustum without allocating the full-size image.
from pathlib import Path
import bpy,sys,json,runpy,numpy as np
D=Path(__file__).resolve().parent
stage,key=sys.argv[sys.argv.index('--')+1:]
stripe=key.startswith('stripe_')
crop=key.removeprefix('stripe_')
assert stage.isdecimal() and int(stage)>=4
v,x,y,w,h,k={
 'wing23':('23',49,401,366,294,2),
 'hood23':('23',92,367,604,167,1.2),
 'side13':('13',172,486,536,213,1.36),
 'rear18':('18',75,458,621,294,1.18),
 'corner17':('17',245,514,185,225,3),
 'corner23':('23',211,455,247,270,2.75),
 'headlight':('23',228,471,216,264,3),
 'taillight':('15',263,306,180,378,2),
 'bumper':('03',328,591,348,198,2),
 'wheel':('18',219,567,300,300,2),
 'rear':('15',56,579,360,266,2),
 'mirror':('17',417,367,184,163,3),
 'header':('03',130,293,476,177,1.5)
}[crop]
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
S.cycles.samples=10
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
  if not m.name.startswith('Obsidian'): continue
  dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=(35,18,62) if crop!='hood23' else (58,12,26)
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

