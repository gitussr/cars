"""Grey shape study. Run from the repository root with Blender 4.5 in background."""
import bpy, numpy as np, math, os, sys, time
from mathutils import Vector
from pathlib import Path
start=time.time()
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
# Vary cell size along the body, keeping the fine grid local to the snout and eyes.
step=float(next((a[5:] for a in args if a.startswith('step=')),.88))
xx=[-21.]
while xx[-1]<244:
    xx.append(xx[-1]+np.interp(xx[-1],[18,40],[1.09,1])*np.interp(xx[-1],[-16,-8,4,16,26,48,97,112,195,226],[.43,.49,.65,.58,.91,step,step,step,step,1.05]))
for i in reversed(range(len(xx)-1)):
    if xx[i]<-10:xx.insert(i+1,(xx[i]+xx[i+1])/2)
xg=np.array(xx,dtype='f')[:,None,None]
pitch=np.interp(xg,[-16,-9,5,15,23,46],[.42,.5,.6,.54,.82,step]).astype('f')
pitch*=np.interp(xg,[-13,-8,22,43],[.62,1.105,1.105,1])
yg=np.arange(-75,76,dtype='f')[None,:,None]*pitch
iz=np.arange(-136,67,dtype='f')[None,None,:]
zg=94.29+iz*pitch+np.minimum(iz+54,0)*(step-pitch)
zg-=np.clip(16-zg,0,100)*(-.38)
# Add enough rows for the lowest cells under the extended forefoot.
field=np.full((len(xx),yg.shape[1],zg.shape[2]),1000,dtype='f')
def extent(mask):
    ii=np.flatnonzero(mask)
    return slice(ii[0],ii[-1]+1) if len(ii) else slice(0,0)
def block(c,r,k):
    a,b,h=c
    u,v,w=np.array(r)+abs(k)+step*2
    i=extent(abs(xg[:,0,0]-a)<u)
    j=extent(np.any(abs(yg[i,:,0]-b)<v,axis=0))
    l=extent(np.any(abs(zg[i,0,:]-h)<w,axis=0))
    return field[i,j,l],xg[i]-a,yg[i,j]-b,zg[i,:,l]-h


def blend(f,d,k):
    if k<0:
        f[:]=np.maximum(f,-d)+np.maximum(-k-np.abs(f+d),0)**2/(-4*k)
    else:
        f[:]=np.minimum(f,d)-np.maximum(k-np.abs(f-d),0)**2/(4*k)

# Axes along the long direction, across the animal, and perpendicular in profile.
def egg(c,r,k=3,angle=0,p=2,yaw=0,roll=0):
    a,b,t=np.radians([angle,yaw,roll])
    u=np.array([np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)])
    v=np.array([-np.sin(b),np.cos(b),0])
    w=np.cross(u,v)
    rot=np.array([u,v*np.cos(t)+w*np.sin(t),w*np.cos(t)-v*np.sin(t)])
    f,x,y,z=block(c,np.linalg.norm(rot*np.array(r)[:,None],axis=0)*(1.22 if p>2 else 1),k)
    q=[abs(x*i+y*j+z*l)/s for (i,j,l),s in zip(rot,r)]
    d=(sum(j**p for j in q)**(1/p)-1)*min(r)
    blend(f,d,k)

def tendon(A,B,ra,rb,k=2,wide=1):
    a,b=np.array(A),np.array(B)
    u=b-a
    f,x,y,z=block((a+b)/2,abs(u)/2+max(ra,rb)*max(wide,1),k)
    t=np.clip((x*u[0]+y*u[1]+z*u[2])/u.dot(u),-.5,.5)
    blend(f,np.sqrt((x-u[0]*t)**2+((y-u[1]*t)/wide)**2+(z-u[2]*t)**2)-(ra+rb)*.5-t*(rb-ra),k)

# Torso sections give dorsal line, sternum, and rib width independently.
def loft(data,k,p=2):
    data=np.array(data)
    xs=data[:,0]
    i,j=np.searchsorted(xg[:,0,0],[xs[0],xs[-1]])
    x=xg[i:j,0,0]
    v=data[:,1:]
    slope=np.gradient(v,xs,axis=0)
    idx=np.searchsorted(xs,x,side='right')-1
    h=(xs[idx+1]-xs[idx])[:,None]
    t=(x-xs[idx])[:,None]/h
    values=v[idx]+(v[idx+1]-v[idx])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*slope[idx]-t*slope[idx+1])
    top,bot,rad,cy=(a[:,None,None] for a in values.astype('f').T)
    ry=np.maximum(rad,.1)
    rz=np.maximum((top-bot)/2,.1)
    yy=abs(yg[i:j]-cy)/ry
    zz=abs(zg[i:j]-(top+bot)/2)/rz
    blend(field[i:j],((yy**p+zz**p)**(1/p)-1)*np.minimum(ry,rz),k)

loft([(42,92,91,1,0),(46,104,73,11,0),(54,118,62,18,0),(65,128,56,22,0),
      (76,129,56,24,0),(90,125,60,24,0),(106,121,68,20,0),(123,119,79,15,0),
      (135,120,82,15,0),(149,122,79,19,0),(159,120,78,20,0),(170,112,85,14,0),
      (175,100,99,1,0)],3)
