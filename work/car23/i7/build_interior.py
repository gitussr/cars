"""Parts D, E, S, R, C, O and P. Interior coordinates in mm along Blender X (right), Y (forward), Z (up)."""
from pathlib import Path
import os, math, tempfile, subprocess, struct
from math import sin, cos, pi, radians, sqrt
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

base=Path(__file__).resolve().parent
os.chdir(base)
output=base/'interior'
output.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
with bpy.data.libraries.load(str(base/'car23.blend'),link=False) as (src,dst):
    dst.objects=src.objects
for ob in dst.objects:
    scene.collection.objects.link(ob)
bpy.context.view_layer.update()
body=[o for o in dst.objects if o.type=='MESH']

def world_mm(o):
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    m=np.array(o.matrix_world)
    return (v.reshape(-1,3)@m[:3,:3].T + m[:3,3])*1000


def measure():
    meshes={o.name:world_mm(o) for o in body}
    # If the shell has no floor or firewall, retain those readings as unknown.
    readings={}
    for key in ('floor','bulkhead','firewall'):
        parts=[v for n,v in meshes.items() if key in n.lower()]
        readings[key]=None if not parts else np.vstack(parts).max(0).tolist()
    for side in ('L','R'):
        v=meshes['Door_'+side]
        readings[side]=abs(v[(v[:,1]>0)&(v[:,1]<400),0]).min()
    for n in ('Windscreen','Roof'):
        v=meshes[n]
        readings[n]=v[(abs(v[:,0])<670)&(v[:,1]<400)&(v[:,1]>0),2].min()
    v=meshes['Roll_Cage']
    readings['bar']=v[(v[:,1]>300)&(v[:,2]<1000),1].min()
    print('Space mm:',{n:round(float(v)) if np.isscalar(v) else v for n,v in readings.items()},flush=True)
    return readings

space=measure()
# The placeholder cage belongs to the appended copy only.
old=bpy.data.objects['Roll_Cage']
body.remove(old)
bpy.data.objects.remove(old,do_unlink=True)
# Work in elevation (right, up, projection towards driver) relative to the fascia.
Y0=min(92.,float(space['bar'])-310.)
TOP=min(962.,float(space['Windscreen'])-60.)
assert min(space['L'],space['R'])>675 and TOP<=space['Roof']+20
group=bpy.data.collections.new('D  |  Instruments and steering')
scene.collection.children.link(group)
created=[]
identity=np.eye(3)
def turn(deg):
    c,s=cos(radians(deg)),sin(radians(deg))
    return np.array(((c,-s,0),(s,c,0),(0,0,1)))
def tilt(deg):
    c,s=cos(radians(deg)),sin(radians(deg))
    return np.array(((1,0,0),(0,c,-s),(0,s,c)))
def xyz(a):
    return np.asarray(a)[...,[0,2,1]]*[1,-1,1]

