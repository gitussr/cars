"""Turbobreak | exterior master. Blender 4.5, factory scene. See report for CLI."""
import bpy,sys,json,math,os,csv,time
from math import sin,cos,pi,sqrt,atan2,exp
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
iteration=int(args[0]) if args else 4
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
paint=material('Obsidian • clearcoat',(.014,.014,.021),.19,.53)
paint.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.34
glass=material('Smoke • privacy',(.013,.022,.032),.115,.38)
wind=material('Smoke • front',(.033,.054,.072),.14,.28)
piano=material('Piano black',.006,.155,.3)
void=material('Absorber',.002,.82)
rubber=material('Tread',.013,.53)
trim=material('Satin black',.022,.31,.45)
metal=material('Gunmetal',(.11,.116,.14),.245,.8)
chrome=material('Brightwork',.47,.17,.89)
red=material('Brake lacquer',(.51,.004,.014),.25,.35)
stop=material('Garnet',(.58,.002,.021),.18,.28,.86)
white=material('Ice',(.72,.85,1),.18,.1,2.1)
amber=material('Marker',(.96,.22,.008),.24,.24,.45)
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
def mesh(name,mat,verts,faces,sub=1,flip=False,origin=(0,0,0)):
 m=bpy.data.meshes.new(name)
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
section=[(.30,.951),(.39,.975),(.425,.99),(.455,1),(.468,1.002),(.475,.993),(.492,.993),(.53,1.003),(.551,1.008),(.585,1.009),(.78,1.014),(.99,1.015),(1.145,1.01),(1.213,1.004),(1.224,1.003),(1.236,.997),(1.25,.991),(1.32,.97),(1.39,.934)]
def skin(y,z):return interp(z,section)-.063*max(0,abs(y)-1.85)**2-.36*max(0,abs(y)-2.27)**2
def belt(y):return 1.339+.009*y-.092*max(0,-y-.88)-.07*max(0,-y-1.55)
def jamb(z):return interp(z,[(.35,-.916),(.52,-.929),(1,-.965),(1.22,-.978),(1.35,-.94)])
def join(z):return .214-.023*(z-.47)+.012*sin((z-.45)*3)
def backdoor(z):return interp(z,[(.35,1.006),(.54,1.02),(.76,1.068),(.845,1.121),(.95,1.205),(1.14,1.31),(1.235,1.325),(1.39,1.308)])
def top(y):return 1.335+.012*y+.006*cos(1.6*y)
for s,h in sides:
 ret=(-s*.023,0,0)
 for label,lo,hi in [('Front door',jamb,join),('Rear door',join,backdoor)]:
  def door(u,z):
   y=mix(lo(z)+.0026,hi(z)-.0026,u)
   if z>1.30:z=top(y)-(1.35-z)
   return s*skin(y,z),y,z
  patch(label+h,paint,support(9,.005),[.39,.395,.425,.455,.468,.475,.492,.53,.551,.585,.76,.845,.95,1.06,1.145,1.213,1.224,1.236,1.25,1.30,1.344,1.35],door,ret=ret,flip=s<0,sub=2)
 for y in [-.055,1.025]:
  z=1.134+.017*y
  pod('Handle cup'+h,piano,(s*(skin(y,z)+.001),y,z),(.007,.102,.037),.68)
  pod('Door pull'+h,paint,(s*1.035,y,z+.006),(.022,.114,.022),.45)
  sweep('Pull highlight'+h,metal,[(s*1.057,y+t*.095,z+.018) for t in [-1,-.8,.7,1]],.0025)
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
     z=mix(z,1.22 if rear else 1.105,q)
    l,r=start(z)+.0026,end(z)-.0026
    if rear and y<c:y=max(l+.012,y)
    pts.append((y,z))
   y0,z0=pts[0];y1,z1=pts[-1]
   pts=[(mix(start(z0)+.0026,y0,u),z0) for u in [0,.025,.24,.48,.72,.92]]+pts+[(mix(y1,end(z1)-.0026,u),z1) for u in [.08,.26,.53,.76,.975,1]]
   return [(s*(skin(y,z)+interp(t,[(0,.011),(.035,.014),(.04,.012),(.056,.003),(.2,0)])),y,z) for y,z in pts]
  rows=[row(t) for t in [0,.004,.026,.035,.04,.056,.12,.24,.43,.62,.79,.94,1]]
  for t in ([.03,.13,.28,.62,.95,1] if rear else [.16,.39,.63,.84,.965,1]):
   row2=[]
   for i,(_,y,z) in enumerate(rows[12]):
    Z=mix(z,top(y) if rear else belt(y),t)
    u=i/(len(rows[12])-1)
    Y=y+(start(Z)-start(z))*(1-u)**4+(end(Z)-end(z))*u**4
    row2.append((s*skin(Y,Z),Y,Z))
   rows.append(row2)
  grid(name,paint,rows,ret=ret,flip=s<0,sub=2)
  patch('Wheelhouse • '+name,void,[.68,.91,.97,.996],[pi*u for u in line(28)],lambda x,a:(s*x,*arch(a,-.005)),flip=s<0)
  patch('Rolled arch • '+name,trim,[.958,.982,1.003,1.014],[pi*u for u in line(32)],lambda x,a:(s*x,*arch(a,-.001)),flip=s<0)
  if not rear:
   sweep('Amber side marker'+h,amber,[(s*1.029,*arch(a,.025)) for a in [.16,.175,.29,.42,.56,.575]],.012)
 pod('Sill'+h,paint,(s*.935,.004,.378),(.067,1.057,.055),.2)
 pod('Running step'+h,trim,(s*.924,.004,.311),(.105,1.06,.032),.24)
 sweep('Step edge'+h,metal,[(s*1.024,y,.309) for y in [-1.01,-.97,.965,1.017]],.005)
 sweep('Rocker moulding'+h,piano,[(s*1.003,y,.457+.011*y) for y in [-.92,-.86,.4,.95,1.014]],.014)
