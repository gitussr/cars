"""Turbobreak | exterior master. Blender 4.5, factory scene. See report for CLI."""
import bpy,sys,json,math,os,csv,time
from math import sin,cos,pi,sqrt,atan2,exp
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
iteration=int(args[0]) if args else 46
S=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
cams=json.loads((D/'cameras.json').read_text())
L=json.loads((D/'landmarks3d.json').read_text())['points']
ax=L['rear_left_tyre_contact'][1]
def group(name):
 global collection
 collection=bpy.data.collections.new(name)
 S.collection.children.link(collection)
def material(name,color,r=.25,m=.2,emit=0):
 a=bpy.data.materials.new(name); a.use_nodes=True
 if isinstance(color,(float,int)):color=(color,color,color)
 b=a.node_tree.nodes.get('Principled BSDF')
 a.diffuse_color=(*color,1)
 for k,v in [('Base Color',a.diffuse_color),('Roughness',r),('Metallic',m),('Emission Color',a.diffuse_color),('Emission Strength',emit)]: b.inputs[k].default_value=v
 return a
# Non-metallic dyed base beneath a polished dielectric clearcoat.
paint=material('Obsidian • clearcoat',(.0032,.0028,.0051),.115,0)
bs=paint.node_tree.nodes['Principled BSDF']
for k,v in [('Coat Weight',1),('Coat Roughness',.052),('Coat IOR',1.48),('Specular IOR Level',.10)]:bs.inputs[k].default_value=v
def glazing(name,tint,amount):
 mat=material(name,(.008,.009,.012),.15,.09)
 nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
 clear=nodes.new('ShaderNodeBsdfTransparent');clear.inputs[0].default_value=(*tint,1)
 mixnode=nodes.new('ShaderNodeMixShader');mixnode.inputs[0].default_value=amount
 link(nodes['Principled BSDF'].outputs[0],mixnode.inputs[1]);link(clear.outputs[0],mixnode.inputs[2])
 link(mixnode.outputs[0],nodes['Material Output'].inputs[0])
 return mat
glass=glazing('Smoke • privacy',(.345,.38,.4),.63)
wind=glazing('Smoke • front',(.73,.8,.815),.76)
piano=material('Piano black',.006,.155,.3)
# Dedicated injection-moulded gloss, isolated from wheels and rear lamps.
lacquer=material('Polished black fascia',(.00065,.00065,.00083),.044,0)
lacquer.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.405
glossParts=('Grille frame','Front mask','Inner cheek','Corner return','Blade recess','Lamp sill',
            'Lamp reveal','Lamp foot','Inner visor','Upper blade','Blade undercut','Bonnet reveal',
            'Corner bezel','Outer pocket inset','Vane bevel','Front splitter')
void=material('Absorber',.002,.82)
rubber=material('Tread',.013,.53)
trim=material('Satin black',.022,.31,.45)
metal=material('Gunmetal',(.135,.14,.17),.19,.78)
chrome=material('Brightwork',.47,.17,.89)
red=material('Brake lacquer',(.63,.002,.009),.21,.27,.16)
stop=material('Garnet',(.58,.002,.021),.18,.28,.86)
white=material('Ice',(.72,.85,1),.18,.1,2.1)
amber=material('Marker',(.99,.195,.002),.205,.18,.69)
def line(n):return [i/n for i in range(n+1)]
def support(n,e=.012):return [0,e]+line(n)[1:-1]+[1-e,1]
def sym(seq):return [-i for i in seq[:0:-1]]+seq
def mix(a,b,t):return a+(b-a)*t
def interp(t,seq):
 for (a,x),(b,y) in zip(seq,seq[1:]):
  if t<=b:return mix(x,y,max(0,(t-a)/(b-a)))
 return seq[-1][1]
def spow(x,p):return math.copysign(abs(x)**p,x)
def circle(n):return [i*pi*2/n for i in range(n)]
def ease(v):
 v=max(0,min(1,v))
 return v*v*(3-2*v)
def envelope(p):
 # Apply the same plan-view correction to the skins, trim and shut faces.
 x,y,z=p
 a=abs(x)
 if y>1.8:
  k=ease((y-1.9)/.78)
  x*=1-.046*k
  y-=k*(.074*ease(a/.94)+.012*ease((z-1.32)/.35))
 if y< -1.86:
  k=ease((-y-1.88)/.50)*ease((a-.38)/.59)
  x*=1-.009*k+.012*ease((a-.87)/.15)*ease((1.18-z)/.43)*ease((-y-1.9)/.27)
  y+=.064*k
 z+=ease((.61-z)/.31)*(.023+.024*ease((y-1.55)/.81))
 if z>1.35 and y<.72:
  x*=1-.034*ease((z-1.35)/.51)*ease((.72-y)/1.08)
 if abs(x)>1.03 and y< -1.7:x=math.copysign(1.03,x)
 return x,y,z
def mesh(name,mat,verts,faces,sub=1,flip=False,origin=(0,0,0),fitted=False):
 m=bpy.data.meshes.new(name)
 if not fitted and not collection.name.startswith('05'):verts=[envelope(p) for p in verts]
 m.from_pydata([Vector(v)-Vector(origin) for v in verts],[],[f[::-1] for f in faces] if flip else faces)
 if name.split('.')[0] in glossParts:mat=lacquer
 m.materials.append(mat);m.polygons.foreach_set('use_smooth',[True]*len(faces));m.update()
 obj=bpy.data.objects.new(name,m);collection.objects.link(obj);obj.location=origin
 if sub:
  mod=obj.modifiers.new('Catmull-Clark','SUBSURF');mod.levels=1;mod.render_levels=sub;mod.show_only_control_edges=True
 return obj
def grid(name,mat,rows,wrap=False,loop=False,ret=None,**kw):
 v=[p for row in rows for p in row];w=len(rows[0]);h=len(rows)
 assert w*h==len(v),name
 f=[]
 for j in range(h-1+loop):
  for i in range(w-1+wrap):
   a,b=j*w,(j+1)%h*w;k=(i+1)%w
   f.append([a+i,a+k,b+k,b+i])
 if ret:
  assert not (wrap or loop)
  idx=list(range(w-1))+list(range(w-1,w*h-1,w))+list(range(w*h-1,(h-1)*w,-1))+list(range((h-1)*w,0,-w))
  for t in [.1,1]:
   nxt=list(range(len(v),len(v)+len(idx)))
   v.extend(Vector(v[i])+Vector(ret)*(t if t<1 else .9) for i in idx)
   for j in range(len(idx)):f.append([idx[j],idx[j-1],nxt[j-1],nxt[j]])
   idx=nxt
 return mesh(name,mat,v,f,**kw)
def patch(name,mat,X,Y,fn,**kw):return grid(name,mat,[[fn(x,y) for x in X] for y in Y],**kw)
def sweep(name,mat,path,r,closed=False,axis=(1,0,0),n=8,**kw):
 pts=list(map(Vector,path)); rows=[]
 for i,p in enumerate(pts):
  t=(pts[(i+1)%len(pts) if closed else min(i+1,len(pts)-1)]-pts[i-1 if i or closed else 0]).normalized()
  a=t.cross(Vector(axis)).normalized()
  if a.length<.001:a=t.cross(Vector((0,0,1))).normalized()
  b=t.cross(a)
  rows.append([p+r*(a*cos(q)+b*sin(q)) for q in circle(n)])
 return grid(name,mat,rows,True,closed,**kw)
def pod(name,mat,c,size,p=.38,fn=None,**kw):
 def at(t,u):
  x,y,z=spow(cos(t),p)*spow(cos(u),p),spow(sin(t),p)*spow(cos(u),p),spow(sin(u),p)
  if fn:x,y,z=fn(x,y,z)
  return tuple(a+d*f for a,d,f in zip(c,size,(x,y,z)))
 return patch(name,mat,circle(24),[-1.57079,-1.56,-1.32,-.88,-.45,0,.45,.88,1.32,1.56,1.57079],at,wrap=True,**kw)
sides=[(1,'.L'),(-1,'.R')]
group('01   /   Body • coachwork')
# Side surface section table, running straight through all panel joins
section=[(.30,.951),(.39,.975),(.425,.989),(.455,.998),(.468,1.002),(.475,.991),(.492,.99),(.514,.994),(.535,1.008),(.54,1.011),(.55,1.011),(.59,1.004),(.638,.998),(.68,.999),(.85,1.011),(.99,1.015),(1.145,1.011),(1.182,1.008),(1.198,1.008),(1.209,1.015),(1.216,1.016),(1.223,1.015),(1.236,1.004),(1.25,.992),(1.32,.97),(1.39,.934)]
def skin(y,z):return interp(z,section)-.063*max(0,abs(y)-1.85)**2-.36*max(0,abs(y)-2.27)**2
def belt(y):return 1.339+.009*y-.092*max(0,-y-.88)-.07*max(0,-y-1.55)
def jamb(z):return interp(z,[(.35,-.916),(.52,-.929),(1,-.965),(1.22,-.978),(1.35,-.94)])
def join(z):return .214-.023*(z-.47)+.012*sin((z-.45)*3)
def backdoor(z):return interp(z,[(.35,.984),(.54,.987),(.615,1.001),(.7,1.028),(.76,1.058),(.845,1.111),(.95,1.194),(1.06,1.265),(1.145,1.3),(1.235,1.32),(1.39,1.3)])
def top(y):return 1.335+.012*y+.006*cos(1.6*y)
# Front corner in fitted world coordinates. q runs from the grille out to
# the side. Use one plan curve for the wing, black return and aperture.
def corner(q,z,d=0):
 t=1-q
 x=.655*t**3+3*.889*t*t*q+1.016*q*q*(3-2*q)
 y=-2.366*t**3-3*2.276*t*t*q-3*2.173*t*q*q-1.90*q**3
 dx=.702*t*t+.762*q*t
 dy=.270*t*t+.618*t*q+.819*q*q
 # A full lower shoulder rolls inward towards the bonnet.
 high=ease((z-.92)/.29)
 low=ease((.99-z)/.39)
 x+=(.009+.003*low-.034*high)*ease((q-.37)/.49)+.009*ease((q-.54)/.26)*(1-ease((q-.80)/.2))*(1-high)
 y+=(.010*high-.014*low)*sin(pi*q)+(.021+.012*high)*ease(q/.28)*(1-ease((q-.32)/.34))*ease((z-.59)/.30)
 # Match the painted skin at the sloping parting line.
 # Bring the lower corner forward, preserving the upper blade station.
 fullness=ease((1.125-z)/.295)*ease((z-.415)/.205)
 y-=.003*fullness*ease((q-.35)/.34)
 # Tuck the outer end of the brow in under the bonnet shoulder.
 x-=.020*ease((q-.32)/.27)*ease((z-.77)/.345)
 x=mix(x,wingX(y,z),ease((q-.55)/.124))
 r=math.hypot(dx,dy)
 return s*(x+d*dy/r),y-d*dx/r,z
def boundary(z):
 # Black extends to the arch at the foot and tapers under the blade.
 return interp(z,[(.411,.712),(.61,.785),(.68,.775),(.8,.721),(.92,.677),(.983,.678),(1.045,.71),(1.10,.765),(1.16,.824),(1.18,.83)])
def flank(z):
 # A continuously curved section through the door stations.
 return 1.015-.157*(z-.979)**2
def wingX(y,z):
 d=z-.979
 # Continuous quadratic section over the wheel, with a tighter forward
 # roll in plan. Keep the transition to the heel below the arch crest.
 f=ease((-y-1.23)/.83)
 bow=(.0062-.122*d-.23*d*d)*f
 field=flank(z)+bow-.075*max(0,-y-1.82)**2-4.7*max(0,-y-2.01)**2
 heel=1.0294-.087*(z-.72)**2-.14*(y+2.1)**2-5.4*max(0,-y-2.06)**2
 return mix(field,heel,ease((.90-z)/.216)*ease((-y-1.61)/.45)*ease((z-.39)/.224))
def wingTop(y):
 return 1.18+.153*(y+2.0203)-.014*(y+2.0203)**2
def shoulder(y,t):
 # Fade the door crease out gradually along the wing.
 u=(y+2.0203)/1.067
 z=mix(1.105,wingTop(y),t)
 dz=mix(1.105,wingTop(-.953),t)
 x=wingX(y,z)+ease((u-.16)/.84)*(interp(dz,section)-flank(dz))
 return x,z
def leading(u):
 p=corner(.041+.789*u,1.18+.004*sin(pi*u))
 a=envelope(crown(0,0))
 return tuple(c+(b-d)*(1-u)**4 for b,c,d in zip(a,p,corner(.041,1.18)))
