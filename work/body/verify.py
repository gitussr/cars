"""Read-only check of the saved Blender scene, topology table and comparisons."""
import sys,json,bpy,csv,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
stage=int(sys.argv[-1]) if sys.argv[-1].isdecimal() else 12
assert stage>=7
S=bpy.context.scene
cams=json.loads((D/'cameras.json').read_text())
with (D/'topology.csv').open(encoding='utf-8-sig') as f:
 rows={r['object']:[int(r[k]) for k in ('quads','triangles','ngons')] for r in csv.DictReader(f)}
meshes=[o for o in S.objects if o.type=='MESH']
assert len(meshes)==len(rows)
bounds=[]
for obj in meshes:
 assert rows[obj.name]==[len(obj.data.polygons),0,0]
 assert all(len(p.vertices)==4 for p in obj.data.polygons)
 if not obj.name.startswith('Mirror'):
  for p in obj.bound_box:bounds.append(tuple(obj.matrix_world@__import__('mathutils').Vector(p)))
assert np.allclose(np.ptp(bounds,0),[2.06,5.41,1.938],atol=.00001)
print('Cage bounds',np.min(bounds,0),np.max(bounds,0),'size',np.ptp(bounds,0))
print(len(meshes),'meshes,',sum(r[0] for r in rows.values()),'quads')
for i in range(3):
 for sign in [-1,1]:
  print('extreme',i,max((sign*(o.matrix_world@__import__('mathutils').Vector(p))[i],o.name) for o in meshes if not o.name.startswith('Mirror') for p in o.bound_box))
for v,c in cams.items():
 assert np.allclose(np.array(S.objects[v].matrix_world),c['matrix_world'],atol=2e-6)
 if 'geometry' in sys.argv:continue
 for directory in [D/'compare']+[D/'compare'/('round'+str(i)) for i in (1,2,3,5,6,stage)]:
  for prefix in ['side','render','overlay']:
   f=directory/(prefix+'_'+v+'.png')
   with f.open('rb') as im:
    assert struct.unpack('>II',im.read(24)[16:])==((1472 if prefix=='side' else 736),981)
for f in ['clay_side','clay_top','clay_front34','clay_rear34','wire_front34']:
 assert (D/(f+'.png')).stat().st_size>20000
if 'geometry' not in sys.argv:
 out=D/'compare'/('round'+str(stage))
 assert (out/'build_snapshot.txt').read_bytes()==(D/'build_body.py').read_bytes()
 for f in ['match_17','match_23','match_03','plan']:
  assert (D/'compare'/'round9'/(f+'.png')).stat().st_size>10000
 for k in (['corner17','wing23','side13','rear18'] if stage>=13 else ['corner17','corner23']):
  assert (out/('review_'+k+'.png')).stat().st_size>20000
  sizes=[]
  for n in [7 if stage<13 else (12 if k in ('corner17','wing23') else 13),stage]:
   with (D/'compare'/('round'+str(n))/('detail_'+k+'.png')).open('rb') as im:
    sizes.append(struct.unpack('>II',im.read(24)[16:]))
  assert sizes[0]==sizes[1],k
 for k in cams:
  for pre in ['render','side','overlay']:
   f=pre+'_'+k+'.png'
   assert (D/'compare'/f).read_bytes()==(D/'compare'/('round'+str(stage))/f).read_bytes()
 print('Before and after dimensions and final plates OK')
print('Camera transforms and topology OK')
# Compare evaluated placement of the authored left/right cages in world space.
def points(o):
 coords=np.empty(len(o.data.vertices)*3,dtype=np.float32)
 o.data.vertices.foreach_get('co',coords)
 M=np.array(o.matrix_world)
 return coords.reshape(-1,3)@M[:3,:3].T+M[:3,3]