pod('Undertray',void,(0,.08,.371),(.792,2.386,.091),.26)
pod('Floor',void,(0,.08,.71),(.609,2.31,.344),.25)

# door cuts are backed by recessed strips
for s,h in sides:
 for i,fn in enumerate([jamb,join,backdoor]):
  patch('Jamb liner '+str(i)+h,void,[-.028,.028],[.38,.43,.49,.58,.76,.845,.95,1.14,1.22,1.26,1.34],lambda u,z:(s*(skin(fn(z),z)-.012),fn(z)+u,z),flip=s<0)
 if s==1:
  sweep('Filler door seam',void,[(skin(2.17,1.023+.091*spow(sin(a),.49))+.001,2.17+.115*spow(cos(a),.49),1.023+.091*spow(sin(a),.49)) for a in circle(32)],.0028,True)
# Hood, wing crowns and cowl
def hood(x,t):
 a=abs(x)
 y=mix(-2.528+.146*(a/.69)**2,-1.151+.16*(a/.835)**2,t)
 z=1.198+.157*t+.033*sin(pi*t)-.013*(a/.8)**2
 z+=interp(a,[(0,0),(.303,0),(.357,.004),(.389,.022),(.406,.025),(.44,.024),(.52,.01),(.64,.006),(.8,.019)])
 return x,y,z
def bonnet(u,t):return hood(u*(.683+.158*t),t)
ht=[0,.005,.018,.055,.14,.295,.46,.63,.8,.92,.986,.996,1]
patch('Bonnet',paint,sym([0,.15,.32,.43,.5,.525,.547,.575,.637,.755,.88,.964,.994,1]),ht,bonnet,ret=(0,0,-.036),sub=2)
for s,h in sides:
 def crown(u,t):
  x,y,z=bonnet(1,t)
  Y=mix(-2.102,-.945,t)
  Z=belt(Y)
  return s*mix(x+.004,skin(Y,Z),u),mix(y,Y,u),mix(z,Z,u**2)+.02*sin(u*pi)
 patch('Wing crown'+h,paint,support(7),ht,crown,ret=(0,0,-.025),flip=s<0,sub=2)
patch('Cowl',trim,sym(support(6)),support(3),lambda u,v:(u*.88,-1.16+.168*u*u+v*.114,1.346+.036*v-.005*u*u),ret=(0,0,-.04))
group('02   /   Greenhouse')
def shield(u,t):
 return u*(.843-.131*t),-1.099+.668*t+(.113-.014*t)*u*u-.031*sin(pi*t),1.372+.45*t-.008*u*u+.017*sin(pi*t)