wingSide=[.411,.425,.46,.505,.54,.568,.59,.61,.625,.65,.68,.72,.76,.8,.84,.88,.92,.955,.983,1.015,1.045,1.075,1.10,1.105]
wingUpper=[1.117,1.134,1.15,1.16,1.173,1.18]
wingT=[0,.004,.026,.035,.04,.056,.095,.137,.18,.23,.29,.36,.43,.50,.57,.64,.71,.78,.85,.92,.983,1]
def lipRise(t):return interp(t,[(0,.011),(.035,.014),(.04,.012),(.056,.003),(.2,0)])
def beadX(y,z,t):
 return min(1.0295-.003*ease((z-.790)/.055)*ease((.967-z)/.067),wingX(y,z)+lipRise(t)*(.54+.46*ease((y+2.07)/.31)))
def cutY(z):
 # Straight cut in elevation from the outer landing to the blade end.
 t=(z-.61)/.47
 return mix(corner(boundary(z),z)[1],-.064-2+.012*t,ease((z-.568)/.042)*ease((1.105-z)/.025))
def cutX(z):return 1.029-.040*(z-.61)/.47
def rolledFront():
 # One arch fan from the lamp to the jamb. No change of parameterisation
 # or section law above the wheel centre.
 edge=[.411,.425,.46,.505,.54,.568,.59,.61,.638,.68,.73,.78,.83,.88,.93,.98,1.025,1.066,1.10,1.105]
 n=len(edge)-1; m=34
 def cross(Y,Z,i):
  return mix(Y,jamb(Z)-.004,support(m-2,.005)[i])
 y0=corner(boundary(1.105),1.105)[1]
 perimeter=[(cutY(z),z) for z in edge[:-1]]
 perimeter.extend((cross(y0,1.105,i),1.105) for i in range(m+1))
 perimeter.extend((jamb(z)-.004,z) for z in edge[-2::-1])
 def point(i,t):
  Y,Z=perimeter[i]
  if i<n:a=.88*i/n
  elif i<=n+m:a=mix(.88,pi-.88,(i-n)/m)
  else:a=pi-.88*(2*n+m-i)/n
  y,z=arch(a,min(t,.056))
  w=max(0,(t-.056)/.944)
  y=mix(y,Y,w);z=mix(z,Z,w)
  recess=.003*ease((a-.29)/.055)*ease((.89-a)/.06)*ease((t-.005)/.015)*ease((.056-t)/.013)
  x=beadX(y,z,t)-recess
  if i<n:
   x+=ease((w-.68)/.32)*ease((Z-.568)/.042)*ease((1.105-Z)/.025)*(cutX(Z)-wingX(Y,Z))
  x+=ease((y+1.135)/.174)*(skin(y,z)-flank(z))*ease((.81-z)/.18)
  return s*x,y,z
 rows=[[point(i,t) for i in range(len(perimeter))] for t in wingT]
 # Weld shoulder stations directly into the fan below.
 def upper(i,t):
  z=mix(1.105,1.18,t)
  y=cross(corner(boundary(z),z)[1],mix(1.105,wingTop(-.953),t),i)
  x,z=shoulder(y,t)
  return s*x,y,z
 ts=[0,.087,.176,.27,.35,.412,.453,.489,.52,.55,.58,.643,.71,.81,.902,.978,1]
 w=len(perimeter)
 verts=[p for row in rows for p in row]
 faces=[]
 prev=list(range(w))
 for row in rows[1:]:
  nxt=[a+w for a in prev]
  faces.extend([a,a+1,b+1,b] for a,b in zip(prev[:-1],nxt))
  prev=nxt
 prev=prev[n:n+m+1]
 for t in ts[1:]:
  nxt=list(range(len(verts),len(verts)+m+1))
  verts.extend(upper(i,t) for i in range(m+1))
  faces.extend([a,a+1,b+1,b] for a,b in zip(prev[:-1],nxt))
  prev=nxt
 # Walk the true outside edges only, keeping the shoulder continuous.
 boundaryEdges={}
 for face in faces:
  for a,b in zip(face,face[1:]+face[:1]):
   if (b,a) in boundaryEdges:del boundaryEdges[b,a]
   else:boundaryEdges[a,b]=True
 for depth in [.0023,.0207]:
  new={}
  for a,b in boundaryEdges:
   if a not in new:
    new[a]=len(verts)
    x,y,z=verts[a];verts.append((x-s*depth,y,z))
  faces.extend([b,a,new[a],new[b]] for a,b in boundaryEdges)
  boundaryEdges={(new[a],new[b]):True for a,b in boundaryEdges}
 mesh('Front wing'+h,paint,verts,faces,sub=2,fitted=True,flip=s<0)
for s,h in sides:
 ret=(-s*.023,0,0)
 for label,lo,hi in [('Front door',jamb,join),('Rear door',join,backdoor)]:
  def door(u,z):
   y=mix(lo(z)+.004,hi(z)-.004,u)
   if z>1.30:z=top(y)-(1.35-z)
   return s*skin(y,z),y,z
  patch(label+h,paint,support(9,.005),[.39,.395,.425,.455,.468,.475,.492,.514,.535,.54,.55,.59,.638,.68,.76,.845,.95,1.06,1.145,1.182,1.198,1.209,1.216,1.223,1.236,1.25,1.30,1.344,1.35],door,ret=ret,flip=s<0,sub=2)
 for y in [-.048,1.015]:
  z=1.138+.017*y
  pod('Handle cup'+h,void,(s*1.011,y,z-.012),(.007,.113,.035),.66)
  def pull(q,u):
   t=abs(u)
   r=1-.37*t**6
   return s*(1.0211654-.016*t**6+.008*r*spow(cos(q),.49)),y+.123*u,z+.005+.019*r*spow(sin(q),.54)
  patch('Door pull'+h,piano,circle(16),sym([0,.39,.69,.83,.94,.986,1]),pull,wrap=True,flip=s>0,sub=2)
  sweep('Pull highlight'+h,chrome,[pull(.95,u) for u in sym([0,.41,.67,.82,.89,.93])],.0027,axis=(0,0,1))
  sweep('Pull undercut'+h,metal,[pull(-1.17,u) for u in sym([0,.41,.67,.82,.93])],.002,axis=(0,0,1))
  sweep('Latch split'+h,trim,[pull(q,-.71) for q in circle(16)],.0019,True,(0,1,0))
 # arch patches: wheel opening to shoulder using fan of curves 
 for rear in [False,True]:
  c=ax if rear else -ax
  rz=.502 if rear else .517
  start=backdoor if rear else lambda z:-2.178+.088*max(0,z-.68)
  end=(lambda z:2.54-.04*(z-1)**2) if rear else jamb
  name=('Rear quarter' if rear else 'Front wing')+h
  # horizontal skirts to left and right of arch, with extra support columns
  def arch(a,d=0):
   return c-(.477+d)*spow(cos(a),.88),.411+(rz+d)*spow(sin(a),.88)
  if rear:
   # The broad quarter uses a single convex section, with the original
   # rear interface retained where it turns into the tail.
   def rearSkin(y,z):
    k=ease((y-1.85)/.23)*ease((.94-z)/.37)
    edge=mix(skin(y,z),1.007-.055*(y-1.85)**2-.054*(z-.62)**2,k)
    field=flank(z)-.063*max(0,y-1.85)**2-.36*max(0,y-2.27)**2
    return mix(field,edge,max(ease((y-2.36)/.14),ease((.85-z)/.37)))
   angles=[pi*j/48 for j in range(49)]
   edge=[.411,.45,.49,.535,.59,.638,.7,.76,.845,.95,1.06,1.145,1.178]
   def perimeter(i):
    if i<=12:return backdoor(edge[i])+.004,edge[i]
    if i>=36:return end(edge[48-i])-.003,edge[48-i]
    k=(i-12)/24
    return mix(backdoor(1.178)+.004,end(1.178)-.003,k),1.178
   def qr(i,t):
    Y,Z=perimeter(i)
    y,z=arch(angles[i],min(t,.045))
    q=max(0,(t-.045)/.955)
    # Smoothly follow the change in jamb direction.
    y=mix(y,Y,q);z=mix(z,Z,q)
    if i<=12:y=max(y,backdoor(z)+.004+.001*(1-q))
    d=interp(t,[(0,.009),(.024,.013),(.035,.013),(.04,.009),(.045,.004),(.22,0)])
    return s*(rearSkin(y,z)+d),y,z
   rows=[[qr(i,t) for i in range(49)] for t in [0,.004,.024,.035,.04,.045,.093,.14,.195,.25,.31,.37,.43,.49,.55,.61,.67,.73,.79,.85,.9,.95,.979,1]]
   grid('Arch surround'+h,paint,rows,ret=ret,flip=s<0,sub=2)
   rows=[rows[-1][12:37]]
   edgeRow=rows[-1]
   for t in [.035,.117,.183,.222,.263,.34,.42,.64,.95,1]:
    row2=[]
    for i,(_,y,z) in enumerate(edgeRow):
     Z=mix(z,top(y),t)
     u=i/(len(edgeRow)-1)
     Y=y+(start(Z)-start(z))*(1-u)**4+(end(Z)-end(z))*u**4
     row2.append((s*skin(Y,Z),Y,Z))
    rows.append(row2)
   grid(name,paint,rows,ret=ret,flip=s<0,sub=2)
  else:rolledFront()
  patch('Wheelhouse • '+name,void,[.68,.91,.97,.996],[pi*u for u in line(28)],lambda x,a:(s*x,*arch(a,-.005)),flip=s<0)
  patch('Rolled arch • '+name,trim,[.958,.982,1.003,1.014],[pi*u for u in line(32)],lambda x,a:(s*x,*arch(a,-.001)),flip=s<0)
  if not rear:
   # Seat the lens in the recessed arch bead. Its edges return inward.
   def marker(t,a,depth):
    y,z=arch(a,t)
    return s*min(1.0299,beadX(y,z,t)+depth),y,z
   for label,m,lo,hi,p in [
    ('Marker gasket',trim,.341,.856,[(.009,-.006),(.011,-.0017),(.022,-.0012),(.035,-.0012),(.043,-.0018),(.046,-.006)]),
    ('Amber side marker',amber,.351,.846,[(.012,-.004),(.014,-.0004),(.022,.00025),(.031,.0004),(.041,-.0004),(.043,-.004)])]:
    patch(label+h,m,p,[mix(lo,hi,v) for v in support(18)],lambda r,a:marker(r[0],a,r[1]),ret=(-s*.004,0,0),flip=s>0,fitted=True,sub=2)
 pod('Rear splash shield'+h,void,(s*.912,2.06,.384),(.069,.049,.083),.31)
 pod('Sill'+h,paint,(s*.935,.004,.378),(.067,1.057,.055),.2)
 pod('Running step'+h,trim,(s*.924,.004,.311),(.105,1.06,.032),.24)
 sweep('Step edge'+h,metal,[(s*1.024,y,.309) for y in [-1.01,-.97,.965,1.017]],.005)
 for label,lo,hi in [('Forward',jamb,join),('Aft',join,backdoor)]:
  def molding(u,row):
   v,d=row
   y=mix(lo(.49)+.005,hi(.49)-.005,u)
   z=.495+.017*y+v*(.051-.024*u**4 if label=='Aft' else .051)
   return s*(1.002+d-.018*(u**8+(1-u)**8)),y,z
  patch(label+' door moulding'+h,piano,support(12,.007),[(-1,-.014),(-.96,.003),(-.82,.011),(-.71,.012),(-.52,.01),(-.22,.006),(.04,.005),(.17,.011),(.86,.016),(.97,.015),(1,.001)],molding,ret=ret,flip=s<0,sub=2)
  sweep(label+' sill glint'+h,metal,[molding(u,(-.72,.012)) for u in support(12)],.0024)
pod('Front subframe',void,(0,-1.511,.278),(.747,.437,.074),.41)
pod('Rear subframe',void,(0,1.442,.283),(.756,.389,.071),.41)
pod('Undertray',void,(0,.08,.371),(.792,2.386,.091),.26)
pod('Floor',void,(0,.08,.71),(.609,2.31,.344),.25)

# door cuts are backed by recessed strips
for s,h in sides:
 for i,fn in enumerate([jamb,join,backdoor]):
  zs=[.393,.405,.425,.455,.468,.475,.492,.514,.535,.54,.55,.59,.615,.638,.68,.7,.76,.845,.95,1.06,1.145,1.182,1.198,1.209,1.216,1.223,1.236,1.25,1.30,1.333,1.34]
  patch('Shut line '+str(i)+h,void,[-.0039,0,.0039],zs,lambda u,z:(s*(skin(fn(z),z)+.0003),fn(z)+u,z),flip=s<0)
  patch('Jamb liner '+str(i)+h,void,[-.028,.028],[.38,.43,.49,.58,.76,.845,.95,1.14,1.22,1.26,1.34],lambda u,z:(s*(skin(fn(z),z)-.012),fn(z)+u,z),flip=s<0)
 if s==1:
  def filler(a):
   y=2.17+.115*spow(cos(a),.49);z=1.023+.091*spow(sin(a),.49)
   return rearSkin(y,z)+.001,y,z
  sweep('Filler door seam',void,[filler(a) for a in circle(48)],.0028,True)
