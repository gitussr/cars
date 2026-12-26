"""Make the inspection sheets, outline log and wheel tone samples from existing renders."""
from compare import *
stage=sys.argv[1]
assert int(stage)>=39
out=C/('round'+stage)
old=C/'round38'
cams=json.loads((D/'cameras.json').read_text())
if (out/'metrics.json').exists():
 raw=[json.loads((d/'metrics.json').read_text()) for d in (old,out)]
 def pct(m):return 100*(m['extra']+m['missing'])/m['union']
 rows=[]
 for v in cams:
  a,b=[d[v] for d in raw];delta=b['extra']+b['missing']-a['extra']-a['missing']
  rows.append(f"|[{v}](compare/side_{v}.png)|[Trace](compare/overlay_{v}.png)|{pct(a):.4f}|{pct(b):.4f}|{delta:+d}|")
  print(rows[-1])
 print('Means',[np.mean([pct(d[v]) for v in cams]) for d in raw])
 (out/'outline_table.md').write_text('\n'.join(rows))
 pairs=[]
 for v in ('18','23','17','13','07','19','03','15'):
  a=np.load(out/(v+'.npy'));ref=np.fromfile(C/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
  pairs.append(np.concatenate([ref,blend(a,cams[v])],1)[238:876:2,::2])
 png(out/'review_sheet.png',np.concatenate([np.concatenate(pairs[i:i+2],axis=1) for i in range(0,8,2)],0))
 # Project an inboard disc and upper arch gap. Check the transparent
 # renders directly without the comparison program's hole filling.
 log=[]
 for v in ('18','13','17','07','23','19','15'):
  c=cams[v];m=np.array(c['matrix_world'])
  rear=v in ('18','19','15')
  sign=1 if v in ('13','17','18') else -1
  for label,r0,r1,low,high in [('rim',.01,.30,0,360),('arch',.432,.454,14,166)]:
   a,r=np.meshgrid(np.deg2rad(np.arange(low,high,.45)),np.linspace(r0,r1,90))
   local=np.stack([a*0+sign*((.865 if rear else .8685)+.11),r*np.cos(a)+(1.5355 if rear else -1.5355),.4188+r*np.sin(a)],-1)
   x,y,z=((local.reshape(-1,3)-m[:3,3])@m[:3,:3]).T
   u=(c['cx']-c['f_px']*x/z).astype(int);t=(c['cy']+c['f_px']*y/z).astype(int)
   ok=(u>=0)&(u<736)&(t>=0)&(t<981)
   pix=np.unique(736*t[ok]+u[ok])
   misses=[int(np.sum(np.load(d/(v+'.npy'))[:,:,3].ravel()[pix]<128)) for d in (old,out)]
   log.append(f'{v} {label} pixels {len(pix)} | below half alpha v6 {misses[0]} new {misses[1]}')
 (out/'coverage.txt').write_text('\n'.join(log))
# Sample display-referred luma in the same wheel annulus and neighbouring
# body patch. This includes reflections, openings, brakes and occlusions.
regions={'13':(283,680,47,57,-.16,(369,552,412,592)),
         '17':(432,695,34,68,-.38,(500,552,532,580)),
         '23':(199,701,56,96,.39,(145,490,204,520)),
         '07':(304,697,36,68,.42,(202,540,227,572)),
         '18':(369,727,89,88,0,(144,584,209,625))}
rows=[]
for v,(cx,cy,rx,ry,tilt,body) in regions.items():
 if not (out/(v+'.npy')).exists():continue
 ref=np.fromfile(C/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
 y,x=np.ogrid[:981,:736]
 r2=((x-cx)/rx)**2+((y-cy-tilt*(x-cx))/ry)**2
 mask=(r2>.12)&(r2<.94)
 def stats(a):
  x1,y1,x2,y2=body
  L=a[:,:,:3]@np.array([.2126,.7152,.0722])
  b=L[y1:y2,x1:x2].mean();w=L[mask]
  return f'{w.mean():.0f} / {b:.0f} / {np.percentile(w,95):.0f}'
 vals=[stats(ref)]+[stats(np.load(d/(v+'.npy'))) for d in [old,out]]
 rows.append(f"|{v}|"+'|'.join(vals)+'|')
 print(rows[-1])
(out/'tones.md').write_text('\n'.join(rows))
# Visible red area diagnostic, counted in the original 736 x 981 grid.
coverage=[]
for v,x,y,w,h in [('18',395,687,55,62),('23',143,643,39,90),('17',443,661,26,82),('13',298,639,37,72),('07',258,640,32,98)]:
 if not (out/(v+'.npy')).exists():continue
 photos=[np.fromfile(C/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)]
 photos.extend(np.load(d/(v+'.npy'))[:,:,:3] for d in (old,C/'round45',out))
 counts=[]
 for img in photos:
  r,g,b=img[y:y+h,x:x+w].astype(float).transpose(2,0,1)
  counts.append(str(np.sum((r>55)&(r>2*g)&(r>1.5*b))))
 coverage.append(f'|{v}|{x},{y} + {w} x {h}|'+ '|'.join(counts)+'|')
 print(coverage[-1])
(out/'brakes.md').write_text('\n'.join(coverage))
# The diagnostic PNG writer in compare.py always emits unfiltered RGB.
def triptych(v):
 data=(out/f'review_wheel{v}.png').read_bytes()
 w,h=struct.unpack('>II',data[16:24])
 assert data[37:41]==b'IDAT'
 size=int.from_bytes(data[33:37],'big')
 a=np.frombuffer(zlib.decompress(data[41:41+size]),np.uint8).reshape(h,3*w+1)
 assert np.all(a[:,0]==0)
 photo,prior,new=np.split(a[:,1:].reshape(h,w,3),3,axis=1)
 assert np.array_equal(prior,np.load(C/'round39'/f'wheel{v}.npy'))
 assert np.array_equal(new,np.load(out/f'wheel{v}.npy'))
 baseline=(C/'round39'/f'review_wheel{v}.png').read_bytes()
 assert np.array_equal(photo,np.frombuffer(zlib.decompress(baseline[41:41+int.from_bytes(baseline[33:37],'big')]),np.uint8).reshape(h,2*w+1)[:,1:w+1].reshape(photo.shape))
 strip=np.full((410,1110,3),26,np.uint8)
 for j,im in enumerate([photo,prior,new]):
  a=im[:h//2*2,:w//6*2].reshape(h//2,2,w//6,2,3).mean((1,3))
  x=j*370+(370-a.shape[1])//2;y=(410-a.shape[0])//2
  strip[y:y+a.shape[0],x:x+a.shape[1]]=a
 return strip
order=('18','20','23','17','13','07')
if all((out/f'review_wheel{v}.png').exists() for v in order):
 png(out/'wheels.png',np.concatenate([triptych(v) for v in order],axis=0))