def hatchglass(u,t):return u*(.842-.061*t),2.682-.245*t-.064*u*u+.014*sin(t*pi),1.362+.415*t+.006*u*u
def window(name,fn,mat,ret,flip=False):
 patch(name,mat,sym(support(7,.007)),support(7,.011),fn,ret=ret,flip=flip,sub=2)
 edge=[fn(u,0) for u in sym(support(9,.046))[:-1]]+[fn(1,v) for v in support(5,.05)[:-1]]+[fn(-u,1) for u in sym(support(9,.046))[:-1]]+[fn(-1,1-v) for v in support(5,.05)[:-1]]
 sweep(name+' • channel',piano,edge,.0135,True,(0,1,0) if ret[1] else (1,0,0))
window('Windscreen',shield,wind,(0,.022,-.019))
window('Rear glass',hatchglass,glass,(0,-.026,0),True)
for s,h in sides:
 sweep('Wiper'+h,trim,[shield(s*t,.064-.015*t) for t in [.012,.074,.35,.69,.864]],.009,axis=(0,1,0))
 def side(y,t):
  return (s*(.949-.129*t+.012*sin(t*pi)-.004*(y-.6)**2),y,mix(top(y)+.005,1.815-.008*(y-.5)**2,t))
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
 return .828*u,mix(-.438+.127*u*u,2.378-.041*u*u,t),1.912-.045*(t-.43)**2-.029*u*u-.071*abs(u)**16-.052*(1-t)**13-.028*t**13
patch('Roof',paint,sym([0,.21,.42,.63,.78,.872,.93,.967,.991,1]),support(15,.005),roof,ret=(0,0,-.036),sub=2)
for s,h in sides:
 sweep('Drip rail'+h,piano,[roof(.96*s,t) for t in support(15)],.012,False,(0,0,1))
 patch('Roof rail'+h,trim,circle(16),support(16,.004),lambda a,t:(s*(.614+.039*spow(cos(a),.55)),-.246+2.438*t,1.914+.024*spow(sin(a),.5)-.061*((1-t)**14+t**14)),wrap=True,flip=s>0)
 patch('Roof cant'+h,paint,support(15,.005),[0,.1,.6,1],lambda t,v:(s*(.815+.009*sin(v*pi)),mix(-.301,2.394,t),1.768+.068*v-.01*t*t),ret=(-s*.024,0,0),flip=s<0)
patch('Spoiler',paint,sym(support(9)),[0,.022,.14,.46,.82,.979,1],lambda u,t:(u*(.813-.022*t),2.288+.228*t-.052*u*u,1.851-.039*u*u-.023*t+.018*sin(pi*t)),ret=(0,0,-.056),sub=2)
pod('Spoiler undercut',piano,(0,2.393,1.782),(.794,.119,.046),.31)
sweep('High stop',stop,[(u,2.514,1.8) for u in [-.214,-.198,.198,.214]],.009,axis=(0,1,0))
for s,h in sides:
 sweep('Mirror stalk'+h,paint,[(s*x,y,z) for x,y,z in [(.905,-.828,1.332),(.945,-.837,1.328),(1.009,-.83,1.364),(1.021,-.827,1.398)]],.034,axis=(0,1,0))
 pod('Mirror housing'+h,paint,(s*1.077,-.834,1.427),(.113,.089,.087),.52,lambda x,y,z:(x,y+.29*x*s,z+.083*x*s))
 pod('Mirror glass'+h,metal,(s*1.08,-.752,1.427),(.097,.012,.068),.48,lambda x,y,z:(x,y+2.15*x*s,z+.083*x*s))
 sweep('Mirror break'+h,piano,[(s*(1.077+.114*spow(cos(a),.52)),-.834+.090*spow(sin(a),.52)+.026*spow(cos(a),.52),1.392) for a in circle(24)],.005,True,(0,0,1))

group('03   /   Nose')
# bumper cross-sections turn down both flanks
across=sym([0,.146,.32,.43,.485,.504,.557,.582,.62,.692,.76,.805,.848,.905,.945,.977,.997,1.011,1.017,1.019])
def fy(x):return -2.557+.30*x*x+.169*abs(x)**12
def ry(x):return 2.78-.111*x*x-.456*abs(x)**16
def band(name,mat,profile,rear=False):
 def sectionpt(u,profile):
  z,dx,dy,step=profile
  x=u*(1+dx)
  y=(ry if rear else fy)(u)
  return x,y+dy,z+step*interp(abs(u),[(0,0),(.485,0),(.58,1),(.91,1),(1.02,.4)])
 grid(name,mat,[[sectionpt(x,p) for x in across] for p in profile],ret=(0,-.055 if rear else .066,0),flip=rear,sub=2)