# Hood, wing crowns and cowl
def bonnet(u,t):
 x=u*(.683+.158*t)
 y=mix(-2.54+.137*u*u,-1.151+.16*u*u,t)
 # Keep the highlights on fixed longitudinal loops. Fade out before both shut lines.
 z=1.193+.175*t+.031*sin(pi*t)-.013*u*u
 z+=interp(abs(u),[(0,0),(.44,0),(.508,.003),(.54,.017),(.548,.021),(.56,.022),(.58,.021),(.72,.004),(.87,.002),(1,.003)])*(1-(1-t)**7)*(1-t**7)
 # A shallow continuous shoulder, highest just behind the leading edge.
 return x,y-.010*u**6*(1-t)**4,z+.013*(1-t)**3+.025*u*u*(1-t)**3+.021*(1-t)*(.20+3.1*t)
ht=support(23,.004)
hu=sym([0,.10,.20,.30,.38,.44,.48,.508,.54,.548,.56,.58,.61,.64,.68,.72,.78,.84,.9,.96,.994,1])
patch('Bonnet',paint,hu,ht,bonnet,ret=(0,0,-.033),sub=2)
patch('Bonnet reveal',piano,hu,support(3),lambda u,v:(.685*u,bonnet(u,0)[1]+.003+.004*v,mix(1.148,bonnet(u,0)[2]-.003,v)),ret=(0,.04,0))
for s,h in sides:
 def crown(u,t):
  x,y,z=bonnet(1,t)
  return s*(x+.004),y,z
 def fittedCrown(u,t):
  x,y,z=envelope(crown(0,t))
  Y=mix(-2.0203,-.953,t)
  X,Z=shoulder(Y,1)
  x0,y0,z0=envelope(crown(0,0))
  a,b,c=leading(u)
  # Interpolate the two boundary curves with a continuous falloff
  # of the front shut line towards the cowl.
  r=u**3
  return (mix(x,s*X,u)+(a-mix(x0,s*shoulder(-2.0203,1)[0],u))*(1-t)**4,
          mix(y,Y,u)+(b-mix(y0,-2.0203,u))*(1-t)**4,
          mix(z,Z,r)+(c-mix(z0,1.18,r))*(1-t)**6+.009*u*(1-u))
 patch('Wing crown'+h,paint,support(19),ht,fittedCrown,ret=(0,0,-.025),flip=s<0,sub=2,fitted=True)
patch('Cowl',trim,sym(support(6)),support(3),lambda u,v:(u*.88,-1.16+.168*u*u+v*.114,1.346+.036*v-.005*u*u),ret=(0,0,-.04))
group('02   /   Greenhouse')
def shield(u,t):
 q=t**9*abs(u)**10
 return u*(.843-.14*t-.018*q),-1.099+.668*t+(.113-.014*t)*u*u-.031*sin(pi*t)-.012*q,1.372+.451*t-.008*u*u+.017*sin(pi*t)-.013*q
def hatchglass(u,t):return u*(.842-.061*t),2.682-.245*t-.064*u*u+.014*sin(t*pi),1.362+.415*t+.006*u*u
def window(name,fn,mat,ret,flip=False):
 patch(name,mat,sym(support(7,.007)),support(7,.011),fn,ret=ret,flip=flip,sub=2)
 edge=[fn(u,0) for u in sym(support(9,.046))[:-1]]+[fn(1,v) for v in support(5,.05)[:-1]]+[fn(-u,1) for u in sym(support(9,.046))[:-1]]+[fn(-1,1-v) for v in support(5,.05)[:-1]]
 sweep(name+' • channel',piano,edge,.0095,True,(0,1,0) if ret[1] else (1,0,0))
window('Windscreen',shield,wind,(0,.022,-.019))
window('Rear glass',hatchglass,glass,(0,-.026,0),True)
for s,h in sides:
 sweep('Wiper'+h,trim,[shield(s*t,.064-.015*t) for t in [.012,.074,.35,.69,.864]],.009,axis=(0,1,0))
 def side(y,t):
  return (s*(.949-.146*t+.012*sin(t*pi)-.004*(y-.6)**2),y,mix(top(y)+.005,1.815-.008*(y-.5)**2,t))
 def partitions(t):
  return [-.935+.659*t,-.858+.651*t,.116-.017*t,.238-.008*t,.92-.014*t,.947-.014*t,1.224-.185*t,1.603-.309*t,2.457-.21*t,2.603-.222*t]
 for i,label in enumerate(['A post','Front glass','B pillar','Rear door glass','Divider','Vent glass','C pillar','Quarter glass','D pillar']):
  def pane(u,t):
   a,b=partitions(t)[i:i+2]
   return side(mix(a+.001,b-.001,(u+1)/2),t)
  if i%2:window(label+h,pane,wind if i==1 else glass,(-s*.018,0,0),s<0)
  else:patch(label+h,piano,sym(support(3,.045)),support(6),pane,ret=(-s*.033,0,0),flip=s<0)
 def pillar(u,t):
  x,y,z=shield(s,t); X,Y,Z=side(partitions(t)[0],t)
  return mix(x,X,u)+s*.012*sin(pi*u),mix(y,Y,u)-.015*sin(pi*u),mix(z,Z,u)
 patch('A pillar'+h,paint,support(4,.032),support(9),pillar,ret=(-.018*s,.009,-.002),flip=s<0)
 patch('Belt shoulder'+h,paint,support(16,.003),support(4),lambda u,v:(s*mix(skin(-.948+3.485*u,top(-.948+3.485*u)),.939,v),-.948+3.485*u,top(-.948+3.485*u)+.007*v),ret=(0,0,-.022),flip=s<0)
 sweep('Belt rail'+h,piano,[side(-.938+3.51*t,.006) for t in support(13)],.014)
def roof(u,t):
 a=abs(u)
 # Match the first ring to the screen gasket then turn over the A pillar.
 x=(.813+.01*ease(t*6))*u
 leading=-.43+.135*a*a+.021*a**9
 y=mix(leading,2.378-.081*a*a,t)
 crown=1.912-.045*(t-.43)**2-.029*a*a-.068*a**16-.028*t**13
 rim=1.823-.008*a*a-.017*a**12
 z=mix(crown,rim,(1-t)**19)
 return x,y,z
roofT=[0,.003,.008,.017,.033,.055,.086,.125,.19,.265,.34,.42,.5,.6,.7,.8,.91,.967,.994,1]
patch('Roof',paint,sym([0,.21,.42,.63,.76,.829,.87,.912,.951,.982,.994,1]),roofT,roof,ret=(0,.008,-.019),sub=2)
for s,h in sides:
 def edgecap(t,v):
  x,y,z=roof(s,t)
  return x-s*(.016+.01*(1-v))*(1-v),y+.012*(1-v),z-.035*(1-v)
 patch('Roof cant'+h,paint,roofT,[0,.11,.64,.91,1],edgecap,ret=(-s*.022,0,0),flip=s<0,sub=2)
 sweep('Drip rail'+h,piano,[roof(.961*s,t) for t in roofT[4:]],.005,False,(0,0,1))
 def rail(a,t):
  taper=1-.47*(1-t)**12-.32*t**14
  z=1.915-.019*(2*t-1)**2-.055*(1-t)**18-.054*t**16
  return s*(.612+.029*taper*spow(cos(a),.56)),-.214+2.434*t,z+.023*taper*spow(sin(a),.5)
 patch('Roof rail'+h,piano,circle(16),[0,.004,.016,.031,.052,.09,.14,.22,.34,.45,.5,.55,.66,.78,.86,.91,.95,.982,.996,1],rail,wrap=True,flip=s>0,sub=2)
# The underside sweeps up to a thin trailing edge rather than a vertical return.
def spoiler(u,p):
 t,d=p
 x=u*(.819-.022*t-.007*d)
 y=2.245+.345*t-.066*u*u
 z=1.876-.037*u*u-.044*t+.01*sin(pi*t)-d*(1-.52*abs(u)**6)
 return x,y,z
foil=[(0,0),(.02,0),(.14,0),(.42,0),(.68,0),(.94,0),(.994,0),(1,.004),(.996,.011),(.984,.014),(.908,.023),(.817,.035),(.71,.067),(.62,.086),(.51,.098),(.16,.098),(.02,.095),(0,.085)]
patch('Spoiler',paint,sym(support(13,.005)),foil,spoiler,loop=True,sub=2)
for s,h in sides:
 patch('Spoiler end'+h,paint,[1,.98,.92,.25,.05,.01],foil,lambda k,p:tuple(mix(a,b,k) for a,b in zip(spoiler(s,(.52,.031)),spoiler(s,p))),loop=True,flip=s<0)
patch('Spoiler undercut',piano,sym(support(10)),support(6),lambda u,t:(.757*u,2.331+.182*t-.062*u*u,1.748+.052*t**2-.014*u*u),ret=(0,0,.027))
pod('High stop inset',trim,(0,2.57,1.815),(.191,.009,.011),.35)
sweep('High stop',stop,[(u,2.579,1.815) for u in [-.173,-.16,.16,.173]],.0055,axis=(0,1,0))
for s,h in sides:
 # An asymmetric cap with a cutline, a swept base and a recessed rear face.
 patch('Mirror mount'+h,piano,support(4),support(4),lambda u,v:(s*(.951-.039*v+.013*sin(pi*u)),-.96+.172*u+.125*v*(1-u),1.316+.131*v),ret=(-s*.045,0,0),flip=s<0)
 def stem(a,p):
  x,y,z,w=p
  return s*(x+.018*spow(sin(a),.53)),y+w*spow(cos(a),.53),z-.021*spow(sin(a),.53)
 patch('Mirror stalk'+h,piano,circle(12),[(.929,-.847,1.316,.059),(.947,-.849,1.316,.063),(.977,-.846,1.323,.06),(1.031,-.836,1.362,.049),(1.066,-.824,1.385,.048)],stem,wrap=True,sub=2,flip=s>0)
 def mirror(u,v,d):
  return s*(1.08+.128*u-.009*v),-.767+.032*u-.105*d,1.428+.092*v+.012*u-.007*u**2
 def housing(a,p):
  k,d=p
  u=k*spow(cos(a),.53);v=k*spow(sin(a),.56)
  return mirror(u,v,d*(1-.123*u+.085*v))
 shell=circle(40)
 housing_obj=patch('Mirror housing'+h,paint,shell,[(.013,1.57),(.29,1.57),(.58,1.52),(.76,1.421),(.873,1.25),(.952,.96),(.99,.617),(1,.332),(.997,.127),(.99,.055),(.967,.028),(.901,.031),(.873,.064),(.866,.179)],housing,wrap=True,flip=s<0,sub=2)
 housing_obj.data.materials.append(piano)
 for face in housing_obj.data.polygons:
  if face.center.z<1.414 or face.index//40>=8:face.material_index=1
 patch('Mirror glass'+h,chrome,shell,[(.882,.135),(.848,.14),(.65,.128),(.34,.114),(.004,.112)],housing,wrap=True,flip=s<0)
 def split(t,p):
  v,d=p
  return mirror(1.006*spow(cos(t),.53),v+.039*cos(t),.64+.816*spow(sin(t),.72)+d-.131*cos(t))
 patch('Mirror break'+h,trim,[pi*t for t in support(22)],[(-.289,0),(-.273,.017),(-.224,.023),(-.205,0)],split,flip=s>0)
 patch('Mirror repeater'+h,chrome,[.067,.09,.16,.24,.32,.39,.41],[(-.33,.024),(-.315,.037),(-.265,.039),(-.249,.021)],split,flip=s>0)
group('03   /   Nose')
# bumper cross-sections turn down both flanks
across=sym([0,.146,.32,.43,.485,.504,.557,.582,.62,.692,.76,.805,.848,.905,.945,.977,.997,1.011,1.017,1.019])
def fy(x):return -2.557+.307*x*x+.109*abs(x)**9+.043*abs(x)**38
def ry(x):return 2.78-.077*x*x-.09*abs(x)**9-.224*abs(x)**32-.018*abs(x)**74
def band(name,mat,profile,rear=False):
 def sectionpt(u,profile):
  z,dx,dy,step=profile
  x=u*(1+dx)
  y=(ry if rear else fy)(u)
  if rear:x*=1-.034*ease((abs(u)-.974)/.045)
  else:x*=1-.021*ease((abs(u)-.992)/.027)
  if rear and z<.46:
   y-=.148*interp(abs(x),[(.391,0),(.462,1),(.808,1),(.872,0)])*min(1,(.46-z)/.042)
  return x,y+dy,z+step*interp(abs(u),[(0,0),(.485,0),(.58,1),(.91,1),(1.02,.4)])
 grid(name,mat,[[sectionpt(x,p) for x in across] for p in profile],ret=(0,-.055 if rear else .066,0),flip=rear,sub=2)
