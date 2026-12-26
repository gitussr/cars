"""Fast bottom-band alpha diagnostic. Use single.py for actual deliveries."""
import bpy,sys,json,runpy,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
n,v=sys.argv[-2:]
out=D/'compare'/('round'+n);assert int(n)>=39
S=bpy.context.scene
S.camera=S.objects[v];S.render.film_transparent=True
S.cycles.samples=12;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False
mat=bpy.data.materials.new('Mask');mat.use_nodes=True
t=mat.node_tree;t.links.new(t.nodes.new('ShaderNodeEmission').outputs[0],t.nodes['Material Output'].inputs[0])
S.view_layers[0].material_override=mat
S.render.use_border=True
S.render.border_max_y=.40
S.render.filepath=str(out/('probe'+v+'.png'))
bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(S.render.filepath)
px=np.empty((981,736,4),np.float32);im.pixels.foreach_get(px.ravel())
a=px[::-1,:,3]>=.5
old=np.load(D/'compare/round38'/(v+'.npy'))[:,:,3]>=128
a[:610]=old[:610]
f=runpy.run_path(str(D/'compare.py'))
photo=f['silhouette'](json.loads((D/'outlines.json').read_text())[v])
before,after=map(f['fill'],[old,a])
def score(mask):return np.sum(photo^mask)/np.sum(photo|mask)*100
yy,xx=np.where((after^before))
delta=(after^photo).astype(int)-(before^photo).astype(int)
report=dict(v=v,old=score(before),new=score(after),pixels=int(delta.sum()),regions=[int(d.sum()) for d in np.array_split(delta,8,axis=1)])
print('Score',report)
(out/('probe'+v+'.json')).write_text(json.dumps(report))
img=np.zeros((981,736,3))
img[before]=[55,55,55];img[photo]+=35
img[delta>0]=[255,64,0];img[delta<0]=[0,255,198]
f['png'](out/('diff'+v+'.png'),img[610:860].repeat(2,0).repeat(2,1))