# Sternum, throat and paired neck muscles
egg((49,0,99),(38,18.5,19),6,22)
egg((44,0,91),(25,15,14),4,-23)
egg((57,0,79),(14,15,20),6,-16)
for s in [-1,1]:
    egg((48,s*14,105),(28,6.5,7.6),3,27,2,s*8)
    egg((44,s*13,94),(23,6.9,6),2,-23,2,s*11)
    egg((55,s*8.4,75),(13,9.5,17),3,-26)
    egg((91,s*18,92),(25,6.5,22),6,13)
    egg((123,s*11,111),(29,6,8),6,-2)
    egg((72,s*15,108),(30,12,12),6,-5)
    egg((147,s*14,105),(24,11,12),5,5)
# Cranial dome, stop and mandible
egg((24.5,0,98.4),(16.7,16.3,15.7),3,8,2.3)
egg((23,0,88),(16,15,12),3,15)
egg((6.8,0,76.7),(19.6,8.55,7.15),2,3,3.36)
egg((16,0,82),(15,12,9),3,21)
egg((2.8,0,86.2),(16.8,9.15,8.9),2.4,5,3.9)
egg((3,0,91),(14.5,7.2,5.35),2.35,7,2.55)
for s in [-1,1]:
    egg((21,s*12.2,89.4),(11.8,6.85,11.7),2.4,17,2.15,s*12)
    egg((17,s*13.6,94),(10.8,4.1,4.6),1.7,12,2,s*19)
    egg((2,s*7.45,82.3),(15.3,3.5,7.6),1.8,-3,2.8,s*5)
    egg((11,s*9.7,81.7),(8,3,7.5),1.9,9,2.4,s*20)
    # Superciliary arch
    tendon((8.9,s*3.5,102.1),(15.65,s*14.1,105.45),1.95,2.12,2.2)
    egg((14.65,s*9.4,105.5),(7.45,4.22,3.38),3.35,24,2.2,s*37)
    egg((11,s*11.5,96.35),(6.6,3.5,2.25),1.9,10,2,s*49)
    # A single skin curves up into a rolled helix. Both faces follow
    # the bowl so its wall stays continuous all the way to the tip.
    f,x,y,z=block((34,s*18,108.7),(20,14,14),3)
    u=.949*x+.315*z
    h=.949*z-.315*x
    t=np.clip((u+13)/29,0,1)
    half=7.4*(1-t**1.62)**.77+.85
    h=h-.8*np.sin(5*t)
    roll=np.clip((t-.1)*4,0,1)*np.clip((1-t)*2.7,0,1)
    edge=h/np.maximum(half,2)
    offset=3.12*roll*np.minimum((edge+.115)**2,1.22)
    n=s*y+5.7-14.8*t-2.24*np.sin(3*t)-offset
    wall=1.52+2.65*(1-t)**3+.92*np.exp(-((edge-.69)/.235)**2)*roll
    d=(np.sqrt(edge**2+(n/wall)**2)-1)*wall
    d=np.maximum(d,abs(h)-half)
    cap=u-15.5
    d=np.maximum(cap,d)+np.maximum(1.1-abs(d-cap),0)**2/4.4
    blend(f,np.maximum(-13-u,d),1.54)
    egg((25,s*14.1,105),(7.9,4.85,6.1),2.7,12,2,s*17)

# Sloping nasal pad and lateral alar slits
f,x,y,z=block((-13.2,0,90),(6,12,8),2)
width=np.clip(6.36+.58*z,3.15,8.05)
pad=((abs((x+.29*z-.029*y*y)/4.4)**2.35+abs(y/width)**2.55+abs(z/4.66)**2.45)**(1/2.45)-1)*4.55
blend(f,pad,1.14)
for s in [-1,1]:
    egg((-13.52,s*5.24,91.25),(2.86,2.27,2.47),1.14,0,2.2,s*29)
    egg((-15.61,s*5.52,91.76),(2.05,1.01,.97),-.29,-8,2,-s*44,s*30)
    tendon((-15.86,s*5.71,91.82),(-15.13,s*6.76,91.41),.89,.54,-.27)
    tendon((-15.13,s*6.76,91.41),(-13.42,s*7.66,90.35),.56,.27,-.24)
tendon((-18.02,0,92.2),(-16.93,0,87.55),.35,.46,-.23)
tendon((-16.93,0,87.55),(-13.7,0,83.5),.5,.51,-.27)
tendon((-13.7,0,83.5),(-13.25,0,77),.51,.48,-.28)
# The upper lip rises only above the canine. The commissure sinks into the cheek.
f,x,y,z=block((1,0,78),(21,20,9),1)
x=x+1
snarl=np.exp(-((x+6.9)/4.65)**2)
bottom=76.58-.049*(x+10)-.57*snarl+.35*np.exp(-((x+13)/3)**2)
top=78.21-.085*(x+10)+4.13*snarl-.98*np.exp(-((x+13)/3.2)**2)
corner=6.35+.43*np.maximum(x-4,0)
d=np.maximum(np.maximum(z+78-top,bottom-78-z),np.minimum(x+13.8,corner-abs(y)))
blend(f,np.maximum(d,x-18),-.54)
# Retract the outer lip to give the rising canine a clear silhouette.
for s in [-1,1]:
    egg((-10.58,s*10,80.1),(3.17,4.04,3.62),-.78)
    egg((-6.72,s*10.15,79.7),(3.34,4.83,3.66),-.72)
