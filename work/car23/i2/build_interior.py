"""Parts D and E. Interior coordinates in mm along Blender X (right), Y (forward), Z (up)."""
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
    for x in np.linspace(-564,564,81):
        side=smooth(355,480,abs(x))
        end=655-.00041*x*x-26*side
        height=1050-.000033*x*x-36*side
        path=[]
        for y in np.linspace(Y0+285,end,23):
            z=1013+(height-1013)*smooth(448,end,y)
            path.append((x,z,Y0-y))
        rows.append(path+[(a,b-9,c) for a,b,c in path[::-1]])
    shelf.loft(rows,22)
    shelf.finish()

def fascia():
    g=Mesh('D01   Dash pad and rolled binnacle')
    padded_top(g)
    # Continuous contoured return around the cluster, rolled at the front edge.
    def boundary(a,d):
        path=[]
        for x,z,s,t,r,start,end in [
            (-574,727,-1,-1,56,180,270),(76,727,1,-1,56,270,360),
            (55,869,1,1,71,360,450),(-533,869,-1,1,71,450,540)]:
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
    g.finish()
    p=Mesh('D02   Instrument backplate')
    # Inset plate with a narrow piping seam.
    p.loft([boundary(a,d) for a,d in [(-2,-4),(-1,-2),(-2,0)]],45)
    p.loft([boundary(a,d) for a,d in [(-7,0),(-6,1.3),(-4,1.3),(-3,0)]],loop=True)
    for x,z in [(-599,694),(-596,817),(-483,910),(-379,916),(-185,917),
                (-61,911),(61,915),(106,703),(-453,716),(-437,867),(80,763)]:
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
    instrument('OIL',-546,846,45,['0','2','4','6','8','10'],4,.59,'bar',160)
    instrument('TEMP',-582,745,44,['50','70','90','110','130'],4,.56,'C',160)
    instrument('FUEL',65,862,42,['E','','1/2','','F'],3,.74,'',145)
    instrument('VOLTS',-24,735,44,['10','12','14','16'],5,.43,'',160)
    instrument('Clock',-439,760,36,['12','','','3','','','6','','','9','',''],5,0)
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
        if ob.name in ('D11   RPM','D11   km/h'):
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


def pictures():
    with tempfile.TemporaryDirectory() as td:
        exe=td+'/plot.exe'
        compiler=os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe'
        subprocess.run([compiler,'/nologo','/optimize','/out:'+exe,'InteriorWire.cs'],check=True)
        for name,eye,aim,width in [
            ('dash_front',(-228,Y0-940,1150),(-228,Y0,787),1480),
            ('cockpit',(-228,Y0-940,1150),(-25,Y0,690),1980)]:
            axis=Vector(aim)-Vector(eye)
            right=axis.cross(Vector((0,0,1))).normalized()
            up=right.cross(axis).normalized()
            vertices=[];quads=[];start=0
            for ob,weight in created+[(o,None) for o in body]:
                v=world_mm(ob)
                keep=(v[:,1]>(-400 if name=='cockpit' else -310))&(v[:,2]>220)
                if weight is not None:keep[:]=True
                if not keep.any():continue
                q=np.empty(len(ob.data.polygons)*4,'i')
                ob.data.polygons.foreach_get('vertices',q)
                q=q.reshape(-1,4)
                if weight is None:weight=np.full(len(q),3 if ob.name in ('Windscreen','Roof') else 1,'u1')
                valid=keep[q].all(axis=1)
                if not valid.any():continue
                u,t,z=((v-eye)@np.array([right,up,axis.normalized()]).T).T
                scale=1600*axis.length/width/np.maximum(z,1)
                vertices.append(np.column_stack(((553 if name=='dash_front' else 800)+scale*u,450-scale*t,axis.length**2/np.maximum(z,1))))
                a=np.empty(valid.sum(),dtype=[('idx','<i4',4),('line','u1')])
                a['idx']=q[valid]+start;a['line']=weight[valid]
                start+=len(v);quads.append(a)
            with open(td+'/d.bin','wb') as f:
                f.write(struct.pack('ii',start,sum(map(len,quads))))
                np.vstack(vertices).astype('f').tofile(f)
                np.concatenate(quads).tofile(f)
            subprocess.run([exe,td+'/d.bin',str(output/(name+'.png'))],check=True)

part_d()
check_fit()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'car23_interior.blend'))
pictures()