class Mesh:
    def __init__(self,name,pivot=(0,0,0),frame=identity):
        self.name,self.pivot,self.frame=name,np.array(pivot),frame
        self.v=[];self.q=[];self.transform=identity;self.offset=np.zeros(3)
        self.light=[];self.pen=1
    def place(self,offset=(0,0,0),matrix=identity):
        self.offset=np.array(offset);self.transform=matrix
    def points(self,pts):
        a=len(self.v)
        self.v.extend((np.asarray(pts)@self.transform.T+self.offset).tolist())
        return np.arange(a,len(self.v))
    def quad(self,q):
        self.q.append(q); self.light.append(self.pen)
    def bridge(self,a,b,wrap=True):
        for j in range(0 if wrap else 1,len(a)):
            self.quad((a[j-1],a[j],b[j],b[j-1]))
    def cap(self,ring,n):
        # Coons patch from the four arcs. Keep the boundary indices shared.
        m=len(ring)//2-n
        v=np.array([self.v[i] for i in ring]+[self.v[ring[0]]])
        a,b,c,d=v[:n+1],v[n:n+m+1],v[n+m:2*n+m+1][::-1],v[2*n+m:][::-1]
        u=np.linspace(0,1,n+1)[:,None]
        last=ring[:n+1]
        for j in range(1,m+1):
            t=j/m
            row=a*(1-t)+c*t+(1-u)*(d[j]-a[0]*(1-t)-c[0]*t)+u*(b[j]-a[n]*(1-t)-c[n]*t)
            if j==m:ids=ring[n+m:2*n+m+1][::-1]
            else:
                k=len(self.v);self.v.extend(row[1:-1].tolist())
                ids=[ring[-j],*range(k,k+n-1),ring[n+j]]
            self.bridge(last,ids,False);last=ids
    def loft(self,rows,n=None,loop=False):
        ids=[self.points(p) for p in rows]
        for a,b in zip(ids,ids[1:]):self.bridge(a,b)
        if loop:self.bridge(ids[-1],ids[0])
        if n:
            self.cap(ids[0],n);self.cap(ids[-1],n)
        return ids
    def lathe(self,x,z,profile,N=32,loop=False):
        angles=np.arange(N)*2*pi/N-pi*.75
        self.loft([np.column_stack((x+r*np.cos(angles),z+r*np.sin(angles),np.full(N,d)))
                   for r,d in profile],None if loop else N//4,loop)
    def disc(self,x,z,r,d,h,N=24,b=.5):
        b=min(b,h*.38,r*.28)
        self.lathe(x,z,[(r-b,d),(r,d+b),(r,d+h-b),(r-b,d+h)],N)
    def ring(self,x,z,r,w,d,h,N=48):
        b=min(h*.35,w*.27)
        self.lathe(x,z,[(r-b,d),(r,d+b),(r,d+h-b),(r-b,d+h),(r-w+b,d+h),(r-w,d+h-b),(r-w,d)],N,True)
    def panel(self,x,z,w,h,r,profile,n=8,m=4,k=4,loop=False,skew=0):
        rows=[]
        for inset,d in profile:
            rr=r-inset
            assert rr>0 and min(w,h)>=2*r
            row=[]
            for j,(sx,sz) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
                cx=x+sx*(w/2-r);cz=z+sz*(h/2-r)
                for i in range(k//2,k):
                    a=pi*(1+(j+i/k)/2)
                    row.append((cx+rr*cos(a),cz+rr*sin(a)))
                count=n if j%2==0 else m
                for i in range(count):
                    t=i/count
                    if j%2==0:row.append((cx-2*sx*(w/2-r)*t,cz+sz*rr))
                    else:row.append((cx+sx*rr,cz-2*sz*(h/2-r)*t))
                for i in range(k//2):
                    a=pi*(1+(j+1+i/k)/2)
                    row.append((cx-2*sx*(w/2-r)*(j%2==0)+rr*cos(a),cz-2*sz*(h/2-r)*(j%2==1)+rr*sin(a)))
            rows.append([(a+skew*(b-z),b,d) for a,b in row])
        self.loft(rows,None if loop else n+k,loop)
    def box(self,x,z,w,h,d,t,r=2,b=.5,n=4,m=2,k=2,skew=0):
        b=min(b,t*.4,r*.8)
        self.panel(x,z,w,h,r,[(b,d),(0,d+b),(0,d+t-b),(b,d+t)],n,m,k,skew=skew)
    def trim(self,x,z,w,h,r,d,t,s,n=12,m=5,skew=0):
        b=min(s*.28,t*.35)
        self.panel(x,z,w,h,r,[(b,d),(0,d+b),(0,d+t-b),(b,d+t),(s-b,d+t),(s,d+t-b),(s,d)],n,m,4,True,skew)
    def finish(self,axis=None):
        v=xyz(np.asarray(self.v))*.001
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(v.tolist(),[],self.q)
        mesh.update()
        assert not mesh.validate(),self.name
        bm=bmesh.new();bm.from_mesh(mesh)
        bad=sum(not e.is_manifold for e in bm.edges)
        if bad: print('Non-manifold edges:',self.name,bad,flush=True)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free();mesh.update()
        assert all(p.loop_total==4 for p in mesh.polygons),self.name
        flat=sum(p.area==0 for p in mesh.polygons)
        if flat: print('Zero area:',self.name,flat,flush=True)
        ob=bpy.data.objects.new(self.name,mesh)
        group.objects.link(ob); ob.parent=bpy.data.objects['INTERIOR']
        ob.location=(xyz(self.pivot)+[0,Y0,TOP-990])*.001
        ob.rotation_euler=Matrix(xyz(self.frame.T).T[:,[0,2,1]]*[1,-1,1]).to_euler()
        if axis:
            ob['Rotation axis']='Local '+axis
            ob.lock_rotation=tuple(c!=axis for c in 'XYZ')
            ob.lock_location=(True,)*3
        ob.show_wire=ob.show_all_edges=True
        created.append((ob,np.asarray(self.light,'u1')))
        return ob

fontdir=Path(os.environ['WINDIR'])/'Fonts'
bold=bpy.data.fonts.load(str(fontdir/'arialbd.ttf'))
heavy=bpy.data.fonts.load(str(fontdir/'ariblk.ttf'))
glyphs={}
def lettering(g,label,x,z,d,w,h,depth=.9,slant=0):
    key=(label,h>40)
    if key not in glyphs:
        cu=bpy.data.curves.new('outline','FONT')
        cu.font=heavy if h>40 else bold
        cu.body=label;cu.resolution_u=4;cu.fill_mode='BOTH'
        obj=bpy.data.objects.new('outline',cu);scene.collection.objects.link(obj)
        temp=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bm=bmesh.new();bm.from_mesh(temp)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        bm.verts.index_update()
        coords=np.array([v.co[:2] for v in bm.verts])
        # Recover the contour, retriangulate and retain even-odd fill.
        from mathutils.geometry import delaunay_2d_cdt
        edges=[tuple(v.index for v in e.verts) for e in bm.edges if e.is_boundary]
        nodes,_,tris,*_=delaunay_2d_cdt([Vector(p) for p in coords],edges,[],0,1e-6)
        a,b=coords[edges].transpose(1,0,2)
        coords=np.asarray(nodes)
        tx,ty=coords[tris].mean(1).T[:,:,None]
        hit=(a[:,1]>ty)!=(b[:,1]>ty)
        crossing=a[:,0]+(ty-a[:,1])*(b[:,0]-a[:,0])/np.where(hit,b[:,1]-a[:,1],1)
        faces=[tuple(f) for f,inside in zip(tris,(hit & (tx<crossing)).sum(1)%2) if inside]
        glyphs[key]=((coords-coords.min(0))/np.ptp(coords,axis=0)-.5,faces)
        bm.free();bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(cu);bpy.data.meshes.remove(temp)
    uv,faces=glyphs[key]
    # Split the planar outline fill into quads about face centres and shared midpoints.
    points=list(uv);mid={};boundary={};quads=[]
    for f in faces:
        c=len(points);points.append(uv[list(f)].mean(0))
        ids=[]
        for i,j in zip(f,f[1:]+f[:1]):
            k=tuple(sorted((i,j)))
            if k not in mid:
                mid[k]=len(points);points.append((uv[i]+uv[j])*.5)
                boundary[k]=mid[k]
            else:boundary.pop(k)
            ids.append(mid[k])
        for i,a in enumerate(f):quads.append((a,ids[i],c,ids[i-1]))
    u,v=np.array(points).T
    g.pen=2
    a,b=[g.points(np.column_stack((x+u*w+slant*v*h,z+v*h,np.full(len(u),t)))) for t in (d,d+depth)]
    for q in quads:
        for arr in [a,b]:g.quad(tuple(arr[i] for i in q))
    for (i,j),k in boundary.items():
        g.bridge(a[[i,k,j]],b[[i,k,j]],False)
    g.pen=1


def fastener(g,x,z,d,r=5):
    g.ring(x,z,r,1.1,d,1.7,20)
    g.disc(x,z,r-1.05,d,2.1,16)
    g.box(x,z,r,1,d+2.1,.45,.32,.1,n=2,m=1)

def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)

def padded_top(g):
    # Transverse sections through the toe roll, recessed fascia, visor and crown.
    # The last sections turn down to tuck under the door shoulders.
    rows=[]
    for x in np.r_[-811,-809,-804,-796,-785,np.arange(-770,771,14),785,796,804,809,811]:
        edge=smooth(655,790,abs(x))
        corner=np.interp(abs(x),[785,796,804,809,811],[0,2,7,14,24])
        driver=1-smooth(48,190,x)
        cheek=smooth(471,553,x)*(1-edge)
        lip=916+24*driver-104*cheek-116*edge-corner
        depth=(60+31*driver+4*cheek)*(1-edge)+30*edge
        crown=992+40*np.exp(-((x+265)/264)**2)+20*np.exp(-((x-338)/182)**2)
        crown=min(crown,1011+25*(1-smooth(370,455,abs(x))))
        crown-=86*edge+corner
        low=640+edge*37+corner
        f=-4-22*edge-corner
        back=-285+corner
        # Each end of the section has a rounded return.
        path=[(back+24,low),(-210,low),(-140,low),(-80,low),(f-12,low+2),
              (f,low+6),(f+6,low+13),(f+7,low+21),(f+4,low+27),(f,low+31)]
        path.extend((f,z) for z in np.linspace(low+34,lip-12,13))
        path.extend([(f+2,lip-6),(f+8,lip-2),(f+depth*.5+5,lip),
                     (f+depth-4,lip+2),(f+depth+3,lip+6),(f+depth+7,lip+13)])
        h=crown-lip
        path.extend([(f+depth+8,lip+h*.41),(f+depth+6,lip+h*.62),
                     (f+depth,lip+h*.79),(f+depth-10,lip+h*.91),
                     (f+depth-24,crown-2)])
        rear=1013-98*edge-corner
        path.extend((d,crown+(rear-crown)*smooth(0,1,t)) for t,d in
                    zip(np.linspace(0,1,15),np.linspace(f+depth-39,back,15)))
        path.extend((back,z) for z in np.linspace(rear-12,low+24,15))
        path.extend([(back+3,low+13),(back+11,low+4)])
        rows.append([(x,z,d) for d,z in path])
    # Close each end between the top and bottom radii.
    g.loft([np.roll(row,2,axis=0) for row in rows],10)

    # Thin scuttle over the horizontal cage member. The side returns disappear
    # below the existing belt sheet as the windscreen curves back at its ends.
    shelf=Mesh('E01   Windscreen apron')
    rows=[]
    for x in np.linspace(-644,644,93):
        side=smooth(355,455,abs(x))
        end=655-.00041*x*x-12*side
        height=1050-.000033*x*x-3*side+4*smooth(475,600,abs(x))
        path=[]
        for y in np.linspace(Y0+285,end,23):
            # Lift the shoulders before the belt sheet starts, spanning
            # the triangular recesses either side of the raised centre.
            rise=smooth(448,end,y)*(1-side)+side*(.72*smooth(365,448,y)+.28*smooth(448,end,y))
            z=1013+(height-1013)*rise
            path.append((x,z,Y0-y))
        rows.append(path+[(a,b-9+5*side,c) for a,b,c in path[::-1]])
    shelf.loft(rows,22)
    # Rolled corner infills between the end pads and the movable door caps.
    for s in (-1,1):
        rows=[]
        for y,drop in [(42,19),(44,11),(49,5),(56,1),*((y,0) for y in np.linspace(64,454,21))]:
            row=[]
            for x in np.linspace(605,674,9):
                z=965+14*smooth(66,365,y)+6*smooth(605,670,x)-9*smooth(325,400,y)
                z-=drop+4*smooth(664,674,x)
                row.append((s*x,z+990-TOP,Y0-y-19*smooth(610,674,x)))
            rows.append(row+[(a,b-35+drop*.65,c) for a,b,c in row[::-1]])
        shelf.loft(rows,8)
    shelf.finish()

def fascia():
    g=Mesh('D01   Dash pad and rolled binnacle')
    padded_top(g)
    pad_count=len(g.v)
    # Continuous contoured return around the cluster, rolled at the front edge.
    def boundary(a,d):
        path=[]
        for x,z,s,t,r,start,end in [
            (-574,727,-1,-1,56,180,270),(82,727,1,-1,56,270,360),
            (70,869,1,1,68,360,450),(-533,869,-1,1,71,450,540)]:
            arc=[(x+(r+a)*cos(radians(q)),z+(r+a)*sin(radians(q)),d) for q in np.linspace(start,end,9)]
            if path:path.extend(np.linspace(path[-1],arc[0],8 if s*t>0 else 38)[1:-1])
            path.extend(arc)
        path.extend(np.linspace(path[-1],path[0],8)[1:-1])
        return np.roll(np.array(path),-4,axis=0)
    def lip(a,d):
        p=boundary(a,d)
        rise=np.array([smooth(800,935,z) for z in p[:,1]])
        p[:,2]+=(d+4)/20*rise*70
        p[:,1]-=np.array([smooth(45,158,x) for x in p[:,0]])*rise*21
        return p
    g.loft([lip(a,d) for a,d in [(0,-4),(0,3),(2,10),(5,14),(10,16),(17,16),
                                (23,13),(27,8),(29,2),(30,-4)]],loop=True)
    g.finish()['Pad vertices']=pad_count
    p=Mesh('D02   Instrument backplate')
    # Inset plate with a narrow piping seam.
    p.loft([boundary(a,d) for a,d in [(-2,-4),(-1,-2),(-2,0)]],45)
    p.loft([boundary(a,d) for a,d in [(-7,0),(-6,1.3),(-4,1.3),(-3,0)]],loop=True)
    for x,z in [(-599,694),(-596,817),(-483,910),(-379,916),(-185,917),
                (-61,911),(90,909),(106,703),(-453,716),(-437,867),(9,729)]:
        fastener(p,x,z,0,6)
    p.finish()
    g=Mesh('D03   Twin air register')
    g.box(322,861,309,100,-4,6,15,2,18,6,4)
    g.trim(322,861,309,100,15,2,11,10,18,6)
    g.trim(322,861,286,77,7,2,5,3,18,6)
    for x in (253,391):
        for u in range(-2,3):
            g.box(x+u*23,861,2,70,2,4,.7,.3,1,5)
        for i in range(-1,2):
            g.place((x,861+i*17,10),tilt(13))
            g.box(0,0,131,3,-4,9,1,.4,10,1)
        g.place()
        g.box(x,861,35,6,14.4,4,2,1)
        for u in range(-2,3):g.box(x+u*6,861,1,4,18.4,.5,.35,.12,1,1)
    g.box(322,861,11,74,2,13,3,1,2,5)
    g.finish()
    g=Mesh('D04   Passenger plate  /  23')
    g.box(563,733,184,122,-4,6,10,1,12,7,4)
    g.trim(563,733,184,122,10,2,4,4)
    for x in (484,642):
        for z in (685,781):fastener(g,x,z,2)
    lettering(g,'23',523,733,2,66,52,3,.2)
    for x in (582,605):g.box(x,733,14,107,2,3,1,.4,2,8,2,.49)
    g.finish()

def needle(name,x,z,d,ang,length,width,tail):
    g=Mesh('D12   '+name+'  |  pointer',(x,z,d),turn(-ang))
    g.disc(0,0,width*1.35,0,2.2,24)
    g.loft([[(-r,y,.6),(r,y,.6),(r,y,2.4),(-r,y,2.4)]
            for y,r in [(-tail,width*.55),(-tail+1,width*.72),(0,width*.6),
                        (.7*length,width*.35),(length,width*.14)]],1)
    g.disc(0,0,width,2.4,1.8,20)
    g.finish('Y')

def instrument(name,x,z,R,labels,div,reading,unit='',sweep=260):
    g=Mesh('D11   '+name,(x,z,0))
    N=72 if R>60 else 48
    small=R<60
    rim=5 if small else 8
    a=R-rim
    g.disc(0,0,R-1,0,3,N)
    g.lathe(0,0,[(R-1,2.8),(R,4),(R,8),(R-1,10),(R-2,10.6),
                 (a+1,10.6),(a,9),(a,4),(a+1,3)],N,True)
    g.disc(0,0,a,3,1,N,.25)
    g.ring(0,0,a-1,1,4,1,N)
    clock=name=='Clock'
    count=60 if clock else (len(labels)-1)*div
    for i in range(count+int(not clock)):
        ang=(i/count-.5)*sweep if not clock else i*6
        major=i%div==0
        length=a*(.108 if major else .057)
        width=(1.6 if major else .78)*(.78 if small else 1.15)
        g.place((0,0,0),turn(-ang))
        g.box(0,a-3-length/2,width,length,4,.75,width*.32,.15,1,1)
        if major:
            t=radians(ang);s=labels[i//div]
            r=a*(.665 if small else .724)
            g.place()
            ht=a*(.179 if small else .146)
            if s:lettering(g,s,r*sin(t),r*cos(t),4,ht*(.65*len(s) if s!='1' else .38),ht)
    g.place()
    if not clock:
        h=a*(.244 if small else .165)
        lettering(g,name,0,-a*.37,4,h*.74*len(name),h)
        if unit:lettering(g,unit,0,-a*.61,4,h*.5*len(unit),h*.65)
    g.disc(0,0,a*.106,4,1.4,24)
    g.finish()
    if clock:
        needle('Hours',x,z,5.4,305,a*.5,2.3,4)
        needle('Minutes',x,z,9.6,60,a*.77,1.6,5)
    else:needle(name,x,z,5.4,(reading-.5)*sweep,a*.88,a*.069,a*.22)

def switches():
    g=Mesh('D20   Switch bank and telltales')
    g.box(311,733,286,122,-4,6,12,1,18,8,4)
    g.trim(311,733,286,122,12,2,6,5,18,8)
    for x in (183,439):
        for z in (686,780):fastener(g,x,z,2,5.5)
    for i,name in enumerate(('IGN','FUEL','FAN1','FAN2','PUMP')):
        x=213+44*i if i<4 else 408
        if i<4:
            lettering(g,name,x,766,2,len(name)*8,12,1.4)
            g.ring(x,701,6.4,1.5,2,3,24)
            g.lathe(x,701,[(4.8,2),(4.8,5),(4,7),(2.5,8.3)],20)
        else:lettering(g,name,x-4,689,2,39,12,1.4)
        g.disc(x,732,15,2,3)
        g.ring(x,732,12,5,5,6,12)
        g.ring(x,732,9,2.5,10,3,24)
        t=Mesh('D21   '+name+'  |  toggle',(x,732,11),tilt(31 if i==4 else (21 if i%2==0 else -19)))
        t.lathe(0,0,[(3,-5),(5,-2),(5,1),(4.2,3),(3.1,5),(3.1,11),
                     (3.8,13),(4.6,14),(4.8,18),(4.4,20),(3,21.5),(1.5,22)],20)
        t.finish('X')
    side=turn(0)[:,[2,1,0]]
    g.place((408,775,12),side)
    g.disc(0,0,4,-21,42,20)
    for u in (-18,18):g.box(5,0,12,14,u-2,4,3,.7)
    g.finish()
    c=Mesh('D22   PUMP  |  hinged safety guard',(408,775,12))
    c.place((0,0,0),side)
    c.ring(0,0,7,2.95,-15,30,28)
    c.place()
    # Bent channel, open below for a fingertip, enclosing the lever.
    # Roll the free edge outwards. The skirts sweep back down either side
    # of the switch while the middle arches up over its tip.
    sections=[]
    for y,front,tail in [(-4,8,0),(-8,10,1),(-14,14,-2),(-21,20,-5),
                          (-29,24,-5),(-38,26,-5),(-45,27,-5),(-49,28,-5),
                          (-52,31,-5),(-54,35,-3)]:
        half=[(15,tail),(15,(tail+front-5)/2),(15,front-5),(14.5,front-2.5),
              (13,front-1),(10,front),(5,front)]
        inside=[(12.5,tail),(12.5,(tail+front-5)/2),(12.5,front-5),(12,front-3.7),
                (11,front-3),(9,front-2.6),(5,front-2.6)]
        def channel(points,h):
            return [(-u,v) for u,v in points]+[(0,h)]+points[::-1]
        section=channel(half,front)+channel(inside,front-2.6)[::-1]
        sections.append([(u,y+smooth(38,53,-y)*(8*smooth(13,5,abs(u))-3),v)
                         for u,v in section])
    c.loft(sections,14)
    c.finish('X')


def spoke(g):
    # Each hole is a circular quad loop expanding into half of a tapered spoke.
    join={}
    for index,(x1,x2,r) in enumerate([(37,85,10),(85,135,8)]):
        cx=(x1+x2)/2
        rows=[]
        for z in (-3,3):
            square=[];circle=[]
            for j in range(32):
                t=(j%8)/8
                x,u=[(x1+(x2-x1)*t,-1),(x2,-1+2*t),(x2-(x2-x1)*t,1),(x1,1-2*t)][j//8]
                square.append((x,u*(24-(x-37)*.086),z))
                a=-.75*pi+j*pi/16
                circle.append((cx+(r+1)*cos(a),(r+1)*sin(a),z))
            square,circle=map(np.asarray,(square,circle))
            outer=[]
            for j,p in enumerate(square):
                key=tuple(p)
                if key not in join:join[key]=g.points([p])[0]
                outer.append(join[key])
            prev=outer
            for row in [.5*(square+circle),circle,circle*[r/(r+1),r/(r+1),.68]]:
                nxt=g.points(row);g.bridge(prev,nxt);prev=nxt
            rows.append((outer,prev))
        g.bridge(rows[0][1],rows[1][1])
        for j in range(32):
            if j//8==(3 if index else 1):continue
            k=(j+1)%32
            g.quad((rows[0][0][j],rows[0][0][k],rows[1][0][k],rows[1][0][j]))

def steering():
    center=np.array([-228,891,445])
    frame=tilt(-20)
    g=Mesh('D30   Steering column',center,frame)
    # Lower joint takes the shaft down between the dials to the knee rail.
    g.lathe(0,0,[(25,-365),(32,-358),(34,-348),(34,-316),(34,-284),(34,-252),(34,-224),(32,-219),(30,-215),
                   (27,-143),(26,-115),(29,-106),(30,-85),(30,-72),(28,-67)],40)
    g.place((0,0,-355),tilt(-12))
    g.lathe(0,0,[(19,-131),(20,-126),(20,-116),(18,-110),(17,-100),
                 (18,-38),(22,-32),(24,-21),(23,-6),(16,3)],32)
    # Flanged foot against the instrument plate, with a horizontal mating face.
    g.place((0,0,0))
    foot=Mesh('E02   Column mount',(-228,700,0))
    foot.lathe(0,0,[(21,0),(22,2),(22,6),(21,9),(20,13),(18,18),(16,21)],40)
    foot.finish()
    for t in (-325,-310,-205,-189,-104,-92):g.ring(0,0,33,7,t,6,40)
    g.finish()
    g=Mesh('D31   Steering wheel  |  350 mm',center,frame)
    # Continuous grip with integral raised collars. No stacked rings or
    # coincident seam edges at the marker boundaries.
    bands=((25,8),(90,6),(155,8),(222,5),(318,5))
    samples=[(a,16.35) for a in np.arange(144)*2.5
             if all(abs(a-mid)>width/2+1 for mid,width in bands)]
    for mid,width in bands:
        for sign in (-1,1):
            samples.extend((mid+sign*(width/2+u),r) for u,r in
                           [(1,16.35),(.42,16.35),(.16,16.9),(-.12,17),(-.65,17)])
        samples.append((mid,17))
    rows=[]
    for a,r in sorted(samples):
        c,s=cos(radians(a)),sin(radians(a))
        rows.append([(c*(158+r*cos(t)),s*(158+r*cos(t)),25+1.06*r*sin(t))
                     for t in np.arange(20)*pi/10])
    g.loft(rows,loop=True)
    for a in (10,170,270):
        g.place((0,0,2),turn(a)@tilt(0)@np.array([[cos(.17),0,-sin(.17)],[0,1,0],[sin(.17),0,cos(.17)]]))
        spoke(g)
        g.box(137,0,28,35,-11,22,8,3,4,4,4)
        g.box(125,0,15,43,-12,24,7,2,3,5,4)
        for t in (119,130):g.box(t,0,2,44,-12.5,25,.85,.5,1,5)
    g.place()
    g.lathe(0,0,[(27,-68),(34,-63),(34,-47),(38,-43),(38,-23),(44,-13),
                (48,-10),(49,-6),(49,10),(47,14),(44,15)],64)
    for d in (-59,-48,-38,-29):g.ring(0,0,39,6,d,4,48)
    g.ring(0,0,49,3,10,4,64)
    g.ring(0,0,32,5,15,5,64)
    g.lathe(0,0,[(26,15),(26,19),(25,21),(23,23),(19,25),(14,26),(9,26.6)],48)
    for a in np.arange(6)*pi/3:
        x,z=39*sin(a),39*cos(a)
        g.ring(x,z,6.5,2,15,3,24)
        g.ring(x,z,4.6,2.2,15,4,12)
    wheel=g.finish('Y')
    wheel['Grip diameter mm']=350
    wheel['Driver centre X mm']=int(center[0])

def part_d():
    fascia()
    instrument('RPM',-314,799,92,list(map(str,range(11))),5,.08,'x1000')
    instrument('km/h',-142,790,74,list(map(str,range(0,281,40))),4,0)
    instrument('OIL',-542,846,45,['0','2','4','6','8','10'],4,.59,'bar',160)
    instrument('TEMP',-584,759,39,['50','70','90','110','130'],4,.56,'C',160)
    instrument('FUEL',54,875,37,['E','','1/2','','F'],3,.74,'',145)
    instrument('VOLTS',102,805,36,['10','12','14','16'],5,.43,'',160)
    instrument('Clock',-46,796,17,['12','','','3','','','6','','','9','',''],5,0)
    switches()
    steering()
    bpy.context.view_layer.update()

def check_fit():
    trees=[]
    for o,_ in created:
        v=world_mm(o)
        trees.append((v.min(0),v.max(0),BVHTree.FromPolygons(v,[p.vertices[:] for p in o.data.polygons]),o.name))
    contacts=[]
    for i,(a,b,t,n) in enumerate(trees):
        for c,d,u,m in trees[:i]:
            if (a>d).any() or (b<c).any():continue
            if ('D11' in n and 'D11' in m) or 'D22' in n or 'D30' in n:
                hits=t.overlap(u)
                if hits:
                    print('Joint',n,m,flush=True)
    # Check the view along the driver's line of sight to every main dial marking.
    eye=Vector((-228,Y0-940,1150))
    wheel=next(t for a,b,t,n in trees if 'D31' in n)
    for ob,weights in created:
        if 'D11' in ob.name:
            v=world_mm(ob)
            marks=v[(v[:,1]<Y0-4.01)&(v[:,1]>Y0-7)]
            hidden=sum(wheel.ray_cast(eye,Vector(p)-eye)[0] is not None for p in marks)
            print(ob.name,'obscured samples',hidden,'of',len(marks),flush=True)
    for o in body:
        v=world_mm(o)
        lo,hi=v.min(0),v.max(0)
        tree=None
        for a,b,t,n in trees:
            if (lo>b).any() or (hi<a).any():continue
            if tree is None:tree=BVHTree.FromPolygons(v,[p.vertices[:] for p in o.data.polygons])
            if hits:=tree.overlap(t):
                verts=v[[i for j in set(h[0] for h in hits) for i in o.data.polygons[j].vertices]]
                print(o.name,verts.min(0),verts.max(0),flush=True)
                contacts.append((n,o.name))
    print('D:',len(created),'objects,',sum(len(o.data.polygons) for o,_ in created),'quads. Exterior intersections:',contacts,flush=True)
    assert not contacts


def pictures(views):
    with tempfile.TemporaryDirectory() as td:
        exe=td+'/plot.exe'
        compiler=os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe'
        subprocess.run([compiler,'/nologo','/optimize','/out:'+exe,'InteriorWire.cs'],check=True)
        for name,eye,aim,width in [
            ('doors_closed',(-10000,20,720),(0,20,720),5120),
            ('doors_open',(-3300,-6500,4160),(0,-390,529),5480),
            ('dash_front',(-228,Y0-940,1150),(-228,Y0,787),1480),
            ('cockpit',(-228,-1045,1150),(-139,80,730),2260),
            ('cabin_top',(0,-350,2800),(0,-350,0),2680)]:
            if name not in views:continue
            top=name=='cabin_top'
            exterior=name.startswith('doors_')
            axis=Vector(aim)-Vector(eye)
            right=axis.cross(Vector((0,0,1))).normalized()
            up=right.cross(axis).normalized()
            if top:right=Vector((0,-1,0));up=Vector((1,0,0))
            vertices=[];quads=[];start=0
            for ob,weight in created+[(o,None) for o in body]:
                v=world_mm(ob)
                keep=(v[:,1]>(-400 if name=='cockpit' else -310))&(v[:,2]>220)
                if weight is not None:keep[:]=True
                if exterior:keep[:]=True
                elif top:
                    if weight is None or ob.name.startswith(('D01','E01','C10')):continue
                    if ob.name.startswith('C01 '):keep=v[:,2]<881
                    if ob.name.startswith('C01b'):continue
                elif ob.name.startswith(('L  ','R  ')):
                    keep=(v[:,1]>(-642 if ob.name.startswith('L  ') else -752)) if name=='cockpit' else np.zeros(len(v),bool)
                elif weight is None:
                    keep=(v[:,1]>-770)&(v[:,2]>150)
                else:keep&=v[:,1]>-910
                if not keep.any():continue
                q=np.empty(len(ob.data.polygons)*4,'i')
                ob.data.polygons.foreach_get('vertices',q)
                q=q.reshape(-1,4)
                if weight is None:weight=np.full(len(q),3 if ob.name in ('Windscreen','Roof') else 1,'u1')
                valid=keep[q].all(axis=1)
                if not valid.any():continue
                u,t,z=((v-eye)@np.array([right,up,axis.normalized()]).T).T
                scale=1600*axis.length/width/np.maximum(z,1)
                if top or name=='doors_closed':scale=1600/width
                vertices.append(np.column_stack(((553 if name=='dash_front' else 800)+scale*u,450-scale*t,axis.length**2/np.maximum(z,1))))
                a=np.empty(valid.sum(),dtype=[('idx','<i4',4),('line','u1')])
                a['idx']=q[valid]+start;a['line']=weight[valid]
                start+=len(v);quads.append(a)
            with open(td+'/d.bin','wb') as f:
                f.write(struct.pack('ii',start,sum(map(len,quads))))
                np.vstack(vertices).astype('f').tofile(f)
                np.concatenate(quads).tofile(f)
            subprocess.run([exe,td+'/d.bin',str(output/(name+'.png'))],check=True)


# Part S. Seat tooling uses (lateral, height, forward), in millimetres.
def part_s():
    global group
    group=bpy.data.collections.new('S  |  Competition seats')
    scene.collection.children.link(group)
    start=len(created)
    def finish(g):
        g.v=np.asarray(g.v)*[1,1,-1]
        ob=g.finish()
        ob.location=(0,0,0)
        return ob
    def back(z): return 220-.205*z
    def curve(x): return .00052*x*x
    def samples(keys,count=3):
        # Cubic Hermite with slope limiting at each extremum.
        a=np.asarray(keys,float)
        d=np.diff(a,axis=0)/np.diff(a[:,0])[:,None]
        b=(d[1:]+d[:-1])*.5
        m=np.vstack([d[0],np.where(d[1:]*d[:-1]<=0,0,np.sign(b)*np.minimum(abs(b),2*np.minimum(abs(d[1:]),abs(d[:-1])))),d[-1]])
        for i,(p,q) in enumerate(zip(a,a[1:])):
            for t in np.arange(count)/count:
                yield p+(q-p)*t*t*(3-2*t)+(q[0]-p[0])*t*(1-t)*((1-t)*m[i]-t*m[i+1])
        yield a[-1]
    def perimeter(corners,n,r=0):
        out=[]
        for i,a in enumerate(corners):
            a=np.array(a,float);p=np.array(corners[i-1]);q=np.array(corners[(i+1)%len(corners)])
            for j in range(n):
                t=j/n
                if r and t<r:
                    out.append(a+(p-a)*(r-t)**2/(4*r)+(q-a)*(r+t)**2/(4*r))
                elif r and 1-t<r:
                    b=np.array(corners[(i+2)%len(corners)])
                    out.append(q+(a-q)*(r+1-t)**2/(4*r)+(b-q)*(r-1+t)**2/(4*r))
                else:out.append(a+(q-a)*t)
        return np.array(out)
    def grid(g,patches,map3,d0,d1,n):
        # Joined quad patches with continuous, rolled through-openings.
        ids={};edges={}
        def vertex(x,z,d):
            key=round(x,5),round(z,5),round(d,5)
            if key not in ids:ids[key]=g.points([map3(x,z,d)])[0]
            return ids[key]
        def ring(v,d):return [vertex(x,z,d) for x,z in v]
        for corners,hole in patches:
            outer=perimeter(corners,n)
            for i,a in enumerate(corners):
                key=tuple(sorted((a,corners[(i+1)%4])))
                if key in edges:del edges[key]
                else:edges[key]=perimeter(corners,n)[i*n:(i+1)*n].tolist()+[corners[(i+1)%4]]
            if hole:
                inner=perimeter(hole,n,.24)
                mid=inner*.7+outer*.3
                rings=[ring(outer,d0),ring(mid,d0),ring(.915*inner+.085*outer,d0),
                       ring(inner,d0+2),ring(inner,d1-2),ring(.915*inner+.085*outer,d1),ring(mid,d1),ring(outer,d1)]
                for u,v in zip(rings,rings[1:]):g.bridge(u,v)
            else:
                a,b,c,d=np.asarray(corners,float)
                for dep in [d0,d1]:
                    last=None
                    for t in np.linspace(0,1,n+1):
                        row=ring(np.linspace(a*(1-t)+d*t,b*(1-t)+c*t,n+1),dep)
                        if last:g.bridge(last,row,False)
                        last=row
        for e in edges.values():g.bridge(ring(e,d0),ring(e,d1),False)
    def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
    # Carbon bucket and shaped shoulder apertures.
    g=Mesh('S01   Bucket shell')
    def shell(x,z,d):
        t=max(0,(z-715)/235)
        f=1-.34*t*t*(1.95-t)-.16*t**9
        return x*f,z-27*(abs(x)/211)**5*t**6,back(z)+curve(x*f)+d
    holes=[(49,605),(194,570),(148,720),(47,753)]
    patches=[]
    for a,b in [(-212,-20),(-20,20),(20,212)]:
        for c,d in [(86,243),(243,398),(398,545),(545,771),(771,858),(858,950)]:
            h=None
            if c==545 and a!= -20:
                h=holes if a>0 else [(-holes[i][0],holes[i][1]) for i in (1,0,3,2)]
            patches.append((rect(a,b,c,d),h))
    grid(g,patches,shell,0,18,12)
    g.place((0,0,0),np.eye(3)[:,[0,2,1]])
    g.panel(0,366,442,520,68,[(8,70),(2,73),(0,78),(0,88),(6,94)],18,22,6)
    finish(g)
    g=Mesh('S02   Shoulder slot surrounds')
    for s in [-1,1]:
        v=perimeter(holes,12,.24)
        w=(v-[113,661])
        g.loft([[shell(s*x,z,d) for x,z in v+w*k] for k,d in [(.19,-6),(.21,-3),(.21,28),(.17,34),(-.12,34),(-.2,29),(-.2,-4),(-.13,-8),(.14,-8)]],loop=True)
    finish(g)
    # Sculpted bolsters. Loft transverse sections at anatomical landmarks.
    def oval(u,v,b=1):
        a=np.arange(32)*pi/16-3*pi/4
        return np.stack((u*np.cos(a)*(1+b*.31*np.sin(a)**2),v*np.sin(a)*(1+b*.31*np.cos(a)**2)),axis=1)
    g=Mesh('S03   Wing and lumbar bolsters')
    for s in [-1,1]:
        rows=[]
        for z,x,w,y,h in samples([
          (99,191,13,54,22),(122,190,36,65,43),(200,191,45,86,72),
          (323,195,58,102,97),(376,196,59,103,98),(479,188,44,81,79),
          (533,192,49,87,85),(603,217,50,97,96),(646,224,49,100,99),
          (680,218,46,94,92),(715,200,42,82,79),(760,173,37,65,62),
          (799,155,32,49,46),(885,131,29,46,42),(921,113,25,44,32),
          (940,92,12,40,16)],6):
            rows.append([(s*(x+u+.115*v),z,back(z)+y+v) for u,v in oval(w,h,.8)])
        g.loft(rows,8)
    finish(g)
    def pillow(g,x,z,w,h,r,dep,thick,dome,fn,n=12,m=4):
        i=len(g.v)
        g.panel(0,0,w,h,r,[(r*.72,0),(r*.36,2),(r*.1,thick*.28),(0,thick*.54),
                (.8,thick*.71),(r*.18,thick*.88),(r*.4,thick*.97),(r*.7,thick)],n,m,6)
        v=np.array(g.v[i:])
        for j,(a,b,t) in enumerate(v):
            f=(1-(2*a/w)**2)*(1-(2*b/h)**2)
            g.v[i+j]=fn(x+a,z+b,dep+t+dome*f*(t/thick)**3)
    def up(x,y,z):return x,z,y
    def front(x,z,d):return x,z,back(z)+curve(x)*.65+d
    g=Mesh('S04   Stitched back pads')
    def join(z):
        return 68-8*math.exp(-((z-360)/99)**2)+3*math.exp(-((z-530)/64)**2)
    for j in range(6):
        z=209+j*65
        def quilt(x,h,d):
            edge=join(h)
            u=x*edge/96 if abs(x)<=96 else math.copysign(edge+(abs(x)-96)*1.42,x)
            return front(u,h,d+13*(u/160)**4)
        pillow(g,0,z,192,65,19,16,63,9,quilt,14,3)
        for s in [-1,1]:
            pillow(g,s*129,z,66,65,18,16,63,9,quilt,4,3)
    pillow(g,0,666,86,205,21,16,46,6,front,6,10)
    pillow(g,0,850,277,192,59,14,60,3,lambda x,z,d:(x*(1-.0006*(z-850)),z,back(z)+d),18,11)
    finish(g)
    g=Mesh('S05   Raised headrest insignia')
    g.place((0,0,220),np.array([[-1,0,0],[0,1,0],[0,-.205,1]]))
    lettering(g,'TB',0,868,74,108,53,6,.23)
    lettering(g,'TURBOBREAK',0,809,73,186,19,6,.21)
    finish(g)

    # One upholstered pan. Each longitudinal section rolls over the nose
    # and returns under the seat. The two channels carry through the roll.
    g=Mesh('S06   Contoured squab and integral thigh wings')
    deck=list(samples([(185,161,212),(249,175,257),(312,176,282),
                       (326,169,286),(341,180,290),(384,185,299),
                       (405,178,303),(436,188,306),(490,194,309),
                       (516,177,304),(536,204,300),(558,211,293),(578,214,281)],3))
    sections=list(samples([(0,0,0,0),(77,0,0,0),(104,0,0,-2),
        (112,0,0,-9),(122,0,0,1),(136,.04,0,2),(148,.11,0,0),
        (158,.31,0,0),(178,.81,0,0),(207,1,0,0),(228,.98,.04,0),
        (249,.93,.13,0),(263,.88,.23,0),(270,.84,.33,0),(272,.82,.41,0)],3))
    def section(x,wing,roll,tuck):
        def point(y,z):
            # Sweep the outer cheek inboard behind the side plate.
            u=min(1,max(0,(y-260)/285))
            yy=380+(y-380)*(1-.52*roll)
            zz=158+(z-158)*(1-roll)
            inset=39*(1-u*u*(3-2*u))*max(0,(abs(x)-155)/117)
            return math.copysign(abs(x)-inset,x),zz,yy
        def top(i):
            y,z,h=deck[i]
            return z+(h-z)*wing+tuck
        row=[point(y,top(i)) for i,(y,_,_) in enumerate(deck[:-1])]
        bottom=74-tuck*.35
        for a in np.arange(16)*pi/16:
            row.append(point(578+(72+.75*tuck-7*wing)*sin(a),
                       bottom+(top(-1)-bottom)*(.5+.5*cos(a))))
        row.extend(point(y,bottom) for y in np.linspace(578,185,len(deck))[:-1])
        for a in np.arange(16)*pi/16:
            row.append(point(185-47*sin(a),bottom+(top(0)-bottom)*(.5-.5*cos(a))))
        return row
    rows=[section(-x,*p) for x,*p in sections[:0:-1]]+[section(*p) for p in sections]
    g.loft(rows,len(deck)-1)
    finish(g)
    g=Mesh('S07   Upholstery welts')
    def cord(g,points,r):
        rows=[]
        for j,p in enumerate(points):
            axis=Vector(points[min(len(points)-1,j+1)])-Vector(points[max(0,j-1)])
            u=axis.normalized().cross(Vector((0,0,1))).normalized()
            v=axis.normalized().cross(u)
            rows.append([Vector(p)+r*(u*cos(a)+v*sin(a)) for a in np.arange(8)*pi/4])
        g.loft(rows,2)
    for s in [-1,1]:
        for x,w,r,t in [sections[9],sections[24]]:
            cord(g,section(s*x,w,r,t)[5:50],1.9)
        for j in range(6):
            z=209+j*65
            cord(g,[front(s*join(h),h,67+5*(1-((h-z)/31)**4))
                    for h in np.linspace(z-31,z+31,13)],1.65)
    finish(g)
    # One continuous rear truss. The four open panels share radial webs.
    g=Mesh('S08   Pierced X brace')
    def rear(x,z,d):return x,z,back(z)+curve(x)-d
    outer=[(-181,536),(0,550),(181,536),(168,330),(162,126),(0,126),(-162,126),(-168,330)]
    voids=[[(-127,506),(0,506),(127,506),(0,329)],
           [(147,470),(140,330),(132,193),(38,330)],
           [(112,161),(0,161),(-112,161),(0,331)],
           [(-132,193),(-140,330),(-147,470),(-38,330)]]
    grid(g,[([outer[i*2],outer[i*2+1],outer[(i*2+2)%8],(0,330)],h)
            for i,h in enumerate(voids)],rear,-3,21,10)
    finish(g)
    g=Mesh('S09   Truss fixings and rear badge')
    for s in [-1,1]:
        for x,z in [(148,151),(150,252),(160,506)]:
            g.disc(s*x,z,13,20,5,20,1)
            g.ring(s*x,z,9,3,24,4,16)
            g.disc(s*x,z,5,24,2,8)
    lettering(g,'TB',0,451,-2,92,43,7,.22)
    g.v=[rear(*p) for p in g.v]
    finish(g)
    # Side plates, shoulder bolts, runners and floor feet.
    g=Mesh('S10   Slider carriages and side plates')
    for s in [-1,1]:
        g.place()
        def side(y,z,d):return s*d,z,y
        grid(g,[([(99,43),(502,43),(470,110),(151,247)],
                 [(175,70),(406,70),(387,95),(187,168)])],side,242,255,12)
        g.place((0,0,0),np.array([[0,0,s],[0,1,0],[1,0,0]]))
        for y,z in [(166,201),(145,77),(453,75)]:
            g.disc(y,z,16,180,78,24,2)
            g.ring(y,z,15,4,257,5,24)
            g.disc(y,z,9,257,7,12,1)
        g.box(355,41,466,14,179,76,5,1.5,22,2)
        g.box(355,55,444,19,185,30,5,1,22,2)
        g.box(355,32,486,10,187,25,4,1,24,2)
    finish(g)
    g=Mesh('S11   Fixed floor tracks')
    for s in [-1,1]:
        g.place((0,0,0),np.array([[0,0,s],[0,1,0],[1,0,0]]))
        g.box(358,15,522,16,178,44,5,1,24,2)
        for x in [178,213]:g.box(358,26,519,13,x,9,4,1,24,2)
        for y in [119,597]:
            g.box(y,5,68,10,169,63,3,1)
            g.disc(y,18,9,216,9,16)
            g.disc(y,18,5,224,4,8)
    finish(g)
    # Webbing swept in a moving frame, with narrow sewn selvedges.
    def basis(axis,across):
        e=Vector(axis).normalized()
        n=Vector(across).cross(e).normalized()
        return np.array([e.cross(n),e,n]).T
    def belt(g,points,width,across=(1,0,0),th=5):
        path=np.array(points,float)
        frames=[basis(q,across) for q in np.gradient(path,axis=0)]
        x=width/2
        strip=[(-x,-th*.28),(-x+1,-th*.5),(-x+4,-th*.5),
               *[(k,-th*.5) for k in np.linspace(-x+6,x-6,7)],(x-4,-th*.5),(x-1,-th*.5),(x,-th*.28)]
        strip+= [(-a,-b) for a,b in strip[:]]
        g.loft([p+np.array([(a,0,b) for a,b in strip])@f.T for p,f in zip(path,frames)],12)
    def span(keys,count=4):
        return [p[1:] for p in samples([(i,*q) for i,q in enumerate(keys)],count)]
    g=Mesh('S12   Five point webbing')
    for s in [-1,1]:
        path=[(47,255,367),(77,271,332),(111,316,273),(106,380,246),
              (101,448,228),(98,522,214),(99,572,213),(101,601,198),
              (104,621,173),(105,632,137),(105,635,87),(105,630,74),(105,611,68),(105,572,79)]
        belt(g,span([(s*x,z,y) for x,z,y in path]),58)
        belt(g,span([(s*48,241,402),(s*72,234,398),(s*98,227,391),
                     (s*124,220,384),(s*139,217,381),(s*149,212,379),
                     (s*151,201,378),(s*151,112,378)]),53,(0,0,1))
        # Fold over the friction bar and back down.
        belt(g,span([(s*104,420,247),(s*104,403,252),(s*107,393,260),(s*108,408,262),(s*103,486,231)]),52)
    belt(g,span([(0,215,438),(0,205,458),(0,200,485),(0,198,501),
                 (0,191,511),(0,178,516),(0,99,516)]),50)
    finish(g)
    g=Mesh('S13   Cam lock tongues and adjusters')
    def loop(p,axis,across,w,h):
        g.place(p,basis(axis,across))
        g.trim(0,0,w,h,10,-6,12,6,6,3)
        g.box(0,0,w-8,8,-5,10,3)
    for s in [-1,1]:
        loop((s*105,410,251),(-s*.08,1,-.25),(1,0,0),81,48)
        g.box(0,-25,38,13,-3,6,3)
        g.box(0,-7,68,10,4,9,4,1.5)
        loop((s*125,220,384),(s,0,-.32),(0,0,1),68,36)
        g.place((s*105,578,78),np.array([[1,0,0],[0,1,0],[0,0,-1]]))
        g.box(0,0,74,32,-26,34,7)
        for x in [-22,22]:g.disc(x,0,6,8,5,16)
    # Buckle sits at the break between the lap and crotch belts.
    hub=np.array([0,239,396])
    plate=basis((0,.5,-.866),(1,0,0))
    for a in [-55,55,-98,98,180]:
        c=cos(radians(a));s=sin(radians(a))
        f=plate@np.array([[c,s,0],[-s,c,0],[0,0,1]])
        g.place(hub,f)
        g.box(0,36,36,38,-7,12,6)
        g.trim(0,58,67,23,9,-7,12,5,6,2)
    g.place(hub,plate)
    g.disc(0,0,44,-13,21,40,3)
    g.ring(0,0,42,6,7,7,40)
    g.disc(0,0,33,7,13,32,3)
    g.ring(0,0,28,2,19,2,32)
    g.box(0,0,45,17,19,5,7,1,4,2,4)
    finish(g)

    bpy.context.view_layer.update()
    seat=created[start:]
    del created[start:]
    def arrays(ob):
        v=world_mm(ob)
        q=np.empty(len(ob.data.polygons)*4,'i')
        ob.data.polygons.foreach_get('vertices',q)
        return v,q.reshape(-1,4)
    obstacles=[]
    for o in body+[o for o,_ in created]:
        v,q=arrays(o)
        if not len(v):continue
        a,b=v.min(0),v.max(0)
        if b[1]<-1300 or a[1]>-100 or b[2]<100 or a[2]>1380 or b[0]<-620 or a[0]>650:continue
        obstacles.append((a,b,BVHTree.FromPolygons(v,q),o.name))
    def floor_at(x,y):
        hits=[]
        for a,b,t,n in obstacles:
            if a[2]>415:continue
            p=t.ray_cast(Vector((x,y,415)),Vector((0,0,-1)),300)[0]
            if p:hits.append((p.z,n))
        return max(hits,default=(0,'open'))
    wheel=next(o for o,w in created if 'D31' in o.name)
    driver=round(wheel.matrix_world.translation.x*1000)
    # The C floor is fitted to the bottom of the two rail sets at Z=165.
    door=world_mm(bpy.data.objects['Door_L'])
    sill=door[(door[:,1]<-250)&(door[:,1]>-750),2].min()
    allv=[];allq=[];offset=0
    for ob,_ in seat:
        v,q=arrays(ob)
        allv.append(v);allq.append(q+offset);offset+=len(v)
    verts=np.vstack(allv);quads=np.vstack(allq)
    # Both sides use the same bucket, including the full shoulder contour.
    # Leave a continuous passage for the tunnel between the buckets.
    half=abs(verts[:,0]).max()
    placed=[]
    k=521/(2*half)
    for x in (driver,371):
        shift=np.array([x,-950.,165.])
        points=verts*[k,1,1]+shift
        a,b=points.min(0),points.max(0)
        tree=BVHTree.FromPolygons(points,quads)
        for c,d,t,n in obstacles:
            if not ((a>d).any() or (b<c).any()):
                assert not tree.overlap(t),('Seat interference',x,n)
        obstacles.append((a,b,tree,'Bucket'))
        placed.append((shift,k,obstacles[-1]))
    for shift,k,(a,b,*_) in placed:
        print('Seat clear',shift,'size',np.round(b-a,1),flush=True)
    print('Sill',sill,'rail contacts', [floor_at(x-199,y+d) for (x,y,_),_,_ in placed for d in (119,597)],flush=True)
    sliders=[None,None]
    for (ob,_),v in zip(seat,allv):
        other=ob.copy()
        other.data=ob.data.copy()
        group.objects.link(other)
        for side,obj,(shift,k,_) in zip([0,1],[ob,other],placed):
            obj.name='LR'[side]+'  '+ob.data.name
            obj.data.vertices.foreach_set('co',(v*[k,1,1]*.001).astype('f').ravel())
            obj.data.update()
            if 'S11' in obj.name or 'S01' in obj.name:
                obj.location=shift*.001
                if 'S01' in obj.name:
                    sliders[side]=obj
                    obj.lock_location=(True,False,True)
                    obj['Travel axis']='Y'
            else:
                obj.parent=sliders[side]
                obj.location=(0,0,0)
    bpy.context.view_layer.update()
    print('S:',sum(len(o.data.polygons) for o,_ in seat),'quads per seat',flush=True)
    return seat,True

def seat_pictures(seat):
    with tempfile.TemporaryDirectory() as td:
        compiler=os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe'
        exe=td+'/wire.exe'
        src=Path(td)/'wire.cs'
        for name,w,h,views in [
            ('seat',1100,1200,[(550,(.63,1,.51),1.035)]),
            ('seat_views',1880,1050,[(315,(0,1,0),.99),(919,(0,-1,0),.99),(1530,(-1,0,0),.99)])]:
            src.write_text(Path('InteriorWire.cs').read_text(encoding='utf-8-sig').replace('1600*S,H=900*S',f'{w}*S,H={h}*S'))
            subprocess.run([compiler,'/nologo','/optimize','/out:'+exe,str(src)],check=True)
            vertices=[];quads=[];start=0
            for cx,eye,scale in views:
                axis=Vector(eye).normalized()
                right=Vector((0,0,1)).cross(axis).normalized()
                up=axis.cross(right)
                for ob,weight in seat:
                    v=world_mm(ob)-np.array(ob.matrix_world.translation)*1000-[0,325,475]
                    u,t,z=(v@np.array([right,up,axis]).T).T
                    vertices.append(np.column_stack((cx+scale*u,h/2-scale*t,1000+z)))
                    q=np.empty(len(ob.data.polygons)*4,'i')
                    ob.data.polygons.foreach_get('vertices',q)
                    a=np.empty(len(weight),dtype=[('idx','<i4',4),('line','u1')])
                    a['idx']=q.reshape(-1,4)+start;a['line']=weight
                    start+=len(v);quads.append(a)
            with open(td+'/s.bin','wb') as f:
                f.write(struct.pack('ii',start,sum(map(len,quads))))
                np.vstack(vertices).astype('f').tofile(f)
                np.concatenate(quads).tofile(f)
            subprocess.run([exe,td+'/s.bin',str(output/(name+'.png'))],check=True)


# Part C. Native vehicle axes in mm, with panel depth along the local normal.
def part_c():
    global group
    group=bpy.data.collections.new('C  |  Cockpit equipment')
    scene.collection.children.link(group)
    face=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    side=np.array([[0,0,1],[1,0,0],[0,1,0]])
    def done(g,p=(0,0,0),axis=None):
        g.v=(np.asarray(g.v)-p)@face
        ob=g.finish(axis)
        ob.location=Vector(p)*.001
        return ob
    def unit(v): return v/np.linalg.norm(v)
    def frame(v):
        z=unit(np.array(v,float))
        x=unit(np.cross(z,[1,0,0] if abs(z[0])<.85 else [0,1,0]))
        return np.column_stack((x,np.cross(z,x),z))
    def pipe(g,path,r=19,n=20,step=35):
        a=np.array(path,float)
        pts=[]
        for u,v in zip(a,a[1:]):
            pts.extend(np.linspace(u,v,max(1,math.ceil(np.linalg.norm(v-u)/step)),endpoint=False))
        pts.append(a[-1])
        rows=[]
        t=np.arange(n)*2*pi/n
        x=frame(a[1]-a[0])[:,0]
        for p,d in zip(pts,np.gradient(pts,axis=0)):
            z=unit(d)
            y=unit(np.cross(z,x));x=np.cross(y,z)
            rows.append(p+r*(np.outer(np.cos(t),x)+np.outer(np.sin(t),y)))
        g.place()
        g.loft(rows,n//4)
    def clamp(g,a,b,f):
        p=np.array(a)*(1-f)+np.array(b)*f
        F=frame(np.subtract(b,a))
        g.place(p,F)
        g.ring(0,0,22.5,3.5,-15,30,32)
        for z in (-14,11):g.ring(0,0,23.5,2,z,3,32)
        g.place(p,F@side)
        g.disc(0,0,7,21,4,16)
        g.disc(0,0,4.8,25,3,12)
    g=Mesh('C01   Main hoop and roof rails | 38 mm')
    for s in (-1,1):
        a=[(s*x,y,z) for x,y,z in [
            (668,429,178),(668,429,870),(665,422,901),(650,404,934),
            (618,368,967),(578,323,1000),(547,287,1060),(504,157,1236),
            (497,132,1256),(490,101,1266),(486,62,1269),(486,-700,1269),
            (485,-844,1255),(478,-992,1212),(472,-1046,1183),(470,-1079,1149),
            (470,-1090,1108),(470,-1090,178)]]
        pipe(g,a)
        for j,t in [(0,.3),(6,.55),(10,.12),(10,.88),(16,.29)]:clamp(g,a[j],a[j+1],t)
        g.place()
        for x,y in [(668,429),(470,-1090),(667,-655)]:
            g.box(s*x,y,84,87,165,13,10,2)
            for i in (-28,28):
                for j in (-29,29):g.disc(s*x+i,y+j,6,178,5,12)
        rail=[(s*x,y,z) for x,y,z in [(668,429,372),(668,-575,372),(668,-603,367),(668,-628,352),(667,-647,329),(667,-655,300),(667,-655,178)]]
        pipe(g,rail)
        clamp(g,rail[0],rail[1],.72)
        # Low step-over at the pull loop. Turn inboard only behind the
        # shoulder wing, to land on the narrower rear hoop.
        bar=[(s*x,y,z) for x,y,z in [
            (668,429,608),(668,-64,444),(668,-91,438),(668,-118,438),
            (668,-145,444),(668,-863,702),(665,-887,711),
            (655,-909,720),(639,-927,728),(470,-1090,798)]]
        pipe(g,bar)
        for j,t in [(0,.28),(0,.82),(4,.29),(4,.88),(8,.74)]:
            clamp(g,bar[j],bar[j+1],t)
        brace=[(668*s,221,539),(668*s,392,372)]
        pipe(g,brace)
        clamp(g,*brace,.59)
    for y,z,x in [(64,1269,486),(-1079,1149,470),(-1090,726,470)]:
        a,b=(-x,y,z),(x,y,z)
        pipe(g,[a,b])
        for t in (.09,.91):clamp(g,a,b,t)
    pipe(g,[(-470,-1090,229),(470,-1090,1126)])
    done(g)
    g=Mesh('C01b   Rolled inner sill caps')
    for s in (-1,1):
        g.place()
        g.box(666*s,-292,61,1330,925,43,26,10,4,48,6)
        g.box(656*s,-292,36,1324,906,19,14,5,3,48,4)
        g.box(529*s,473,238,296,941,27,19,5,14,17,4)
        g.box(522*s,608,208,95,951,23,12,4,14,7,4)
        g.box(658*s,-266,35,1270,964,10,12,3,3,44,4)
    done(g)
    g=Mesh('C02   Footwells and heel plates')
    g.box(0,-332,1080,1664,148,17,42,4,24,36,4)
    for s in (-1,1):
        g.box(617*s,-129,186,1258,148,17,36,4,6,32,4)
        g.box(519*s,-935,44,450,148,17,13,2,2,10)
        g.box(705*s,-97,23,1178,155,161,10,4,2,34,4)
        g.box(704*s,-97,27,1174,313,9,11,3,2,34,4)
    g.place((0,495,0),face)
    g.box(0,420,1410,514,0,15,18,3,34,12)
    g.place()
    for x in (-264,408):
        g.box(x,62,398,536,165,5,26,1,16,18,4)
        g.trim(x,62,395,533,25,170,3,6)
        for i in (-181,181):
            for j in (-249,249):g.disc(x+i,62+j,5,170,3,12)
        for j in range(-9,10):
            for i in range(-6,7):
                g.place((x+i*27,62+j*26,170),turn(45 if (i+j)%2 else -45))
                g.box(0,0,24,5,0,2.6,2.4,1,2,1)
        g.place()
    done(g)
    # Tunnel sections taper in plan before entering the gap between seats.
    g=Mesh('C03   Gearbox tunnel and console')
    sections=[(-944,72,35,309),(-785,72,35,325),(-445,72,35,361),
              (-330,72,35,383),(-300,72,35,390),(-248,85,66,397),
              (-169,92,98,403),(-83,101,114,409),(50,107,123,423),(470,107,123,425)]
    rows=[]
    for a,b in zip(sections,sections[1:]):
        for y,x,w,h in np.linspace(a,b,math.ceil((b[0]-a[0])/25),endpoint=False):
            l=x-w;r=x+w
            p=[(l+6,165),(l,170),(l+3,h-28),(l+5,h-13),(l+10,h-5),(l+18,h)]
            p+=[(u,h) for u in np.linspace(l+18,r-18,11)[1:-1]]
            p+=[(2*x-u,v) for u,v in p[5::-1]]
            p+=[(u,165) for u in np.linspace(r-6,l+6,11)[1:-1]]
            rows.append([(u,y,v) for u,v in p])
    g.loft(rows,10)
    g.place((140,39,512),face@tilt(-11))
    g.box(0,0,231,208,-193,193,18,6,14,10,4)
    g.trim(0,20,196,98,12,0,6,7)
    g.box(0,20,180,82,0,1,5)
    for z in range(-11,56,13):g.box(0,z,183,4,1,8,1.8)
    for x in (-60,0,60):g.box(x,20,3,82,1,6,1.4)
    for x in (-102,102):
        for z in (-73,82):g.disc(x,z,5,0,4,12)
    g.place((96,-152,404),tilt(4))
    g.box(0,0,142,145,-8,11,13,2,8,8,4)
    g.trim(0,0,137,140,14,3,5,6)
    for i in (-58,58):
        for j in (-59,59):g.disc(i,j,5,8,3,12)
    g.place((72,-498,356),tilt(7))
    g.box(0,0,71,198,-14,17,11,2,5,12,4)
    g.trim(0,0,67,194,10,3,9,5)
    done(g)
    g=Mesh('C04   Concertina gaiter')
    g.place((96,-152,408))
    rings=[]
    for j in range(4):
        z=j*18;r=54-j*9
        rings.extend([(r-4,z),(r,z+4),(r,z+10),(r-3,z+14),(r-10,z+17)])
    g.lathe(0,0,rings,40)
    done(g)
    g=Mesh('C05   Gear lever and ball')
    p=(96,-152,431)
    g.place(p,tilt(6))
    g.disc(0,0,10,0,145,24)
    g.ring(0,0,14,5,116,12,32)
    g.lathe(0,0,[(33*cos(t),158+33*sin(t)) for t in np.linspace(-1.32,1.38,20)],40)
    lever=done(g,p)
    lever['Motion']='Two-axis pivot at selector ball'
    lever.lock_location=(True,)*3
    lever.lock_rotation=(False,False,True)
    g=Mesh('C06   Parking brake')
    p=(91,-405,365)
    g.place(p,tilt(-61))
    g.lathe(0,0,[(11,0),(12,36),(8,108),(13,112),(14,117),(14,207),(12,211),(6,212),(6,223),(4,225)],24)
    for j in (119,198):g.ring(0,0,15,2,j,4,24)
    g.place(p,side)
    g.disc(0,0,16,-14,28,24)
    done(g,p,'X')
    g=Mesh('C07   Pedal carrier')
    pipe(g,[(-493,337,573),(15,337,573)],14)
    for x in (-468,-20):
        g.place()
        g.box(x,401,24,152,557,32,7)
    done(g)
    for i,x in enumerate((-386,-238,-96)):
        g=Mesh('C08   '+('Clutch','Brake','Throttle')[i])
        p=(x,337,573)
        g.place(p,side)
        g.ring(0,0,20,6,-20,40,28)
        pipe(g,[p,(x,320,500),(x,251,393),(x,223,316)],11,16)
        g.place((x,211,311),face@tilt(-16))
        # Perforated pads. Share the grid edges across adjacent bores.
        nx=2 if i==2 else 3
        ny=6 if i==2 else 5
        edges={}
        for a in range(nx):
            for b in range(ny):
                u,v=(a-(nx-1)/2)*24,(b-(ny-1)/2)*26
                t=np.arange(12)*pi/6+pi/4
                rings=[]
                for outer,r,z in [(1,0,0),(0,7.5,0),(0,6,1.5),(0,6,8),(0,7.5,10),(1,0,10)]:
                    ring=[]
                    for ang in t:
                        c,d=cos(ang),sin(ang)
                        k=max(abs(c),abs(d))
                        pt=(u+(12*c/k if outer else r*c),v+(13*d/k if outer else r*d),z)
                        key=tuple(round(q,4) for q in pt)
                        if key not in edges:edges[key]=g.points([pt])[0]
                        ring.append(edges[key])
                    rings.append(ring)
                for A,B in zip(rings,rings[1:]):g.bridge(A,B)
                for j in range(12):
                    A,B=rings[0],rings[-1]
                    if (b==ny-1,a==0,b==0,a==nx-1)[j//3]:
                        k=(j+1)%12
                        g.quad((A[j],A[k],B[k],B[j]))
        done(g,p,'X')
    g=Mesh('C09   Suppression bottle and cradle')
    g.place((452,296,173))
    g.lathe(0,0,[(39,0),(49,4),(53,11),(54,26),(54,272),(53,280),(49,290),(41,298),(22,307),(17,312),(17,332)],36)
    for h in (46,239):
        g.ring(0,0,58,4,h,18,40)
        g.box(0,120,43,130,h,18,6)
        g.box(0,-58,27,10,h-3,24,4)
    g.disc(0,0,12,332,36)
    g.box(22,0,93,18,357,10,7)
    g.box(32,0,78,14,343,6,6)
    g.place((452,296,518),face)
    g.disc(0,0,14,0,24)
    g.ring(0,0,14,3,23,4)
    pipe(g,[(449,296,516),(403,296,516),(373,295,507),(354,290,480),(346,287,440),(349,281,313)],7,16,15)
    done(g)
    g=Mesh('C10   Rear view mirror')
    pipe(g,[(0,65,1266),(0,44,1214),(0,23,1197)],9)
    g.place((0,25,1193),face)
    g.box(0,0,248,76,-9,19,19,4,18,5,6)
    g.trim(0,0,245,74,18,10,5,6,18,5)
    g.box(0,-40,28,8,0,8,3)
    done(g)
    bpy.context.view_layer.update()

def audit_c():
    def tree(o,v):
        q=np.empty(len(o.data.polygons)*4,'i')
        o.data.polygons.foreach_get('vertices',q)
        return BVHTree.FromPolygons(v,q.reshape(-1,4))
    contacts=[]
    items=[]
    for o,w in created:
        v=world_mm(o)
        items.append((o,v.min(0),v.max(0),tree(o,v)))
    for o in body:
        v=world_mm(o)
        if not len(v):continue
        u=None
        for g,a,b,t in items:
            if (a>v.max(0)).any() or (b<v.min(0)).any():continue
            if u is None:u=tree(o,v)
            if h:=u.overlap(t):
                pts=v[[i for j in set(k[0] for k in h) for i in o.data.polygons[j].vertices]]
                contacts.append((o.name,g.name))
                print('CLASH',o.name,g.name,pts.min(0).round(),pts.max(0).round(),flush=True)
    for i,(o,a,b,t) in enumerate(items):
        if not o.name.startswith('C'):continue
        for g,c,d,u in items[:i]:
            if (a>d).any() or (b<c).any():continue
            if t.overlap(u) and g.name.startswith(('L  ','R  ')) and 'S11' not in g.name:
                contacts.append((o.name,g.name))
    print('Body, glass and seat clashes:',contacts,flush=True)
    print('Interior:',len(created),'objects,',sum(len(o.data.polygons) for o,_ in created),'quads',flush=True)
    return contacts

# The donor's Belt is a pair of broad horizontal sheets underneath the
# side windows. Preserve the exterior shoulder, cutting back only the shelf.
def inset_sills():
    ob=bpy.data.objects['Belt']
    v=world_mm(ob)
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    inner=[bm.verts[i] for i,(x,y,z) in enumerate(v) if -1185<y<412 and abs(x)<648]
    bmesh.ops.delete(bm,geom=inner,context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

def part_o():
    global group
    group=bpy.data.collections.new('O  |  Doors and jambs')
    scene.collection.children.link(group)
    doors=[]
    # The former end cushions extended to the outer wing, right through
    # the new door cards. Tuck only the end rolls inboard of the latch.
    pad=next(ob for ob,w in created if ob.name.startswith('D01 '))
    # Keep the cluster return wide enough for TEMP. Only the upholstered
    # pad, built before the return, needs the full door-side taper.
    pad_end=pad['Pad vertices']
    for p in pad.data.vertices:
        x=p.co.x
        if x<-.588 and p.index>=pad_end:
            p.co.x=max(x,-.631+(x+.631)*.29)
            continue
        if abs(x)>.588:
            p.co.x=math.copysign(.588+(abs(x)-.588)*.295,x)
    pad.data.update()
    def faces(o):
        q=np.empty(len(o.data.polygons)*4,'i')
        o.data.polygons.foreach_get('vertices',q)
        return q.reshape(-1,4)

    def grid(o,start,across):
        # Recover the two directions of the original welded quad net.
        bm=bmesh.new();bm.from_mesh(o.data)
        v=world_mm(o);v[:,0]*=s
        corners=[p for p in bm.verts if len(p.link_edges)==2]
        a=max(corners,key=lambda p:start(*v[p.index]))
        along=max(a.link_edges,key=lambda e:across(*(v[e.other_vert(a).index]-v[a.index])))
        row=[a]
        while True:
            a=along.other_vert(a);row.append(a)
            if len(a.link_edges)==2:break
            along=next(e for e in a.link_edges if e.is_boundary and e!=along)
        rows=[];seen=set()
        while row:
            rows.append([p.index for p in row]);seen.update(row)
            row=[e.other_vert(p) for p in row for e in p.link_edges if e.other_vert(p) not in seen]
        assert len(seen)==len(v)
        bm.free()
        return v[rows]

    def shell(name,patches,closed=False):
        verts=[];quads=[]
        for a in patches:
            ix=np.arange(a.size//3).reshape(a.shape[:2])+len(verts)
            verts.extend(a.reshape(-1,3))
            quads.extend(np.stack((ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]),2).reshape(-1,4))
        v=np.asarray(verts)*[s,1,1]
        origin=hinge if closed else np.zeros(3)
        me=bpy.data.meshes.new(name)
        me.from_pydata(((v-origin)*.001).tolist(),[],quads)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if closed:
            assert all(e.is_manifold for e in bm.edges),name
        elif s*sum(f.normal.x for f in bm.faces)<0:
            bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        assert all(p.loop_total==4 and p.area>0 for p in me.polygons)
        me.shade_smooth()
        ob=bpy.data.objects.new(name,me);group.objects.link(ob)
        ob.show_wire=ob.show_all_edges=True
        body.append(ob)
        return ob

    def attach(o):
        mat=o.matrix_world.copy()
        o.parent=door
        o.matrix_world=mat

    def split(o,mask,name):
        # Copy only the selected islands or strips. Keep the other faces fixed.
        dst=o.copy();dst.data=o.data.copy();dst.name=name
        group.objects.link(dst);body.append(dst)
        for ob,remove in ((o,mask),(dst,~mask)):
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if remove[f.index]],context='FACES')
            bm.to_mesh(ob.data);bm.free();ob.data.update()
        bpy.context.view_layer.update()
        attach(dst)
        return dst

    for s,l in [(-1,'L'),(1,'R')]:
        hinge=np.array([825*s,550,640])
        old=bpy.data.objects['Door_'+l];crown=bpy.data.objects['Shoulder_'+l]
        side=grid(old,lambda x,y,z:y-z,lambda x,y,z:-y)
        shoulder=grid(crown,lambda x,y,z:y+2*x,lambda x,y,z:-y)
        assert side.shape==(23,37,3) and shoulder.shape[0]==17
        trim=bpy.data.objects['Door_Trim_'+l]
        tv=world_mm(trim)*[s,1,1]
        bm=bmesh.new();bm.from_mesh(trim.data)
        moving=np.zeros(len(bm.faces),bool)
        cuts={};seen=set()
        for p in bm.verts:
            if p in seen:continue
            stack=[p];seen.add(p);island=[]
            while stack:
                a=stack.pop();island.append(a)
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b not in seen:seen.add(b);stack.append(b)
            n=len(island)
            if n in (386,66,222):
                for a in island:
                    for f in a.link_faces:moving[f.index]=True
            # The crease beads originally extended through both seams.
            # End each one at its own side of the rounded gap moulding.
            if n in (90,54,222):
                ids=[a.index for a in island]
                ys=tv[ids,1]
                ends={90:(525,ys.max()),54:(ys.min(),-698),222:(-685,512)}
                lo,hi=ends[n]
                for i in ids:
                    y=tv[i,1]
                    t=(y-ys.min())/(ys.max()-ys.min())
                    trim.data.vertices[i].co.y+=(lo+t*(hi-lo)-y)*.001
            if n in (296,304):
                # Walk the rings of the original 8-sided shut line.
                a=min((p for p in island if p.is_boundary),key=lambda p:tv[p.index,2] if n==296 else tv[p.index,1])
                ring={a}
                for _ in range(4):
                    ring.update([e.other_vert(p) for p in ring for e in p.link_edges if e.is_boundary])
                used=set();path=[]
                while ring:
                    path.append(tv[[p.index for p in ring]].mean(0));used.update(ring)
                    ring={e.other_vert(p) for p in ring for e in p.link_edges}-used
                cuts['bottom' if n==304 else ('front' if path[0][1]>0 else 'rear')]=np.array(path)
        bm.free()
        # The horizontal shut line crosses the original lower row of quads.
        sill=cuts['bottom']
        def low(dz):
            a,b=side[1:3]
            z=np.interp(a[:,1],sill[:,1],sill[:,2])+dz
            return a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
        base_edge=low(0)
        outer=side[2:].copy()
        outer=np.vstack([low(4.6)[None],outer])
        outer[:,0,1]-=5.3;outer[:,-1,1]+=5.3
        # Follow both curved seams over the shoulder. Preserve all the
        # original longitudinal rails away from the two new cut edges.
        ia,ib=[np.argmin(abs(shoulder[0,:,1]-p[1])) for p in side[-1,[0,-1]]]
        assert ib-ia==36
        cap=shoulder[:,ia:ib+1].copy()
        for j,row in enumerate(shoulder.copy()):
            for key,i,k,d in [('front',ia,0,-1),('rear',ib,-1,1)]:
                y=cuts[key][-17+j,1]
                def sample(t):
                    return np.array([np.interp(t,row[::-1,1],u) for u in row[::-1].T])
                # Relax four columns around the cut, sampling on the old skin.
                for a in range(5):
                    t=a/5
                    cap[j,k-d*a]=sample((y+d*(5.3+1.6*j/16))*(1-t)+row[i-d*5,1]*t)
                    shoulder[j,i+d*a]=sample(y*(1-t)+row[i+d*5,1]*t)
        cap[0]=outer[-1]
        skin=np.vstack([outer,cap[1:]])
        # The hem turns round into the inner pressing, including the
        # narrow waist under the window scraper.
        inner=skin.copy()
        u=np.linspace(0,1,skin.shape[1])
        h=np.r_[np.linspace(354,858,len(outer)),np.linspace(865,959,16)]
        inner[:,:,0]=np.interp(h,[354,390,890,959],[728,731,731,709])[:,None]
        inner[:,:,1]=np.interp(h,[354,860,959],[458,454,378])[:,None]*(1-u)-u*598
        inner[:,:,2]=h[:,None]
        patches=[skin,inner]
        for edge,inside in [(skin[0],inner[0]),(skin[-1],inner[-1]),(skin[:,0],inner[:,0]),(skin[:,-1],inner[:,-1])]:
            patches.append(np.array([edge+(inside-edge)*t for t in (0,.075,.24,.5,.78,.94,1)]))
        for ob in (old,crown):
            body.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
        shell('Shoulder_'+l,[shoulder[:,:ia+1],shoulder[:,ib:]])
        shell('O  Sill skin '+l,[np.vstack([side[:2],base_edge[None]])])
        door=shell('Door_'+l,patches,True)
        door.location=hinge*.001
        door.lock_location=(True,)*3;door.lock_rotation=(True,True,False)
        door['Open degrees']=s*65
        limit=door.constraints.new('LIMIT_ROTATION');limit.owner_space='LOCAL'
        limit.use_limit_z=True;limit.min_z=radians(min(0,65*s));limit.max_z=radians(max(0,65*s))
        doors.append((s,door))
        bpy.context.view_layer.update()
        attach(bpy.data.objects['Mirror_'+l])
        split(trim,moving,'O  Hardware '+l)
        for name in ('Belt','Window_Trim','Roof'):
            o=bpy.data.objects[name];v=world_mm(o)[faces(o)]*[s,1,1]
            x,y,z=v.mean(1).T
            if name=='Belt':
                mask=(x>620)&(y>-580)&(y<362)
            elif name=='Window_Trim':
                mask=(x>700)&(y>-584)&(y<347)&(z<1021)
            else:
                # Three rows of sill between the roof reveal and shoulder.
                mask=(x>698)&(y>-584)&(y<361)&(z<995)
            strip=split(o,mask,'O  '+name+' '+l)
            w=world_mm(strip)
            for p,(_,y0,z0) in zip(strip.data.vertices,w):
                if y0<w[:,1].min()+2:
                    p.co.y+=.007 if name=='Belt' else .0015
                if y0>w[:,1].max()-2:p.co.y-=.0006
                if name=='Belt':
                    p.co.x+=s*(700-s*w[p.index,0])*.00049
            strip.data.update()
            # Relieve the underside of the fixed scraper ends where the
            # crown passes beneath them. Leave the visible lip in place.
            if name=='Roof':
                for p,(x0,y0,z0) in zip(o.data.vertices,world_mm(o)):
                    if s*x0>=699 and -695<y0<451 and z0<996:
                        p.co.z+=.0018
                o.data.update()

        def detail(g,mobile=True):
            # Panel coordinates are forward, up, depth towards the cabin.
            g.v=np.array(g.v)[:,[2,1,0]]*[s,1,-1]
            ob=g.finish()
            ob.location=(0,0,0)
            bpy.context.view_layer.update()
            if mobile:attach(ob)
        g=Mesh('O  Panel '+l)
        g.box(-73,646,1010,556,729,2,27,.7,25,14,6)
        g.box(-73,646,998,544,719,10,24,2,26,14,6)
        g.trim(-73,646,973,518,18,715,4,5,23,13)
        for z in (494,512,684,702,854):
            g.box(-73,z,940,6,715,4,2.8,.9,26,2)
        g.box(-73,941,964,36,708,22,15,4,24,3,6)
        g.box(-108,968,919,28,676,32,12,4,28,3,6)
        for y in (-539,-288,-45,198,393):
            for z in (406,887):
                g.disc(y,z,8,712,4,16);g.disc(y,z,5,709,3,12)
        detail(g)
        g=Mesh('O  Recess and latch '+l)
        g.box(167,782,230,94,707,12,19,2,10,4,6)
        g.trim(167,782,225,89,17,698,9,9)
        g.box(245,781,40,70,681,26,12,4)
        g.box(166,768,149,18,676,16,8,3,10)
        g.box(94,772,19,26,679,19,8,3)
        g.disc(246,782,9,677,4,16)
        detail(g)
        g=Mesh('O  Pull loop '+l)
        for z in (557,646):
            g.box(0,z,62,46,702,17,7,2)
            for y in (-19,19):
                g.disc(y,z,8,697,5,16);g.disc(y,z,5,694,3,12)
        path=np.array([(701,646),(689,635),(675,615),(665,594),(660,573),(659,547),(662,529),(668,521),(675,523),(682,531),(689,544),(701,557)])
        rows=[]
        for (x,z),(dx,dz) in zip(path,np.gradient(path,axis=0)):
            r=math.hypot(dx,dz)
            rows.append([(y,z+t*dx/r,x-t*dz/r) for t in [-3,3] for y in ([-16,-13,-10,0,10,13,16] if t<0 else [16,13,10,0,-10,-13,-16])])
        g.loft(rows,6)
        detail(g)

        # Boxed A and B returns, continuous step and inset sill plate.
        frame=[]
        for i,d in [(0,1),(-1,-1)]:
            a=np.vstack([base_edge[i],side[2:,i]])
            b=a.copy();b[:,0]=703;b[:,1]+=d*26
            frame.append(np.array([a+(b-a)*t for t in (0,.08,.36,.68,.87,1)]))
            frame.append(np.array([b,b+[0,d*8,0],b+[0,d*48,0]]))
        b=base_edge.copy();b[:,0]=700;b[:,2]=317
        frame.append(np.array([base_edge+(b-base_edge)*t for t in (0,.15,.4,.74,1)]))
        frame.append(np.array([b,b-[0,0,8],b-[0,0,72]]))
        shell('O  Jamb returns '+l,frame)
        g=Mesh('O  Scuff plate '+l)
        g.box(-47,293,1080,53,692,8,9,2,26,3)
        for y in (-553,-260,166,455):g.disc(y,295,6,689,3,12)
        detail(g,False)
    bpy.context.view_layer.update()
    return doors

def check_doors(doors):
    def geometry(ob):
        v=world_mm(ob)
        q=np.empty(len(ob.data.polygons)*4,'i')
        ob.data.polygons.foreach_get('vertices',q)
        return v,q.reshape(-1,4)
    for s,door in doors:
        parts=[door,*door.children]
        fixed=[]
        for o in body+[g for g,w in created]:
            if o in parts:continue
            v,q=geometry(o)
            if not len(v) or max(v[:,0]*s)<625 or min(v[:,1])>570 or max(v[:,1])<-720 or min(v[:,2])>1100 or max(v[:,2])<320:continue
            fixed.append((o,v.min(0),v.max(0),BVHTree.FromPolygons(v,q)))
        findings={}
        c=np.array(door.location)*1000
        def sweep(o):
            v,q=geometry(o)
            hits={}
            for angle in [0,.02,.05,.1,.2,.35,.5,.75,*np.arange(1,65.01,.5)]:
                w=(v-c)@turn(s*angle).T+c
                a=w.min(0);b=w.max(0);tree=None
                for other,lo,hi,t in fixed:
                    if (a>hi).any() or (b<lo).any():continue
                    if tree is None:tree=BVHTree.FromPolygons(w,q)
                    if h:=tree.overlap(t):
                        pts=v[q[[i for i,j in h]]].mean(1)
                        hits.setdefault((o.name,other.name),[]).append((angle,pts))
            return hits
        for o in parts:
            hits=sweep(o)
            # Allow a small extra hem clearance at the traced seams. Adjust
            # just the edge rows and feather into the adjacent quad strip.
            for _ in range(3):
                if not hits:break
                v,q=geometry(o)
                pts=np.vstack([p for vals in hits.values() for a,p in vals])
                y,z=v[:,1],v[:,2]
                offset=np.zeros_like(v)
                if o==door:
                    if min(pts[:,2])<355:
                        offset[:,2]=np.clip((356-z)/12,0,1)*1.2
                    if max(pts[:,1])>368 or min(pts[:,1])<-570:
                        for front in (True,False):
                            d=1 if front else -1
                            edge=pts[d*pts[:,1]>(368 if front else 570)]
                            if not len(edge):continue
                            station=np.interp(z,side[:,0 if front else -1,2],side[:,0 if front else -1,1])
                            taper=np.clip(1-(d*(station-y)-6)/25,0,1)
                            zone=np.clip(1-np.maximum(edge[:,2].min()-z,z-edge[:,2].max())/60,0,1)
                            offset[:,1]-=d*1.4*taper*zone
                    if max(pts[:,2])>948:
                        offset[:,2]-=1.1*np.clip((z-950)/24,0,1)*np.clip((739-abs(v[:,0]))/29,0,1)
                elif o.name.startswith(('O  Roof','O  Belt','O  Window_Trim')):
                    for d in (-1,1):
                        if max(d*pts[:,1])>max(d*y)-40:
                            offset[:,1]-=d*1.6*np.clip(1-(max(d*y)-d*y)/47,0,1)
                if not offset.any():break
                inv=np.linalg.inv(np.array(o.matrix_world)[:3,:3])
                for i in np.flatnonzero(offset.any(1)):
                    o.data.vertices[i].co+=Vector(inv@offset[i])*.001
                o.data.update()
                hits=sweep(o)
            findings.update(hits)
        for key,vals in findings.items():
            p=np.vstack([v for a,v in vals])
            print('O contact',*key,vals[0][0],vals[-1][0],p.min(0).round(),p.max(0).round(),flush=True)
        print('Door sweep',door.name,len(findings),'contact pairs',flush=True)
        assert not findings,findings.keys()

def check_p():
    blockers=[]
    for o,_ in created:
        if o.name.startswith(('D01 ','D31 ','D02 ','D30 ')):
            blockers.append((o.name[:3],BVHTree.FromPolygons(world_mm(o),[p.vertices[:] for p in o.data.polygons])))
    for o,_ in created:
        if o.name not in ('D11   Clock','D11   OIL','D11   TEMP'):continue
        v=world_mm(o)
        for y in (Y0-940,-1045):
            eye=Vector((-228,y,1150))
            hits={}
            for name,tree in blockers:
                for p in v[v[:,1]<Y0-3.95]:
                    ray=Vector(p)-eye
                    if tree.ray_cast(eye,ray,ray.length-.05)[0] is not None:
                        hits[name]=hits.get(name,0)+1
            print('View',round(y),o.name,hits,flush=True)

inset_sills()
part_d()
check_fit()
seat,clear=part_s()
for o,w in seat:
    created.extend([(o,w),(next(t for t in group.objects if t.name=='R  '+o.data.name),w)])
part_c()
conflicts=audit_c()
def retire_sill_caps():
    # Part O replaces the three long temporary upper-door pads on each
    # side. The short windscreen corner pads share the same mesh.
    ob=next(o for o in bpy.data.objects if o.name.startswith('C01b '))
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    remove={p for p in bm.verts if p.co.y<-.1}
    stack=list(remove)
    while stack:
        p=stack.pop()
        for edge in p.link_edges:
            q=edge.other_vert(p)
            if q not in remove:
                remove.add(q)
                stack.append(q)
    assert remove and len(remove)<len(bm.verts)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    for i,(o,w) in enumerate(created):
        if o==ob:created[i]=(o,np.ones(len(o.data.polygons),'u1'))
    bpy.context.view_layer.update()

retire_sill_caps()
doors=part_o()
check_doors(doors)
check_p()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'car23_interior.blend'))
pictures(['cockpit','dash_front','cabin_top'])
for s,door in doors:door.rotation_euler.z=radians(s*65)
bpy.context.view_layer.update()
pictures(['doors_open'])
for s,door in doors:door.rotation_euler.z=0
bpy.context.view_layer.update()
assert not conflicts,conflicts