for s in [-1,1]:
    # Set the mandibular lip back behind the upper canine.
    egg((-5.7,s*9.55,75.9),(4.25,2.48,4.25),-.98)
    f,x,y,z=block((-6.45,s*9.26,78),(5,6,7),1)
    t=np.clip((4.65-z)/9.2,0,1)
    radius=1.91*(1-t)**.88+.24*t
    d=np.sqrt((x+.32-2.0*t*t)**2+(y*s-2.44*np.sin(t*1.98))**2+np.maximum(abs(z-.05)-4.6,0)**2)-radius
    blend(f,d,.18)
    f,x,y,z=block((-10.97,s*7.65,78),(4,6,5),1)
    t=np.clip((z+2.9)/5.85,0,1)
    radius=1.44*(1-t)**.86+.21*t
    d=np.sqrt((x+.32*np.sin(t*3.1)-.79*t*t)**2+(s*y-2.82*t*(2-t))**2+np.maximum(abs(z-.025)-2.925,0)**2)-radius
    blend(f,d,.19)

# Long low tail
loft([(154,111,108,1,0),(165,115,96,9.1,0),(179,107,91,7.7,1),(195,91,79,5.8,2),
      (214,76,68,3.9,3),(226,70,65,2.5,3),(231,67,64,1.6,3),(232.5,65.6,65.3,.2,3)],4)

def paw(x,y,size):
    egg((x+.1,y,5.8),(6.5*size,6*size,6.3),2,-12,2.3)
    egg((x+3.4,y,2.9),(4*size,5.5*size,3.5),1.55)
    for i in (-1.5,-.5,.5,1.5):
        a=x-(8.4-abs(i)*1.9)*size
        b=y+i*3.65*size
        egg((a,b,4.62),(5.45*size,2.12*size,6.47-abs(i)),.91,22,2.25,i*-4)
        egg((a+1.4,b,8.48-abs(i)*.9),(3.18,2.17,3.35),1.08,18)
        tendon((a+1.3,b,9.84-abs(i)*.8),(x+.2,b-1.08*i,11.6-abs(i)*.94),1.24,.89,.91)
        tendon((a-4*size,b,4),(a-7.25*size,b+i*.25,1.72),1.84,1.28,.56,.88)
    for i in (-1,0,1):
        tendon((x-13*size,y+3.65*i*size,2.8),(x-5*size,y+3.65*i*size,10.5),.98,.84,-.53)
for s in [-1,1]:
    near=s==-1
    def L(x,y,z):return (x,s*y,z)
    d=-3 if near else 5
    sh=L(56+d,21,87)
    el=L(67+2*d,22,58)
    egg(L(66+d,21,102),(26,10.5,13),5,55)
    egg(L(59+d,25,91),(12,8,15),3,42)
    egg(L(72+d,22,82),(13,9.7,24),4,-12+d*2)
    tendon(sh,el,12,7.5,4,.86)
    egg(L(63+1.4*d,26,74),(19,6,8),2.3,-63+d*2)
    wr=L(31 if near else 81,22.6,22)
    foot=L(26.4 if near else 81,22.6,9)
    tendon(el,wr,9.88,5.32,3.4,.85)
    tendon(L(el[0]-3,22,61),L(wr[0]+(4 if near else -2),22.6,29),7.45,4.64,2.9,.92)
    tendon(L(el[0]-3,27.2,57),L(wr[0]-.6,26,22),3.89,1.86,2,.94)
    tendon(L(el[0]+6,22,56),L(wr[0]+4.65,22.6,22),4.21,1.97,1.68,.84)
    egg(L(el[0]+2.6,21,60),(7,6,7.2),2.8)
    egg(wr,(6.72,5.95,6.02),1.85,15 if near else 0,2.6)
    tendon(wr,foot,5.51,6.14,2,.96)
    tendon(L(wr[0]+4.65,22.6,22),L(foot[0]+5,22.6,9),1.83,2,1.3)
    paw(foot[0],foot[1],1.17)
    hip=L(154 if near else 148,17,98)
    knee=L(141 if near else 122,17,62)
    hock=L(184 if near else 149,16.5,33)
    heel=L(179 if near else 139,16.5,9)
    egg(hip,(20,12,21),6,16)
    tendon(hip,knee,18,10,5,.75)
    egg(L(146 if near else 136,22,84),(26,9,13),3,61 if near else 52)
    tendon(L(164 if near else 158,16,96),L(knee[0]+13,20,62),12,7,3,.81)
    tendon(knee,L(hock[0]-2,16.5,31),10.38,4.72,3.1,.87)
    egg(L(knee[0]-6,18.5,62.6),(4.4,4.55,5),2,22)
    tendon(L(knee[0]+10,18,65),L(hock[0]-12,16.5,42),8.65,4.83,2.4,.84)
    tendon(L(knee[0]+14,16,65),L(hock[0]-(9 if near else 4),16,48),6.5,4.18,2.25,.95)
    # Recessed web between the tibia and the cord of the Achilles.
    tendon(L(hock[0]-(17 if near else 11),16.5,47),L(hock[0]+1,16.5,35),6.8,4.54,2.43,.46)
    tendon(L(hock[0]-(10 if near else 4),16.5,49),L(hock[0]+3.55,16.5,36),3.53,2.32,1.54,1.07)
    tendon(L(hock[0]+3.55,16.5,36),hock,3.15,4.7,1.65)
    egg(hock,(6.58,5.88,6.37),1.9,15,2.55)
    tendon(hock,heel,5.18,5.84,2,.98)
    tendon(L(hock[0]+4.55,16.5,34),L(heel[0]+4.52,16.5,10),2,1.95,1.24)
    paw(heel[0],heel[1],1.105)
    tendon(L(165 if near else 156,21,101),L(knee[0]+13,22,69),7,4.5,2,.9)
    egg(L(42,16,95),(16,4.3,4.4),2,-29,2,s*13)
    egg(L(56+d,27,94),(16,6.6,6.5),2.3,58)
    egg(L(74+d,27,86),(19,5.6,7),2.5,78)
    egg(L(157 if near else 148,25,87),(20,6,7.4),2.2,69 if near else 48)
