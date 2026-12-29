"""Run in Blender 4.5 background mode. All fitting coordinates below are mm.
The donor faces +Y. Rotate its complete coordinate system into SUV space.
"""
import bpy, bmesh, numpy as np, re, math, json, struct
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D.parent/'body/body.blend'),load_ui=False)
scene=bpy.context.scene
exterior=list(scene.objects)
# The original underbody has a solid black filler up to the belt. Preserve
# the radiused underside and both ends, cutting only inside the new tub.
def cut_floor():
 o=bpy.data.objects['Floor']
 bpy.ops.mesh.primitive_cube_add(location=(0,.193,1.03))
 c=bpy.context.object
 c.dimensions=(1.38,2.576,1.10)
 bpy.context.view_layer.update()
 bpy.context.view_layer.objects.active=o
 for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 m=o.modifiers.new('Cabin recess','BOOLEAN')
 m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=m.name)
 bpy.data.objects.remove(c,do_unlink=True)
 bpy.ops.mesh.primitive_cube_add(location=(0,1.95,1.24))
 c=bpy.context.object;c.dimensions=(1.38,1.10,.60)
 bpy.context.view_layer.update()
 m=o.modifiers.new('Load recess','BOOLEAN');m.operation='DIFFERENCE';m.object=c
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
 bpy.data.objects.remove(c,do_unlink=True)
cut_floor()
def collection(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
temp=collection('Donor')
def clean(n):return ' '.join(n.split()).replace('23 trim | Thread | ','')
def needed(n):
 n=clean(n)
 return n.startswith(('D0','D1','D2','D3','E0','L S0','L S1','R S0','R S1','C02','C03','C04','C05','C06','C07','C08','C09','C10','O Panel ','O Pull loop ','O Recess and latch ','X23 | 0')) and not n.startswith('X23 | 06')
with bpy.data.libraries.load(str(D.parent/'car23/car23_interior_painted.blend')) as (a,b):
 b.objects=[n for n in a.objects if needed(n)]
for o in b.objects:temp.objects.link(o)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
groups={}
def link(o,k):
 if k not in groups:groups[k]=collection('BH  /  '+k)
 groups[k].objects.link(o)
 return o
def mat(n):return bpy.data.materials['23 trim | '+n]
def xyz(x,y,z):return Vector((-x*.001,-y*.001,z*.001))
def mesh(n,v,f,m,k):
 me=bpy.data.meshes.new(n);me.from_pydata([xyz(*p) for p in v],[],f);me.update()
 me.materials.append(mat(m))
 return link(bpy.data.objects.new(n,me),k)
def loft(n,rows,m='panel',k='Shell',bevel=0):
 w=len(rows[0])
 faces=[tuple(reversed(range(w))),tuple(range(len(rows)*w-w,len(rows)*w))]
 for i in range(0,(len(rows)-1)*w,w):
  for a in range(w):
   b=(a+1)%w
   faces.append((i+a,i+b,i+b+w,i+a+w))
 o=mesh(n,sum(rows,[]),faces,m,k)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 if bevel:
  mod=o.modifiers.new('Edge radius','BEVEL');mod.width=bevel*.001;mod.segments=3;mod.harden_normals=True
  o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
 return o
def box(n,x,X,y,Y,z,Z,m='panel',k='Shell',r=4):
 return loft(n,[[(x,y,h),(X,y,h),(X,Y,h),(x,Y,h)] for h in (z,Z)],m,k,r)
def badge(n,x,y,z,w,h):
 c=bpy.data.curves.new(n,'FONT');c.body='BLACK HOUND';c.align_x='CENTER';c.align_y='CENTER'
 c.shear=.16;c.offset=.015;c.space_character=1.07;c.resolution_u=5
 o=link(bpy.data.objects.new(n,c),'Dash')
 o.location=xyz(x,y,z);o.rotation_euler=(math.pi/2,0,math.pi)
 c.materials.append(mat('cream'));bpy.context.view_layer.update()
 scale=min(w*.001/o.dimensions.x,h*.001/o.dimensions.y)
 o.scale=(scale,)*3;c.extrude=.0008/scale;c.bevel_depth=.00018/scale;c.bevel_resolution=2
def vertices(me):
 v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
def discard(me,mask):
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if mask[v.index]],context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
def ramp(x,a,b):return np.clip((x-a)/(b-a),0,1)
def dash(x):
 return x-222+106*ramp(x,139,166)+323*ramp(x,479,634)
