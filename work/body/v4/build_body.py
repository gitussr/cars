"""Turbobreak | exterior master. Blender 4.5, factory scene. See report for CLI."""
import bpy,sys,json,math,os,csv,time
from math import sin,cos,pi,sqrt,atan2,exp
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
iteration=int(args[0]) if args else 12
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
paint=material('Obsidian • clearcoat',(.007,.0069,.0105),.213,.48)
bs=paint.node_tree.nodes['Principled BSDF']
for k,v in [('Coat Weight',.93),('Coat Roughness',.082),('Coat IOR',1.48),('Specular IOR Level',.24)]:bs.inputs[k].default_value=v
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
 r=math.hypot(dx,dy)
 return s*(x+d*dy/r),y-d*dx/r,z
def boundary(z):
 # Black extends to the arch at the foot and tapers under the blade.
 return interp(z,[(.411,.712),(.61,.785),(.68,.775),(.8,.721),(.92,.677),(.983,.678),(1.045,.71),(1.10,.765),(1.16,.824),(1.18,.83)])
def wingX(y,z):
 lo,hi=.48,1.
 for _ in range(18):
  mid=(lo+hi)/2
  if corner(mid,z)[1]<y:lo=mid
  else:hi=mid
 a=abs(corner(hi,z)[0])
 # Blend towards the corresponding section on the axle line. Follow
 # the sloping belt stations instead of slicing the belt ridge diagonally.
 atAxle=z+max(0,1.23-z)*.35*ease((z-1.10)/.096)*ease((-y-1.55)/.46)
 return mix(a,skin(y,atAxle),ease((y+1.90)/.35))
def leading(u):
 p=corner(.041+.789*u,1.18+.004*sin(pi*u))
 a=envelope(crown(0,0))
 return tuple(c+(b-d)*(1-u)**4 for b,c,d in zip(a,p,corner(.041,1.18)))
wingSide=[.411,.425,.46,.505,.54,.568,.59,.61,.625,.65,.68,.72,.76,.8,.84,.88,.92,.955,.983,1.015,1.045,1.075,1.10,1.105]
wingUpper=[1.117,1.134,1.15,1.16,1.173,1.18]
wingT=[0,.004,.026,.035,.04,.056,.12,.24,.43,.62,.79,.94,1]
def lipRise(t):return interp(t,[(0,.011),(.035,.014),(.04,.012),(.056,.003),(.2,0)])
def beadX(y,z,t):
 return min(1.0295,wingX(y,z)+lipRise(t)*(.54+.46*ease((y+2.07)/.31)))