field[:]=np.maximum(field,-zg)

# Dual surface nets. Each crossing contributes to four neighbouring cells.
def mesh_field(f):
    inside=f<0
    # Suppress isolated pockets in the lips, ears and toe creases.
    for rep in range(3):
        density=sum(np.roll(inside,shift,axis=axis).astype('i1') for axis in range(3) for shift in (-1,1))
        f[(density>=5)&~inside]=-.15
        f[(density<=1)&inside]=.15
        inside=f<0
    # Resolve ambiguous checkerboard faces at the grid scale.
    for _ in range(4):
        for axis in range(3):
            v=np.moveaxis(inside,axis,0)
            a,b,c,d=v[:,:-1,:-1],v[:,1:,:-1],v[:,1:,1:],v[:,:-1,1:]
            ids=np.where((a==c)&(b==d)&(a!=b))
            A=np.moveaxis(f,axis,0)
            for i,j,l in zip(*ids):
                tile=A[i,j:j+2,l:l+2]
                m=np.unravel_index(abs(tile).argmin(),tile.shape)
                tile[tile>0]=-.12
            inside=f<0
        # Repair diagonally opposed corners in a cube.
        import itertools
        cubes=[inside[i:i+inside.shape[0]-1,j:j+inside.shape[1]-1,l:l+inside.shape[2]-1] for i,j,l in itertools.product(range(2),repeat=3)]
        count=sum(c.astype('i1') for c in cubes)
        for i in range(4):
            m=((count==2)&cubes[i]&cubes[7-i])|((count==6)&~cubes[i]&~cubes[7-i])
            for x,y,z in zip(*np.where(m)):
                tile=f[x:x+2,y:y+2,z:z+2]
                if count[x,y,z]==6:tile[tile>0]=-.15
                else:tile[tile<0]=.15
        inside=f<0
    faces=[]; points=[]
    for axis in range(3):
        u,v,w=np.roll(np.eye(3,dtype=int),-axis,axis=0)
        inds=np.stack(np.nonzero(np.diff(inside,axis=axis)),axis=1)
        da=f[tuple(inds.T)]
        db=f[tuple((inds+u).T)]
        points.append(inds+(da/(da-db))[:,None]*u)
        quad=inds[:,None,:]-np.array([[0,0,0],v,v+w,w])
        quad[da>0]=quad[da>0,::-1]
        faces.append(np.ravel_multi_index(quad.transpose(2,0,1),f.shape))
    _,idx=np.unique(np.concatenate(faces),return_inverse=True)
    quads=idx.reshape(-1,4)
    idx=idx.ravel()
    counts=np.bincount(idx)
    pos=np.array([np.bincount(idx,np.repeat(q,4))/counts for q in np.concatenate(points).T]).T
    adj=np.roll(quads,1,axis=1).ravel()
    for a in [.47,.47,.46,.43,-.38,.45,-.38]:
        pos+=a*(np.array([np.bincount(idx,q[adj])/counts for q in pos.T]).T-pos)
    a,b,c=pos.T
    i,j,l=pos.astype(int).T
    def mix(q,t):return q[0]+(q[1]-q[0])*t
    def interp(g,J,L,t):
        return mix([mix([g[I,J[0],L[0]],g[I,J[1],L[1]]],t) for I in (i,i+1)],a-i)
    return np.column_stack((mix([xg[i,0,0],xg[i+1,0,0]],a-i),interp(yg,[j,j+1],[0,0],b-j),interp(zg,[0,0],[l,l+1],c-l))),quads