band('Front bumper',paint,[(.32,-.012,.038,0),(.332,-.01,.028,0),(.41,-.008,.01,0),(.487,-.004,.008,0),(.545,0,.013,0),(.567,0,.015,0),(.576,0,.002,0),(.602,.006,0,0),(.618,.006,-.004,0),(.635,.005,0,0),(.66,0,.019,0),(.684,-.002,.021,0),(.712,-.003,.022,0),(.72,-.003,.023,0)])
band('Front splitter',piano,[(.277,-.022,-.012,-.022),(.28,-.019,-.022,-.022),(.304,-.009,-.038,-.024),(.316,-.008,-.038,-.027),(.338,-.006,-.015,-.025),(.359,-.006,.002,-.018),(.361,-.006,.014,-.018)])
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
# bridge between blade, grille and lamp recess
for s,h in sides:
 def cheek(u,t):
  x=mix(.478+.171*t,1.017-.028*t,u)
  return s*x,gy(x)+.024+.182*u**10-.032*sin(pi*t),.65+.509*t+.029*u*t
 patch('Front mask'+h,paint,support(10),support(8),cheek,ret=(0,.05,0),flip=s<0,sub=2)
 def blade(u,v):
  x=.66+.333*u
  return s*x,-2.396+.153*u+.22*u**5-.01*v,1.104+.043*v+.017*u+.012*u**4
 patch('Upper blade'+h,piano,support(9),support(3),blade,ret=(0,.042,0),flip=s<0)
 sweep('Blade ribbon'+h,metal,[blade(u,.74) for u in support(12)],.006,axis=(0,1,0))
 def lamp(u,v,offset=0):
  x=mix(.831-.033*sin(pi*v)-.018*v,.987-.009*v,u)
  return s*x,-2.34+.086*u+.071*v+.046*u**5-offset,.59+.42*v+.067*u*v+.013*u
 patch('Front light housing'+h,piano,support(6,.03),support(9,.016),lamp,ret=(0,.082,0),flip=s<0,sub=2)
 for u,mat,r in [(.814,metal,.026),(.812,white,.015),(.973,trim,.009)]:
  sweep('DRL'+h,mat,[lamp(u,t,.029 if mat==white else .013) for t in support(13)],r,axis=(0,1,0))
 for i in range(9):
  v=.107+.096*i
  pod('Optic %02d'%i+h,metal,lamp(.548,v,.016),(.019,.018,.02),.85,sub=0)
  pod('Lens %02d'%i+h,white,lamp(.548,v,.033),(.009,.006,.011),.84,sub=0)
 for i in range(8):
  sweep('Intake rib'+h,trim,[lamp(u,.108+.107*i,.008) for u in [.04,.14,.27,.34]],.004,axis=(0,1,0),sub=0)
 def pocket(u,v):
  x=mix(.496+.051*v,.798-.101*v,u)
  return s*x,fy(x)-.046,.358+.176*v
 patch('Corner pocket'+h,void,support(5),support(4),pocket,ret=(0,.035,0),flip=s<0)
 sweep('Corner bezel'+h,piano,[pocket(u,0) for u in support(5)[:-1]]+[pocket(1,v) for v in support(3)[:-1]]+[pocket(1-u,1) for u in support(5)[:-1]]+[pocket(0,1-v) for v in support(3)[:-1]],.016,True,(0,1,0))
 for i in range(5):
  sweep('Slat'+h,trim,[pocket(u,.124+i*.17) for u in support(3)],.009,axis=(0,1,0))
 patch('Duct vane'+h,trim,support(3),support(3),lambda u,v:(s*(.507+.073*u+.039*v),fy(.507+.073*u+.039*v)-.065,.371+.145*v),ret=(0,.02,0),flip=s<0)
patch('Lower intake',void,sym(support(7)),support(3),lambda u,v:(u*(.521+.045*v),fy(u*(.521+.045*v))-.014,.352+.189*v),ret=(0,.022,0))
lattice('Lower grille',trim,8,.048,.37,.022,lambda i:.514+i*.005,lambda x:fy(x)-.024)
patch('Front blank',trim,sym(support(3)),support(3),lambda u,v:(u*(.15-.023*v),-2.594+.006*u*u,.354+.098*v),ret=(0,.023,0))