band('Front bumper',paint,[(.32,-.012,.038,0),(.332,-.01,.028,0),(.41,-.008,.01,0),(.487,-.004,.008,0),(.545,0,.013,0),(.567,0,.015,0),(.576,0,.002,0),(.602,.006,0,0),(.618,.006,-.004,0),(.635,.005,0,0),(.66,0,.019,0),(.684,-.002,.021,0),(.712,-.003,.022,0),(.72,-.003,.023,0)])
# Splitter with a raised centre, kicked ends and two stepped flanges.
def chin(u,r):
 z,d,w=r
 a=abs(u);x=u*(1+w)
 ramp=interp(a,[(0,0),(.47,0),(.495,-.002),(.568,-.034),(.583,-.035),(.82,-.026),(.93,-.012),(.976,.008),(1.02,.046)])
 return x,fy(u)+d,z+ramp
lipx=sym(sorted(set(across[19:]+[.465,.49,.568,.584,.92,.985])))
patch('Front splitter',piano,lipx,[(.292,.015,-.025),(.296,-.013,-.017),(.302,-.029,-.005),(.318,-.038,.002),(.323,-.038,.003),(.331,-.026,.002),(.343,-.017,-.005),(.351,-.005,-.009),(.374,.013,-.013)],chin,ret=(0,.065,0),sub=2)
patch('Lip highlight',metal,lipx,[(.304,-.034,.002),(.309,-.037,.003),(.316,-.038,.003)],chin)
def gy(x):return -2.526+.294*x*x
def grille(u,v):
 x=u*(.537+.133*v)
 return x,gy(x),.735+.408*v+.027*u*u*(1-v)+.005*u*u
patch('Grille cavity',void,sym(support(9)),support(8),lambda u,v:(grille(u,v)[0],grille(u,v)[1]+.024,grille(u,v)[2]),ret=(0,.039,0))
# sectioned frame
gp=[grille(u,0) for u in sym(support(7,.066))[:-1]]+[grille(1,v) for v in support(6,.08)[:-1]]+[grille(-u,1) for u in sym(support(7,.066))[:-1]]+[grille(-1,1-v) for v in support(6,.08)[:-1]]
sweep('Grille frame',piano,gp,.039,True,(0,1,0),12,sub=2)
sweep('Grille inlay',chrome,[(x*.963,y-.033,.942+(z-.942)*.917) for x,y,z in gp],.0065,True,(0,1,0),sub=2)
def lattice(name,mat,n,pitch,low,H,width,fn):
 verts=[];faces=[]
 for i in range(n):
  z=low+i*H
  for j in range(-17,18):
   x=(j+.5*(i%2))*pitch
   if abs(x)>width(i)-pitch*.41:continue
   start=len(verts)
   for u,v in [(-.53,.19),(-.45,.19),(-.07,-.29),(0,-.31),(.07,-.29),(.45,.19),(.53,.19)]:
    X=x+u*pitch
    for d,b in [(0,.004),(-.005,.002),(-.006,-.001),(.002,-.005),(.013,-.003),(.013,.003)]:
     verts.append((X,fn(X)+d,z+H*v+b))
   for k in range(6):
    for l in range(6):
     a=start+k*6+l;b=start+k*6+(l+1)%6
     faces.append((a,b,b+6,a+6))
 mesh(name,mat,verts,faces,sub=0)
lattice('Grille • interlocking vanes',trim,15,.057,.768,.0243,lambda i:.516+i*.009,gy)
# Refractor sheets. Fresnel-controlled reflection over transmitted internal parts.
def lensmat(name,tint):
 m=glazing(name,tint,.93)
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 f=nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.52
 inv=nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=.96
 link(f.outputs[0],inv.inputs[1]);link(inv.outputs[0],nodes.get('Mix Shader').inputs[0])
 b=nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.074;b.inputs['Metallic'].default_value=.88;b.inputs[0].default_value=(.87,.91,1,1)
 return m