pos,quads=mesh_field(field)
# Smooth the sampled skin before modelling the muscle insertions.
x,y,z=pos.T
def anatomy(P,Q):
    X,Y,Z=P.T.copy()
    normals=np.zeros_like(P)
    a,b,c,d=P[Q].transpose(1,0,2)
    fn=np.cross(c-a,d-b)
    for ids in Q.T:np.add.at(normals,ids,fn)
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1.e-8)
    nx,ny,nz=normals.T
    def ramp(t):return np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
    R=abs(Y)
    # Longissimus columns, dorsal furrow, sternum and abdominal tuck
    back=ramp((X-52)/27)*ramp((170-X)/21)*ramp((Z-106)/10)*ramp(nz*2)
    P[:,2]+=back*(1.69*np.exp(-((R-6.6)/5.35)**2)-1.03*np.exp(-(Y/1.93)**2))
    P[:,2]+=1.85*ramp(-nz*1.6)*np.exp(-((X-116)/16)**2-((Z-74)/13)**2)
    chest=ramp((X-36)/7)*ramp((78-X)/14)*ramp((91-Z)/10)*ramp((Z-50)/9)
    cleft=chest*(2.9*np.exp(-(Y/2.05)**2)-1.68*np.exp(-((R-7)/4.7)**2))
    P[:,0]+=cleft*ramp(-nx*1.8)
    P[:,2]+=cleft*ramp(-nz*1.8)
    for s in (-1,1):
        near=s<0
        h=-3 if near else 5
        ids=np.where((s*Y>0)&(X>5)&(X<200))[0]
        x,y,z=X[ids],R[ids],Z[ids]
        outward=s*ny[ids]
        disp=np.zeros_like(x)
        # Endpoints in profile, half-width, relief, curvature and inner limit.
        def stroke(a,b,c,d,w,height,curve=0,base=21,mask=1):
            u,v=c-a,d-b
            length=np.hypot(u,v)
            t=((x-a)*u+(z-b)*v)/length**2
            arch=4*t*(1-t)
            off=((z-b)*u-(x-a)*v)/length-curve*arch
            i=np.where((arch>0)&(abs(off)<3*w)&(y>base))[0]
            width=w*(.54+.46*arch[i])
            taper=np.sin(np.pi*t[i])**(1.05 if height>0 else .82)
            gain=ramp((y[i]-base)/4)*ramp((outward[i]+.06)/.65)
            disp[i]+=height*taper*np.exp(-(off[i]/width)**2)*gain*(mask if np.isscalar(mask) else mask[i])
        # Jaw, temporal fossa, sternocephalicus and trapezius
        stroke(13,82,29,95,5,.99,-2,12)
        stroke(13,88,30,96,1.4,-.54,-1.5,13)
        stroke(12,105,29,105,3.8,.68,2,10)
        neck=ramp((29-y)/6)
        for group in [(26,101,53,72,4.6,2.43,-3.35),(28,96,52,69,1.57,-2.14,-4.32),
            (29,104,51,78,1.76,-2.2,-.72),(37,101,73,126,5.4,2.1,4),
            (35,98,67,118,1.55,-1.77,3.2),(40,88,56,61,4.5,1.9,-2)]:
            stroke(*group,10,neck)
        # Scapular spine, supraspinatus, infraspinatus, deltoid heads,
        # biceps and the two visible heads of the triceps
        def arm(a,b,c,d,w,m,bow=0,base=21):
            stroke(a+h,b,c+h,d,w,m*(1 if near else 1.09),bow,base)
        arm(49,90,74,122,5.1,1.8,1,17)
        arm(51,87,76,124,1.74,-1.15,1.85,18)
        arm(53,87,79,123,2.91,1.08,-1.36,19)
        arm(57,87,81,120,1.54,-1.28,-3.7)
        arm(59,85,86,117,5,2.16,.6)
        arm(63,80,87,113,1.68,-2.13,-1.15)
        arm(49,90,66,73,4.3,2.04,-2)
        arm(52,94,67,77,1.35,-1.85,-1.3)
        arm(54,96,72,79,4.5,1.85,-1)
        arm(50,83,64,60,4.3,1.84,-1.9,17)
        arm(53,87,67,60,1.55,-2.33,-.55)
        arm(58,87,69,60,4.3,2.05,.44)
        arm(62,88,71,60,1.46,-2.36,1.16)
        arm(79,101,69+h,58,5.25,2.39,1.86)
        arm(88,103,73+h,58,1.55,-2.14,.4)
        arm(86,93,77+h,66,3.6,1.31,1)
        # Latissimus, serratus, ribs and oblique
        trunk=ramp((29-y)/6)
        def flank(a,b,c,d,w,m,bow=0,base=10):stroke(a,b,c,d,w,m,bow,base,trunk)
        flank(76+h,80,139,113,7.6,2.12,3)
        flank(79+h,77,131,110,1.74,-1.62,2.67)
        flank(79,113,143,114,2.1,-.92,-3.6)
        for j in range(6):
            a=82+h*.48+j*5.87
            b=66+.45*j*j
            top=86+j*3.4
            flank(a,b,a+7.5,top,1.27,-.98,-2.5)
            flank(a+1.6,b+3,a+10.6,top,2.88,1.02,-2.1)
            if j<4:flank(a-3,b+6.5,a+9,top+1.5,2.16,1,.72,16)
        flank(93,65,137,99,1.5,-1.76,-2.9,7)
        flank(95,64,136,94,3.95,1.56,-3.1,7)
        # Iliac crest, gluteals, quadriceps, biceps femoris,
        # semitendinosus and medial adductors
        k=141 if near else 122
        hock=184 if near else 149
        def leg(a,b,c,d,w,m,bow=0,base=18):
            def shift(v):return 0 if near else -19+12*np.clip((v-62)/43,0,1)
            stroke(a+shift(b),b,c+shift(d),d,w,m*(1.06 if near else .96),bow,base)
        leg(129,105,170,110,7.4,2.48,3,16)
        leg(132,105,167,101,1.85,-1.81,-3.2)
        leg(130,93,139,61,4.51,1.85,-2.01,14)
        leg(141,59,140,99,1.55,-1.61,3,16)
        leg(141,60,148,103,5.4,2.19,2.9)
        leg(143,58,155,104,1.77,-2.42,2.14)
        leg(146,59,161,106,5.5,2.45,1.42)
        leg(150,58,166,105,1.6,-1.98,-.88)
        leg(151,60,171,104,4.7,1.67,-.9)
        leg(155,62,172,100,1.51,-1.88,-2.7,16)
        leg(157,65,174,103,3.2,1.33,-4,13)
        inside=ramp(-outward*1.6)*ramp((14-y)/6)*ramp((z-56)/9)
        line=x-k-(z-62)*(.39 if near else .66)
        disp+=inside*np.exp(-((z-79)/15)**2)*(1.23*np.exp(-((line-5)/5)**2)-1.07*np.exp(-(line/1.75)**2))
        stroke(k-9,69,k-1,56,1.28,-1.04,1.48,14)
        stroke(k-8,66,k-4,58,3.1,1.12,-1,14)
        for a,w,m,bow in [(3,3.5,1.28,-2.9),(3,1.4,-1.99,-1.32),
                             (8,4.15,2.04,1.7),(12,1.35,-1.78,2.92),
                             (16,3.2,1.39,4.86)]:
            stroke(k+a,63,hock,33,w,m,bow,12)
        # Forearm fan narrows to the carpus.
        wrist=31 if near else 81
        elbow=61 if near else 77
        for a,b,w,m,c in [(-8,-3,2.75,1.25,-.6),(-5,-1.5,1.23,-1.1,-1.72),
                           (-2.7,-.5,2.37,1.2,-1.66),(0,.75,1.28,-1.42,.33),
                           (3,1.85,2.34,1.24,.94),(6,3,1.1,-1.14,.6),
                           (8,3.5,2.18,.83,.8)]:
            stroke(elbow+a*1.17,62,wrist+b*1.35,22,w*1.17,m*(1 if near else 1.1),c,18)
        for joint,foot,top,base in [(wrist,26.4 if near else 81,22,18),(hock,179 if near else 139,33,10)]:
            stroke(joint-3,top+2,foot-2,8,1.65,.79,.38,base)
            stroke(joint-.55,top-1,foot+1,7,1.02,-.81,.44,base)
            stroke(joint-3.6,top,joint+4,top+1,2.18,1.1,-.32,base)
        # Veins cross the grain of the large muscle bellies.
        arm(48,88,67,102,1.05,.91,-2.9)
        arm(53,90,57,99,.98,.69,-.75)
        stroke(elbow-6,56,wrist+10 if near else wrist-2,33,.93,.67,1.5,21)
        leg(136,70,155,90,1.06,.78,3.3)
        leg(142,81,150,86,.97,.68,.78)
        N=normals[ids].copy()
        N[:,0]*=.28
        N[:,2]*=.28
        N[:,1]=np.sign(N[:,1])*(.65+.35*abs(N[:,1]))
        P[ids]+=N*disp[:,None]
    fair(P,Q,.42*ramp((X-10)/18),4)

