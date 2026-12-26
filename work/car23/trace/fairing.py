"""Fair ink samples in image coordinates, retaining the designated corners."""
import numpy as np

def norm(x):
    return np.linalg.norm(x,axis=-1)

def reversals(p):
    # Equal arc length samples, so denser ellipse tessellation cannot buy a lower count.
    s=np.r_[0,norm(np.diff(p,axis=0)).cumsum()]
    t=np.arange(0,s[-1],2.)
    q=np.array([np.interp(t,s,a) for a in p.T]).T
    d=np.diff(q,axis=0)
    da=np.diff(np.unwrap(np.arctan2(d[:,1],d[:,0])))
    sign=np.sign(da[np.abs(da)>np.deg2rad(.75)])
    return int(np.sum(sign[1:]!=sign[:-1]))

def nearest(q,A,r=5):
    # Local projection for fitting only. The final distance check is independent.
    h,w=A.shape
    dy,dx=np.mgrid[-r:r+1,-r:r+1].reshape(2,-1)
    x,y=np.rint(q).astype(int).T
    i=x[:,None]+dx;j=y[:,None]+dy
    d=(i-q[:,0,None])**2+(j-q[:,1,None])**2
    d[A[j.clip(0,h-1),i.clip(0,w-1)]>110]=1e6
    k=np.argmin(d,axis=1)
    return np.c_[dx[k]+x,dy[k]+y]

def ellipse_fit(c,r,angle,t,flip,snap,A,circle=False):
    # Geometric normal least squares with a weak guide prior for foreshortened arcs.
    x=np.r_[c,r,angle].astype(float)
    ref=x.copy()
    u,v=np.cos(t)*flip[0],np.sin(t)*flip[1]
    def eval_at(x):
        h,k,a,b,theta=x
        cs,sn=np.cos(theta),np.sin(theta)
        return np.c_[h+a*u*cs-b*v*sn,k+a*u*sn+b*v*cs]
    guide=eval_at(x)
    target=snap(guide,2.5)
    if circle:x[2:4]=np.mean(r)
    for step in range(20):
        h,k,a,b,theta=x
        cs,sn=np.cos(theta),np.sin(theta)
        p=eval_at(x)
        n=np.c_[b*u*cs-a*v*sn,b*u*sn+a*v*cs]
        n/=norm(n)[:,None]
        nx,ny=n.T
        J=np.c_[nx,ny,u*(nx*cs+ny*sn),v*(ny*cs-nx*sn),ny*(p[:,0]-h)-nx*(p[:,1]-k)]
        if circle:
            J[:,2]+=J[:,3];J[:,3:]=0
        diff=target-p
        weights=np.ones(len(p))
        if step:
            proj=nearest(p,A)
            d=norm(proj-p)
            bad=d>2.72
            if not bad.any():break
            diff[bad]=(proj-p)[bad]*(1-2.52/d[bad,None])
            weights[bad]=min(5000,20*step**2)
        R=np.diag([1,1,2,2,max(r)**2])*.008*len(p)
        delta=np.linalg.solve((J.T*weights)@J+R,(J.T*weights)@(diff*n).sum(1)-R@(x-ref))
        if circle:delta[3]=delta[2]
        x+=delta*(1 if step==0 else .75)
    return eval_at(x),x

def basis(t,knots,loop):
    # Cox-de Boor basis of an open or periodic cubic B-spline.
    L=knots[-1]
    if loop:
        K=np.r_[knots[-4:-1]-L,knots,knots[1:4]+L]
    else:K=np.pad(knots,3,mode='edge')
    z=np.minimum(t[:,None],np.nextafter(L,0))
    B=((z>=K[:-1])&(z<K[1:])).astype(float)
    for j in range(1,4):
        a=(z-K[:-j])/np.maximum(1e-10,K[j:]-K[:-j])
        B=(B*a)[:,:-1]+(B*(1-a))[:,1:]
    if loop:
        B[:,:3]+=B[:,-3:]
        B=B[:,:-3]
    return B

