"""Low memory validation of a border around the affected silhouette, original camera."""
from pathlib import Path
import bpy, numpy as np,json,sys,runpy
D=Path(__file__).resolve().parent
C=D/'compare'
stage,v=sys.argv[-2:]
out=C/('round'+stage)
S=bpy.context.scene
S.camera=bpy.data.objects[v]
x,y,w,h={'03':(80,489,48,215),'07':(665,507,50,166),'13':(0,516,56,141),'17':(30,530,50,159),'19':(698,485,38,113),'23':(663,439,58,204)}[v]
S.cycles.samples=12
S.cycles.use_denoising=False
S.render.resolution_percentage=100
S.render.use_border=True
S.render.use_crop_to_border=True
S.render.border_min_x=(x+.02)/736
S.render.border_max_x=(x+w+.02)/736
S.render.border_min_y=(981-y-h+.02)/981
S.render.border_max_y=(981-y+.02)/981
S.render.film_transparent=True
S.render.image_settings.color_mode='RGBA'
S.render.filepath=str(out/f'edge{v}.png')
bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(S.render.filepath,check_existing=False)
assert list(im.size)==[w,h], im.size[:]
a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a)
new=a.reshape(h,w,4)[::-1,:,3]>=.5
old=np.load(C/f'round24/{v}.npy')[y:y+h,x:x+w,3]>=128
target=runpy.run_path(str(D/'compare.py'))['silhouette'](json.loads((D/'outlines.json').read_text())[v])[y:y+h,x:x+w]
delta=(new^target).sum(1)-(old^target).sum(1)
print('edge',v,delta.sum(),[(i+y,int(delta[i:i+10].sum())) for i in range(0,h,10) if delta[i:i+10].sum()])