# Local fairing, masked to the pinnae, carpi and forearms.
def fair(pos,faces,weight,passes):
    ids=faces.ravel()
    adj=np.roll(faces,1,axis=1).ravel()
    count=np.bincount(ids)
    for _ in range(passes):
        mean=np.stack([np.bincount(ids,q[adj])/count for q in pos.T],1)
        pos+=weight[:,None]*(mean-pos)
wrist=np.clip((64-z)/15,0,1)*np.clip((z-9)/9,0,1)*np.clip((95-x)/9,0,1)
fair(pos,quads,.49*wrist,16)
pin=np.clip((abs(y)-14)/4,0,1)*np.clip((z-97)/5,0,1)*np.clip((x-18)/6,0,1)*np.clip((52-x)/5,0,1)
fair(pos,quads,.54*pin,28)
# Fair both sides together along the rim, with a gradual falloff at the root.
pin=np.clip((abs(y)-16)/5,0,1)*np.clip((z-100)/6,0,1)*np.clip((x-21)/7,0,1)*np.clip((54-x)/5,0,1)
for _ in range(9):
    fair(pos,quads,.53*pin,1)
    fair(pos,quads,-.39*pin,1)
anatomy(pos,quads)
# Smooth the enamel continuously across the two curved tapers.
enamel=np.exp(-((x+8)/5.7)**6-((z-77)/5.3)**6)*np.clip((abs(y)-6)/2,0,1)
for _ in range(4):
    fair(pos,quads,.46*enamel,1)
    fair(pos,quads,-.32*enamel,1)