def rolledFront(rows):
 # Keep the original control vertices from the arch apex back to the door.
 aft=[[envelope(p) for p in row[19:]] for row in rows]
 Y0=corner(boundary(1.105),1.105)[1]
 ys=[mix(Y0,aft[12][0][1],i/14) for i in range(1,15)]
 perimeter=[(corner(boundary(z),z)[1],z) for z in wingSide]+[(y,1.105) for y in ys]
 result=[]
 for j,t in enumerate(wingT):
  row=[]
  for i,(Y,Z) in enumerate(perimeter[:-1]):
   a=(.90*i/(len(wingSide)-1) if i<len(wingSide) else .90+(pi/2-.90)*(i-len(wingSide)+1)/14)
   y,z=arch(a,min(t,.056))
   w=max(0,(t-.056)/.944)
   y=mix(y,Y,w);z=mix(z,Z,w)
   row.append((s*beadX(y,z,t)-s*.003*ease((a-.29)/.055)*ease((.89-a)/.06)*ease((t-.005)/.015)*ease((.056-t)/.013),y,z))
  result.append(row+aft[j])
 for j,Z in enumerate(wingUpper):
  last=aft[13+j][0]
  Y=corner(boundary(Z),Z)[1]
  row=[]
  for i in range(14):
   y=mix(Y,last[1],i/14)
   z=mix(Z,last[2],i/14)
   w=ease((y+1.922)/.369)
   # Ease the shoulder ridge out of the upper fan before the arch apex.
   sectionX=[1.011,1.009,1.006,1.002,.992,.988][j]
   endX=mix(s*sectionX,last[0],ease((y+1.692)/.14))
   row.append((mix(s*wingX(min(y,-1.90),z),endX,w),y,z))
  result.append(row+aft[13+j])
 # Upper belt strips share the top of the radial fan.
 w=len(result[0])
 verts=[p for row in result[:13] for p in row]
 faces=[]
 for j in range(12):
  for i in range(w-1):
   a=j*w+i;faces.append([a,a+1,a+w+1,a+w])
 prev=list(range(12*w+len(wingSide)-1,13*w))
 for row in result[13:]:
  nxt=list(range(len(verts),len(verts)+len(row)))
  for i in range(len(row)-1):faces.append([prev[i],prev[i+1],nxt[i+1],nxt[i]])
  verts.extend(row);prev=nxt
 rim=list(range(w))+[i*w-1 for i in range(2,14)]+[13*w+j*len(prev)-1 for j in range(1,6)]+prev[::-1]+[13*w+j*len(prev) for j in range(4,-1,-1)]+list(range(12*w+len(wingSide)-1,12*w-1,-1))+[w*j for j in range(11,0,-1)]
 for d in [.0023,.0207]:
  nxt=list(range(len(verts),len(verts)+len(rim)))
  verts.extend((verts[i][0]-s*d,*verts[i][1:]) for i in rim)
  for i,a in enumerate(rim):faces.append([a,rim[i-1],nxt[i-1],nxt[i]])
  rim=nxt
 mesh('Front wing'+h,paint,verts,faces,sub=2,flip=s<0,fitted=True)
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
  def row(t):
   pts=[]
   for a in [0,.04]+[pi*i/24 for i in range(1,24)]+[pi-.04,pi]:
    y,z=arch(a,min(.056,t))
    u=a/pi
    if t>.056:
     q=(t-.056)/.944
     yt=mix(c-.403 if rear else c-.55,c+.64 if rear else c+.514,u)
     y=mix(y,yt,q)
     z=mix(z,1.178 if rear else 1.105,q)
    l,r=start(z)+.0026,end(z)-.0026
    if rear and y<c:y=max(l+.012,y)
    pts.append((y,z))
   y0,z0=pts[0];y1,z1=pts[-1]
   pts=[(mix(start(z0)+.0026,y0,u),z0) for u in [0,.025,.24,.48,.72,.92]]+pts+[(mix(y1,end(z1)-.0026,u),z1) for u in [.08,.26,.53,.76,.975,1]]
   return [(s*(skin(y,z)+interp(t,[(0,.011),(.035,.014),(.04,.012),(.056,.003),(.2,0)])),y,z) for y,z in pts]
  rows=[row(t) for t in [0,.004,.026,.035,.04,.056,.12,.24,.43,.62,.79,.94,1]]
  if rear:
   # Concentric quarter-panel strips. Each end of the fan now runs along
   # the lower edge, and the top uses the same horizontal belt loops as the door.
   def rearSkin(y,z):
    k=ease((y-1.85)/.23)*ease((.94-z)/.37)
    return mix(skin(y,z),1.007-.055*(y-1.85)**2-.054*(z-.62)**2,k)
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
   rows=[[qr(i,t) for i in range(49)] for t in [0,.004,.024,.035,.04,.045,.13,.24,.41,.58,.75,.9,.979,1]]
   grid('Arch surround'+h,paint,rows,ret=ret,flip=s<0,sub=2)
   rows=[rows[-1][12:37]]
  edgeRow=rows[-1]
  for t in ([.035,.117,.183,.222,.263,.34,.42,.64,.95,1] if rear else [.16,.39,.63,.84,.965,1]):
   row2=[]
   for i,(_,y,z) in enumerate(edgeRow):
    Z=mix(z,top(y) if rear else belt(y),t)
    u=i/(len(edgeRow)-1)
    Y=y+(start(Z)-start(z))*(1-u)**4+(end(Z)-end(z))*u**4
    row2.append((s*skin(Y,Z),Y,Z))
   rows.append(row2)
  if rear:grid(name,paint,rows,ret=ret,flip=s<0,sub=2)
  else:rolledFront(rows)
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
  sweep('Filler door seam',void,[(skin(2.17+.115*spow(cos(a),.49),1.023+.091*spow(sin(a),.49))+.002,2.17+.115*spow(cos(a),.49),1.023+.091*spow(sin(a),.49)) for a in circle(32)],.0028,True)