pairs=0
for o in meshes:
 if '.L' not in o.name:continue
 if not (o.name.startswith(('Front wing.', 'Wing crown.', 'Amber side marker.', 'Marker gasket.', 'Wing to apron seam.')) or o.users_collection[0].name.startswith('03')):continue
 other=S.objects[o.name.replace('.L','.R')]
 a=points(o)*[-1,1,1];b=points(other)
 if not np.allclose(a,b,rtol=0,atol=2e-6):
  # Mirroring a sweep can reverse its angular parameter.
  assert all(np.min(np.linalg.norm(b-p,axis=1))<2e-6 for p in a),o.name
  assert all(np.min(np.linalg.norm(a-p,axis=1))<2e-6 for p in b),o.name
 pairs+=1
print(pairs,'mirrored pairs checked')
# The incoming file is opened as a read-only library. Objects are not
# linked to this scene. This invocation exits without saving the file.
saved={o.name:o for o in meshes}
with bpy.data.libraries.load(str(D/('v4' if stage>=13 else 'v3')/'body.blend'),link=False) as (src,dst):
 names=list(src.objects);dst.objects=list(names)
edited=[];same=0
for name,prior in zip(names,dst.objects):
 if not prior or prior.type!='MESH':continue
 obj=saved.get(name)
 if obj is None:continue
 def authored(o):
  result=np.empty(3*len(o.data.vertices),np.float32)
  o.data.vertices.foreach_get('co',result)
  return result
 if np.array_equal(authored(prior),authored(obj)) and np.array_equal(prior.matrix_basis,obj.matrix_basis):
  same+=1
 else:edited.append(name)
print(same,'unchanged incoming cages')
print('Changed base names:',sorted(set(n.split('.')[0] for n in edited)))
allowed=('Front wing.','Wing crown.','Amber side marker.','Bonnet','Lower cheek.','Blade header.','Blade ribbon.','Corner return.','Daylight guide.','Front light housing.','Front mask.','Guide flute.','Headlamp clear cover.','Intake rib.','Lamp reveal.','Optic well ','Projector ','Upper blade.')
if stage>=13:
 allowed+=('Arch surround.','Filler door seam','Marker gasket.','Wing to apron seam.','Corner landing.','Corner heel.','Lamp foot.','Inner cheek.','Blade recess.','Blade undercut.','Lamp sill.','Inner visor.','Blade ribbon.','Guide bed.','Guide prism.','Guide outside edge.','Reflector crescent','Flute glint.','Inner rib.','Bonnet corner gap.')
 allowed+=('Rear quarter.','Daylight reflector.')
 oldnames=set(n for n,o in zip(names,dst.objects) if o and o.type=='MESH')
 assert not oldnames-set(saved)
 assert set(saved)-oldnames=={'Projector bridge.L','Projector bridge.R'}
assert all(n.startswith(allowed) for n in edited),[n for n in edited if not n.startswith(allowed)]
for v in ('17','23'):
 sign=1 if v=='17' else -1
 marker=S.objects['Amber side marker.'+('L' if sign==1 else 'R')]
 eye=S.objects[v].location
 dg=bpy.context.evaluated_depsgraph_get()
 for i in range(2,19,3):
  pos=marker.data.vertices[i*6+2].co
  hit=S.ray_cast(dg,eye,(pos-eye).normalized())[4]
  assert hit==marker,(v,i,hit)
print('Amber lens centreline visible on both sides')

if stage>=12 and 'geometry' not in sys.argv:
 baseline=json.loads((D/'compare'/('round12' if stage>=13 else 'round6')/'metrics.json').read_text())
 revised=json.loads((out/'metrics.json').read_text())
 for v in cams:
  a,b=[t[v]['mismatch_pct'] for t in (baseline,revised)]
  if stage>=13:
   x,y=baseline[v],revised[v]
   assert (y['extra']+y['missing'])*x['union']<=(x['extra']+x['missing'])*y['union'],(v,a,b)
  else:assert (b<a if v in ('03','07','17','23') else b<=a),(v,a,b)
 print('All eight outline targets met')