# Contract the skin in short folds above the exposed tooth.
r=abs(y)
d=x+.53*(z-86)+.04*(z-86)**2
mask=np.exp(-((z-86.8)/4.6)**2)*np.clip((r-3)/5,0,1)
for offset,strength in [(-6.4,.88),(-2.95,.7),(.3,.41)]:
    y+=np.sign(y)*mask*strength*(.48*np.exp(-((d-offset-1.19)/1.18)**2)-np.exp(-((d-offset)/.86)**2))
# Replace each orbital surface with continuous edge loops. Keep the iris
# and pupil in the same manifold as the lids, even under the brow.
def orbit(P,Q,s):
    a,b=.63,np.sqrt(1-.63**2)
    X,Y,Z=P.T
    X=X-10.25
    Y=s*Y-11.1
    Z=Z-99.45
    U=a*X+b*Y
    N=-b*X+a*Y
    H=Z-.22*U
    cut=(U[Q].mean(1)/6.55)**2+(H[Q].mean(1)/4.45)**2<1
    cut&=N[Q].mean(1)>-4.9
    edges={}
    for row in Q[cut]:
        for i,j in zip(row,np.roll(row,-1)):
            if (j,i) in edges:del edges[j,i]
            else:edges[i,j]=1
    nxt=dict(edges.keys())
    rim=[next(iter(nxt))]
    while nxt[rim[-1]]!=rim[0]:
        rim.append(nxt[rim[-1]])
        assert len(rim)<=len(nxt)
    rim=np.asarray(rim)
    m=len(rim)
    print('patch',s,m,len(edges),N[rim].min(),N[rim].max(),flush=True)
    assert m==len(edges) and m%2==0
    ang=np.unwrap(np.arctan2(H[rim]/4.45,U[rim]/6.55))
    theta=np.arange(m)*np.sign(ang[-1]-ang[0])*2*np.pi/m
    theta+=np.mean(ang-theta)
    ct,st=np.cos(theta),np.sin(theta)
    def coords(u,h,n):
        return np.stack([10.25+a*u-b*n,s*(11.1+b*u+a*n),99.45+h+.22*u],1)
    loops=[]
    def ring(rx,rz,depth,shape):
        u=rx*ct
        h=rz*st*(1-shape*ct**2)
        n=depth-.086*u*u-.08*h-1.18-.26*st
        return coords(u,h,n)
    outer=ring(4.57,2.34,.06,.19)
    for t in [.24,.49,.74]:
        q=(1-t)*P[rim]+t*outer
        for j in range(3):q=.5*q+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
        loops.append(q)
    loops.append(outer)
    # raised rim, crease and waterline
    for spec in [(4.02,1.79,.25,.28),(3.83,1.56,.47,.36),(3.71,1.45,.43,.4),
                 (3.64,1.38,.28,.43),(3.61,1.35,.02,.43),(3.58,1.33,-.52,.43)]:
        loops.append(ring(*spec))
    u=3.54*ct
    h=1.31*st*(1-.43*ct**2)
    v=h+.22*u
    # Rays from the pupil are clipped where the iris runs under a lid.
    du,dv=u+.76,v+.20
    radius=np.hypot(du,dv)
    def globe(t,depth):
        p=-.76+du*t
        q=-.20+dv*t
        loops.append(coords(p,q-.22*p,-1.39-.094*(p*p+q*q)-depth-.205*(q-.22*p)))
    globe(1,.35)
    globe(.985,.14)
    globe(.96,0)
    margin=np.minimum(.96*radius,2.02)-1.02
    for fac,depth in [(.89,0),(.74,0),(.65,.21),(.53,.22),(.41,.035)]:
        globe((1.02+fac*margin)/radius,.55*depth*np.clip((radius-1.42)/.43,0,1))
    # Turn a narrow circular seat within the iris, undercutting the bezel.
    for r,depth in [(1.02,-.015),(.98,.01),(.954,.17),(.93,.62),(.79,.72),(.36,.78)]:
        globe(r/radius,depth)
    faces=[]
    prev=rim
    for j,loop in enumerate(loops):
        new=len(P)+j*m+np.arange(m)
        faces.extend(np.stack([prev,np.roll(prev,-1),np.roll(new,-1),new],1))
        prev=new
    center=len(P)+len(loops)*m
    for j in range(0,m,2):
        faces.append([prev[j],prev[j+1],prev[(j+2)%m],center])
    bound=rim.copy()
    P=np.vstack([P,*loops,loops[-1].mean(0)])
    Q=np.vstack([Q[~cut],faces])
    used=np.zeros(len(P),bool)
    used[Q]=True
    weight=np.zeros(len(P))
    weight[Q[np.any(np.isin(Q,bound),axis=1)]]=.45
    weight[bound]=.66
    P=P[used]
    Q=(used.cumsum()-1)[Q]
    fair(P,Q,weight[used],8)
    return P,Q
for side in [-1,1]:
    pos,quads=orbit(pos,quads,side)
x,y,z=pos.T
x+=3.65*np.exp(-((x-45)/8)**2-((z-65)/9)**2)
# Discard any disconnected sub-voxel pieces left inside the toe cuts.
links=[[] for v in pos]
for i,j in zip(quads.ravel(),np.roll(quads,1,axis=1).ravel()):links[i].append(j)
keep=np.zeros(len(pos),bool)
stack=[int(x.argmin())]
while stack:
    i=stack.pop()
    if not keep[i]:
        keep[i]=True
        stack.extend(links[i])
