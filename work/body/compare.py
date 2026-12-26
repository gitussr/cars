"""Build comparison plates and measure external silhouettes at the scan resolution."""
from pathlib import Path
import numpy as np, struct, zlib, json, sys, shutil
D=Path(__file__).resolve().parent
C=D/'compare'
def png(file,rgb):
 def chunk(key,data):return struct.pack('>I',len(data))+key+data+struct.pack('>I',zlib.crc32(key+data))
 h,w=rgb.shape[:2]
 raw=np.pad(np.uint8(np.clip(rgb,0,255)).reshape(h,-1),((0,0),(1,0)))
 file.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw.tobytes(),3))+chunk(b'IEND',b''))
def silhouette(poly):
 mask=np.zeros((981,736),bool)
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if b==d:continue
  for y in range(min(b,d),max(b,d)):
   x=round(a+(y+.5-b)*(c-a)/(d-b))
   mask[y,:x]^=True
 return mask
def fill(mask):
 # Propagate exterior air along all 4-connected scanlines from the image boundary.
 stack=[]
 h,w=mask.shape
 air=np.zeros_like(mask)
 prev=[]
 for y,row in enumerate(mask):
  runs=np.flatnonzero(np.diff(np.r_[False,~row,False])).reshape(-1,2)
  nextrow=[]
  for a,b in runs:
   node=[y,a,b,[]]
   for old in prev:
    if old[1]<b and old[2]>a:
     old[3].append(node);node[3].append(old)
   if a==0 or b==w or y in (0,h-1):stack.append(node)
   nextrow.append(node)
  prev=nextrow
 while stack:
  y,a,b,edges=stack.pop()
  if air[y,a]:continue
  air[y,a:b]=True;stack.extend(edges)
 return ~air
def grow(mask):
 return mask|np.roll(mask,1,0)|np.roll(mask,-1,0)|np.roll(mask,1,1)|np.roll(mask,-1,1)
def blend(a,cam):
 h,w=a.shape[:2]
 Y,X=np.indices((h,w),dtype=np.float32)
 m=np.array(cam['matrix_world'],np.float32)
 u=(X*736/w-cam['cx'])/cam['f_px'];v=(cam['cy']-Y*981/h)/cam['f_px']
 ray=lambda i:m[i,0]*u+m[i,1]*v-m[i,2]
 d=-m[2,3]/np.minimum(ray(2),-.001)
 x=m[0,3]+d*ray(0);y=m[1,3]+d*ray(1)
 base=246-110*np.exp(-((x/1.07)**6+(y/2.36)**6))-49*np.exp(-((x/1.24)**2+(y/3)**2))
 base-=127*np.exp(-(((abs(x)-.87)/.216)**4+((abs(y)-1.5355)/.27)**2))
 base=np.maximum(16,base)
 alpha=a[:,:,3:4]/255.
 return np.uint8(np.clip(a[:,:,:3]*alpha+base[:,:,None]*(1-alpha),0,255))
def measure(stage,views):
 out=C/('round'+stage)
 cams=json.loads((D/'cameras.json').read_text());polys=json.loads((D/'outlines.json').read_text())
 metrics={}
 for k in views or cams:
  ref=np.fromfile(C/('photo_'+k+'.raw'),np.uint8).reshape(981,736,3)
  a=np.load(out/(k+'.npy'));h,w=a.shape[:2]
  a=a[(np.arange(981)*h//981)[:,None],np.arange(736)*w//736]
  photo=silhouette(polys[k]);mask=fill(a[:,:,3]>=128)
  edge=mask & grow(~mask);edge[:,[0,-1]]=False
  union=(mask|photo).sum()
  metrics[k]=dict(mismatch_pct=round(100*float((mask^photo).sum())/union,3),extra=int((mask&~photo).sum()),missing=int((photo&~mask).sum()),union=int(union))
  print(k,metrics[k])
  render=blend(a,cams[k])
  overlay=ref.copy();overlay[grow(edge)]=[0,77,96];overlay[edge]=[49,255,248]
  for name,img in [('overlay',overlay),('side',np.concatenate([ref,render],1)),('render',render)]:
   fn=name+'_'+k+'.png'
   png(out/fn,img)
   if int(stage)>=3:shutil.copyfile(out/fn,C/fn)
  png(out/('check_'+k+'.png'),np.concatenate((ref,render,overlay),1)[244:856:2,::2])
 if not views:(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':measure(sys.argv[1],sys.argv[2:])
