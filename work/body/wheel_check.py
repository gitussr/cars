"""Audit saved scene and exercise wheel controls in memory."""
import bpy,numpy as np,sys,json,csv
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
stage=sys.argv[-1]
out=D/'compare'/('round'+stage)
S=bpy.context.scene
meshes=[o for o in S.objects if o.type=='MESH']
with (D/'topology.csv').open(encoding='utf-8-sig') as f:
 rows={r['object']:[int(r[k]) for k in ('quads','triangles','ngons')] for r in csv.DictReader(f)}
assert len(meshes)==len(rows)
def coords(o):
 a=np.empty((len(o.data.vertices),3),np.float32)
 o.data.vertices.foreach_get('co',a.ravel());return a
def world(o):
 M=np.array(o.matrix_world)
 return coords(o)@M[:3,:3].T+M[:3,3]
def report(*a):
 line=' '.join(map(str,a))
 print(line);log.append(line)
log=[]
bounds=[]
for o in meshes:
 assert rows[o.name]==[len(o.data.polygons),0,0]
 assert all(len(p.vertices)==4 for p in o.data.polygons)
 if not o.name.startswith('Mirror'):
  xyz=world(o)
  bounds.extend([xyz.min(0),xyz.max(0)])
unique={o.data for o in meshes}
report(len(rows),'meshes',sum(r[0] for r in rows.values()),'quads',len(unique),'unique meshes',sum(len(d.polygons) for d in unique),'unique quads')
report('Envelope',np.ptp(bounds,axis=0),'min',np.min(bounds,axis=0))
assert np.allclose(np.ptp(bounds,axis=0),[2.06,5.41,1.938],atol=1e-5)
cams=json.loads((D/'cameras.json').read_text())
for k,c in cams.items():assert np.allclose(np.array(S.objects[k].matrix_world),c['matrix_world'],atol=2e-6)
assert (out/'build_snapshot.txt').read_bytes()==(D/'build_body.py').read_bytes()
if (out/'metrics.json').exists():
 for k in cams:
  for pre in ['render','side','overlay']:
   fn=pre+'_'+k+'.png'
   assert (D/'compare'/fn).read_bytes()==(out/fn).read_bytes()
 for v in ['18','23','17','13','20','07']:
  assert (out/('review_wheel'+v+'.png')).stat().st_size>150000
 report('All comparison plates and published copies checked')
for letter in 'AB':
 o=S.objects['Blade '+letter+' 1 / Front.L']
 v=coords(o)
 deviations=[]
 for f in o.data.polygons:
  p=v[list(f.vertices)].astype(float)
  n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)
  deviations.append(abs((p[3]-p[0])@n))
 report('Max quad warp, blade',letter,round(max(deviations)*1e6,4),'microns')
 assert max(deviations)<1e-6
def project(v,pt):
 c=cams[v];m=np.array(c['matrix_world'])
 x,y,z=(pt-m[:3,3])@m[:3,:3]
 return np.array([c['cx']-c['f_px']*x/z,c['cy']+c['f_px']*y/z])
pts=[]
for letter in 'AB':
 a=world(S.objects['Blade '+letter+' 2 / Rear.L']).reshape(8,22,3)
 # Radial station 103 mm, flange station 303 mm and the spine kink.
 root=.28*a[1]+.72*a[2]
 i,j=(17,2) if letter=='A' else (2,17)
 pts.append([root[i],root[j],a[6,i],a[6,j],a[4,10]])
for part,xyz,picks in [
 ('root',np.array(pts)[:,:2].reshape(-1,3),[[371.6,699],[363.6,699],[360,700.6],[352.6,704.4]]),
 ('rim',np.array(pts)[:,2:4].reshape(-1,3),[[382.8,645.4],[364.4,644.8],[345.2,646.4],[328.4,653.6]]),
 ('hook',np.array(pts)[:,4],[[373.4,659],[340.4,665]]),
 ('lug',[world(S.objects['Lug • hex %d / Rear.L'%k])[-6:].mean(0) for k in range(1,7)],
 [[388,723.4],[376,709],[357.2,712],[350.2,728.6],[362.2,743.4],[381.4,741.4]])]:
 uv=np.array([project('18',p) for p in xyz])
 report('Installed 18',part,'uv',uv.round(2).tolist(),'errors px',np.round(np.linalg.norm(uv-picks,axis=1),2).tolist())
 if part in ('root','rim'):report('Widths mm',np.round(np.linalg.norm(xyz[::2]-xyz[1::2],axis=1)*1000,2))