group('04   /   Tail')
def lift(u,row):
 z,k,off=row
 x=u*(.853+.006*sin(z*4))
 if abs(u)<=.64:x*=1-.233*max(0,min(1,(z-.919)/.296))
 return x,2.72-.064*x*x-.049*k*interp(abs(u),[(0,1),(.565,1),(.58,.97),(.631,.05),(.64,0)])+off,z-.008*x*x
patch('Liftgate',paint,sym([0,.15,.35,.5,.559,.565,.58,.631,.64,.73,.86,.96,.993,1]),[(.768,0,-.04),(.782,0,-.014),(.8,0,-.003),(.87,0,0),(.91,0,0),(.918,.02,0),(.928,.44,0),(.946,.99,0),(.956,1,0),(1.17,1,0),(1.181,1,0),(1.195,.05,.008),(1.203,0,.009),(1.215,0,.006),(1.249,0,0),(1.316,0,-.016),(1.347,0,-.023),(1.362,0,-.026)],lift,ret=(0,-.052,0),flip=True,sub=2)
pod('Plate backing',trim,(0,2.677,1.066),(.171,.011,.093),.2)
band('Rear bumper',paint,[(.386,-.012,-.074,0),(.396,-.011,-.07,0),(.45,-.008,-.045,0),(.497,-.006,-.032,0),(.507,-.006,-.028,0),(.516,-.004,-.013,0),(.56,0,0,0),(.653,.005,.035,0),(.698,.005,.035,0),(.72,.005,.03,0),(.742,0,.01,0),(.754,-.001,-.012,0),(.771,-.004,-.085,0),(.79,-.011,-.13,0)],True)
band('Rear diffuser',trim,[(.292,-.07,-.13,.006),(.297,-.066,-.103,.006),(.319,-.046,-.078,0),(.376,-.031,-.049,0),(.416,-.017,-.035,0),(.433,-.012,-.032,0)],True)
for i in range(4):
 sweep('Load sill rib',trim,[(x,2.71+.017*i-.094*x*x,.763-.003*i) for x in sym([0,.3,.54,.72,.84,.88])],.008,axis=(0,0,1))
for s,h in sides:
 def lamp2(u,row,d=0):
  z,y,x,b,w=row
  return s*(x+w*(u+.16*sin(pi*u))),y-b*u**2+.012*sin(pi*u)+d,z
 tail=[(.79,2.669,.854,.15,.132),(.804,2.677,.854,.15,.14),(.848,2.682,.854,.15,.145),(1.206,2.673,.85,.148,.145),(1.226,2.67,.85,.143,.144),(1.255,2.669,.85,.128,.134),(1.324,2.651,.842,.108,.113),(1.36,2.64,.838,.093,.102),(1.388,2.626,.833,.085,.097),(1.755,2.394,.779,.04,.064),(1.789,2.375,.774,.037,.058)]
 patch('Rear light housing'+h,piano,support(8),tail,lamp2,ret=(0,-.087,0),flip=s>0,sub=2)
 for u,r,rows2 in [(.184,.011,tail),(.412,.013,tail[:7]),(.936,.009,tail[1:6])]:
  sweep('Stop guide'+h,stop,[lamp2(u,p,.008) for p in rows2],r,axis=(0,1,0))
 patch('Tail return'+h,paint,support(8),support(6),lambda u,t:(s*(.843+.152*sin(pi*u/2)),2.635-.184*u*u-.036*t,.733+.632*t),ret=(0,-.04,0),flip=s>0)
 patch('Bumper side'+h,paint,support(8),support(6),lambda u,t:(s*(.993-.062*u**5+.008*sin(t*pi)),2.018+.632*u,.353+.448*t+.042*u),ret=(-s*.04,0,0),flip=s<0)
 sweep('Reflector'+h,stop,[(s*x,ry(x)-.002,.514) for x in [.54,.565,.74,.845,.89]],.012,axis=(0,1,0))
 for i,x in enumerate([.563,.748]):
  def exhaust(a,r):
   d,f=r
   return s*(x+f*(.083*spow(cos(a),.49)+.012*sin(a))),2.681-.121*(x-.56)+d,.357+.062*f*spow(sin(a),.49)
  patch('Tailpipe '+str(i)+h,metal,circle(24),[(-.07,1),(.04,1),(.055,1),(.056,.981),(.056,.886),(.048,.871),(-.05,.845)],exhaust,wrap=True,flip=s<0)
  pod('Outlet depth'+h,void,(s*x,2.712-.121*(x-.56),.357),(.069,.012,.051),.44)
 for x in [.22,.311,.421]:pod('Strake'+h,trim,(s*x,2.632,.341),(.014,.111,.062),.32,lambda x,y,z:(x,y+.21*z,z))
