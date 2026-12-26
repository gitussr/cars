import bpy,numpy as np,json,sys
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
cams=json.loads((D/'cameras.json').read_text())
S=bpy.context.scene
for o in S.objects:
 for m in o.modifiers:
  if m.type=='SUBSURF':m.levels=m.render_levels
dg=bpy.context.evaluated_depsgraph_get()
v=sys.argv[-1]
c=cams[v]
p=S.objects[v].matrix_world
def point(x,y):
 d=p.to_3x3()@Vector(((x-c['cx'])/c['f_px'],(c['cy']-y)/c['f_px'],-1))
 ok,pos,n,idx,obj,m=S.ray_cast(dg,p.translation,d)
 return obj.name if ok else 'air'
if v=='17' and 'joins' in sys.argv:
 for y in [560,565,569,675,679,682,685,688,690,693,694,695,696,697,698,700]:
  names=[]
  for x in range(265,385):
   name=point(x,y)
   if not names or name!=names[-1][1]:names.append((x,name))
  print(y,names)
else:
 a=np.load(D/f'compare/round24/{v}.npy')[:,:,3]>=128
 for y in range(450 if v=='23' else 505,666,4):
  side=-1 if v in ('13','17') else 1
  x=np.where(a[y])[0][0 if side<0 else -1]
  for i in range(14,-17,-1):
   hit=point(x+i*side+.5,y+.5)
   if hit!='air':break
  print(y,x,i,hit)