def tunnel(me,x,y,z):
 # Preserve the top fittings, grow the plain side rails and lower the skirt.
 center=np.interp(y,[-445,-300,-248,-169,-83,50],[72,72,85,92,101,107])
 width=np.interp(y,[-445,-300,-248,-169,-83,50],[35,35,66,98,114,123])
 X=x-center
 X+=np.sign(X)*(172-width)*ramp(abs(X),width*.45,width-6)
 # Rigid parts on top of the tunnel keep their original widths.
 # Identify the one continuous tunnel shell by connectivity.
 faces=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',faces)
 pairs=faces.reshape(-1,2);idx=np.arange(len(x))
 while True:
  prev=idx.copy();np.minimum.at(idx,pairs,idx[pairs].min(axis=1)[:,None]);idx=idx[idx]
  if np.array_equal(idx,prev):break
 shell=idx==idx[z.argmin()]
 X=np.where(shell,X,x-np.where(y>0,107,95))
 drop=105*ramp(y,-135,0)
 return X,y+505+76*ramp(y,73,445),z+466-drop-(111-drop)*ramp(z,295,165)
def donor(o,rear=False):
 name=clean(o.name);code=name.split()[0];suffix=' rear' if rear else ' front'
 me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
 me.transform(o.matrix_world)
 def read():return (vertices(me)*1000).T.copy()
 x,y,z=read()
 if code=='C02':
  discard(me,~((z>164.8)&(z<174)&(y>-212)&(y<336)&(abs(x-72)>131)&(x>-470)&(x<614)))
  x,y,z=read()
 if code=='D04':
  # Letters are independent cream islands. Keep the original two slashes.
  # Use component centres to separate the left stripe from the lettering.
  bm=bmesh.new();bm.from_mesh(me)
  for v in bm.verts:v.tag=False
  remove=[]
  for v in bm.verts:
   if v.tag:continue
   todo=[v];v.tag=True;island=[]
   for a in todo:
    island.append(a)
    for e in a.link_edges:
     b=e.other_vert(a)
     if not b.tag:b.tag=True;todo.append(b)
   xx=x[[a.index for a in island]]
   if xx.min()>476 and xx.max()<568 and xx.mean()>493:remove+=island
  bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(me);bm.free();me.update()
  x,y,z=read()
 k='Dash';n=name.replace('X23 | ','').replace(' / 23',' / BLACK HOUND')
 if 'Thread |' in o.name:n+=' • stitch'
 if code in ('L','R'):
  sign=-1 if code=='L' else 1
  X=x+sign*((354 if rear else 450)-(228 if sign<0 else 371))
  Y=y+(-410 if rear else 570);Z=z+620
  k='Seats'+suffix;n+=suffix
 elif code=='O' or '05 ' in name[:10] and code=='X23':
  sign=-1 if ('05 L ' in name or name.endswith(' L')) else 1
  X=x+sign*146
  Z=z+338
  # Give the door a deeper plain lower trim, leave hardware and TB rigid.
  Z-=137*ramp(z,480,368)
  Y=y+338+110*ramp(y,286,432)+57*ramp(y,-270,-578)
  if rear:
   Y=y-665+35*ramp(y,286,432)
   Y+=ramp(y,-275,-578)*np.interp(Z,[600,770,950,1070,1170,1370],[265,217,94,21,0,0])
  k='Doors'+suffix;n+=suffix
 elif code=='C02' or 'Heel plate' in name:
  X=x+np.where(x<0,-186,42);Y=y+557;Z=z+357;k='Footwells'
  if rear:Y=Y*.53-811;n+=suffix
  if code=='C02':
   # Drop disconnected triangles from the original broad floor sheet.
   mask=(abs(X)<237)|(abs(X)>657)|(y>331)|(y< -207)
   discard(me,mask);x,y,z=read();X=x+np.where(x<0,-186,42);Y=y+557;Z=z+357
   if rear:Y=Y*.53-811
 elif code=='C03':
  X,Y,Z=tunnel(me,x,y,z);k='Console'
 elif code in ('C04','C05','C06') or '02 ' in name[:10] and code=='X23':
  X=x-95;Y=y+505;Z=z+466;k='Console'
  if 'Tunnel piping' in name:
   Z-=105*ramp(y,-135,0)
   X-=12*ramp(y,-135,0)
 elif code in ('C07','C08') or '04 ' in name[:10] and code=='X23':
  X=x-222;Y=y+554;Z=z+357;k='Footwells'
 elif code=='C09' or '01 ' in name[:10] and code=='X23':
  X=x-159;Y=y+173;Z=z+358;k='Console'
 elif code=='C10':
  X=x;Y=y+316;Z=z+528;k='Roof trim'
 elif 'Air register' in name:
  X=x-np.where(z<695,107,116);Y=y+np.where(z<695,505,685);Z=z+np.where(z<695,361,344)
 elif 'Chassis plate' in name:
  X=x+62;Y=y+685;Z=z+344
 elif code=='D04':
  X=x-76+255*ramp(x,497,545);Y=y+685;Z=z+344
 elif code in ('D01','E01') or 'Hood seam' in name:
  X=dash(x);Z=z+344
  # Sweep the scuttle back along the curved bottom seal.
  end=1075-117*(X/850)**2
  Y=685+y-(685+364-end)*ramp(y,155,364)
  if code=='E01':
   Y=727+(end-727)*ramp(y,42,655-0.00041*x*x-12*ramp(abs(x),355,455))
   X=np.clip(X,-866,866)
   Z=np.minimum(Z,1354-10*(X/850)**2)-5*ramp(abs(X),750,850)*ramp(Y,880,950)
 elif code in ('D03','D20','D21','D22'):
  X=x-116;Y=y+685;Z=z+344
 else:
  X=x-222;Y=y+685;Z=z+344
  if code in ('D30','D31'):
   Z+=76*(ramp(y,58,-230) if code=='D30' else 1)
 if not len(x):return
 me.vertices.foreach_set('co',np.ascontiguousarray(np.column_stack((-X,-Y,Z))*.001,dtype='f').ravel());me.update()
 ob=link(bpy.data.objects.new(n,me),k)
 if code in ('D04','C03','C02','D31','C10') or 'Chassis plate' in name:
  print(n,np.round(np.array([[v.min(),v.max()] for v in (X,Y,Z)]).ravel()).astype(int))
