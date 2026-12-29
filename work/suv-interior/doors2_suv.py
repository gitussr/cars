"""Build from the approved cabin. Run in Blender 4.5 background mode."""

import bpy, numpy as np, math, json, sys
from mathutils import Matrix, Vector
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'suv_colour.blend'))
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def group(o):
 return o.users_collection[0].name.split('  /  ')[-1]
def coords(me):
 a=np.empty(len(me.vertices)*3,'f')
 me.vertices.foreach_get('co',a)
 return a.reshape(-1,3)
def world(o):
 ev=o.evaluated_get(dg)
 m=ev.to_mesh()
 v=coords(m)
 ev.to_mesh_clear()
 M=np.array(ev.matrix_world)
 return v@M[:3,:3].T+M[:3,3]
import bmesh, subprocess
from math import radians,cos,sin,pi
orig=list(scene.objects)
O=bpy.data.objects
def newgroup(n):
 c=bpy.data.collections.new('BH  /  '+n)
 scene.collection.children.link(c)
 return c
frame=newgroup('Door apertures')
rig=newgroup('Door pivots')
doors={}
def put(n,me,c):
 o=O.new(n,me)
 c.objects.link(o)
 return o
def attach(o,p):
 if p:
  m=o.matrix_world.copy()
  o.parent=p
  o.matrix_world=m
def remove(o):
 O.remove(o,do_unlink=True)
def prep(o):
 me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
 me.transform(o.matrix_world)
 o.modifiers.clear()
 o.data=me
 o.matrix_world=Matrix.Identity(4)
 return me
def deform(o,fn):
 me=prep(o)
 for v in me.vertices:
  x,y,z=v.co
  X,Y,Z=fn(abs(x),y,z)
  v.co=(s*X,Y,Z)
 me.update()
def mat(n):
 return O[n].data.materials[0]
paint=mat('Rear door.L')
black=mat('B pillar.L')
rubber=mat('Jamb liner 0.L')
alloy=mat('Forward sill glint.L')
def loft(name,rows,m,p=None,r=0,loop=False):
 w=len(rows[0])
 verts=[(s*x,y,z) for row in rows for x,y,z in row]
 faces=[]
 for i in range(len(rows)-1+int(loop)):
  for j in range(w):
   a,b=i*w,(i+1)%len(rows)*w
   k=(j+1)%w
   faces.append([a+j,a+k,b+k,b+j])
 if not loop:faces+=[list(range(w))[::-1],list(range(len(verts)-w,len(verts)))]
 me=bpy.data.meshes.new(name)
 me.from_pydata(verts,[],faces)
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 me.materials.append(m)
 o=put(name+' '+side,me,frame if not p else cases[p.name])
 if r:
  b=o.modifiers.new('Edge radii','BEVEL');b.width=r;b.segments=2;b.harden_normals=True
 attach(o,p)
 return o