# Hood, wing crowns and cowl
def bonnet(u,t):
 x=u*(.683+.158*t)
 y=mix(-2.54+.137*u*u,-1.151+.16*u*u,t)
 # Keep the highlights on fixed longitudinal loops. Fade out before both shut lines.
 z=1.193+.175*t+.031*sin(pi*t)-.013*u*u
 z+=interp(abs(u),[(0,0),(.44,0),(.508,.003),(.54,.017),(.548,.021),(.56,.022),(.58,.021),(.72,.004),(.87,.002),(1,.003)])*(1-(1-t)**7)*(1-t**7)
 # Overhang at the two leading corners only.
 edge=ease((abs(u)-.75)/.24)*max(0,1-t/.09)**3
 return x,y-.010*edge,z+.002*edge+ease((abs(u)-.75)/.23)*(.006+.019*ease(t/.145))*(1-ease((t-.175)/.255))
ht=[0,.004,.014,.045,.09,.17,.295,.46,.63,.8,.92,.986,.996,1]
hu=sym([0,.15,.31,.44,.508,.54,.548,.56,.58,.64,.72,.87,.96,.994,1])
patch('Bonnet',paint,hu,ht,bonnet,ret=(0,0,-.033),sub=2)
patch('Bonnet reveal',piano,hu,support(3),lambda u,v:(.685*u,-2.537+.137*u*u+.004*v,1.148+.042*v-.013*u*u),ret=(0,.04,0))
for s,h in sides:
 def crown(u,t):
  x,y,z=bonnet(1,t)
  Y=mix(-2.139,-.945,t)
  Z=belt(Y)
  X=mix(x+.004,skin(Y,Z),u)
  yf=-2.403+.14*u+.067*u*u+.057*u**5
  return s*X,mix(y,Y,u)+(yf-mix(-2.403,-2.139,u))*(1-t)**4,mix(z,Z,u**3)+.006*sin(u*pi)*sin(t*pi)
 def fittedCrown(u,t):
  old=envelope(crown(u,t))
  start=envelope(crown(u,0))
  target=leading(u)
  k=1-ease(t/.47)
  x,y,z=[a+k*(b-c) for a,b,c in zip(old,target,start)]
  roll=u**6
  endY=corner(.83,1.18)[1]
  k2=1-ease((y+1.75)/.20)
  z=mix(z,mix(1.18,belt(-1.5535),(y-endY)/(-1.5535-endY)),roll*k2)
  w=ease((y+1.922)/.369)
  sideX=mix(s*wingX(min(y,-1.90),z),s*skin(-1.5535,belt(-1.5535)),w)
  return mix(x,sideX,roll*k2),y,z
 patch('Wing crown'+h,paint,support(10),ht,fittedCrown,ret=(0,0,-.025),flip=s<0,sub=2,fitted=True)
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
for s,h in sides:
 # Carry the inner cheek behind the grille edge.
 def face(q,z,d=0):
  if q>=0:return corner(q,z,d)
  x=.655+.702*q
  return s*x,-2.366+.27*q-d,z
 patch('Front mask'+h,paint,support(7),wingSide[7:]+wingUpper,lambda u,z:face(mix(-.201+.151*ease((z-.71)/.41),-.039,u),z),ret=(0,.04,0),flip=s<0,fitted=True,sub=2)
 # Aperture, reveals and lens all use the same (u,v) chart. The outside
 # edge sweeps rearward at the head. Two short flats break the inboard arc.
 lv=[0,.012,.034,.061,.106,.158,.20,.236,.266,.315,.4,.5,.6,.7,.79,.86,.91,.947,.976,.992,1]
 lu=support(14,.016)
 def aperture(u,v):
  inside=interp(v,[(0,.413),(.034,.372),(.158,.30),(.236,.279),(.315,.268),(.60,.285),(.79,.316),(.91,.345),(.976,.38),(1,.422)])
  outside=.524+.087*v+.059*v**6-.009*(1-v)**9
  q=mix(inside,outside,u)
  bottom=.626+.014*(1-u)**4+.002*u
  top=1.023+.056*spow(u,1.33)
  return q,mix(bottom,top,v)
 def lamp(u,v,d=0):
  return corner(*aperture(u,v),d)
 def mount(name,mat,U,V,fn,**kw):
  return patch(name+h,mat,U,V,fn,flip=s<0,fitted=True,**kw)
 # Four surrounding patches end at the actual opening. Retain a broad
 # uninterrupted return outboard, narrowing just above the reflector.
 def framePoint(u,v):
  if 0<=u<=1:return aperture(u,v)
  q,z=aperture(0 if u<0 else 1,v)
  return (mix(q,-.04,-u) if u<0 else mix(q,boundary(z),u-1)),z
 left=[-1+x for x in support(10)]
 right=[1+x for x in support(6)]
 span=left[:-1]+lu+right[1:]
 for name,cols in [('Inner cheek',left),('Corner return',right)]:
  mount(name,piano,cols,lv,lambda u,v:corner(*framePoint(u,v)),sub=2)
 def closeout(u,v,upper):
  q,z=framePoint(u,upper)
  Z=mix(z,1.18 if upper else .61,v)
  if u>1:q+=(boundary(Z)-boundary(z))*(u-1)
  return corner(q,Z)
 mount('Blade recess',piano,span,support(7),lambda u,v:closeout(u,v,1),sub=2)
 mount('Lamp sill',piano,span,support(4),lambda u,v:closeout(u,1-v,0),sub=2)
 outline=[(u,0) for u in lu[:-1]]+[(1,v) for v in lv[:-1]]+[(u,1) for u in lu[:0:-1]]+[(0,v) for v in lv[:0:-1]]
 def reveal(p,r):
  u,v=p;w,d=r
  return lamp(mix(u,.5,w),mix(v,.5,w*.41),d)
 mount('Lamp reveal',piano,outline,[(-.034,-.002),(-.024,.001),(-.009,.0025),(.009,.001),(.019,-.004),(.056,-.027),(.074,-.032)],reveal,wrap=True,sub=2)
 mount('Front light housing',void,lu,lv,lambda u,v:lamp(u,v,-.035),ret=(-s*.015,.022,0),sub=2)
 mount('Headlamp clear cover',clearcoat,lu,lv,lambda u,v:lamp(u,v,-.005+.0035*sin(pi*u)),sub=2)
 mount('Lamp foot',piano,support(12),[(.606,-.004),(.613,.012),(.621,.013),(.623,.01),(.625,-.006)],lambda u,p:corner(.34+.254*u,*p),sub=2)
 # Keep the guide's section constant while the opening varies in width.
 # Distances run inward from the outer edge in plan parameter units.
 def channel(a,v,d):
  q,z=aperture(1,v)
  inner,_=aperture(0,v)
  u=1-a/(q-inner)
  return lamp(u,v,d)
 def strip(label,mat,profile,start,end):
  mount(label,mat,profile,[mix(start,end,v) for v in lv],lambda p,v:channel(p[0],v,p[1]),sub=1)
 strip('Guide bed',metal,[(.136,-.029),(.125,-.019),(.104,-.018),(.034,-.018),(.018,-.02),(.013,-.03)],.036,.969)
 strip('Guide prism',clearcoat,[(.091,-.017),(.087,-.009),(.069,-.006),(.036,-.006),(.029,-.009),(.027,-.018)],.042,.977)
 strip('Guide outside edge',silver,[(.038,-.017),(.033,-.012),(.028,-.011),(.024,-.019)],.062,.956)
 strip('Daylight reflector',silver,[(.129,-.022),(.123,-.011),(.098,-.009),(.088,-.015)],.063,.947)
 strip('Daylight guide',day,[(.12,-.012),(.113,-.007),(.109,-.006),(.099,-.006),(.095,-.012)],.044,.961)
 strip('Flute glint',white,[(.049,-.016),(.045,-.009),(.036,-.008),(.031,-.016)],.078,.938)
 for i in range(58):
  v=.059+.0154*i
  mount('Guide flute',silver if i%3 else chrome,[.087,.08,.058,.039,.031],[(0,-.015),(.003,-.008),(.006,-.0085),(.009,-.016)],lambda a,p:channel(a,v+p[0]-.043*a,p[1]),sub=0)
 # Overlapping, partly shrouded ellipsoidal mirrors with small crescent
 # highlights. Deep centres are masked at both ends by the returned walls.
 for i,(v,r,a) in enumerate([(.143,.91,.158),(.224,1,.171),(.303,.98,.176),(.388,1.02,.175),(.474,1,.184),(.573,1.07,.181),(.669,1.14,.18),(.77,1.14,.186),(.858,1.1,.187)]):
  def optic(t,p):
   k,d=p
   return channel(a-.044*r*k*cos(t),v+.054*r*k*sin(t),d+.0025*cos(t))
  mount('Optic well %02d'%i,silver,circle(20),[(1,-.03),(.976,-.017),(.87,-.014),(.79,-.015),(.73,-.024),(.54,-.029),(.07,-.03)],optic,wrap=True,sub=0)
  mount('Projector %02d'%i,day if i>=6 else metal,circle(20),[(.8,-.03),(.61,-.025),(.45,-.021),(.19,-.018),(.002,-.018)],optic,wrap=True,sub=0)
  mount('Reflector crescent',white if i>=5 else silver,[mix(-1.2,1.45,u) for u in line(10)],[(.86,-.018),(.68,-.012),(.49,-.017)],optic,sub=0)
 def shutter(u,v):
  q,z=aperture(0,v)
  b=aperture(1,v)[0]-.182-.011*sin(pi*v)
  return corner(mix(q,max(q+.01,b),u),z+.002*u,-.008-.003*u)
 mount('Inner visor',piano,support(4),lv,shutter,ret=(-s*.01,.016,0))
 # Cross ribs have a short bright arris inside the lens and a dark
 # extension of diminishing height across the gloss moulding.
 for i in range(11):
  v=.115+i*.075
  q,z=aperture(0,v)
  def rib(u,p):
   f=ease(u)
   return corner(q-.146*(1-u),z+p[0]*f-.004*(1-u),p[1]*f-.001)
  mount('Intake rib',trim,support(7),[(-.006,-.004),(-.002,.006),(.001,.007),(.003,.004),(.005,-.003)],rib,sub=1)
  mount('Inner rib',metal,support(4),[(-.003,-.014),(.0005,-.0055),(.003,-.014)],lambda u,p:corner(q+.073*u,z+p[0],p[1]),sub=0)
 # The blade follows the plan curve past the top of the vertical lens.
 def blade(u,v,d=0):
  q=.011+.841*u
  taper=1-.972*u**12
  top=1.149+.016*u**3
  return corner(q,top-.042*taper*(1-v),.005+d)
 bu=support(28,.005)
 patch('Upper blade'+h,piano,bu,[(0,-.018),(0,-.002),(.045,.002),(.14,.003),(.79,.003),(.96,.002),(1,-.001),(1,-.016)],lambda u,r:blade(u,*r),flip=s<0,sub=2,fitted=True)
 for m,v,w in [(silver,.79,.07),(metal,.54,.044)]:
  patch('Blade ribbon'+h,m,bu,[(-1,.002),(0,.004),(1,.002)],lambda u,p:blade(u,v+w*p[0],p[1]),flip=s<0,fitted=True)
 patch('Blade undercut'+h,void,bu,[0,.08,.84,1],lambda u,v:corner(.011+.841*u,1.149+.016*u**3-(.042+.031*(1-v))*(1-.972*u**12),.001+.0026*v),flip=s<0,sub=2,fitted=True)
 # Diagonal cut from the blade tip to the forward arch return.
 def wingSeam(u):
  y=mix(-2.073,-1.816,u)
  z=1.087-.201*u
  return s*(wingX(y,z)+.0008),y,z
 sweep('Wing to apron seam'+h,void,[wingSeam(u) for u in support(16)],.0019,axis=(1,0,0),fitted=True)
 def heel(u,z):
  q=mix(.45,boundary(z),u)
  k=ease((.615-z)/.18)
  return corner(q,z,-(.045*(1-u)+.006)*k)
 patch('Corner heel'+h,paint,support(8),wingSide[:8],heel,ret=(-s*.02,0,0),flip=s<0,fitted=True,sub=2)
 # Break the ledge into a nearly horizontal land and angled lower face.
 def shelf(u,r):
  height,depth=r
  q=.105+.679*u
  z=interp(q,[(.105,.702),(.153,.694),(.295,.61),(.344,.605),(.58,.606),(.706,.597),(.784,.596)])
  k=ease((q-.105)/.12)*(1-.96*ease((q-.58)/.20))
  return corner(q,z+height,depth*k)
 mount('Corner landing',paint,[0,.014,.064,.08,.178,.268,.293,.347,.4,.48,.57,.65,.73,.82,.95,.986,1],[(.014,-.009),(.013,.001),(.007,.007),(.001,.010),(-.002,.011),(-.006,.010),(-.034,.003),(-.054,-.008)],shelf,ret=(-s*.019,.025,0),sub=2)
 mount('Blade header',paint,support(22),[(.002,-.005),(.005,.0005),(.014,.001),(.026,.001),(.034,-.003)],lambda u,p:corner(.039+.79*u,1.149+.016*u**3+p[0]*(1-.52*u**3),p[1]),sub=2)
 mount('Bonnet corner gap',void,support(12),[0,.2,.8,1],lambda u,v:corner(.013+.386*u,1.149+.004*v,.004),sub=1)
 # Apron and intake returns.
 def fascia(x,z,d):
  return s*x,fy(x)-d+.004*(1-ease(x/.35)),z
 def apron(u,row):
  a,b,z,Z,d,D=row
  x=mix(a,b,u)
  # Only the two rows reaching the lamp ledge are drawn in.
  w=ease((z-.535)/.09)
  return fascia(x,mix(z,Z,u),mix(d,D,u)+(.018-.009*w)*sin(pi*u)-.027*ease((x-.805)/.17)*w)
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
alloy=material('Diamond cut',(.212,.218,.277),.232,.81,.095)
shadow=material('Wheel pockets',(.024,.025,.036),.31,.53)
steel=material('Machined face',(.47,.483,.57),.174,.85,.31)
tireEdge=material('Sidewall moulding',.021,.379,.12)

