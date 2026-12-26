from pathlib import Path
import sys,json,math,re
import numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
boxes={
'side_left':[(82,320,487,667),(810,102,1110,295),(1328,110,1628,360),(1800,84,2150,295)],
'top':[(110,188,594,342),(570,420,930,730),(1140,59,1460,243),(1630,40,1905,292)],
'front':[(83,454,462,735),(411,248,935,428),(92,706,524,939),(928,40,1316,340)],
'rear':[(133,378,485,760),(260,658,778,926),(899,105,1371,446),(342,80,730,332)],
'front34':[(8,402,438,816),(501,246,908,463),(1175,102,1586,399),(1390,381,1758,675)],
'rear34':[(30,147,473,361),(15,422,536,780),(656,320,1048,622),(937,122,1346,440)]}
def crops(im,p):
 for i,b in enumerate(boxes[v]):
  cut=im.crop(b)
  cut.resize(tuple(2*k for k in cut.size),Image.Resampling.BICUBIC).save(D/(p+str(i+1)+'.png'))
v=sys.argv[1]
im=Image.open(D.parent/'ref'/(v+'.png')).convert('L')
if 'map' in sys.argv:
 W,H=im.size
 grid=im.convert('RGB');pen=ImageDraw.Draw(grid)
 for x in range(0,W,25):
  for y in range(0,H,25):
   if x%100==0 and y%100==0:
    pen.text((x,y),str(x)+','+str(y),fill='blue',stroke_width=1,stroke_fill='white')
   pen.line((x-2,y,x+2,y),fill='red',width=1);pen.line((x,y-2,x,y+2),fill='red',width=1)
 grid.save(D/'map.png')
 sys.exit()
if 'look' in sys.argv:
 crops(im,'inspect')
 sys.exit()

A=np.asarray(im)
H,W=A.shape
curves={};err={};fits={}
def unit(x):
 return x/np.maximum(1e-7,np.linalg.norm(x,axis=-1,keepdims=True))
def interp(p):
 if len(p)<2:return p
 ds=np.linalg.norm(np.diff(p,axis=0),axis=1)
 s=np.r_[0,np.cumsum(ds)]
 m=np.gradient(p,s,axis=0)
 result=[]
 for i,L in enumerate(ds):
  t=np.arange(0,L,1.8)[:,None]/L
  vec=(p[i+1]-p[i])/L
  def tangent(j):
   a=m[j]
   weight=min(1,2.5*min(ds[max(0,j-1):j+1])/L)*max(0,a@vec)**2
   return vec+weight*(a-vec)*min(1,14/(L*np.linalg.norm(a-vec)+1e-6))
  result.extend(p[i]+(p[i+1]-p[i])*t*t*(3-2*t)+L*t*(1-t)*(tangent(i)*(1-t)-tangent(i+1)*t))
 return np.vstack([result,p[-1]])
def sample(p):
 x,y=np.moveaxis(p,-1,0)
 i=x.astype(int);j=y.astype(int)
 a=x-i;b=y-j
 return (1-b)*((1-a)*A[j,i]+a*A[j,i+1])+b*((1-a)*A[j+1,i]+a*A[j+1,i+1])
def snap(p,bound=3,outer=False):
 t=unit(np.gradient(p,axis=0));n=t[:,::-1]*[-1,1]
 r=np.arange(-bound,bound+.01,.5)
 pos=p[:,None,:]+n[:,None,:]*r[None,:,None]
 L=sample(pos)
 def along(q):
  return .4*sample(q)+.3*(sample(q+t[:,None]*1.65)+sample(q-t[:,None]*1.65))
 mid=along(pos)
 out=along(pos-n[:,None]*2)
 inside=along(pos+n[:,None]*2)
 score= .4*L+.6*mid+(2 if bound>4 else 5)*r**2
 if outer:score+=.85*(mid-out)
 else:score+=.24*(2*mid-out-inside)
 score=(score*2+np.roll(score,1,0)+np.roll(score,-1,0))/4
 d=r[score.argmin(1)]
 d=np.convolve(np.pad(d,2,mode='edge'),[.08,.22,.4,.22,.08],mode='valid')
 if len(d)>18:
  smooth=np.convolve(np.pad(d,4,mode='edge'),np.array([1,2,3,4,5,4,3,2,1])/25,mode='valid')
  d=.35*d+.65*smooth
 return p+d[:,None]*n