def box(name,x,y,z,a,b,c,m,p=None,r=.002):
 return loft(name,[[(x+i*a/2,y+j*b/2,z+k*c/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],m,p,r)
def tube(n,path,r,m,p=None,loop=False,count=10):
 rows=[]
 path=[Vector(v) for v in path]
 for i,v in enumerate(path):
  t=(path[(i+1)%len(path)] if loop or i<len(path)-1 else v)-(path[i-1] if i or loop else v)
  a=t.cross(Vector((1,0,0)) if abs(t.normalized().x)<.85 else Vector((0,1,0))).normalized()
  b=t.normalized().cross(a)
  rows.append([v+r*(cos(j*2*pi/count)*a+sin(j*2*pi/count)*b) for j in range(count)])
 return loft(n,rows,m,p,loop=loop)
def clip(o,cuts,parents,prepared=False):
 # Cut the evaluated surface, preserving the factory curvature on both sides.
 me=o.data if prepared else prep(o)
 for i,p in enumerate(parents):
  bm=bmesh.new();bm.from_mesh(me)
  for j,(pt,normal,gap) in enumerate(cuts):
   v=Vector(normal).normalized()
   pt=Vector(pt)+v*(gap if i>j else -gap)
   res=bmesh.ops.bisect_plane(bm,geom=list(bm.faces)+list(bm.edges)+list(bm.verts),dist=1e-7,plane_co=pt,plane_no=v,clear_inner=i>j,clear_outer=i<=j)
   edges=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
   if edges:
    res=bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    for f in res['faces']:f.smooth=False
  if bm.faces:
   new=me.copy();bm.to_mesh(new)
   obj=put(o.name+' section '+str(i),new,o.users_collection[0]);attach(obj,p)
  bm.free()
 remove(o)
def top(y):return 1.335+.012*y+.006*cos(1.6*y)
def jamb(z):return np.interp(z,[.35,.52,1,1.22,1.35],[-.916,-.929,-.965,-.978,-.94])
def join(z):return .214-.023*(z-.47)+.012*sin((z-.45)*3)
def back(z):return np.interp(z,[.35,.54,.615,.7,.76,.845,.95,1.06,1.145,1.235,1.39],[.984,.987,1.001,1.028,1.058,1.111,1.194,1.265,1.30,1.32,1.3])
def clamp(u):return min(1,max(0,u))
def sidept(y,t,d=0):
 z=(top(y)+.005)*(1-t)+(1.815-.008*(y-.5)**2)*t
 x=.949-.146*t+.012*sin(t*pi)-.004*(y-.6)**2
 f=clamp((z-1.35)/.51);g=clamp((.72-y)/1.08)
 return (x*(1-.034*f*f*(3-2*f)*g*g*(3-2*g))-d,y,z)
cases={}
watch={o.name:world(o) for o in orig if o.type=='MESH' and o.name.startswith(('Front door.','Rear door.','Front glass.','Rear door glass.','Vent glass.','Front wing.','Arch surround.','Rear quarter.','Quarter glass.'))}
for s,side in [(1,'L'),(-1,'R')]:
 h='.'+side
 F,R=['Door_'+k+side for k in 'FR']
 for key,y in [(F,-1.024),(R,.181)]:
  p=put(key,None,rig)
  doors[key]=p;cases[key]=newgroup(key+' fittings')
  p.location=(s*(1.013 if key==F else 1.007),y,.92)
  p.empty_display_type='CIRCLE';p.empty_display_size=.052
  p.lock_location=(True,)*3;p.lock_rotation=(True,True,False)
  p['Open degrees']=-65*s
  limit=p.constraints.new('LIMIT_ROTATION');limit.owner_space='LOCAL';limit.use_limit_z=True
  limit.min_z,limit.max_z=sorted([0,radians(-65*s)])
 bpy.context.view_layer.update()
 F,R=doors[F],doors[R]
 for o in list(scene.objects):
  if not o.users_collection:continue
  n=o.name
  if group(o) in ['Doors front','Doors rear'] and world(o)[:,0].mean()*s>0:
   rear=group(o)=='Doors rear'
   def liner(x,y,z):
    if rear:
     y=.268+.852*(y-.198)
     y=min(y,back(z)-.092, .953 if z<1.015 else 1.208)
    else:
     y=y-.072*clamp((y+.20)/.383)

    return x,y,z
   # Keep the trim inside the dash overlap fixed and carry the remainder on the leaf.
   split=not rear and world(o)[:,1].min()<-.665
   deform(o,liner)
   if split:
    clip(o,[((0,-.665,0),(0,1,0),.00105)],[None,F],prepared=True)
    if n.startswith('Waist rail'):
     for v in O[n+' section 0'].data.vertices:
      v.co.x=s*min(abs(v.co.x),.888)
   else:attach(o,R if rear else F)

  if h not in n:continue
  if n.startswith(('Front door.','Forward door','Forward sill','Front glass.','Mirror ','A post.','Shut line 0.')):
   if n.startswith('Forward'):deform(o,lambda x,y,z:(x,min(y,.201-.16*(.210-y)) if y>.19 else y,z))

   if n.startswith('Mirror mount'):deform(o,lambda x,y,z:(x,max(y,-.923,-.911+1.365*(z-1.34)),z))
   if n.startswith('Shut line 0.'):deform(o,lambda x,y,z:(x,y+.00235,z))
   attach(o,F)
  if n.startswith(('Rear door','Aft door','Aft sill','Vent glass.','Divider.','Shut line 1.')):attach(o,R)
  if n.startswith(('Handle cup','Door pull','Pull highlight','Pull undercut','Latch split')):attach(o,R if n.endswith('001') else F)
 for n in ['Door backing ','Door backing wing ','B return ']:remove(O[n+side])
 for i,dy in [(1,.00172),(2,.00385)]:
  deform(O['Shut line '+str(i)+h],lambda x,y,z:(x,y+dy,z))
 for j in range(3):remove(O['Jamb liner '+str(j)+h])
 # Use the same separating planes through every layer of the sash.
 mid=((s*.95,.199,1.34),(-s*.235,1,0),.0014)
 tail=((0,1.30085,1.35),(0,1,.436),.00115)
 nose=((0,-.915,1.34),(0,1,-1.365),.0011)
 clip(O['B pillar'+h],[mid],[F,R])
 clip(O['C pillar'+h],[tail],[R,None])
 deform(O['A pillar'+h],lambda x,y,z:(x,min(y,-.917+1.365*(z-1.34)),z))
 deform(O['A post'+h],lambda x,y,z:(x,max(y,-.913+1.365*(z-1.34)),z))
 deform(O['Belt rail'+h],lambda x,y,z:(x,max(y,-.913+1.365*(z-1.34)),z))
 # Outer roof and rocker lips travel with their respective doors.
 def outer_band(o,x,planes):
  if x:
   name=o.name
   clip(o,[((s*x,0,0),(s,0,0),.0012)],[None,None])
   o=O[name+' section 1']
  clip(o,planes,[None,F,R,None])
 cuts=[nose,mid,tail]
 outer_band(O['Drip rail'+h],0,cuts)
 outer_band(O['Roof cant'+h],0,cuts)
 roof=O['Roof' if s==1 else 'Roof section 0']
 outer_band(roof,.736,cuts)
 clip(O['Sill'+h],[((0,0,.404),(0,0,1),.00105)],[None,None])
 lip=O['Sill'+h+' section 1']
 deform(lip,lambda x,y,z:(x if x>.953 else .943+.119*(x-.869),y,z))
 outer_band(lip,0,[((s*1.,y,0),(-s*k,1,0),g) for y,k,g in [(-.930,0,.0011),(.210,.115,.003),(.980,.13,.0012)]])
 # Relieve only the inner corners of the rocker ends for the sweep.
 for i,lo in enumerate([-.920,.2162,.987],1):
  me=O['Sill'+h+' section 1 section '+str(i)].data
  for v in me.vertices:v.co.y=max(v.co.y,lo)
  me.update()
 for n in ['Belt shoulder','Belt rail']:
  clip(O[n+h],[mid,tail],[F,R,None],prepared=n=='Belt rail')
  if n=='Belt shoulder':
   for v in O[n+h+' section 0'].data.vertices:
    v.co.x+=s*.00165*clamp((-.866-v.co.y)/.055)

 # Fixed returns behind the trim
 deform(O['Sill '+side],lambda x,y,z:(x,y,.482+.42*(z-.482)))

 deform(O['B pillar '+side],lambda x,y,z:(x-.045,.17+(y-.17)*.68,z))
 deform(O['C pillar '+side],lambda x,y,z:(x,y+.087*clamp((1.45-y)/.19),z))
 deform(O['Kick panel '+side],lambda x,y,z:(x,min(y,-.913),z))
 deform(O['Quarter trim '+side],lambda x,y,z:(x,max(y,1.326),z))
 # Door box sections with tapered hems, set into the existing skin returns
 levels=[.416,.434,.458,.48,.505,.537,.544,.56,.57,.61,.68,.76,.845,.95,.991,1.06,1.145,1.18,1.216,1.25,1.30,1.322]
 for rear,p in enumerate((F,R)):
  rows=[];sealA=[];sealB=[]
  for z in levels:
   u=clamp((z-.54)/.03)
   a,b=(join(z),back(z)) if rear else (jamb(z),join(z))
   X=np.interp(z,[.416,.45,.54,.68,.99,1.18,1.216,1.25,1.32],[.967,.985,.993,.993,1.007,1,1.007,.984,.952])
   x=.949-.054*u
   aa=a+(.026 if rear else .037)+.025*u
   bb=b-.036-(.049 if rear else .064)*u
   if rear:bb=min(bb,.944 if z<1 else .944+(z-.991)*.886)
   if not rear:aa=max(aa,-.848) if z>.9 else max(aa,-.877)
   xx=x
   rows.append([(X,a+.009,z),(X,b-.009,z),(.951,b-.027,z),(max(.933,x),bb,z),(x,bb,z),(x,aa+.178,z),(xx,aa+.095,z),(xx,aa,z),(max(.935,x),aa,z),(.955,a+.017,z)])
   sealA.append((xx+.01,aa+.001,z));sealB.append((x+.01,bb-.001,z))
  loft('Hemmed inner door shell',rows,paint,p,.002)
  tube('Lower weatherstrip',sealA+sealB[::-1],.006,rubber,p,True)
  # Sash and glass runs
  def ends(t):
   return (.257-.008*t,1.24-.185*t) if rear else (-.874+.65*t,.129-.017*t)
  def rim(a,b,t):
   return [sidept(y,t,d) for y,d in [(a,.013),(b,.013),(b,.041),(a,.041)]]
  for k in range(2):
   path=[];rows=[]
   for t in np.linspace(0,1,19):
    a=ends(t)[k]
    rows.append(rim(a-.012,a+.012,t))
    path.append(sidept(a,t,.042))
   loft('Sash upright',rows,black,p,.002)
   tube('Flocked glass run',path,.0045,rubber,p)
  rows=[]
  for y in np.linspace(*ends(1),19):
   rows.append([sidept(y,t,d) for t,d in [(.956,.011),(.997,.011),(.997,.041),(.956,.041)]])
  loft('Window header',rows,black,p,.002)
  yy=.947 if rear else .109
  zz=.906
  if rear:yy=.945
  box('Latch face',.907,yy,zz,.052,.009,.094,alloy,p)
  box('Latch throat',.907,yy+.005,zz,.032,.007,.025,rubber,p)
  for j in [-1,1]:
   tube('Latch screw',[(.905,yy+.003,zz+j*.032),(.905,yy+.008,zz+j*.032)],.005,black,p)
  # Hinge leaves and interleaved knuckles
  for z in [.677,1.078]:
   y=.24 if rear else -.89
   box('Hinge leaf',.909,y+.017,z,.05,.046,.064,alloy,p)
   for dz in [-.019,.019]:tube('Hinge bolt',[(.888,y+.024,z+dz),(.879,y+.024,z+dz)],.005,black,p,count=6)
   tube('Hinge barrel',[(.903,y,z-.025),(.903,y,z+.025)],.013,alloy,p)
   for j in [-1,1]:
    tube('Hinge cap',[(.903,y,z+j*.025),(.903,y,z+j*.032)],.009,black,p)
 # Sill, jamb boxing, body weather seals
 box('Rocker return',.886,.007,.459,.102,1.982,.124,paint,None,.008)
 box('Threshold tread',.854,.004,.525,.126,1.94,.012,black)
 rows=[]
 for z in [.481,.524,.56,1.2,1.31,1.341]:
  rows.append([ (x,y,z) for x,y in [(.754,.132),(.817,.132),(.817,.219),(.754,.219)] ])
 loft('Centre post',rows,paint,None,.009)
 for k in [0,1]:
  rows=[];path=[]
  for z in (levels+[1.34] if k else levels[:-2]+[1.298]):
   a=back(z)+.016 if k else jamb(z)-.023
   x=.843 if not k else .794
   b=a+(.016 if k else -.101)
   rows.append([(x,a,z),(.967,a,z),(.967,b,z),(x,b,z)])
   path.append((x+.018,a,z))
  loft('Lock pillar' if k else 'Hinge pillar',rows,paint,None,.004)
  tube('Body pinch seal',path,.009,rubber)
 # Close the upper pillar reveals and carry the seals around the openings.
 for k in [0,1,2]:
  rows=[];path=[]
  for t in np.linspace(0,1,17):
   y=[-.977+.65*t,.174-.015*t,1.339-.198*t][k]
   a,b=[(-.04,.012),(-.033,.033),(-.004,.066)][k]
   rows.append([sidept(y+u,t,d) for u,d in [(a,.088),(b,.088),(b,.163),(a,.163)]])
   path.append(sidept(y+(a if k==2 else b),t,.095))
  loft('Upper jamb',rows,paint,None,.003)
  tube('Pillar bulb seal',path,.006,rubber)
 for a,b in [(-.92,.135),(.22,.978)]:
  tube('Threshold seal',[(.906,a,.53),(.906,b,.53)],.007,rubber)
 for a,b in [(-.302,.137),(.189,1.16)]:
  tube('Roof weatherstrip',[sidept(y,1,.102) for y in np.linspace(a,b,16)],.008,rubber)
 for y in [.134,.218]:
  tube('B post seal',[(.808,y,.526),(.808,y,1.342)],.008,rubber)
 for y,x in [(.133,.792),(back(.91)+.016,.904)]:
  box('Striker plate',x,y,.91,.045,.008,.076,alloy)
  tube('Striker loop',[(x,y,.889),(x,y-.016,.889),(x,y-.016,.931),(x,y,.931)],.0045,alloy)
 for z in [.677,1.078]:
  for x,y in [(.915,jamb(z)-.023),(.793,.219)]:
   box('Hinge anchor',x,y,z,.041,.013,.085,alloy)
   for dz in [-.031,.031]:tube('Anchor bolt',[(x-.012,y+.004,z+dz),(x-.012,y+.012,z+dz)],.005,black,count=6)
   tube('Hinge pin',[(x,y+.007,z-.036),(x,y+.007,z+.036)],.009,black)
bpy.context.view_layer.update()
print('Shut skin and glazing max delta mm',max(np.linalg.norm(world(O[n])-v,axis=1).max() for n,v in watch.items())*1000,flush=True)
bpy.context.preferences.filepaths.save_version=0
exec(compile((D/'wheel2_suv.py').read_text(encoding='utf-8'),'wheel2_suv.py','exec'),dict(__file__=__file__))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_doors2.blend'),compress=True)
manifest=[]
with open(D/'doors2.bin','wb') as out:
 for o in scene.objects:
  if o.type not in ('MESH','CURVE','FONT') or o.hide_render or o.users_collection[0].hide_render:continue
  ev=o.evaluated_get(dg);me=ev.to_mesh()
  if not me or not me.polygons:ev.to_mesh_clear();continue
  M=np.array(ev.matrix_world);v=(coords(me)@M[:3,:3].T+M[:3,3]).astype('f')
  tri=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',tri)
  edge=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',edge)
  colors=np.empty(len(me.loop_triangles),'i');me.loop_triangles.foreach_get('material_index',colors)
  mats=[m.name.split(' | ')[-1] if m else '' for m in me.materials]
  k='SUV' if o.users_collection[0].name[:2].isdigit() else group(o)
  manifest.append([o.name,k,len(v),len(tri)//3,len(edge)//2,mats,o.parent.name if o.parent and o.parent.name in doors else ''])
  for a in [v,tri,edge,colors]:a.tofile(out)
  ev.to_mesh_clear()
(D/'doors2.json').write_text(json.dumps(manifest))
(D/'pivots2.json').write_text(json.dumps({k:[*p.location,p['Open degrees']] for k,p in doors.items()}))

subprocess.run(['node',str(D/'doors2_check.js')],cwd=D,check=True)