clearcoat=lensmat('Optical polycarbonate',(.95,.977,1))
silver=material('Polished reflector',(.55,.59,.68),.115,.94,.13)
prism=material('Cut acrylic',(.16,.23,.31),.145,.6,.42)
day=material('Daylight core',(.74,.87,1),.12,.12,5.5)
brightEdge=material('Black chrome chamfer',(.085,.089,.11),.107,.88,.22)
lightPipe=material('Opal light pipe',(.79,.91,1),.14,.03,9.5)
edgeLight=material('Blade bright cut',(.42,.465,.54),.085,.92,1.10)
smokedBlade=lensmat('Blade window',(.34,.36,.42))
# Optical output is collimated along the vehicle axis. The six lower cells
# have a narrower beam than the three fill elements at the top.
cell=material('Collimated reflector',(.055,.062,.080),.11,.79)
nodes=cell.node_tree.nodes;link=cell.node_tree.links.new
axis=nodes.new('ShaderNodeVectorMath');axis.operation='DOT_PRODUCT'
axis.inputs[1].default_value=(0,-1,0)
link(nodes.new('ShaderNodeNewGeometry').outputs['Incoming'],axis.inputs[0])
power=nodes.new('ShaderNodeMath');power.operation='POWER'
power.inputs[1].default_value=25
link(axis.outputs[1],power.inputs[0])
flux=nodes.new('ShaderNodeMath');flux.operation='MULTIPLY'
flux.inputs[1].default_value=8.0
link(power.outputs[0],flux.inputs[0])
bs=nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(.77,.9,1,1)
link(flux.outputs[0],bs.inputs['Emission Strength'])
facet=material('Dark prism face',(.036,.052,.070),.13,.84,.4)
ledgeFinish=material('Graphite landing',(.059,.054,.075),.044,.17)
fluteEdge=material('Flute bright edge',(.41,.51,.61),.136,.68,.75)
glint=material('Matrix facet',(.79,.9,1),.11,.18,10.5)
from mathutils.bvhtree import BVHTree
for s,h in sides:
 # Carry the inner cheek behind the grille edge.
 def face(q,z,d=0):
  if q>=0:return corner(q,z,d)
  x=.655+.702*q
  return s*x,-2.366+.27*q-d,z
 patch('Front mask'+h,paint,support(7),wingSide[7:]+wingUpper,lambda u,z:face(mix(-.201+.151*ease((z-.71)/.41),-.039,u),z),ret=(0,.04,0),flip=s<0,fitted=True,sub=2)

 # Review 5. Local flat pattern in metres about the light pipe.
 # The main face has one tangent and a separate outer return.
 def mount(name,mat,U,V,fn,**kw):
  return patch(name+h,mat,U,V,fn,flip=s<0,fitted=True,**kw)
 def sheet(name,rows,mat=lacquer,sub=0,wrap=False,rev=False):
  obj=grid(name+h,mat,rows,flip=(s<0)^rev,fitted=True,sub=sub,wrap=wrap)
  if not sub:obj.data.polygons.foreach_set('use_smooth',[False]*len(obj.data.polygons))
  return obj
 def xyz(x,y,z):return np.array((s*x,y,z))
 ref=json.loads((D/'lamp_points.json').read_text())
 def pick(n):return np.array(ref[n])
 bar0=pick('Bar base')+[-.014,.017,-.008]
 bar1=pick('Bar top')+[-.016,.030,-.002]
 def base(z):return mix(bar0,bar1,(z-bar0[2])/(bar1[2]-bar0[2]))
 def chart(r,z,d=0):
  x,y,_=base(z)
  # Fold only outboard of the light pipe. The inboard wall meets the duct.
  return xyz(x+r-.42*max(0,r),y+.855*r+.10*max(0,r)-d,z)
 def anchor(n,dx=0,dz=0):
  x,y,z=ref[n];z+=dz
  return (x+dx-base(z)[0],z)
 foot=pick('Outer foot')[2]-.006
 head=pick('Outer head')[2]+.002
 outer=.068
 A=anchor('Inner foot',-.010,-.007)
 B=(outer,foot)
 C=(outer,head)
 E=anchor('Inner head',.004)
 F=anchor('Upper bend',.003)
 G=anchor('Lower bend',.008)
 contour=[A,B,C,E,F,G]
 def inset(poly,w):
  p=np.array(poly);e=np.roll(p,-1,0)-p
  e/=np.linalg.norm(e,axis=1)[:,None]
  n=e[:,::-1]*[-1,1];prev=np.roll(n,1,0)
  return p+w*(n+prev)/(1+(prev*n).sum(1)[:,None])
 def ring(poly,w,d,fold=False):
  p=inset(poly,w);pts=[]
  for i,(a,b) in enumerate(zip(p,np.roll(p,-1,0))):
   ts=[0,.035,.965]
   if fold and i in (0,2):
    t=-a[0]/(b[0]-a[0]);ts.extend([t-.012,t,t+.012])
   for t in sorted(ts):pts.append(chart(*mix(a,b,t),d))
  return pts
 def rim(name,poly,profile,mat=lacquer,fold=False):
  return sheet(name,[ring(poly,w,d,fold) for w,d in profile],mat,1,True)
 def fillplate(name,poly,d,mat):
  # Sweep horizontal chords between the two sides with a crease at the pipe.
  a,b,c,e,f,g=np.array(poly)
  rows=[]
  for left in [a,g,f,e]:
   t=(left[1]-a[1])/(e[1]-a[1]);right=mix(b,c,t)
   rows.append([chart(*mix(left,right,u),d) for u in [0,.25,.5,.75,1]])
  return sheet(name,rows,mat)
 rim('Lamp bezel',contour,[(-.003,-.007),(-.001,.001),(0,.003),(.002,.004),(.005,.004),(.007,.002),(.0075,-.003),(.009,-.004),(.011,-.004),(.012,-.003),(.013,-.003),(.014,-.005),(.015,-.024),(.017,-.031),(.020,-.032)],fold=True)
 fillplate('Front light housing',contour,-.031,void)
 # Adjacent framed louver pocket with its own recessed back.
 H=anchor('Ribs head',-.016,-.002)
 I=anchor('Ribs heel',-.022)
 J=anchor('Ribs foot',-.059,-.007)
 ribpoly=[J,A,G,F,E,H,I]
 rim('Louvre frame',ribpoly,[(-.002,-.010),(-.001,.000),(.002,.002),(.005,.002),(.007,.000),(.008,-.015),(.010,-.021),(.013,-.021)])
 def sideAt(poly,z):
  hits=[]
  for (x,a),(y,b) in zip(poly,poly[1:]+poly[:1]):
   if min(a,b)<=z<=max(a,b) and a!=b:hits.append(mix(x,y,(z-a)/(b-a)))
  return min(hits),max(hits)
 def panel(u,z,d,offset=0):
  lo,hi=sideAt(ribpoly,z)
  return chart(mix(lo+offset,hi-offset,u),z,d)
 levels=sorted([q[1] for q in ribpoly])
 sheet('Louvre cavity',[[panel(u,z,-.021) for u in line(4)] for z in [levels[0]+.0003]+levels[1:-1]+[levels[-1]-.0003]],void)
 for i,z in enumerate(np.linspace(.642,.984,12)):
  sheet('Recess vane %02d'%i,[[panel(u,z+dz,d,.006) for u in support(4)] for dz,d in [(-.008,-.023),(-.002,-.006),(.000,-.005),(.002,-.005),(.004,-.007),(.006,-.023)]],trim,1)
 # From grille return to the inside edge of the louvre frame.
 lipI,lipH=chart(*I),chart(*H)
 def cheek(z):
  if z>H[1]:return mix(lipH,xyz(.770,-2.310,1.079),(z-H[1])/(1.079-H[1]))
  return mix(lipI,lipH,(z-I[1])/(H[1]-I[1]))
 def mask(z):return xyz(.624,-2.378,z)
 def planeEdge(z):
  p=cheek(z)
  return xyz(.624,p[1]+.32*(.624-abs(p[0])),z)
 def span(name,pairs,mat=lacquer,sub=0):
  return sheet(name,[[mix(a,b,u) for u in support(4)] for a,b in pairs],mat,sub)
 span('Inner cheek',[(planeEdge(z),cheek(z)) for z in [I[1],H[1]]])
 sheet('Cheek crown',[[planeEdge(H[1]),lipH],[planeEdge(1.079),cheek(1.079)]])
 sheet('Blade soffit',[[planeEdge(1.079),cheek(1.079)],[mask(1.079)+xyz(0,0,.003),cheek(1.079)+xyz(0,.002,.003)]])
 sheet('Cheek return',[[planeEdge(z),mask(z)+xyz(-.012,.062,0)] for z in [I[1],H[1],1.079]])
 sheet('Cheek seat',[[mask(I[1]-.016),lipI+xyz(.001,.014,-.01)],[planeEdge(I[1]),lipI]])
 # Shut face against the original leading edge of the wing.
 def wingedge(z):return xyz(cutX(z),cutY(z),z)
 def end(z):return chart(outer,z)
 # Exact intersection of two planes. The crease never inherits the wing curvature.
 def ridge(z):
  a=end(z);b=wingedge(z)
  dy=(s*(b[0]-a[0])-.42*(b[1]-a[1]))/(.87-.42)
  return a+xyz(.87*dy,dy,0)
 stations=[foot,head]
 span('Corner return',[(end(z),ridge(z)) for z in stations])
 span('Wing abutment',[(ridge(z),wingedge(z)) for z in stations])
 span('Wing shut face',[(wingedge(z),wingedge(z)+xyz(-.012,.004,0)) for z in stations],void)
 # Brow rises from the frame to a projected arris under the smoked blade.
 topPath=[H,E,(0,mix(E[1],C[1],-E[0]/(C[0]-E[0]))),C]
 roots=[chart(*a) for a in topPath]
 upper=[cheek(1.079),xyz(.851,-2.240,1.079),xyz(.922,-2.175,1.080),end(head)+xyz(.002,-.003,.009)]
 # Lift a single shallow, ruled visor over the two frame heads.
 def browrow(t):
  pts=[mix(a,b,t) for a,b in zip(roots,upper)]
  return [mix(a,b,u)+xyz(0,-.003*sin(pi*t),0) for a,b in zip(pts,pts[1:]) for u in [0,.08,.33,.67,.92]]+[pts[-1]]
 sheet('Angled brow',[browrow(t) for t in [0,.06,.33,.66,.94,1]],ledgeFinish,1)
 sheet('Brow closure',[[end(head),ridge(head),wingedge(head)],[upper[-1],xyz(.978,-2.079,1.092),wingedge(1.092)]])
 # The painted header follows the actual crown return, even at its high inner end.
 tip=pick('Blade tip')
 def rail(u):
  x,y,z=leading(u)
  return np.array((x,y,1.149+.014*u**3))
 headerU=support(19)
 railA=[rail(u) for u in headerU]
 railB=[np.array(leading(u))+xyz(0,.0006,-.0035) for u in headerU]
 sheet('Blade header',[[p+xyz(0,.009,.001) for p in railA],railA,
     [mix(a,b,.08) for a,b in zip(railA,railB)],[mix(a,b,.94) for a,b in zip(railA,railB)],railB,
     [p+xyz(0,.008,0) for p in railB]],paint,2)
 sheet('Bonnet corner gap',[[p+xyz(0,.005,-.005) for p in railB],[p+xyz(0,.005,.005) for p in railB]],void)
 topRail=[xyz(.626,-2.38,1.149)]+[rail(u) for u in [0,.19,.36,.54,.72,.85,.92,1]]
 lowRail=[mask(1.079),xyz(.690,-2.354,1.079)]+upper+[xyz(.978,-2.079,1.092),wingedge(1.092),xyz(*tip)+xyz(.001,-.003,-.009)]
 def blade(v,d):
  row=[]
  for i,(a,b) in enumerate(zip(lowRail,topRail)):
   u=ease((i-1)/7)
   row.append(mix(a,b,v)+xyz(d*u,-d*(1-.86*u),0))
  return [mix(a,b,t) for a,b in zip(row,row[1:]) for t in [0,.14,.5,.86]]+row[-1:]
 def tier(name,profile,mat=lacquer):
  sheet(name,[blade(v,d) for v,d in profile],mat,1)
 tier('Upper blade',[(.02,-.013),(.025,.001),(.05,.003),(.11,.004),(.63,.004),(.665,.002),(.68,-.007)])
 tier('Blade crown',[(.72,-.009),(.74,.001),(.80,.005),(.91,.006),(.97,.004),(.98,-.001),(.99,-.016)])
 tier('Blade undercut',[(0,-.018),(0,.001),(.02,.002),(.05,.001),(.08,-.011)])
 sheet('Blade back',[blade(v,-.009) for v in line(6)],void)
 sheet('Blade cap',[[blade(v,d)[-1] for d in [-.009,.004]] for v in [0,.68,1]])
 # Straight ramp. All four corners lie in one plane, including the diagonal cut.
 j,a,b,i=[chart(*k) for k in (J,A,B,I)]
 elbow=xyz(.770,-2.381,.555)
 front=xyz(.952,-2.224,.555)
 joinPt=xyz(.696,-2.416,.623)
 outside=wingedge(foot)
 rear0=xyz(.810,-2.338945,.611)
 rear1=xyz(.956,-2.213,.611)
 shelfFront=[mix(elbow,front,u) for u in [0,.24,.47,.65,.85,1]]
 rear=[mix(rear0,rear1,u) for u in [0,.24,.47,.65,.85,1]]
 sheet('Corner landing',[shelfFront,rear],ledgeFinish)
 # Rolled seat at the base of the clear cover. Return under the lamp,
 # with the maximum projection beneath the folded corner of the glazing.
 seat=[j,a,chart(0,foot),b,ridge(foot),outside]
 stopline=[mix(r,p,.42) for r,p in zip(rear,seat)]
 stopline[1]=xyz(.875,-2.284,.611)
 stopline[2]=xyz(.920,-2.259,.611)
 stopline[3]=xyz(.952,-2.218,.611)
 sheet('Lamp sill',[rear,stopline,seat])
 sheet('Lamp foot',[[p+xyz(0,d,z) for p in stopline[1:5]] for d,z in [(.016,-.007),(.002,-.004),(0,-.002),(0,.001),(.006,.003),(.022,.003)]],lacquer,1)
 sheet('Sill end',[[front,xyz(1.022,-2.088,.569)],[rear1,outside]],ledgeFinish)
 sheet('Ledge chamfer',[[p+xyz(-.009,.033,-.033) for p in shelfFront],[p+xyz(0,0,-.005) for p in shelfFront],shelfFront],piano)
 sheet('Landing edge',[[p+xyz(0,d,z) for p in shelfFront] for d,z in [(.002,-.005),(-.0006,-.003),(-.0006,-.001),(.0005,0)]],brightEdge,1)
 sheet('Ledge diagonal',[[elbow,rear0],[joinPt,i]])
 sheet('Sill tie',[[rear0,j],[i+xyz(.002,.005,-.003),i]])
 sheet('Pocket tie',[[mask(.603),joinPt],[planeEdge(I[1]),i]])
 sheet('Pocket return',[[elbow+xyz(-.009,.033,-.033),joinPt+xyz(-.020,.008,-.044)],[elbow,joinPt]])
 sheet('Sill return',[[front+xyz(-.009,.033,-.033),xyz(1.012,-2.06,.522)],[front,xyz(1.022,-2.088,.569)]])

 # Recess the buried lip directly behind the well and the landing.
 # The centre and the rest of the bumper profile retain the v5 cage.
 if s==1:
  for vtx in bpy.data.objects['Front bumper'].data.vertices:
   x,y,z=vtx.co
   if abs(x)>.68 and z>.544:
    vtx.co.y+=.116*ease((abs(x)-.68)/.13)*ease((z-.544)/.068)
 # A folded cover spanning the stepped seat. Chords are split exactly at
 # the guide axis so the clear sheet cannot eat into the optical rails.
 cover=inset(contour,.011)
 a,b,c,e,f,g=cover
 def slopeAt(x,p,q):return mix(p[1],q[1],(x-p[0])/(q[0]-p[0]))
 def cap(x):return slopeAt(x,e,c)
 def bottom(x):return slopeAt(x,a,b)
 rows=[]
 for p in [a,g,f,e]:
  t=(p[1]-a[1])/(e[1]-a[1])
  rows.append([chart(*p,-.0018),chart(0,mix(bottom(0),cap(0),t),-.0018),chart(*mix(b,c,t),-.0018)])
 sheet('Headlamp clear cover',rows,clearcoat)
 rim('Bezel arris',contour,[(.0008,.0034),(.002,.0045),(.003,.0046),(.004,.0043)],brightEdge,True)
 rim('Inner bezel line',contour,[(.009,-.003),(.010,-.002),(.011,-.0025)],metal,True)
 rim('Louvre reveal',ribpoly,[(.004,.0018),(.005,.0025),(.006,.0016)],metal)
 # Single continuous luminous extrusion, distinct from the prismatic side guide.
 def column(name,profile,mat):
  return sheet(name,[[chart(r,mix(bottom(r)+.004,cap(r)-.003,t),d) for r,d in profile] for t in [0,.004,.20,.80,.996,1]],mat)
 column('Guide bed',[(-.021,-.025),(-.020,-.011),(.049,-.014),(.052,-.026)],metal)
 core=column('Daylight guide',[(-.014,-.012),(-.013,-.006),(-.011,-.004),(-.004,-.0035),(0,-.0035),(.002,-.004),(.003,-.006),(.004,-.013)],lightPipe)
 column('Guide inlay',[(-.020,-.012),(-.019,-.006),(-.0175,-.006),(-.017,-.012)],silver)
 column('Guide outer rail',[(.044,-.011),(.046,-.005),(.050,-.005),(.052,-.014)],silver)
 column('Guide lens',[(.005,-.012),(.007,-.004),(.043,-.004),(.045,-.012)],clearcoat)
 for k,z in enumerate(np.arange(.635,1.053,.0094)):
  flute=sheet('Guide flute %02d'%k,[[chart(r,z+dz+.17*(r-.027),d) for r in [.006,.012,.038,.046]] for dz,d in [(-.0046,-.014),(-.001,-.009),(.001,-.006),(.0046,-.014)]],facet)
  flute.data.materials.append(fluteEdge)
  for face in flute.data.polygons:face.material_index=int(face.index//3==1 or (face.index%3==2 and face.index//3==0))
 # Mirror cups with clipped corners. A deeper outer wall shades the lower
 # facets at grazing incidence. Individual cut faces alternate across the stack.
 for k in range(9):
  r0=-.042-.004*sin(k*pi/8)
  z0=.687+.0397*k
  path=[(-.72,-1),(.72,-1),(1,-.72),(1,.72),(.72,1),(-.72,1),(-1,.72),(-1,-.72)]
  def optic(u,v,d):
   return chart(r0+.017*u,z0+.0186*v,d+.005*u)
  shell=sheet('Optic well %02d'%k,[[optic(x*t,y*t,d) for x,y in path] for t,d in [(1.12,-.024),(1.1,-.013),(1,-.011),(.92,-.012),(.76,-.020)]],silver,0,True)
  def cut(u,v):
   d=-.015+.0032*(1-abs(u))+.0022*(1-abs(v))+.0012*sin(9*u+11*v+k)
   return optic(.86*u,.87*v,d)
  # Staggered facets with a shallow chevron fold, held inside the cup.
  def prismpt(u,v):
   return cut(u+.16*sin(5*v+k)*(1-u*u),v+.17*u*(1-v*v))
  lens=sheet('Projector %02d'%k,[[prismpt(2*u-1,2*v-1) for u in line(7)] for v in line(7)],cell)
  for m in [prism,day,silver,glint,fluteEdge]:lens.data.materials.append(m)
  for face in lens.data.polygons:
   u=face.index%7;v=face.index//7
   if k>=6:face.material_index=[4,4,5,2,2,4,3,4,2,4,5,4,0][(u*3+v*7+k*5+v*u)%13]
   elif u==0 or v==6:face.material_index=[1,3,0,5,3][(u+v+k)%5]
   elif (u*7+v*3+k)%17==1:face.material_index=5
  if k<6:
   sheet('Optic partition %02d'%k,[[chart(r,z0+z,d) for r,d in [(-.027,-.023),(-.025,-.005),(-.022,-.005),(-.021,-.022)]] for z in [-.019,.019]],lacquer)
 # Smoked blade window, edged with a bright crown and a second narrow return.
 sheet('Blade glazing',[blade(v,d) for v,d in [(.08,.004),(.12,.005),(.58,.005),(.64,.004)]],smokedBlade,1)
 tier('Blade ribbon',[(.800,.005),(.837,.0067),(.877,.007),(.905,.0058)],edgeLight)
 tier('Blade pinstripe',[(.634,.004),(.661,.0055),(.682,.005),(.704,.001)],silver)
 tier('Brow arris',[(.017,.002),(.03,.0032),(.056,.0034),(.078,.0026)],brightEdge)

 # Diagonal cut from the blade tip to the forward arch return.
 # Project the parting strip onto the limit surface, including the arch bead.
 # Use equal transverse offsets along the full length instead of a buried tube.
 if s==1:
  wing=bpy.data.objects['Front wing'+h]
  wing.modifiers[0].levels=2
  tree=BVHTree.FromObject(wing,bpy.context.evaluated_depsgraph_get())
  wing.modifiers[0].levels=1
 def wingSeam(u):
  y=mix(-2.052,-1.810,u)
  z=mix(1.089,.857,u)
  hit=tree.ray_cast((s*1.15,y,z),(-s,0,0),.3)[0]
  return (s*min(1.02782,abs(hit.x)+.00058 if hit else wingX(y,z)+.0005),y,z)
 if s==1:parting=[wingSeam(u) for u in line(112)]
 sweep('Wing to apron seam'+h,void,[(s*x,y,z) for x,y,z in parting],.00212,axis=(1,0,0),fitted=True)
 def heel(u,z):
  q=mix(.45,boundary(z),u)
  k=ease((.615-z)/.18)
  p=np.array(corner(q,z,-(.045*(1-u)+.006)*k))
  p[1]+=.069*ease((z-.532)/.062)*(1-ease((u-.53)/.44))
  return p
 patch('Corner heel'+h,paint,support(8),wingSide[:8],heel,ret=(-s*.02,0,0),flip=s<0,fitted=True,sub=2)
 # Apron and intake returns.
 def fascia(x,z,d):
  return s*x,fy(x)-d+.004*(1-ease(x/.35)),z
 def apron(u,row):
  a,b,z,Z,d,D=row
  x=mix(a,b,u)
  # Only the two rows reaching the lamp ledge are drawn in.
  w=ease((z-.535)/.09)
  level=mix(z,Z,u)
  recess=.104*ease((level-.529)/.071)*ease((x-.642)/.135) if z>=.51 else 0
  return fascia(x,level,mix(d,D,u)-recess+(.018-.009*w)*sin(pi*u)-.027*ease((x-.805)/.17)*w)
 patch('Lower cheek'+h,paint,support(10),[
 (.766,1.005,.392,.409,.046,.003),(.763,1.007,.4,.418,.047,.004),
 (.732,1.013,.467,.526,.051,.001),(.729,1.012,.478,.539,.052,.004),
 (.705,1.011,.51,.564,.054,.028),(.695,1.009,.529,.571,.055,.032),
 (.628,1.005,.626,.597,.052,.027),(.622,1.003,.634,.601,.049,.024),
 (.652,.959,.674,.608,.008,.008),(.682,.913,.69,.62,-.018,-.011)],
 apron,ret=(0,.061,0),flip=s<0,sub=2)
 patch('Outer pocket inset'+h,piano,support(6),[(.765,1.006,.406,.427,.048,.008),(.761,1.006,.413,.435,.05,.01),(.727,1.004,.489,.548,.052,.011),(.725,1.004,.495,.554,.052,.011)],apron,ret=(0,.018,0),flip=s<0)
 def pocket(u,v,d=.014):
  x=mix(.488+.063*v,.789-.108*v,u)
  return fascia(x,.375+.169*v+.012*u,d)
 patch('Corner pocket'+h,void,support(5),support(4),pocket,ret=(0,.036,0),flip=s<0)
 path=[pocket(u,0) for u in support(5,.06)[:-1]]+[pocket(1,v) for v in support(3,.08)[:-1]]+[pocket(1-u,1) for u in support(5,.06)[:-1]]+[pocket(0,1-v) for v in support(3,.08)[:-1]]
 def inset(p,row):
  k,d=row
  return fascia(.636+(abs(p[0])-.636)*k,.46+(p[2]-.46)*k,d)
 patch('Corner bezel'+h,piano,path,[(1.14,.006),(1.13,.038),(1.093,.053),(1.068,.055),(1,.051),(.97,.046),(.94,.013)],inset,wrap=True,sub=2,flip=s<0)
 for i in range(5):
  patch('Duct slat'+h,trim,support(4),[(-.013,.012),(-.004,.038),(.002,.04),(.006,.038),(.012,.012)],lambda u,p:pocket(.04+.92*u,.125+i*.18+p[0]/.17,p[1]),flip=s<0)
 def vane(u,r):
  v,d=r
  return pocket(.018+u*.29+.055*v,v+.093*u*(1-v),d+.011*sin(pi*u))
 patch('Duct vane'+h,metal,[0,.03,.16,.22,.76,.85,.97,1],[(.023,.04),(.046,.055),(.065,.057),(.875,.056),(.925,.054),(.958,.039)],vane,ret=(0,.027,0),flip=s<0)
 patch('Vane shoulder'+h,metal,support(4),[.872,.896,.929,.945],lambda u,v:pocket(.16+.788*u,v,.057+.002*sin(pi*v)),ret=(0,.019,0),flip=s<0)
 patch('Vane bevel'+h,piano,[.66,.73,.92,1.05],[(.083,.057),(.13,.061),(.84,.06),(.87,.057)],vane,flip=s<0)
 for x,z,d in [(.35,.616,.03),(.868,.484,.055)]:
  pod('Fascia sensor'+h,trim,fascia(x,z,d),(.014,.006,.014),.93,sub=0)
  pod('Sensor centre'+h,piano,fascia(x,z,d+.005),(.01,.004,.01),.93,sub=0)
 # The painted brow of the intake continues into an angled return beside each pocket.
 path=[(.0,.569),(.048,.569),(.386,.574),(.546,.579),(.615,.582),(.645,.58),(.664,.568),(.68,.545),(.762,.414),(.786,.38),(.787,.371),(.776,.355),(.758,.349),(.559,.345),(.49,.345)]
 prof=[(-.011,.004),(-.009,.042),(-.005,.054),(.001,.055),(.006,.051),(.021,.022),(.026,.004)]
 def frame(i,r):
  x,z=path[i];w,d=r
  X,Z=path[max(0,i-1)];U,V=path[min(len(path)-1,i+1)]
  l=math.hypot(U-X,V-Z)
  return fascia(x-w*(V-Z)/l,z+w*(U-X)/l,d-.017*max(0,1-x/.55))
 patch('Intake perimeter'+h,piano,range(len(path)),prof,frame,flip=s<0,sub=2)
 sweep('Frame arris'+h,trim,[frame(i,(.003,.055)) for i in range(len(path))],.003,axis=(0,1,0))
patch('Lower intake',void,sym(support(10)),support(3),lambda u,v:(u*(.513+.055*v),fy(u*(.513+.055*v))-.012,.352+.212*v),ret=(0,.022,0))
lattice('Lower grille',trim,9,.046,.373,.022,lambda i:.50+i*.007,lambda x:fy(x)-.024)
patch('Front blank',trim,sym([0,.25,.8,.92,.96,1]),[(.355,.016),(.36,.031),(.366,.036),(.45,.037),(.458,.031),(.464,.013)],lambda u,p:(u*(.15-.24*(p[0]-.355)),fy(.15*u)-p[1]+.004*u*u,p[0]),ret=(0,.02,0))
patch('Bridge under grille',paint,sym(support(10)),[(.563,.009),(.58,.017),(.592,.022),(.635,.02),(.645,.019),(.672,.003),(.692,-.01),(.727,-.035)],lambda u,p:(u*.716,fy(u*.716)-p[1]+.047*abs(u)**16,p[0]+.009*u*u-.027*abs(u)**10),ret=(0,.045,0),sub=2)

group('04   /   Tail')
def lift(u,row):
 z,k,off=row
 x=u*(.853+.006*sin(z*4))
 if abs(u)<=.64:x*=1-.233*max(0,min(1,(z-.919)/.296))
 return x,2.72-.064*x*x-.049*k*interp(abs(u),[(0,1),(.565,1),(.58,.97),(.631,.05),(.64,0)])+off,z-.008*x*x
patch('Liftgate',paint,sym([0,.15,.35,.5,.559,.565,.58,.631,.64,.73,.86,.96,.993,1]),[(.768,0,-.04),(.782,0,-.014),(.8,0,-.003),(.87,0,0),(.91,0,0),(.918,.02,0),(.928,.44,0),(.946,.99,0),(.956,1,0),(1.17,1,0),(1.181,1,0),(1.195,.05,.008),(1.203,0,.009),(1.215,0,.006),(1.249,0,0),(1.316,0,-.016),(1.347,0,-.023),(1.362,0,-.026)],lift,ret=(0,-.052,0),flip=True,sub=2)
pod('Plate backing',trim,(0,2.677,1.066),(.171,.011,.093),.2)
band('Rear bumper',paint,[(.382,-.018,-.066,0),(.401,-.013,-.051,0),(.435,-.008,-.028,0),(.453,-.007,-.012,0),(.468,-.006,-.01,0),(.482,-.006,-.013,0),(.492,-.005,-.03,0),(.502,-.004,-.026,0),(.52,-.004,-.012,0),(.545,-.002,-.009,0),(.557,0,.002,0),(.575,.001,.019,0),(.638,.004,.034,0),(.65,.004,.035,0),(.659,.004,.033,0),(.668,.003,.019,0),(.679,.002,.016,0),(.704,.002,.023,0),(.725,.002,.019,0),(.74,0,.011,0),(.752,-.001,-.012,0),(.771,-.004,-.085,0),(.79,-.011,-.13,0)],True)
band('Bumper waist',piano,[(.65,.004,.035,0),(.657,.005,.035,0),(.666,.005,.029,0),(.696,.004,.028,0),(.704,.003,.025,0)],True)
band('Rear diffuser',trim,[(.273,-.067,-.152,-.004),(.283,-.066,-.117,-.004),(.301,-.048,-.098,0),(.385,-.025,-.046,0),(.401,-.019,-.042,0),(.419,-.017,-.041,0),(.432,-.012,-.032,0)],True)
band('Diffuser blade',piano,[(.431,-.014,-.017,0),(.44,-.009,-.004,0),(.45,-.008,0,0),(.46,-.006,-.005,0)],True)
patch('Loading tread',piano,sym(support(12)),support(4),lambda u,t:(u*.916,2.68+.117*t-.083*u*u,.778-.014*t-.01*u*u),ret=(0,0,-.037))
for i in range(6):
 sweep('Load sill rib',silver,[(x,2.718+.015*i-.098*x*x,.79-.0016*i-.01*x*x) for x in sym([0,.3,.54,.72,.84,.88])],.0049,axis=(0,0,1))
smoke=material('Smoked lens',(.012,.005,.012),.098,.45)
ruby=material('Reflector • unlit',(.24,.001,.014),.19,.34)
for s,h in sides:
 # Lens stations run past the gate onto the flank. The raised guides end short of the cap.
 tail=[(.862,2.658,.853,.105,.122),(.875,2.672,.851,.127,.134),(.896,2.682,.849,.137,.14),
       (.916,2.685,.848,.14,.143),(.934,2.686,.847,.142,.143),(1.15,2.685,.845,.145,.145),
       (1.218,2.682,.844,.145,.144),(1.235,2.68,.843,.144,.14),(1.246,2.676,.842,.138,.131),
       (1.259,2.673,.84,.121,.12),(1.29,2.668,.839,.108,.102),(1.337,2.664,.837,.092,.088),
       (1.365,2.659,.834,.082,.083),(1.39,2.648,.832,.079,.081),
       (1.706,2.464,.779,.059,.073),(1.752,2.437,.772,.055,.071),(1.767,2.429,.771,.053,.07)]
 def lamp2(u,row,d=0):
  z,y,x,b,w=row
  return s*(x+w*(u+.195*sin(pi*u))+.88*d*u),y-b*u**2.58+.006*sin(pi*u)+d*(1-.53*u),z
 patch('Rear light housing'+h,smoke,support(14),tail,lamp2,ret=(-s*.026,-.056,0),flip=s>0,sub=2)
 tinted=lensmat('Claret smoke'+h,(.81,.735,.795))
 tinted.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.24,.23,.29,1)
 core=material('Ruby filament'+h,(.99,.001,.075),.12,.23,3.7)
 wine=material('Ruby light pipe'+h,(.39,.001,.044),.17,.28,.53)
 def tailband(name,mat,mid,width,rows,d,bulge=.002):
  patch(name+h,mat,[0,.045,.23,.49,.77,.955,1],rows,lambda u,row:lamp2(mid+width*(u-.5),row,d+bulge*sin(pi*u)),ret=(-s*.002,-.006,0),flip=s>0)
 def station(z):
  return [z]+[interp(z,[(r[0],r[i]) for r in tail]) for i in range(1,5)]
 def run(a,b):
  return [station(z) for z in [a,a+.004,a+.013]+[r[0] for r in tail if a+.018<r[0]<b-.018]+[b-.013,b-.004,b]]
 for u,w,a,b in [(.139,.108,.953,1.358),(.389,.128,.952,1.28),(.88,.04,.945,1.224)]:
  part=run(a,b)
  tailband('Garnet bezel',wine,u,w*1.68,part,.003,.003)
  tailband('Stop guide',stop if u<.8 else ruby,u,w,part,.007,.004)
  tailband('Stop filament',core if u<.8 else wine,u-.04*w,w*.35,run(a+.009,b-.008),.012)
 tailband('Side marker pip',core,.884,.043,run(1.206,1.222),.014)
 tailband('Lower divider',piano,.644,.17,tail[2:9],.005)
 tailband('Lamp heel',trim,.46,.82,tail[:3],.004)
 tailband('Outer bevel',metal,.97,.042,tail,.006)
 topLens=run(1.315,1.765)
 tailband('Tail crystal',silver,.448,.81,topLens,.005,.003)
 tailband('Upper refractor',prism,.59,.38,topLens,.009)
 for i in range(28):
  z=1.34+.0148*i
  patch('Crystal facet'+h,silver,[.076,.22,.52,.818],[station(z+t) for t in [0,.002,.005]],lambda u,r:lamp2(u,r,.011+.003*sin(pi*(r[0]-z)/.005)),flip=s>0,sub=0)
 for u in [.262,.795]:
  tailband('Upper ruby edge',stop,u,.058,run(1.322,1.762),.014)
 for label,mat,rows in [('Tail smoked cover',tinted,tail[:12]),('Tail clear cover',clearcoat,tail[11:])]:
  patch(label+h,mat,support(14),rows,lambda u,row:lamp2(u,row,.016+.006*sin(pi*u)),flip=s>0,sub=2)
 for u in [0,1]:
  patch('Tail cover return'+h,smoke,[-.018,.002,.015,.016],tail,lambda d,r:lamp2(u,r,d),flip=(s>0)==bool(u))
 patch('Tail heel'+h,paint,support(9),[(.716,2.742),(.749,2.744),(.778,2.703),(.797,2.686),(.839,2.68),(.861,2.672),(.891,2.658)],lambda u,p:(s*(.827+.164*sin(pi*u*.5)),p[1]-.151*u**2,p[0]),ret=(0,-.094,0),flip=s>0,sub=2)
 patch('Tail return'+h,paint,support(8),support(6),lambda u,t:(s*(.843+.127*sin(pi*u/2)),2.648-.139*u*u-.045*t,.733+.632*t),ret=(0,-.04,0),flip=s>0)
 patch('Bumper side'+h,paint,support(8),support(6),lambda u,t:(s*(.976-.044*u**5+.019*sin(t*pi)),2.013+.577*u,.322+.451*t+.02*u),ret=(-s*.04,0,0),flip=s<0)
 patch('Valance corner'+h,trim,support(6),[(.286,-.116),(.296,-.075),(.31,-.061),(.365,-.044),(.414,-.033),(.429,-.036)],lambda u,r:(s*(.795+.182*u),ry(.795+.182*u)+r[1]-.018*u,r[0]+.035*u),ret=(0,-.078,0),flip=s>0)
 patch('Spoiler bracket'+h,piano,support(4),support(3),lambda u,v:(s*(.71+.096*u),2.417+.078*v-.041*u,1.731+.074*v-.009*u),ret=(0,-.072,0),flip=s>0)
 def reflector(u,p):
  x=.539+.334*u
  return s*x,ry(x)+p[1],.518+p[0]*min(1,.19+8*u, .13+7*(1-u))-.012*u**5
 patch('Reflector surround'+h,piano,support(10),[(-.029,-.015),(-.022,.003),(-.018,.008),(.022,.008),(.029,-.009)],reflector,flip=s>0)
 patch('Reflector'+h,ruby,support(10),[(-.015,.01),(-.012,.014),(.011,.014),(.015,.01)],reflector,flip=s>0)
 for x in [.28,.48,.913]:
  pod('Parking insert'+h,trim,(s*x,ry(x)+.033,.618),(.014,.004,.014),.94,sub=0)
 # Open-bottom angular valance. Two individual folded tips sit well ahead of the cavity floor.
 def surround(u,p):
  x,z=u;w,d=p
  X=x+w*(x-.648)
  return s*X,ry(X)+d,.346+(z-.346)*(1+w)
 rimpath=[(.486,.27),(.48,.284),(.438,.401),(.437,.416),(.448,.422),(.49,.422),(.764,.422),(.773,.417),(.79,.397),(.839,.306),(.849,.296),(.889,.3),(.917,.307)]
 patch('Diffuser return'+h,trim,rimpath,[(-.016,-.151),(-.016,-.047),(0,-.031),(.027,-.028),(.15,-.029),(.175,-.036),(.19,-.065)],surround,sub=2,flip=s>0)
 patch('Exhaust recess'+h,void,support(7),support(4),lambda u,v:(s*(.469+.361*u-.042*v),ry(.469+.361*u-.042*v)-.147,.29+.13*v),flip=s>0)
 # Tangency points of the corner radii, in local metres.
 mouth=[(-.046,-.05),(.046,-.05),(.055,-.049),(.06,-.043),(.063,-.035),(.068,.029),(.068,.04),(.062,.048),(.049,.05),(-.052,.05),(-.062,.048),(-.068,.041),(-.068,.031),(-.062,-.036),(-.058,-.046),(-.054,-.049)]
 for i,x in enumerate([.558,.707]):
  def exhaust(uv,r):
   d,f=r
   u,v=uv
   X=x+(u-.269*v)*f
   return s*X,ry(X)-.042+d+.195*v,.337+v*f
  patch('Tailpipe '+str(i)+h,metal,mouth,[(-.109,1),(-.012,1),(-.002,1),(0,.986),(0,.913),(-.002,.899),(-.008,.892),(-.09,.892)],exhaust,wrap=True,flip=s>0,sub=2)
  patch('Exhaust throat'+h,void,mouth,[(-.023,.895),(-.075,.87),(-.098,.82),(-.099,.05),(-.1,.001)],exhaust,wrap=True,flip=s<0)
 for x in [.211,.312,.413]:
  def fin(uv,w):
   y,z=uv
   return s*(x+w+.024*(.397-z)/.137),ry(x)+y,z
  patch('Diffuser fin'+h,trim,[(-.196,.284),(-.193,.273),(-.086,.269),(-.078,.27),(-.071,.282),(-.014,.406),(-.014,.413),(-.019,.418),(-.16,.412)],[-.013,-.011,.011,.013],fin,wrap=True,ret=None,flip=s<0)
  for w in [-.013,.013]:
   patch('Fin cheek'+h,metal,support(3),support(3),lambda u,v:fin((mix(-.168,-.081+.067*v,u),.272+.143*v),w),flip=(s*w<0))
