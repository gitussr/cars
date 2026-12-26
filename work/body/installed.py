"""Measure physical points of the installed assembly from saved local cages."""
import sys,bpy,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D))
from lamp_fit import marks,views,project,angle,np
out=D/'compare'/('round'+sys.argv[-1])
def vertex(name,i):
 obj=bpy.context.scene.objects[name+'.L']
 return np.array(obj.matrix_world@obj.data.vertices[i].co)
# Each long edge crossing the fold carries three extra crease samples.
indices=[0,6,9,15,18,21]
points={name:vertex('Lamp bezel',48+i) for name,i in zip(
 ('Inner foot','Outer foot','Outer head','Inner head','Upper bend','Lower bend'),indices)}
points.update({
 'Bar top':vertex('Daylight guide',43),'Bar base':vertex('Daylight guide',3),
 'Blade tip':vertex('Blade cap',5),
 'Ribs head':vertex('Louvre frame',21+15),'Ribs heel':vertex('Louvre frame',21+18),
 'Ribs foot':vertex('Louvre frame',21),'Ledge outside':vertex('Sill end',3),
 'Ledge front':vertex('Sill end',1),'Ledge elbow':vertex('Corner landing',0),
 'Ledge high':vertex('Ledge diagonal',3),'Pocket join':vertex('Ledge diagonal',2)})
lines=['# Installed corner, round '+sys.argv[-1],
'','The free triangulation in [the report](../../report.md) estimates a point independently for each feature. This table measures the assembled cage in [body.blend](../../body.blend). Each cell gives projected x,y in original pixels followed by distance to the hand pick. The fitted cameras and picks are identical for both tables.',
'','I sampled the zero-offset outer bevel, the inner support on the louvre surround, the centre of the core face at each end, and the top outside cap of the blade. The outside fold of the shelf supplies both outer points. The top of the diagonal shares the heel of the rib frame. Subdivision softens the tight corners slightly. Compare the image crops for their visible edges.',
'','|Point|X, Y, Z in metres|03|07|17|23|RMS px|','|---|---|---:|---:|---:|---:|---:|']
for n in marks:
 p=points[n];uv=project(p);err=np.linalg.norm(uv-marks[n],axis=1)
 lines.append('|'+n+'|'+', '.join(f'{x:.4f}' for x in p)+'|'+''.join(f'{x:.1f},{y:.1f} / {e:.2f}|' for (x,y),e in zip(uv,err))+f'{np.mean(err**2)**.5:.2f}|')
for i,v in enumerate(views):
 audit=json.loads((out/('audit'+v+'.json')).read_text())
 assert np.allclose([project(points[n])[i] for n in ('Bar top','Bar base')],audit['ends'],atol=.01)
 assert all(t['missed']==0 for t in audit.get('far',{}).values())
(out/'installed.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('Checked installed features and ray audits')
