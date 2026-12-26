"""Join colour comparisons on exactly matching pixel grids."""
from compare import *
out=C/('round'+sys.argv[1])
crops={'03':(80,490,145,215,4),'07':(315,525,155,195,4),'17':(250,530,150,190,4),'23':(230,470,190,255,3)}
rows=[]
for v,(x,y,w,h,k) in crops.items():
 old=np.load(C/'round26'/('v5'+v+'.npy'))
 new=np.load(out/('lamp'+v+'.npy'))
 photo=np.fromfile(C/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
 ref=photo[y:y+h,x:x+w].repeat(k,0).repeat(k,1)
 assert old.shape==new.shape==ref.shape
 plate=np.hstack([ref,old,new])
 png(out/('review_corner'+v+'.png'),plate)
 rows.append(np.pad(plate[::2,::2],[(0,430-len(plate[::2])),(0,930-plate.shape[1]//2),(0,0)],constant_values=244))
png(out/'corners.png',np.vstack([np.hstack(rows[:2]),np.hstack(rows[2:])]))
if (out/'beauty20.npy').exists():png(out/'beauty.png',np.load(out/'beauty20.npy'))
if (out/'metrics.json').exists():
 checks=[]
 for v in json.loads((D/'cameras.json').read_text()):
  a=np.load(out/(v+'.npy'))
  photo=np.fromfile(C/('photo_'+v+'.raw'),np.uint8).reshape(981,736,3)
  render=blend(a,json.loads((D/'cameras.json').read_text())[v])
  checks.append(np.hstack([photo,render])[244:856:2,::2])
 png(out/'review_sheet.png',np.vstack([np.hstack(checks[i:i+2]) for i in range(0,8,2)]))