group('05   /   Rolling stock')
# One local +X-outboard assembly, linked data on every corner.
# All placement, steering and spin live on the parent empties.
def finish(label,c=.12,r=.25,m=.7):
 return material('Forged '+label,c,r,m)
face=finish('graphite',(.114,.107,.133),.205,.81)
cut=finish('cut',(.264,.25,.296),.175,.83)
edge=finish('edge',(.76,.74,.83),.17,.9)
well=finish('recess',(.011,.010,.016),.255,.62)
wall=finish('barrel',(.039,.037,.05),.28,.64)
crown=finish('satin',(.067,.061,.081),.24,.72)
rotor=material('Iron • swept',.153,.34,.81)
hat=material('Iron • oxide',.018,.51,.6)
pad=material('Backing plate',.009,.49,.2)
enamel=material('Piston housing',(.64,.0008,.004),.215,.15,.189)
rearRed=material('Rear • piston cover',(.42,.001,.006),.25,.21,.10)
boot=material('Rear • seal',(.042,.002,.004),.38,.25)
treadMat=material('Tyre • compound',(.016,.015,.018),.51,0)
mould=material('Tyre • relief',.035,.294,0)
felt=material('Arch felt',.002,.88,0)
# Polished edges and the cut rim catch a narrow line of fill.
for mat,k in [(edge,.164),(cut,.043)]:
 bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Strength'].default_value=k