group('05   /   Rolling stock')
for s,h in sides:
 for axle,y,track in [('Front',-ax,.8685),('Rear',ax,.865)]:
  n=' • '+axle+h
  origin=(s*track,y,.4188)
  def radial(a,r,d):return (s*(track+d),y+r*cos(a),.4188+r*sin(a))
  def turn(label,mat,prof,N=64,sub=1):
   patch(label+n,mat,circle(N),prof,lambda a,p:radial(a,*p),wrap=True,loop=True,origin=origin,flip=s<0,sub=sub)
  tread=[(.31,-.118),(.32,-.133),(.356,-.1425),(.377,-.1425),(.4,-.134),(.415,-.115),(.4188,-.098)]
  for x in [-.071,-.024,.024,.071]:tread.extend([(.4188,x-.006),(.4188,x-.004),(.411,x-.003),(.411,x+.003),(.4188,x+.004),(.4188,x+.006)])
  turn('Tyre',rubber,tread+[(.4188,.097),(.416,.114),(.405,.129),(.395,.135),(.379,.1425),(.36,.1425),(.343,.14),(.337,.137),(.333,.139),(.327,.139),(.32,.135),(.311,.127),(.304,.112),(.302,-.101)],96)
  turn('Barrel',metal,[(.293,-.119),(.307,-.119),(.316,-.11),(.318,.115),(.321,.124),(.321,.133),(.318,.135),(.31,.135),(.301,.131),(.296,.114),(.291,-.085)])
  turn('Rim lip',chrome,[(.312,.133),(.317,.133),(.317,.1355),(.312,.1355)])
  turn('Brake disc',metal,[(.067,.022),(.22,.022),(.228,.025),(.228,.047),(.225,.05),(.069,.05)])
  turn('Rotor hat',trim,[(.005,.024),(.116,.034),(.119,.048),(.115,.059),(.005,.06)])
  patch('Caliper'+n,red,circle(16),[-.505,-.49,-.46,-.39,-.23,0,.23,.39,.46,.49,.505],lambda t,a:radial(a,.216+.037*spow(cos(t),.42)*min(1,(.515-abs(a))*19),.032+.045*spow(sin(t),.51)*min(1,(.515-abs(a))*19)),wrap=True,origin=origin,flip=s>0)
  turn('Hub',metal,[(.001,.056),(.092,.06),(.094,.096),(.083,.12),(.053,.117),(.041,.122),(.001,.122)])
  turn('Centre cap',trim,[(.0001,.121),(.041,.12),(.041,.128),(.037,.13),(.0001,.13)],48)
  turn('Cap rim',chrome,[(.039,.123),(.043,.122),(.043,.13),(.039,.13)],48)
  for i in range(6):
   a=pi*i/3+.18
   pod('Lug seat'+n,piano,radial(a,.062,.118),(.008,.017,.017),.93,sub=0)
   pod('Lug'+n,chrome,radial(a,.062,.125),(.011,.010,.010),.74,sub=0)
  for i in range(12):
   def spoke(p,t):
    w,d=p
    r=.072+.236*t
    a=pi*(i+.5)/6+.092*t+.078+w*mix(.151,.109,t)
    return radial(a,r,.111+.019*sin(t*pi)+.006*t+d)
   patch('Spoke %02d'%(i+1)+n,metal,[(-1,-.026),(-1,-.003),(-.91,.002),(-.71,.003),(-.48,.001),(-.29,.001),(.19,.012),(.31,.012),(.78,.005),(.96,.001),(1,-.005),(1,-.024),(.84,-.029),(-.84,-.029)],[0,.035,.13,.31,.62,.86,.97,1],spoke,wrap=True,origin=origin,flip=s<0)