for o in b.objects:
 name=clean(o.name)
 if 'Chassis plate | cream' in name:continue
 donor(o)
 if name.startswith(('L S','R S','O Panel','O Pull','O Recess','X23 | 05','C02')) or 'Heel plate' in name:donor(o,True)
bpy.data.collections.remove(temp)
bpy.data.orphans_purge(do_recursive=True)
badge('Passenger inscription',551,761,1049,259,40)
badge('Coachbuilder inscription',659,694,1178,78,9)
# Sealed cabin tub. The front arches end at y=1061. Rear wheels
# rise to 940 mm, with the felt liners starting at x=646.
box('Carpet pan',-902,902,-1020,1047,486,522,'floor')
box('Rear footwell extension',-633,633,-1475,-965,486,522,'floor')
box('Toe board',-929,929,1032,1056,487,1295,'floor')
box('Load deck',-774,774,-2485,-1400,953,985,'floor','Cargo',9)
box('Load step',-636,636,-1478,-1420,499,973,'floor','Cargo')
box('Tailgate lining',-774,774,-2495,-2460,923,1331,'panel','Cargo',12)
for s in [-1,1]:
 side=' L' if s<0 else ' R'
 def pair(a,b):return sorted([s*a,s*b])
 box('Arch housing'+side,*pair(622,902),-1990,-1005,947,979,'floor','Cargo',8)
 box('Arch return'+side,*pair(615,642),-1500,-1002,491,980,'floor','Cargo',9)
 box('Arch kick'+side,*pair(626,900),-1027,-985,488,977,'floor','Cargo',9)
 box('Quarter trim'+side,*pair(842,880),-2190,-1230,964,1325,'panel','Cargo',12)
 loft('Tail pocket'+side,[[(s*x,-y,z) for x,z in [(a,958),(b,958),(b,1326),(a,1326)]] for y,a,b in [(2120,842,875),(2190,828,870),(2310,760,800),(2480,740,778)]],'panel','Cargo',6)
 box('Cargo edge'+side,*pair(748,870),-2280,-1965,939,983,'floor','Cargo')
 box('Kick panel'+side,*pair(849,920),883,1052,498,1298,'floor')
 box('Sill'+side,*pair(807,927),-1010,1000,482,581,'rubber',r=12)
 box('Door backing'+side,*pair(876,925),-1004,966,536,1310)
 box('Door backing wing'+side,*pair(876,925),-1300,-991,957,1319)
 box('B return'+side,*pair(850,904),-221,-150,566,1319)
 for j,(y,Y) in enumerate([(-172,960),(-1280,-174),(-2200,-1285)]):
  def rail(t):
   z=1335+.012*t+6*math.cos(.0016*t)
   return [(s*(x-(.54*max(x-827,0) if j==2 or t< -735 else 0)),-t,z+h-(14 if j==2 else 0)) for x,h in [(827,-39),(827,-10),(923,-6),(934,-33),(905,-60),(852,-60)]]
  loft('Waist rail'+side,[rail(t) for t in np.linspace(-Y,-y,12)],'dash','Doors'+(' front' if j==0 else ' rear') if j<2 else 'Cargo',3)
 for rear in (False,True):
  x=354 if rear else 450;y=-410 if rear else 570
  k='Seats'+(' rear' if rear else ' front')
  for u in [-177,177]:
   a=s*x+u
   box('Seat riser'+side,a-42,a+42,y-852,y-329,519,781,'metal',k,12)
   box('Runner cap'+side,a-50,a+50,y-868,y-312,759,786,'rubber',k,6)
  box('Seat cross tie'+side,*pair(x-198,x+198),y-803,y-737,598,750,'panel',k,8)
 # Inner garnish follows the rake of each pillar, set behind the glass.
 for label,lo,hi,toplo,tophi in [('A',-958,-862,-290,-213),('B',120,234,103,225),('C',1228,1599,1044,1290),('D',2461,2583,2251,2358)]:
  rows=[]
  for t in np.linspace(0,1,16):
   a=lo+(toplo-lo)*t;b=hi+(tophi-hi)*t
   z=(1330+.012*a)*(1-t)+(1810-.008*(a*.001-.5)**2)*t
   x=949-146*t+12*math.sin(math.pi*t)-4*(a*.001-.6)**2-26*t*max(0,min(1,(720-a)/1000))
   cross=[(x-43-29*t,a),(x-43-29*t,b),(x-81-21*t,b-7),(x-86-21*t,a+9)]
   if label=='A':
    ax=(843-140*t-18*t**9)*(1-.034*t)
    ay=-986+654*t-31*math.sin(math.pi*t)-12*t**9
    cross=[(ax-29,ay+88),(x-88,a+72),(x-99,b+25),(x-135,b+22),(ax-72,ay+103)]
    z-=21*t
   if label=='D':
    z-=93*t
    cross=[(767-79*t,2280-140*t),(776-97*t,2470-233*t),(718-97*t,2488-249*t),(696-97*t,2444-227*t),(723-83*t,2250-125*t)]
   rows.append([(s*u,-v,z) for u,v in cross])
  loft(label+' pillar'+side,rows,'suede','Roof trim',5)