assemblies={}
for o in meshes:
 if not o.users_collection[0].name.startswith('05') or o.name.startswith('Arch •'):continue
 stem,key=o.name.split(' / ')
 assemblies.setdefault(stem,set()).add(o.data)
 spin=S.objects['Spin • '+key]
 if stem.startswith(('Caliper','Brake')):assert o.parent==spin.parent
 else:assert o.parent==spin
assert all(len(ds)==1 for ds in assemblies.values())
report('Shared components',len(assemblies),'per corner')
for key in ['Front.L','Rear.L','Front.R','Rear.R']:
 spin=S.objects['Spin • '+key];root=spin.parent
 sign=1 if key.endswith('L') else -1;front=key.startswith('Front')
 assert np.allclose(root.location,[sign*(.8685 if front else .865),-1.5355 if front else 1.5355,.4188])
 tire=S.objects['Tyre • casing / '+key];brake=S.objects['Caliper • bridge / '+key];disc=S.objects['Rotor • friction 0 / '+key]
 for obj in (brake,disc,tire):assert np.allclose(obj.matrix_world.translation,root.location)
 v=coords(tire)
 assert abs(np.ptp(v[:,0])-.285)<1e-6 and abs(np.linalg.norm(v[:,1:],axis=1).max()-.4188)<1e-6
 b=world(brake);r=world(disc);start=spin.rotation_euler.x
 for delta in (0,.72):
  spin.rotation_euler.x=start+delta;bpy.context.view_layer.update()
  dep=bpy.context.evaluated_depsgraph_get()
  pts=world(tire.evaluated_get(dep));low=pts[pts[:,2]<.0001]
  report(key,'spin delta',delta,'z min',round(pts[:,2].min(),6),'flat points',len(low),'flat length',round(np.ptp(low[:,1]),4) if len(low) else 0)
  assert np.allclose(b,world(brake)) and (delta==0 or not np.allclose(r,world(disc)))
 if front:
  root.rotation_euler.z=.18;bpy.context.view_layer.update()
  assert not np.allclose(b,world(brake))
  root.rotation_euler.z=0
 spin.rotation_euler.x=start;bpy.context.view_layer.update()
# Compare every object outside collection 05, including topology, placement,
# subdivision levels, used material names, studio lights and camera optics.
current={o.name:o for o in S.objects if not o.users_collection[0].name.startswith('05')}
with bpy.data.libraries.load(str(D/'v6/body.blend'),link=False) as (src,dst):
 names=list(src.objects);dst.objects=list(names)
checked=0
for name,old in zip(names,dst.objects):
 if name not in current:continue
 new=current[name];assert old.type==new.type
 assert np.allclose(old.matrix_basis,new.matrix_basis,atol=1e-6),name
 if old.type=='MESH':
  assert np.array_equal(coords(old),coords(new)),name
  def loops(o):
   a=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',a);return a
  assert np.array_equal(loops(old),loops(new)),name
  assert [(m.type,getattr(m,'render_levels',0)) for m in old.modifiers]==[(m.type,getattr(m,'render_levels',0)) for m in new.modifiers]
  assert [m.name.split('.')[0] for m in old.data.materials]==[m.name.split('.')[0] for m in new.data.materials]
 elif old.type=='LIGHT':
  for k in ('energy','size','size_y','color'):assert np.allclose(getattr(old.data,k),getattr(new.data,k))
 elif old.type=='CAMERA':
  for k in ('lens','shift_x','shift_y'):assert np.allclose(getattr(old.data,k),getattr(new.data,k))
 checked+=1
assert checked==len(current)
report('Unchanged outside rolling stock',checked)
(out/'verified.txt').write_text('\n'.join(log),encoding='utf8')