def span(p,q,inf,A,loop,straight=False):
    if len(p)<4:return q,1
    t=np.r_[0,np.maximum(1e-4,norm(np.diff(p,axis=0))).cumsum()]
    L=t[-1]
    chord=q[0]+(q[-1]-q[0])*(t/L)[:,None]
    if not loop and (straight or np.percentile(norm(chord-q),93)<.81):
        if np.max(norm(nearest(chord,A)-chord)[~inf],initial=0)<2.98:return chord,1
    knots=np.linspace(0,L,5 if loop else 2)
    weights=np.ones(len(t))
    if not loop:weights[[0,-1]]=1e5
    for iteration in range(32):
        B=basis(t,knots,loop)
        R=B.T*weights
        M=R@B+np.eye(B.shape[1])*1e-7
        def solve(RHS):return np.linalg.solve(M,RHS)
        base=R@q
        out=B@solve(base)
        dist=norm(out-q)
        # Add knots only at supported changes in shape, never for single-pixel noise.
        smooth=np.convolve(np.pad(dist,2,mode='edge'),[.1,.2,.4,.2,.1],'valid')
        near=np.min(abs(t[:,None]-knots),axis=1)
        ix=np.argsort(-smooth)
        add=[]
        for i in ix:
            if smooth[i]<1.16:break
            if near[i]>5 and all(abs(t[i]-s)>8 for s in add):add.append(t[i])
            if len(add)>=len(knots):break
        if add:
            knots=np.sort(np.r_[knots,add])
            continue
        # Constrain the whole spline, never replace individual output samples.
        for k in range(12):
            pixel=nearest(out,A)
            ds=norm(pixel-out)
            bad=(ds>2.75)&~inf
            if not bad.any():break
            C=B[bad]
            aim=out[bad]+(pixel-out)[bad]*(1-2.50/ds[bad,None])
            if k==0:
                P=M.copy();Y=base.copy()
            w=min(1e4,20*(k+1)**2)
            P+=w*C.T@C;Y+=w*C.T@aim
            out=B@np.linalg.solve(P,Y)
        if not bad.any() or np.max(ds[~inf],initial=0)<2.985:break
        idx=np.argmax(ds*(~inf))
        if near[idx]<4:break
        knots=np.sort(np.r_[knots,t[idx]])
    return out,len(knots)-1

def fit(name,p,q,inf,corners,A):
    loop=norm(p[-1]-p[0])<.01
    cuts=sorted(set(corners))
    if loop and cuts:
        i=cuts[0]
        def shift(a):return np.concatenate([a[i:-1],a[:i+1]])
        p,q,inf=map(shift,(p,q,inf))
        cuts=[j-i for j in cuts]
    limits=sorted(set([0,*cuts,len(p)-1]))
    out=q.copy();count=0
    for a,b in zip(limits,limits[1:]):
        sl=slice(a,b+1)
        out[sl],n=span(p[sl],q[sl],inf[sl],A,loop and not cuts,name.startswith('cage.') and len(p[sl])>5 and np.max(norm(p[sl]-np.linspace(p[a],p[b],b-a+1)))<2)
        count+=n
    if loop:
        out[-1]=out[0]
        if cuts:
            out=np.roll(out[:-1],i,axis=0)
            out=np.vstack([out,out[0]])
    return out,count

def rounded(points,radius):
    # Tangent cubic fillets of a perspective rectangle.
    corners=[]
    for a,b,c in zip(np.roll(points,1,0),points,np.roll(points,-1,0)):
        r=min(radius,.47*norm(a-b),.47*norm(c-b))
        u=(a-b)*r/norm(a-b);v=(c-b)*r/norm(c-b)
        corners.append((b+u,b+.43*u,b+.43*v,b+v))
    out=[]
    for j,(a,b,c,d) in enumerate(corners):
        z=corners[j-1][3]
        out.extend(np.linspace(z,a,1+int(norm(z-a)/1.55),endpoint=False))
        t=np.linspace(0,1,max(5,int(radius*1.4)),endpoint=False)[:,None]
        out.extend(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)
    return np.vstack([out,out[0]])