# Continuous roof lining, front and rear headers and cant rails
rows=[]
for u in np.linspace(-1,1,43):
 x=725*u;z=1852-56*abs(u)**5
 a=-366+147*u*u;b=2220-59*u*u
 rows.append([(x,-a,z-53),(x,-(a+104),z-14),(x,-(a+386),z),(x,-1680,z),(x,-(b-185),z-18),(x,-b,z-126),(x,-b,z-112),(x,-(b-185),z-5),(x,-1680,z+13),(x,-(a+386),z+13),(x,-(a+104),z-1),(x,-a,z-40)])
loft('Headlining',rows,'suede','Roof trim',3)
for s in [-1,1]:
 loft('Roof side trim',[[(s*x,-y,z) for x,z in [(677,1809),(721,1810),(729,1775),(706,1767),(673,1784)]] for y in [-197,2140]],'suede','Roof trim',6)
loft('Rear header',[[(x,-y,z-39*(x/688)**4) for y,z in [(2180,1712),(2199,1740),(2294,1703),(2296,1688)]] for x in np.linspace(-688,688,18)],'suede','Roof trim')
# Close the rear corners under the hatch seal.
for s in [-1,1]:
 loft('Load bay bolster'+(' L' if s<0 else ' R'),[[(s*x,-y,z) for x,y in [(724,2168),(800,2185),(774,2306),(762,2458),(716,2458),(693,2290)]] for z in (1296,1372)],'dash','Cargo',6)
 loft('Upper A return'+(' L' if s<0 else ' R'),[[(s*x,-y,z) for x,y in [(627,-260),(671,-275),(702,-220),(705,-174),(650,-198)]] for z in (1769,1796)],'suede','Roof trim',4)
