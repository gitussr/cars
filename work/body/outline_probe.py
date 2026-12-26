import sys,zlib,struct,json
from compare import *
stage=sys.argv[1]
for v in sys.argv[2:]:
 buf=(C/f'round{stage}/edge{v}.png').read_bytes()
 w,h=struct.unpack('>II',buf[16:24]);p=8;raw=b''
 while p<len(buf):
  n=struct.unpack('>I',buf[p:p+4])[0]
  if buf[p+4:p+8]==b'IDAT':raw+=buf[p+8:p+8+n]
  p+=12+n
 lines=np.frombuffer(zlib.decompress(raw),np.uint8).reshape(h,w*4+1)
 mask=np.zeros((h,w),int)
 for i,r in enumerate(lines):
  for j,l in enumerate(r[4::4]):
   a=mask[i,j-1];b=mask[i-1,j];c=mask[i-1,j-1]
   pred=a+b-c
   t=min((a,b,c),key=lambda x:abs(pred-x))
   mask[i,j]=(int(l)+[0,a,b,(a+b)//2,t][r[0]])%256
 x,y={'03':(80,489),'07':(665,507),'13':(0,516),'17':(30,530),'19':(698,485),'23':(663,439)}[v]
 old=np.load(C/f'round24/{v}.npy')[y:y+h,x:x+w,3]>=128
 target=silhouette(json.loads((D/'outlines.json').read_text())[v])[y:y+h,x:x+w]
 def side(m):
  return (x+np.argmax(m,axis=1) if v in ['03','17','13'] else x+w-1-np.argmax(m[:,::-1],axis=1))
 a,b,c=map(side,[old,mask>=128,target])
 print(v,'old-new-target',np.sum(abs(b-c)-abs(a-c)))
 for i in range(0,h,10):
  print(y+i,','.join(str(int(n)) for n in (b-a)[i:i+10]),int(a[i]),int(b[i]),int(c[i]))
