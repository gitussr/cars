"""Render exactly one view from the saved master, never resave the preview overrides."""
import sys,bpy,json,time
from pathlib import Path
from mathutils import Vector
import numpy as np
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
stage,v=args
assert stage.isdecimal() and int(stage)>0
S=bpy.context.scene
out=D/'compare'/('round'+stage)
out.mkdir(exist_ok=True)
S.render.film_transparent=True
S.render.image_settings.color_mode='RGBA'
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_depth='8'
S.cycles.samples={'1':4,'2':6,'3':12,'6':12}.get(stage,12 if int(stage)>=7 else 8)
S.render.resolution_percentage={'1':65,'2':75}.get(stage,100)
S.camera=bpy.data.objects[v]
S.render.filepath=str(out/('alpha_'+v+'.png'))
bpy.ops.render.render(write_still=True)
def pixels(path):
 im=bpy.data.images.load(str(path),check_existing=False)
 w,h=im.size
 raw=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(raw)
 bpy.data.images.remove(im)
 a=raw.reshape(h,w,4)[::-1]
 # Blender exposes stored channel values for these 8-bit byte images.
 return np.uint8(np.clip(a*255+.5,0,255))
photo=D.parent.parent/json.loads((D/'cameras.json').read_text())[v]['file']
ref=D/'compare'/('photo_'+v+'.raw')
pixels(photo)[:,:,:3].tofile(ref)
a=pixels(S.render.filepath)
np.save(out/(v+'.npy'),a)
print('Done',v,a.shape)