box('Mirror shoe',-23,23,314,374,1782,1810,'rubber','Roof trim')
# Fill the forward and lateral dashboard returns, below the original pad.
loft('Scuttle infill',[[(x,y,z) for y,z in [(846,1203),(846,1320),(1074-113*(x/850)**2,1349-17*(x/850)**2),(1040-90*(x/850)**2,1203)]] for x in np.linspace(-870,870,48)],'dash','Dash')
for y in (469,613):
 box('Cradle anchor',153,209,y-20,y+20,543,684,'metal','Console',5)
box('Console plinth',-165,165,-447,996,520,671,'panel','Console',12)
box('Padded armrest',-156,156,-403,-38,773,926,'hide','Console',32)
box('Cubby',-160,160,-421,-21,598,809,'panel','Console',19)
box('Armrest reveal',-155,155,-402,-39,810,822,'steel','Console',5)
# Read only the ornament meshes from the supplied game file. No duplicate body.
def hound():
 data=(D.parent/'hound/turbobreak-suv-garage-hound.glb').read_bytes()
 size=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+size])
 def vectors(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]
  w={'VEC3':3,'SCALAR':1}[a['type']]
  return np.ndarray((a['count'],w),dt,data,28+size+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',w*np.dtype(dt).itemsize),np.dtype(dt).itemsize))
 for node in g['nodes']:
  if node.get('name')=='Emblem_Hound':
   q=node['rotation'];rot=np.array(Quaternion([q[3],*q[:3]]).to_matrix());offset=node['translation']
   for item in [node]+[g['nodes'][i] for i in node['children']]:
    for prim in g['meshes'][item['mesh']]['primitives']:
     v=vectors(prim['attributes']['POSITION'])@rot.T+offset
     v=v[:,[0,2,1]]*[1,-1,1]
     me=bpy.data.meshes.new(item['name']);me.from_pydata(v.tolist(),[],vectors(prim['indices']).reshape(-1,3).tolist());me.update()
     me.materials.append(mat('chrome' if item==node else 'red'))
     link(bpy.data.objects.new(item['name'],me),'Ornament')
   print('Hound',v.min(0),v.max(0))
hound()
eye=Vector((.45,.154,1.695))
cam=bpy.data.cameras.new('Driver eye');camera=link(bpy.data.objects.new('Driver eye',cam),'Views');scene.camera=camera
camera.location=eye;camera.rotation_euler=Vector((-.32,-1,-.546)).to_track_quat('-Z','Y').to_euler()
cam.lens=16.9;cam.clip_start=.025
scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
bpy.context.view_layer.update()
# Use evaluated triangles for clearance tests, original polygon edges for drawings.
dg=bpy.context.evaluated_depsgraph_get()
cache=[];manifest=[]
def capture(o,k):
 if o.type not in ('MESH','CURVE','FONT'):return
 ev=o.evaluated_get(dg);me=ev.to_mesh()
 if not me or not len(me.polygons):ev.to_mesh_clear();return
 M=np.array(ev.matrix_world);v=(vertices(me)@M[:3,:3].T+M[:3,3]).astype('f')
 tri=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',tri)
 edge=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',edge)
 colors=np.empty(len(me.loop_triangles),'i');me.loop_triangles.foreach_get('material_index',colors)
 mats=[m.name.split(' | ')[-1] if m else '' for m in me.materials]
 manifest.append([o.name,k,len(v),len(tri)//3,len(edge)//2,mats])
 v.tofile(binfile);tri.tofile(binfile);edge.tofile(binfile);colors.tofile(binfile)
 cache.append([o.name,k,v.min(0),v.max(0),v,tri.reshape(-1,3),None])
 ev.to_mesh_clear()
with open(D/'wire.bin','wb') as binfile:
 for o in exterior:
  if not o.hide_render:capture(o,'SUV')
 for k,c in groups.items():
  for o in c.objects:capture(o,k)
(D/'wire.json').write_text(json.dumps(manifest),encoding='utf8')
def tree(a):
 if a[-1] is None:a[-1]=BVHTree.FromPolygons(a[4].tolist(),a[5].tolist(),all_triangles=True)
 return a[-1]
hits={}
for i,a in enumerate(cache):
 if a[1] in ('SUV','Ornament'):continue
 for b in cache[:i]:
  if b[1]=='Ornament' or b[1]==a[1]:continue
  if b[1]=='SUV' or ('Seats' in a[1]+b[1] and 'Shell' not in (a[1],b[1])) or ('Dash' in (a[1],b[1]) and 'Doors' in a[1]+b[1]) or ('Console' in (a[1],b[1]) and 'Footwells' in (a[1],b[1])):
   if (a[3]<b[2]).any() or (b[3]<a[2]).any():continue
   pairs=tree(a).overlap(tree(b))
   if pairs:
    hits[a[0]+' / '+b[0]]=len(pairs)
for a in cache:
 if a[1]=='Console' and a[0].startswith('C09'):
  for b in cache:
   if b[0].startswith(('C03','Cradle anchor','R S06')):
    print('Bottle contact with',b[0],len(tree(a).overlap(tree(b))))
print('Contacts:',len(hits),str(hits)[:2300])
(D/'contacts.json').write_text(json.dumps(hits,indent=1))
for a in cache:
 if a[0] in ['Bonnet','Headlining','Floor'] or a[0].startswith('Emblem_Hound'):
  print(a[0],a[2],a[3])
for end in [(.0,-2.406,1.38),(.45,-4,1.20),(.45,.154,2)]:
 ray=Vector(end)-eye
 print('View',end,[(o[0],round(hit[3],3)) for o in cache if (o[1]!='SUV' or o[0] in ('Bonnet','Cowl')) and (hit:=tree(o).ray_cast(eye,ray.normalized(),ray.length))[0] is not None][:6])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_interior.blend'),compress=True)