bs=face.node_tree.nodes['Principled BSDF'];bs.inputs['Coat Weight'].default_value=.32;bs.inputs['Coat Roughness'].default_value=.112
bs=treadMat.node_tree.nodes['Principled BSDF'];bs.inputs['Coat Weight'].default_value=.27;bs.inputs['Coat Roughness'].default_value=.193
def polar(a,r,d):
 return (d,r*cos(a),r*sin(a))
def decorate(obj,slots,fn,flat=False):
 for mat in slots:obj.data.materials.append(mat)
 for f in obj.data.polygons:
  f.material_index=fn(f.index)
  if flat:f.use_smooth=False
 return obj
def lathe(label,mat,profile,N=96,closed=True):
 # Cross section (radius, axial depth) in mm. Around +X, then along profile.
 return patch(label,mat,circle(N),profile,lambda a,p:polar(a,p[0]*.001,p[1]*.001),
              wrap=True,loop=closed,sub=0)
lathe('Rim • barrel',wall,[(292,-118),(311,-118),(315,-114),(315,111),(320,122),(319,128),
 (308,123),(298,111),(294,104),(293,93),(291,90),(291,79),(287,76),(284,69),(284,60),
 (285,56),(290,52),(290,20),(286,10),(285,-9),(288,-22),(296,-40),(297,-105),(292,-113)],144)
lip=lathe('Rim • flange',face,[(295,104),(319,107),(321,122),(321,132),(320,135),(318,136),
 (316,136),(315,135),(314,134),(308,134),(305,132),(304,128),(304,118),(302,116),(298,113)],144)