quads=(keep.cumsum()-1)[quads[keep[quads[:,0]]]]
pos=pos[keep]
floor_z=pos[:,2].min()
origin_x=.5*(pos[:,0].max()+pos[:,0].min())
pos[:,2]-=floor_z
pos[:,0]-=106
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
mesh=bpy.data.meshes.new('Hound clay')
mesh.from_pydata(pos.tolist(),[],quads.tolist())
mesh.update()
mesh.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype=bool))
obj=bpy.data.objects.new('Emblem_Hound',mesh)
scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
import bmesh
bm=bmesh.new()
bm.from_mesh(mesh)
print('Geometry',len(quads),pos.ptp(axis=0) if hasattr(pos,'ptp') else np.ptp(pos,axis=0),'nonmanifold',sum(not v.is_manifold for v in bm.verts),'Euler',len(bm.verts)-len(bm.edges)+len(bm.faces),time.time()-start,flush=True)
bm.verts.ensure_lookup_table()
seen=set()
for v in bm.verts:
    if v.index in seen:continue
    stack=[v]; seen.add(v.index); n=0
    while stack:
        cur=stack.pop(); n+=1
        for e in cur.link_edges:
            w=e.other_vert(cur)
            if w.index not in seen:seen.add(w.index);stack.append(w)
    print('Geometry shell',n,tuple(round(x,1) for x in v.co))
print('Geometry issues',[(tuple(round(x,1) for x in v.co),len(v.link_faces)) for v in bm.verts if not v.is_manifold][:12],flush=True)
from mathutils.bvhtree import BVHTree
bm.faces.ensure_lookup_table()
tree=BVHTree.FromBMesh(bm)
print('CHECK overlaps',[(tuple(round(t,2) for t in bm.faces[i].calc_center_median()),i,j) for i,j in tree.overlap(tree) if not set(bm.faces[i].verts).intersection(bm.faces[j].verts)][:10])
print('Geometry intersections',sum(1 for i,j in tree.overlap(tree) if not set(bm.faces[i].verts).intersection(bm.faces[j].verts)),flush=True)
bm.free()

def mat(ob,g):
    m=bpy.data.materials.new(ob.name+' grey')
    m.diffuse_color=(g,g,g,1)
    m.roughness=.66
    ob.data.materials.append(m)
mat(obj,.21)
stage=bpy.data.curves.new('Backdrop','CURVE')
stage.dimensions='2D'
stage.fill_mode='BOTH'
border=stage.splines.new('POLY')
border.points.add(3)
for point,(a,b) in zip(border.points,[(-1500,-1500),(1500,-1500),(1500,1500),(-1500,1500)]):
    point.co=(a,b,0,1)
border.use_cyclic_u=True
floor=bpy.data.objects.new('Studio floor',stage)
floor.location.z=-.04
scene.collection.objects.link(floor)
floor.hide_set(True)
mat(floor,.06)
world=bpy.data.worlds.new('Soft fill')
scene.world=world
world.color=(.32,)*3
def aim(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,size,power):
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object
    l.name=name
    l.data.energy=power
    l.data.shape='DISK'
    l.data.size=size
    aim(l,(0,0,60))
light('Softbox',(-169,-88,308),64,1280000)
light('Strip',(168,48,215),65,1350000)
light('Eye fill',(-260,-196,99),112,230000)
light('Grazing fill',(194,-94,93),73,411000)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_end=2000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=2 if draft else 8
scene.cycles.use_denoising=True
scene.cycles.max_bounces=1
scene.cycles.use_fast_gi=True
scene.cycles.ao_bounces=1
world.light_settings.distance=40
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=68 if draft else 100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
views={'left':((2,0,65),(0,-1,0),274),'front':((-40,0,65),(-1,0,0),269),
       'three-quarter':((-9,0,62),(-.49,-1,.27),292),'top':((2,0,0),(0,0,1),270),
       'head':((-91,0,92),(-.87,-1,.14),108),'head_front':((-91,0,92),(-1,0,.015),105),
       'head_side':((-91,0,93),(0,-1,0),105)}
for name in ('three-quarter','head','head_front','head_side','left','front'):
    target,direction,width=views[name]
    if name=='top':continue
    scene.render.resolution_percentage=68 if draft else 100
    if args and name not in args and 'all' not in args:continue
    cam.location=Vector(target)+Vector(direction)*500
    aim(cam,target)
    cam.data.ortho_scale=width
    scene.render.filepath='//muscle_grey.png' if name=='three-quarter' and not draft else str(root/(name+'.png'))
    if name=='three-quarter' and not draft:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                region=area.spaces.active.region_3d
                region.view_distance=270
                region.view_location=(0,0,60)
                region.view_rotation=cam.rotation_euler.to_quaternion()
                area.spaces.active.overlay.show_overlays=False
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'hound.blend'))
    scene.render.filepath=str(root/(('study_'+name if draft else {'three-quarter':'muscle_grey','left':'muscle_left'}.get(name,name))+'.png'))
    if time.time()-start>63:break
    bpy.ops.render.render(write_still=True)
    print('Done',name,time.time()-start,flush=True)


