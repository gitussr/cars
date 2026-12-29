import sys,struct,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reduceG import *
def png(path,img):
    def chunk(k,b):
        return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
    w=img.shape[0]
    raw=b''.join(b'\x01'+r[:1].tobytes()+np.diff(r,axis=0).tobytes() for r in img[::-1])
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,w,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,5))+chunk(b'IEND',b''))
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1)[:,None],1e-12)
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def raster(uv,f,size):
    tri=uv[f]*size-.5
    lo=np.ceil(tri.min(1)).astype(int);hi=np.floor(tri.max(1)).astype(int)
    out=np.full((size,size),-1,'i')
    weights=np.zeros((size,size,3),'f')
    for base in range(0,len(tri),800):
        sl=slice(base,base+800)
        wh=hi[sl]-lo[sl]+1
        cnt=wh[:,0]*wh[:,1]
        j=np.repeat(np.arange(len(cnt)),cnt)
        ix=np.arange(len(j))-(cnt.cumsum()-cnt)[j]
        x,y=lo[base+j].T
        x=x+ix%wh[j,0];y=y+ix//wh[j,0]
        j+=base
        a,b,c=tri[sl].transpose(1,0,2)
        bx,by=(b-a).T;cx,cy=(c-a).T
        det=bx*cy-by*cx
        dx,dy=x-a[j-base,0],y-a[j-base,1]
        k=j-base
        v=(dx*cy[k]-dy*cx[k])/det[k]
        w=(dy*bx[k]-dx*by[k])/det[k]
        u=1-v-w
        mask=(u>=0)&(v>=0)&(w>=0)
        px=y[mask],x[mask]
        out[px]=j[mask]
        weights[px]=np.column_stack((u[mask],v[mask],w[mask]))
    return out,weights
def bake(l,size):
    a=np.load(root/(l+'G.npz'))
    p,n,t,f,u=[a[k] for k in ('p','n','t','f','u')]
    face,W=raster(u,f,size)
    mask=face>=0
    img=np.empty((size,size,3),'B');img[:]=[128,128,255]
    yy,xx=np.where(mask)
    report('baking',l,len(yy))
    for base in range(0,len(yy),80000):
        px=yy[base:base+80000],xx[base:base+80000]
        I=f[face[px]]
        def interp(arr):return np.einsum('ij,ijk->ik',W[px],arr[I])
        P=interp(p)
        N=unit(interp(n))
        T=interp(t)
        B=unit(np.cross(N,T[:,:3]))*np.sign(T[:,3:])
        T=np.cross(B,N)*np.sign(T[:,3:])
        hits=[closest(q) for q in P]
        H=np.array([h[1][:] for h in hits],dtype='f')
        K=np.fromiter((h[3] for h in hits),'i')
        del hits
        A,D,E=hp[hf[K]].transpose(1,0,2)
        b=D-A;c=E-A;q=H-A
        cr=np.cross(b,c)
        inv=1/np.maximum(dot(cr,cr),1e-20)
        v=np.clip(dot(np.cross(q,c),cr)*inv,0,1)
        w=np.clip(dot(np.cross(b,q),cr)*inv,0,1)
        fine=unit(np.einsum('ij,ijk->ik',np.column_stack((1-v-w,v,w)),hn[hf[K]]))
        # Reject opposite surfaces in deep folds, preserving the low silhouette.
        blend=np.clip((dot(N,fine)-.04)*3,0,1)[:,None]
        normal=unit(N+(fine-N)*blend)
        rgb=np.column_stack((dot(normal,T),dot(normal,B),dot(normal,N)))
        img[px]=np.rint(np.clip(rgb*127.5+127.5,0,255)).astype('B')
        if base%400000==0:report('samples',base+len(I))
        assert time.monotonic()-start<78
    # Extend chart edges before mip generation.
    for i in range(7):
        border=np.zeros_like(mask)
        for axis in (0,1):
            for step in (-1,1):
                fill=np.roll(mask,step,axis)&~mask&~border
                img[fill]=img[np.roll(fill,-step,axis)]
                border|=fill
        mask|=border
    img[:2,:2]=[128,128,255]
    png(root/('normal_'+l+'.png'),img)
    report('finished',l)
bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
o=bpy.data.objects['Hound']
o.modifiers.new('Sampling','TRIANGULATE')
high=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
hp=array(high.data.vertices,'co')
hn=array(high.data.vertices,'normal')
hf=array(high.data.loop_triangles,'vertices',3,'i')
assert len(hf)==len(high.data.polygons)
closest=high.closest_point_on_mesh
report('source triangles',len(hf))
for l in sys.argv[sys.argv.index('--')+1:]:bake(l,2048 if l=='garage' else 1024)