decorate(lip,[edge,well],lambda i:1 if i//144 in (4,5,9) else 2 if i//144 in (7,11) else 0)
lathe('Rim • deep ledge',edge,[(272,52),(288,51),(289,63),(287,65),(275,65),(273,64),(272,62)],144)
lathe('Rim • throat',cut,[(288,79),(294,78),(295,88),(291,91),(289,91),(288,89)],144)
lathe('Rim • drop centre',well,[(273,-33),(290,-41),(290,15),(280,14),(274,8),(273,0)],128)
# Two independent planar bevel profiles meet along a raised spine.
# Each half scales about the ridge. Within a strip the cross-section lines
# stay parallel, even at the hooked end. No warped milling faces.
phase=math.radians(7.15)
def blade(sign):
 a=math.radians(37.5+sign*14.6)
 # stations: radial distance, inner edge, spine, outer edge, crest depth
 stations=[(68,-14,-6,1,83),(85,-21,-10,4,94),(110,-24,-8,10,104),
           (248,-33,-4,28,139),(256,-34,-4,29,140),(260,-35,-6,30,140),
           (303,-45,-34,38,137),(312,-47,-40,40,136)]
 # Negative side of the blade faces its mate across the narrow opening.
 inside=[(1.0,-.57),(.998,-.52),(.965,-.34),(.91,-.30),(.85,-.32),
         (.80,-.43),(.72,-.455),(.64,-.44),(.14,-.056),(.073,-.005),(0,0)]
 outside=[(.098,-.005),(.18,-.04),(.68,-.24),(.77,-.25),(.84,-.21),(.90,-.205),(.968,-.27),(1,-.45),(1,-.50)]
 rows=[]
 for r,lo,peak,hi,d in stations:
  def point(t,x):
   depth=x
   return (depth*.001,(r*cos(a)-sign*t*sin(a))*.001,(r*sin(a)+sign*t*cos(a))*.001)
  row=[point(peak-t*(peak-lo),d+h*(peak-lo)) for t,h in inside]
  row.extend(point(peak+t*(hi-peak),d+h*(hi-peak)) for t,h in outside)
  row.extend([point(hi,d-39),point(lo,d-39)])
  rows.append(row)
 o=grid('Blade '+('A' if sign<0 else 'B'),face,rows,wrap=True,sub=0,flip=sign>0)
 def finishIndex(i):
  j=i%len(rows[0])
  if j in (2,3,9,10,14,15):return 1
  if j in (1,7,11,16):return 2
  if j==12 and i//len(rows[0])>=5:return 2
  if j in (4,5,6,13) or j>=17 or j==0:return 3
  return 0
 return decorate(o,[edge,cut,well],finishIndex,True)
for sign in [-1,1]:
 o=blade(sign)
 stem=o.name
 o.name=stem+' 1'
 for j in range(1,6):
  instance=bpy.data.objects.new(stem+' '+str(j+1),o.data)
  instance.rotation_euler.x=j*pi/3
  collection.objects.link(instance)
# Six sectors loft from a circular lug pocket into arcs at cap and spider.
# Each sector is a perforated annulus, not a painted black circle.
for j in range(6):
 a=phase+j*pi/3
 outer=[polar(a+q*pi/6,.089,.086) for q in np.linspace(-1,1,13)]
 outer+=[polar(a+pi/6,r,.086) for r in [.080,.068,.055]]
 outer+=[polar(a+q*pi/6,.043,.086) for q in np.linspace(1,-1,13)]
 outer+=[polar(a-pi/6,r,.086) for r in [.055,.068,.080]]
 def bolt(q,r,d):
  return (d,.069*cos(a)+r*cos(a+q),.069*sin(a)+r*sin(a+q))
 ang=[atan2(z*cos(a)-y*sin(a),y*cos(a)+z*sin(a)-.069) for _,y,z in outer]
 rings=[[bolt(q,r,d) for q in ang] for r,d in [(.009,.050),(.016,.050),(.0185,.054),(.0185,.079),(.020,.083),(.021,.085),(.022,.086)]]
 rings.append(outer)
 obj=grid('Hub • socket %d'%(j+1),well,rings,wrap=True,sub=0,flip=True)
 decorate(obj,[face,cut],lambda i:1 if i//32==6 else 2 if i//32==5 else 0)
 nut=patch('Lug • hex %d'%(j+1),cut,circle(6),[(.010,.05),(.013,.053),(.013,.076),(.0115,.078),(.010,.079),(.0003,.078)],
     lambda q,p:bolt(q,*p),wrap=True,sub=0)
 decorate(nut,[edge],lambda i:int(i//6 in [2,3,4]),True)
lathe('Hub • backing',well,[(39,36),(89,36),(89,85),(88,85),(87,49),(40,49)])
lathe('Cap • seat',well,[(35,50),(44,49),(44,85),(42,87),(38,86),(37,83)])
lathe('Cap • chamfer',edge,[(37,76),(39,81),(39,85),(38,86),(37,85),(36,83)])
# Square-to-disc all-quad dome, continuous at the pole.
def dome(u,v):
 y=.037*u*sqrt(1-.5*v*v);z=.037*v*sqrt(1-.5*u*u)
 return (.085-.0045*(y*y+z*z)/.037**2,y,z)
patch('Cap • plain dome',crown,np.linspace(-1,1,19),np.linspace(-1,1,19),dome,sub=0)

# Separate annular friction plates and swept cooling vanes in the air gap.
for j in [0,1]:
 x= -11+j*24
 lathe('Rotor • friction %d'%j,rotor,[(112,x),(205,x),(207,x+1),(207,x+8),(205,x+10),
  (118,x+10),(114,x+8),(112,x+6)],96)
lathe('Rotor • bell',hat,[(40,-10),(114,-10),(118,-7),(118,21),(115,26),(102,27),(98,35),(96,38),(38,38)])
lathe('Rotor • outer land',cut,[(196,21),(204,21),(204,23.5),(196,23.5)])
for idx,r in enumerate([127,131,152,171,182,185,192]):
 lathe('Rotor • sweep %02d'%idx,wall,[(r,22),(r+.65,22),(r+.65,23.15),(r,23.15)],80)
verts=[];faces=[]
for a in circle(44):
 k=len(verts)
 for x in [-.002,.014]:
  for r,q in [(.119,-.018),(.203,.074),(.203,.094),(.119,.018)]:
   verts.append(polar(a+q,r,x))
 for j in range(4):faces.append([k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j])
mesh('Rotor • cooling vanes',hat,verts,faces,sub=0)
# Brake fixed on the upright. Staggered lobes and a recessed bridge.
fixed=[]
def casting(name,mat,a0,span,r0,rw,d0,dw,ex=.46):
 def point(q,t):
  k=max(.02,1-abs(t)**6)**.4
  return polar(a0+span*t,r0+rw*k*spow(cos(q),ex),d0+dw*k*spow(sin(q),ex))
 fixed.append(patch('Caliper • '+name,mat,circle(16),[-1,-.992,-.954,-.86,-.75,-.55,-.32,0,.32,.55,.75,.86,.954,.992,1],
                    point,wrap=True,sub=1,flip=True))
casting('carrier',pad,.046,.56,.180,.039,-.035,.022)
casting('pad',hat,.046,.514,.179,.036,.031,.0065)
casting('arch',enamel,.046,.54,.219,.011,.006,.057)
casting('bridge',enamel,.046,.52,.191,.035,.048,.012)
for j in range(3):
 q=.046+.306*(j-1)
 casting('cylinder %d'%(j+1),enamel,q,.165,.182,.031,.055,.011,.65)
 casting('piston rim %d'%(j+1),enamel,q,.129,.183,.023,.063,.004,.94)
for j in (-1,1):
 casting('end '+str(j),enamel,.046+j*.438,.086,.198,.027,.034,.024,.6)
for j in [-1,1]:
 casting('pad joint '+str(j),hat,.046+j*.153,.010,.181,.026,.065,.0018,.55)
casting('bridge joint',hat,.046,.48,.206,.0016,.060,.0025)
casting('outer rib',enamel,.046,.385,.215,.006,.059,.004)

# Fine incisions only on the running band. Tiny shoulder returns fade
# before the sidewall. Smooth compound over the original nominal carcass.
sectionT=[(.307,-.117),(.321,-.133),(.356,-.1425),(.377,-.1425),(.40,-.134),(.415,-.115),(.4188,-.098)]
for x in [-.071,-.024,.024,.071]:
 sectionT.extend([(.4188,x-.005),(.4188,x-.0031),(.412,x-.0021),(.412,x+.0021),(.4188,x+.0031),(.4188,x+.005)])
sectionT.extend([(.4188,.097),(.416,.114),(.412,.123),(.405,.132),(.395,.1385),(.385,.1423),(.379,.1425),(.36,.1425),(.343,.14),(.337,.137),(.333,.139),(.327,.139),(.32,.135),(.311,.127),(.304,.112),(.302,-.101)])
def treadPoint(q,p):
 a,depth=q;r,d=p
 sweep=ease((r-.398)/.016)
 shift=(.32*abs(d)+.08*d+.004*sin(d*127)+.003*sin(d*261)+.004*sin(a*16+d*81))*sweep
 return polar(a+shift,r-depth*sweep,d)
steps=[((i+t)*2*pi/104,d) for i in range(104) for t,d in [(0,0),(.063,0),(.101,.00265),(.14,0),(.19,0),(.50,0),(.53,.0012),(.56,0)]]
tyre=patch('Tyre • casing',treadMat,steps,sectionT,treadPoint,wrap=True,loop=True,sub=0)
for i,(r,d,h) in enumerate([(328,139,1.3),(335,138.5,1.0),(344,140.4,.7),(347,140.9,.65),(379,142,.5),(382,142.1,1.35),(386,141.7,1.05),(389,140.7,.87),(392,139.65,.78)]):
 lathe('Tyre • relief %d'%i,mould,[(r-1,d-1.4),(r-h,d),(r-.3*h,d+h),(r+.3*h,d+h),(r+h,d-.25),(r+1,d-1.4)],144)
# Raised generic size code in compact segmented strokes. No manufacturer.
verts=[];faces=[]
def emboss(a,r,b,t,w):
 k=len(verts);dy=(b-a)*.363;dz=t-r
 l=math.hypot(dy,dz)
 for ax,scale in [(.1422,1),(.1436,.72)]:
  for theta,R,sg in [(a,r,-1),(b,t,-1),(b,t,1),(a,r,1)]:
   verts.append(polar(theta-sg*scale*w*dz/(l*.363),R+sg*scale*w*dy/l,ax))
 faces.append([k+7,k+6,k+5,k+4])
 for j in range(4):faces.append([k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j][::-1])
strokes=[(0,2,1,2),(1,2,1,1),(1,1,1,0),(1,0,0,0),(0,0,0,1),(0,1,0,2),(0,1,1,1),(0,0,1,2),(0,1,1,0)]
letters={'2':'01643','8':'0123456','5':'05623','/':'7','4':'5612','0':'012345','R':'501684',' ':'',
 'A':'501246','T':'0','S':'05623'}
for off in [pi*.64,pi*1.64]:
 for j,ch in enumerate('285/40 R24'):
  for idx in letters[ch]:
   u,v,x,y=strokes[int(idx)]
   emboss(off-(j*12+u*8)*.001/.363,.356+v*.007,off-(j*12+x*8)*.001/.363,.356+y*.007,.00094)
 for sg in [-1,1]:
  for j in range(22):
   a=off+(.04 if sg>0 else -.361)+sg*j*.012
   emboss(a,.356,a+.014,.371,.00062)
mesh('Tyre • size relief',mould,verts,faces,sub=0)

# Backing dish closes the sightline through the rim. It never spins.
fixed.append(lathe('Brake • dust shield',pad,[(3,-99),(250,-99),(271,-111),(298,-111),(298,-106),(269,-106),(250,-94),(3,-94)]))
templates=list(collection.objects)
def pivot(name,parent,loc=(0,0,0)):
 o=bpy.data.objects.new(name,None);collection.objects.link(o)
 o.empty_display_size=.12;o.empty_display_type='PLAIN_AXES'
 o.parent=parent;o.location=loc
 return o
# Compression stays at six o'clock as the casing rotates through this cage.
lattice=bpy.data.lattices.new('Static footprint')
lattice.points_u=lattice.points_v=2;lattice.points_w=64
lattice.interpolation_type_w='KEY_LINEAR'
low=min(p.co.z for p in lattice.points);high=max(p.co.z for p in lattice.points)
pitch=.1575/(high-low)
for p in lattice.points:
 z=(p.co.z-low)*pitch
 p.co_deform.z=low+max(0,z-.0036*ease((.023-z)/.023))/pitch
for side,suffix in sides:
 for axle,y,track in [('Front',-ax,.8685),('Rear',ax,.865)]:
  name=axle+suffix
  root=pivot(('Steer • ' if y<0 else 'Upright • ')+name,None,(side*track,y,.4188))
  spin=pivot('Spin • '+name,root)
  if y<0:spin.rotation_euler.x=math.radians(-19)
  cage=bpy.data.objects.new('Footprint • '+name,lattice)
  collection.objects.link(cage);cage.parent=root;cage.scale=(1,1,pitch)
  cage.location.z=-.4188-low*pitch;cage.hide_render=True;cage.hide_set(True)
  for proto in templates:
   o=bpy.data.objects.new(proto.name+' / '+name,proto.data)
   collection.objects.link(o)
   o.rotation_euler=proto.rotation_euler;o.scale.x=side
   if proto.name=='Tyre • size relief':o.scale.y=side
   if proto.name.startswith('Caliper'):
    o.rotation_euler.x=.196 if y>0 else .156
    if y>0:
     o.scale.y=.916;o.scale.z=.735
     # Shared castings. Only the exposed piston covers are red at the rear.
     if proto.data.materials[0]==enamel:
      slot=o.material_slots[0];slot.link='OBJECT'
      slot.material=rearRed if 'piston rim' in proto.name else boot if 'cylinder' in proto.name else hat
    else:
     o.scale.y=1.038;o.scale.z=1.25
   if y>0 and proto.name.startswith('Rotor'):o.scale.y=o.scale.z=.875
   o.parent=root if proto in fixed else spin
   for mod in proto.modifiers:
    m=o.modifiers.new(mod.name,mod.type);m.levels=mod.levels;m.render_levels=mod.render_levels
   if proto==tyre:
    o.modifiers.new('Ground contact','LATTICE').object=cage
  # A fixed, flocked wheelhouse back and short end returns sit inside
  # the existing rolled arch. No part of the painted lip is edited.
  def liner(u,t):
   return (side*(.674-.028*(1-u*u)*t),y+.474*u,.325+t*(.099+.516*max(0,1-abs(u)**2.27)**.44))
  patch('Arch • back / '+name,felt,np.linspace(-1,1,49),[0,.05,.32,.75,.99,1],liner,sub=0,flip=side<0)
  for sg in [-1,1]:
   patch('Arch • return '+str(sg)+' / '+name,felt,[.67,.683,.728,.902,.955],[.369,.383,.422,.47],
    lambda x,z:(side*x,y+sg*(.472-.008*ease((z-.42)/.05)),z),sub=0,flip=sg*side<0)
for o in templates:bpy.data.objects.remove(o,do_unlink=True)


group('06   /   Photo stations')
for key,c in cams.items():
 w,h=c['resolution']
 data=bpy.data.cameras.new(key);cam=bpy.data.objects.new(key,data);collection.objects.link(cam)
 data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.lens=c['f_px']/w*36
 data.shift_x=(w/2-c['cx'])/w;data.shift_y=(c['cy']-h/2)/w;data.display_size=.25
 cam.matrix_world=Matrix(c['matrix_world'])
S.camera=bpy.data.objects['17']
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=10;S.cycles.max_bounces=3
S.cycles.use_denoising=True;S.cycles.transparent_max_bounces=6
S.render.resolution_x=736;S.render.resolution_y=981;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX'
S.world=bpy.data.worlds.new('Studio');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.034,.031,.047,1)
group('07   /   Softboxes')
def box(name,loc,aim,w,h,power):
 data=bpy.data.lights.new(name,'AREA');obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
 obj.location=loc;obj.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power
# White overhead sails and continuous side walls separated by negative space.
box('Top diffusion',(0,0,5.3),(0,0,0),4.9,6.2,134)
for sign in (-1,1):
 box('Wall',(4.8*sign,2.7,.87),(0,2.7,.87),13,2.69,107)
 data=collection.objects[-1].data
 data.color=(.83,.79,1)
 box('High ribbon',(3.9*sign,.45,4.1),(0,.45,1.0),6.5,.24,67)
 box('End wall',(0,sign*6,3.7),(0,0,1),6.7,2.8,102)
 box('Floor return',(sign*2.8,0,-2.25),(0,0,.8),7.6,2.65,71)
 box('Side kicker',(sign*5.2,-4.54,1.72),(0,-1.6,.81),.38,3.42,36)
box('Front strip',(0,-5.7,1.95),(0,-1.4,1),5.7,.095,21)
box('Low strip',(0,-5.2,-.32),(0,-2,.75),4.3,.29,21)
if __name__=='__main__':
 with (D/('pending.csv' if 'stage' in args else 'topology.csv')).open('w',encoding='utf-8-sig',newline='') as out:
  writer=csv.writer(out);writer.writerow(['object','quads','triangles','ngons'])
  for obj in S.objects:
   if obj.type!='MESH':continue
   sizes=[len(f.vertices) for f in obj.data.polygons]
   writer.writerow([obj.name,sizes.count(4),sizes.count(3),sum(k>4 for k in sizes)])
 bpy.ops.wm.save_as_mainfile(filepath=str(D/('pending.blend' if 'stage' in args else 'body.blend')))
