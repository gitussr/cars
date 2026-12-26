# Assemble comparison plates already encoded by compare.png (RGB, filter 0).
from compare import C, png, struct, zlib, np, shutil
def read(p):
 data=p.read_bytes()
 w,h=struct.unpack('>II',data[16:24])
 assert data[37:41]==b'IDAT'
 rows=np.frombuffer(zlib.decompress(data[41:]),np.uint8).reshape(h,w*3+1)
 assert not np.any(rows[:,0])
 return rows[:,1:].reshape(h,w,3)
import sys
stage=int(sys.argv[1]) if len(sys.argv)>1 else 12
assert stage>=7
new=C/('round'+str(stage))
for key in (['corner17','wing23','side13','rear18'] if stage>=13 else ['corner17','corner23']):
 old=C/('round7' if stage<13 else ('round12' if key in ('corner17','wing23') else 'round13'))
 fn='detail_'+key+'.png'
 if not (new/fn).exists():continue
 photo,before=np.split(read(old/fn),2,axis=1)
 ref,after=np.split(read(new/fn),2,axis=1)
 assert np.array_equal(ref,photo)
 bar=np.full((len(photo),5,3),31,np.uint8)
 png(new/('review_'+key+'.png'),np.hstack([photo,bar,before,bar,after]))
 print(key,photo.shape)
if stage>=13:
 if stage>=18:
  tests=[np.load(C/('round'+str(i))/'wing23.npy') for i in [15,16,18]]
  bar=np.full((len(tests[0]),5,3),31,np.uint8)
  png(new/'paint_study.png',np.hstack([tests[0],bar,tests[1],bar,tests[2]]))
 for key in ['stripe_wing23','stripe_hood23','stripe_side13','stripe_rear18']:
  if not (new/(key+'.npy')).exists():continue
  a,b=[np.load(d/(key+'.npy')) for d in [C/'round13',new]]
  png(new/('review_'+key+'.png'),np.vstack([a,np.full((5,a.shape[1],3),31,np.uint8),b]))
checks=[new/('check_'+k+'.png') for k in '03 07 13 15 17 18 19 23'.split()]
if all(p.exists() for p in checks):
 png(new/'review_sheet.png',np.vstack([read(p) for p in checks]))
 shutil.copyfile(new/'review_sheet.png',C/'review_sheet.png')
