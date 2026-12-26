"""Audit the installed guide and opposite shell in one fixed view. No save."""
import sys,bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
sys.dont_write_bytecode=True
from lamp_fit import matrix,views,angle,marks
stage,v=sys.argv[-2:]
S=bpy.context.scene
out=D/'compare'/('round'+stage)
m=matrix(v)
def project(p):
 q=m@np.r_[p,1]
 return q[:2]/q[2]
def pts(n):return np.array([o.co[:] for o in S.objects[n+'.L'].data.vertices])
core=pts('Daylight guide').reshape(-1,8,3)
ab=[project(x[3]) for x in [core[-1],core[0]]]
i=views.index(v)
tar=[np.array(marks[k][i]) for k in ['Bar top','Bar base']]
data={'view':v,'ends':np.round(ab,2).tolist(),'dist':np.round(np.linalg.norm(np.subtract(ab,tar),axis=1),2).tolist(),
      'tilt':round(angle(*ab),3),'reference':round(angle(*tar),3)}
assert abs(data['tilt']-data['reference'])<2
if v in ('17','23'):
 # Shoot rays across the far optic, with the transmitting layers and
 # optical inserts temporarily removed. Require an opaque shell behind.
 side='.R' if v=='17' else '.L'
 for o in list(S.objects):
  if o.name.endswith(side) and o.name.startswith(('Headlamp clear','Optic','Guide','Daylight guide','Projector','Inner bezel','Bezel arris')):
   o.hide_viewport=True
  for mod in o.modifiers:
   if mod.type=='SUBSURF':mod.levels=mod.render_levels
 eye=S.objects[v].location
 dg=bpy.context.evaluated_depsgraph_get()
 tests={}
 for name,poly in [('core',core),('window',pts('Headlamp clear cover').reshape(-1,3,3))]:
  missed=0;total=0
  for ra,rb in zip(poly,poly[1:]):
   for t in np.linspace(0,1,32):
    row=(1-t)*ra+t*rb
    for a,b in zip(row,row[1:]):
     for u in np.linspace(0,1,8):
      p=Vector(((1-u)*a+u*b)*([-1,1,1] if v=='17' else [1,1,1]))
      ok=S.ray_cast(dg,eye,(p-eye).normalized())[0]
      total+=1
      if not ok:missed+=1
  tests[name]={'missed':missed,'total':total}
 data['far']=tests
print(data)
(out/('audit'+v+'.json')).write_text(json.dumps(data,indent=2))
