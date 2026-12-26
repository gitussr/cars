from pathlib import Path
from PIL import Image
import numpy as np,json
D=Path(__file__).parent
for v in 'side_left top front rear front34 rear34'.split():
 d=json.loads((D/(v+'.json')).read_text())
 a=np.asarray(Image.open(D.parent/'ref'/(v+'.png')).convert('L'))
 w,h=d['size_px']
 assert a.shape==(h,w)
 assert d['curves']['silhouette']['points'][0]==d['curves']['silhouette']['points'][-1]
 assert len(list(D.glob(v+'_zoom*.png')))==4
 for f in [D/('trace_'+v+'.png'),*D.glob(v+'_zoom*.png')]:
  with Image.open(f) as pic:
   if f.name.startswith('trace_'):assert pic.size==(w,h)
   pic.verify()
 points=[];errors=[]
 for name,c in d['curves'].items():
  assert len(c['points'])==len(c['distance_px'])
  inf=set(c['inferred'])
  for k,xy in enumerate(c['points']):
   if k not in inf:
    points.append(xy);errors.append(c['distance_px'][k])
   else:assert c['distance_px'][k] is None
 x,y=np.array(points).T
 i=x.round().astype(int);j=y.round().astype(int)
 dist=np.full(len(x),np.inf)
 for u in range(-4,5):
  for z in range(-4,5):
   dist=np.minimum(dist,np.where(a[j+z,i+u]<=110,np.hypot(i+u-x,j+z-y),np.inf))
 assert max(abs(dist-errors))<=.00501
 assert len(dist)==d['stats']['count'] and np.mean(dist)<1 and max(dist)<3
 print(v,len(d['curves']),len(dist),round(np.mean(dist),4),round(max(dist),4))
 print('inferred',','.join(k for k,c in d['curves'].items() if c['inferred']))
 if 'mm_per_px' in d:
  print('size',d['bounds_px'],d['mm_per_px'])
  for k,f in d['ellipse_guides'].items():
   if 'fitted' in f and 'inner' not in k and 'cap' not in k:print(k,f['fitted'])
 del a,d