def measure(p):
 # Euclidean distance to nearest dark pixel centre, increasing search for outliers
 x,y=np.round(p).astype(int).T
 best=np.full(len(p),1.e6)
 for k in range(0,17):
  ids=np.flatnonzero(best>max(0,k-.5)**2)
  if not len(ids):break
  a,b=p[ids].T
  for u in range(-k,k+1):
   for w in range(-k,k+1):
    if max(abs(u),abs(w))!=k:continue
    i=(x[ids]+u).clip(0,W-1);j=(y[ids]+w).clip(0,H-1)
    best[ids]=np.minimum(best[ids],np.where(A[j,i]<=110,(i-a)**2+(j-b)**2,1.e6))
 return np.sqrt(best)
def fair(p):
 # Binomial smoothing at fine sampling interval, with corners pinned.
 q=p.copy()
 for _ in range(5):
  q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
 move=q-p
 limit=np.maximum(1,np.linalg.norm(move,axis=1)/1.25)
 # Preserve the original snapped positions at weak or broken strokes.
 new=p+move/limit[:,None]
 weak=measure(np.round(new,2))>2.95
 new[weak]=p[weak]
 return new
def save(name,p,inf=None):
 if 'centres' not in name and len(p)>8:p=fair(p)
 assert name not in curves,name
 p=np.round(p,2)
 if inf is None:inf=np.zeros(len(p),bool)
 ds=measure(p)
 err[name]=ds[~inf]
 curves[name]=dict(kind='landmarks' if 'centres' in name else 'polyline',points=p.tolist(),inferred=np.flatnonzero(inf).tolist(),distance_px=[None if f else round(float(d),2) for f,d in zip(inf,ds)])
 if max(err[name],default=0)>3:
  i=np.argmax(ds*(~inf))
  bad=p[(ds>3)&~inf]
  print(name,round(ds[i],1),' '.join('%d,%d'%tuple(a) for a in bad[::max(1,len(bad)//5)]))
def path(name,s,axis=None):
 ps=[];flags=[];last=None
 for piece in re.split('([|~])',s):
  if piece in ('|','~'):
   last=piece;continue
  nums=np.fromstring(piece,sep=' ')
  pts=nums.reshape(-1,2)
  if axis:
   k,c=axis;pts[:,k]=2*c-pts[:,k]
  if ps:pts=np.vstack([end,pts])
  end=pts[-1]
  p=interp(pts)
  if ps:p=p[1:]
  ps.extend(p);flags.extend([last=='~']*len(p))
 p=np.array(ps)
 if name=='silhouette':p[-1]=p[0]
 wide=name.startswith('!') or name=='silhouette'
 name=name.lstrip('!')
 q=snap(p,7 if wide else 3,name=='silhouette')
 mask=np.array(flags)
 if any(mask):
  idx=np.arange(len(q))
  for k in (0,1):
   q[mask,k]=p[mask,k]+np.interp(idx[mask],idx[~mask],(q-p)[~mask,k])
 if np.linalg.norm(p[-1]-p[0])<.1:q[-1]=q[0]=(q[0]+q[-1])/2
 save(name,q,mask)
def ellipse(name,vals,axis=None):
 x,y,a,b,ang,start,end=(vals+[0,0,360][len(vals)-4:])
 t=np.linspace(start,end,1+int(max(a,b)*abs(end-start)*math.pi/270))*np.pi/180
 z=ang*np.pi/180
 M=np.array([[np.cos(z),np.sin(z)],[-np.sin(z),np.cos(z)]])
 p=np.c_[a*np.cos(t),b*np.sin(t)]@M+[x,y]
 if axis:
  k,c=axis;p[:,k]=2*c-p[:,k]
  if k:y=2*c-y
  else:x=2*c-x
  ang=-ang
 q=snap(p,2.5)
 if end-start==360:q[-1]=q[0]
 save(name,q)
 fits[name]=dict(center=[x,y],radii=[a,b],rotation_deg=ang,arc_deg=[start,end],reflected_axis=axis[0] if axis else None)
def parse(line,axis=None,post=''):
 name,s=line.split(' ',1);name+=post
 if name.startswith('+'):
  p=np.fromstring(s,sep=' ').reshape(-1,2)
  if axis:
   k,c=axis;p[:,k]=2*c-p[:,k]
  for i,(x,y) in enumerate(p):
   # centre small circular hardware using balanced local ink
   a,b=round(x),round(y);win=A[b-3:b+4,a-3:a+4]
   j,k=np.indices(win.shape)-3
   w=np.maximum(0,145.-win)*np.exp(-(k*k+j*j)/7)
   if w.sum():p[i]+=[(k*w).sum()/w.sum(),(j*w).sum()/w.sum()]
  save(name[1:],p)
 elif name.startswith('o.'):ellipse(name[2:],list(map(float,s.split())),axis)
 else:path(name,s,axis)
for line in (D/(v+'.paths')).read_text().splitlines():
 line=line.strip()
 if not line or line[0]=='#':continue
 if line.startswith('@'):
  tag,line=line.split(' ',1);parse(line,None,'.a');parse(line,('xy'.index(tag[1]),float(tag[2:])),'.b')
 else:parse(line)
allerr=np.concatenate(list(err.values()))
stats=dict(count=len(allerr),mean_px=round(float(allerr.mean()),3),max_px=round(float(allerr.max()),3),inferred=sum(len(c['inferred']) for c in curves.values()))
print(v,len(curves),stats)
data=dict(view=v,size_px=im.size,coordinates='pixel centres from top left, x right, y down. inferred = zero-based point indices. distance_px to nearest pixel L<=110. centres are discrete.',stats=stats,ellipse_guides=fits,curves=curves)
if v in ['side_left','top']:
 a=np.array(curves['silhouette']['points']);lo=a.min(0);hi=a.max(0)
 data.update(bounds_px=[*lo,*hi],mm_per_px=4760/(hi[0]-lo[0]))
 print(data['bounds_px'],data['mm_per_px'])
# Least-squares fits to full wheel contours. Partial arcs retain the manual guide.
for key,fit in fits.items():
 if ('tyre' in key or 'rim' in key or 'hub' in key) and fit['arc_deg']==[0,360]:
  xy=np.array(curves[key]['points'][:-1])
  c0=xy.mean(0)
  x,y=(xy-c0).T
  a,b,c,d,e=np.linalg.lstsq(np.c_[x*x,2*x*y,y*y,x,y],np.ones(len(x)),rcond=None)[0]
  M=np.array([[a,b],[b,c]])
  off=np.linalg.solve(M,[-d/2,-e/2])
  lam,U=np.linalg.eigh(M)
  fit['fitted']={'center':(c0+off).round(3).tolist(),'semiaxes':np.sqrt((1+off@M@off)/lam).round(3).tolist(),'major_angle_deg':round(float(np.degrees(np.arctan2(*U[:,0][::-1]))%180),3)}
(D/(v+'.json')).write_text(json.dumps(data,separators=(',',':')))
bg=im.point(lambda a:164+a*91/255).convert('RGB')
dr=ImageDraw.Draw(bg)
for name,c in curves.items():
 p=[tuple(map(round,pair)) for pair in c['points']]
 if 'centres' in name:
  for x,y in p:dr.ellipse((x-2,y-2,x+2,y+2),outline='#ed1010')
 elif c['inferred']:
  hidden=set(c['inferred'])
  for i in range(1,len(p)):
   if i not in hidden or i%6<3:dr.line(p[i-1:i+1],fill='#ed1010',width=1)
 else:dr.line(p,fill='#ed1010',width=1)
bg.save(D/('trace_'+v+'.png'))
crops(bg,v+'_zoom')
bg.thumbnail((1220,720))
bg.save(D/'overview.png')
problem=[]
for c in curves.values():
 ds=np.array([d or 0 for d in c['distance_px']])
 for i in np.argsort(-ds)[:1]:
  if ds[i]<=3:break
  x,y=np.rint(c['points'][i]).astype(int)
  if all(abs(x-a)>62 or abs(y-b)>40 for a,b in problem):problem.append((x,y))
if problem and 'debug' in sys.argv:
 sheet=Image.new('RGB',(768,140*((len(problem)+2)//3)),'white')
 for i,(x,y) in enumerate(problem):
  box=x-64,y-32,x+64,y+32
  tile=im.crop(box).convert('RGB')
  pen=ImageDraw.Draw(tile)
  for c in curves.values():
   if 'centres' not in str(c.keys()):
    pts=[(round(a)-x+64,round(b)-y+32) for a,b in c['points'] if abs(a-x)<70 and abs(b-y)<38]
    for a,b in pts:pen.point((a,b),'red')
  u=i%3*256;w=i//3*140
  sheet.paste(tile.resize((256,128)),(u,w))
  ImageDraw.Draw(sheet).text((u,w+127),str((int(x),int(y))),'black')
 sheet.save(D/'issues.png')