for s,h in sides:
 for axle,y,track in [('Front',-ax,.8685),('Rear',ax,.865)]:
  n=' • '+axle+h
  origin=(s*track,y,.4188)
  def radial(a,r,d):return (s*(track+d),y+r*cos(a),.4188+r*sin(a))
  def turn(label,mat,prof,N=64,sub=1):
   patch(label+n,mat,circle(N),prof,lambda a,p:radial(a,*p),wrap=True,loop=True,origin=origin,flip=s<0,sub=sub)
  # Circumferential grooves, staggered lateral channels and radiused shoulders.
  tread=[(.31,-.118),(.32,-.133),(.356,-.1425),(.377,-.1425),(.4,-.134),(.415,-.115),(.4188,-.098)]
  for x in [-.071,-.024,.024,.071]:tread.extend([(.4188,x-.006),(.4188,x-.004),(.411,x-.003),(.411,x+.003),(.4188,x+.004),(.4188,x+.006)])
  tread.extend([(.4188,.097),(.416,.114),(.405,.129),(.395,.135),(.379,.1425),(.36,.1425),(.343,.14),(.337,.137),(.333,.139),(.327,.139),(.32,.135),(.311,.127),(.304,.112),(.302,-.101)])
  def treadPoint(q,p):
   a,depth=q
   r,d=p
   shift=.34*abs(d)-.05*abs(d)*sin(4*a)
   v=ease((r-.39)/.019)
   X,Y,Z=radial(a+shift*v,r-depth*v,d)
   return X,Y,max(0,Z-.0036*ease((.023-Z)/.023))
  steps=[((i+t)*2*pi/84,d) for i in range(84) for t,d in [(0,0),(.17,0),(.205,.0045),(.29,.0045),(.326,0),(.68,0)]]
  patch('Tyre'+n,rubber,steps,tread,treadPoint,wrap=True,loop=True,origin=origin,flip=s<0,sub=0)
  for r,d in [(.34,.139),(.35,.141),(.38,.142),(.387,.14),(.394,.1365)]:
   turn('Mould ridge',tireEdge,[(r-.0015,d-.001),(r-.0008,d+.0012),(r+.0009,d+.0016),(r+.0016,d-.0015)],96)
  # Raised short ribs grouped around the sidewall, without lettering.
  verts=[];faces=[]
  for i in range(216):
   if i%36 in range(12,25):continue
   a=i*pi/108
   j=len(verts)
   for r in [.361,.377]:
    for q,d in [(0,.142),(.004,.1437),(.01,.1437),(.015,.142)]:
     verts.append(radial(a+q+(r-.36)*.81,r,d))
   for k in range(3):faces.append([j+k,j+k+1,j+k+5,j+k+4])
  mesh('Mould ribs'+n,tireEdge,verts,faces,sub=0,origin=origin,flip=s>0)
  turn('Barrel',alloy,[(.293,-.119),(.307,-.119),(.316,-.11),(.318,.115),(.321,.124),(.321,.133),(.318,.135),(.31,.135),(.301,.131),(.296,.114),(.291,-.085)])
  turn('Rim lip',chrome,[(.312,.133),(.317,.133),(.317,.1355),(.312,.1355)])
  turn('Brake disc',shadow,[(.067,.022),(.22,.022),(.228,.025),(.228,.047),(.225,.05),(.069,.05)])
  turn('Rotor hat',trim,[(.005,.024),(.116,.034),(.119,.048),(.115,.059),(.005,.06)])
  patch('Caliper'+n,red,circle(16),[-.505,-.49,-.46,-.39,-.23,0,.23,.39,.46,.49,.505],lambda t,a:radial(a,.216+.037*spow(cos(t),.42)*min(1,(.515-abs(a))*19),.032+.045*spow(sin(t),.51)*min(1,(.515-abs(a))*19)),wrap=True,origin=origin,flip=s>0)
  turn('Hub',alloy,[(.001,.056),(.092,.06),(.094,.096),(.083,.12),(.053,.117),(.041,.122),(.001,.122)])
  turn('Centre cap',metal,[(.0001,.121),(.041,.12),(.041,.128),(.037,.13),(.0001,.13)],48)
  turn('Cap rim',chrome,[(.039,.123),(.043,.122),(.043,.13),(.039,.13)],48)
  turn('Rotor edge',metal,[(.211,.049),(.216,.052),(.223,.052),(.226,.047)])
  turn('Barrel shadow',shadow,[(.229,-.112),(.29,-.113),(.297,-.106),(.289,-.097),(.229,-.1)])
  for i in range(6):
   a=pi*i/3+.267
   def bolt(q,profile):
    r,d=profile
    X,Y,Z=radial(a,.069,d)
    return X,Y+r*cos(q+a),Z+r*sin(q+a)
   patch('Lug well'+n,piano,circle(24),[(.02,.112),(.019,.125),(.018,.126),(.014,.126),(.012,.12),(.001,.118)],bolt,wrap=True,origin=origin,flip=s<0)
   nut=patch('Hex lug'+n,steel,circle(6),[(.012,.12),(.0124,.13),(.0107,.133),(.009,.133),(.001,.133)],bolt,wrap=True,sub=0,origin=origin,flip=s<0)
   nut.data.polygons.foreach_set('use_smooth',[False]*len(nut.data.polygons))
  # Flat milled faces flanked by narrow chamfers. Straight tapered openings
  # alternate with pairs of bevelled rim shoulders.
  for i in range(12):
   sign=1 if i%2 else -1
   a=pi*(i+.5)/6+.267
   def spoke(p,row):
    w,d=p
    r,width,height,offset=row
    b=sign*(offset+w*width)
    return s*(track+height+d),y+r*cos(a)-b*sin(a),.4188+r*sin(a)+b*cos(a)
   prof=[(-1,-.039),(-1,-.005),(-.96,0),(-.87,.003),(-.78,.003),(-.69,0),(-.57,.001),(.16,.014),(.23,.014),(.81,.003),(.9,.003),(1,-.002),(1,-.036),(.8,-.04),(-.82,-.04)]
   radii=[(.075,.012,.116,0),(.093,.017,.118,.001),(.239,.036,.126,.008),(.275,.046,.124,.011),(.292,.054,.122,.01),(.308,.065,.12,.008),(.317,.067,.118,.007)]
   blade=patch('Spoke %02d'%(i+1)+n,alloy,prof,radii,spoke,wrap=True,origin=origin,flip=s*sign>0,sub=0)
   for m in [steel,shadow,metal]:blade.data.materials.append(m)
   for face in blade.data.polygons:
    j=face.index%len(prof)
    face.use_smooth=False
    face.material_index=1 if j in (2,7,9) else 2 if j in (0,4,11,12,13,14) else 3 if j in (1,5,8) else 0
  turn('Bead ridge',rubber,[(.329,.137),(.334,.138),(.335,.143),(.33,.143)])
  turn('Inner rim step',trim,[(.294,.112),(.303,.114),(.31,.131),(.306,.133),(.3,.127)])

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
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.174,.208,1)
group('07   /   Softboxes')
def box(name,loc,aim,w,h,power):
 data=bpy.data.lights.new(name,'AREA');obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
 obj.location=loc;obj.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power
box('Ceiling',(0,0,5),(0,0,0),3.4,5.2,230)
for sign in (-1,1):
 box('Long side',(4*sign,0,3.4),(0,0,1.2),6,1.14,142)
 box('End strip',(0,sign*5,3.1),(0,0,1),4.6,.35,99)
 box('Upright',(4.6*sign,-3.2*sign,1.2),(0,0,.8),.65,2.5,42)
 box('Sill strip',(3.7*sign,0,.42),(0,0,.6),5.6,.22,17)
 box('Lower bounce',(sign*2.1,sign*4.6,-1.9),(0,0,.58),5,1.7,98)
 box('Vertical card',(sign*4.3,1.6,1.4),(0,0,1),.12,3,13)
if __name__=='__main__':
 with (D/'topology.csv').open('w',encoding='utf-8-sig',newline='') as out:
  writer=csv.writer(out);writer.writerow(['object','quads','triangles','ngons'])
  for obj in S.objects:
   if obj.type!='MESH':continue
   sizes=[len(f.vertices) for f in obj.data.polygons]
   writer.writerow([obj.name,sizes.count(4),sizes.count(3),sum(k>4 for k in sizes)])
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'body.blend'))
