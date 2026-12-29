"""Blender 4.5 -b -P steel2_suv.py -- build cockpit_steel2 steel_close2"""
import random, time, json, sys, math
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
build=args[0]=='build'
bpy.ops.wm.open_mainfile(filepath=str(D/('suv_steel.blend' if build else 'suv_steel2.blend')))
s=bpy.context.scene
O,M=bpy.data.objects,bpy.data.materials
driver=s.camera
rear=O['Second row view']
lamps=bpy.data.collections['BH  /  Cabin lights']
wheel=O['D31 Steering wheel | 350 mm']
def report(*a):print('STEEL2',*a,flush=True)

# All design coordinates in mm. Recover each original frame from the
# stored brush coordinates, including the sign of the longitudinal axis.
def extract():
    me=wheel.data
    slot=me.materials.find('Spoke_Steel')
    assert slot>=0
    ids=sorted({i for p in me.polygons if p.material_index==slot for i in p.vertices})
    pos=np.array([me.vertices[i].co[:] for i in ids])*1000
    grain=me.attributes['Spoke grain']
    coords=np.array([grain.data[i].vector[:] for i in ids])*[1000/42,1000/3700,1000/3700]
    frames=[]
    for mask in [pos[:,2]<1260,(pos[:,2]>=1260)&(pos[:,0]<450),(pos[:,2]>=1260)&(pos[:,0]>450)]:
        g=coords[mask].copy()
        assert len(g)==818
        sign=1 if g[:,0].max()>51 else -1
        g[:,0]*=sign
        xmin=g[:,0].min()
        g[:,0]-=xmin
        assert abs(g[:,0].max()-98)<.002
        fit=np.linalg.lstsq(np.c_[g,np.ones(len(g))],pos[mask],rcond=None)[0]
        u,_,v=np.linalg.svd(fit[:3])
        rot=u@v
        origin=fit[3]
        assert np.max(abs(g@rot+origin-pos[mask]))<.002
        frames.append((origin,rot,xmin,sign))
    bm=bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    doomed=list({v for f in bm.faces if f.material_index==slot for v in f.verts})
    seen=set(doomed)
    for v in doomed:
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in seen:
                seen.add(w)
                doomed.append(w)
    xyz=np.array([v.co[:] for v in doomed])*1000
    bounds=np.array([np.max(abs((xyz-origin)@rot.T-[49,0,0])/[49.2,24.2,3.2],axis=1) for origin,rot,_,_ in frames])
    report('old vertices',len(doomed),'bounds',bounds.min(axis=0).max())
    assert bounds.min(axis=0).max()<1.0
    bmesh.ops.delete(bm,geom=doomed,context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.update()
    return frames

R=.72
N=96
holes=[(24.,11.),(73.,9.)]
points,faces,normals,brush=[],[],[],[]
widths,errors=[],[]
def plate(origin,rot,xmin,sign):
    first=len(points)
    def vertex(xy,z,n):
        x,y=xy
        points.append((np.array([x,y,z])@rot+origin)*.001)
        brush.append(((x+xmin)*sign*.042,y*3.7,z*3.7))
        # Retain the original gentle optical crown across the polished sheet.
        n=np.array(n,dtype=float)
        n[:2]+=np.array([(x+xmin)*.0011,y*.0068])*abs(n[2])
        normals.append(tuple((n/np.linalg.norm(n))@rot))
        return len(points)-1
    def connect(a,b):
        for i in range(len(a)):
            face=tuple(dict.fromkeys((a[i-1],a[i],b[i],b[i-1])))
            if len(face)>=3:faces.append(face)
    # Offset the four planes and sweep quarter circles around the
    # inset perimeter. Each corner terminates at one shared cap vertex.
    slope=.086
    def h(x):return 24-slope*x-R*math.hypot(1,slope)
    corners=np.array([(R,-h(R)),(98-R,-h(98-R)),(98-R,h(98-R)),(R,h(R))])
    a=math.atan(slope)
    angles=[-math.pi,a-math.pi/2,0,math.pi/2-a,math.pi]
    arcs=[np.array([(math.cos(t),math.sin(t)) for t in np.linspace(l,r,9)]) for l,r in zip(angles,angles[1:])]
    unit=np.array([(math.cos(i*math.tau/N),math.sin(i*math.tau/N)) for i in range(N)])
    caps=[corners]+[np.array([x,0])+(r+R)*unit for x,r in holes]
    flat=np.concatenate(caps)
    edges=[]
    start=0
    for loop in caps:
        edges.extend((start+i,start+(i+1)%len(loop)) for i in range(len(loop)))
        start+=len(loop)
    coords,_,tri,source,_,_=delaunay_2d_cdt([Vector(p) for p in flat],edges,[],1,.000001)
    assert len(coords)==len(flat)
    triangles=[]
    for f in tri:
        ids=[source[i][0] for i in f]
        if any(all(k<=i<k+N for i in ids) for k in (4,4+N)):continue
        assert len(f)==3
        triangles.append(ids)
    assert len(triangles)==len(flat)+2
    ends=[]
    for side in [-1,1]:
        cap=[vertex(p,side*3,(0,0,side)) for p in flat]
        faces.extend(tuple(cap[i] for i in t) for t in triangles)
        prev=[[i for i in cap[:4] for _ in range(9)],cap[4:4+N],cap[4+N:]]
        top=prev
        for t in np.linspace(0,math.pi/2,9)[1:]:
            sn,cs=math.sin(t),math.cos(t)
            z=side*(3-R+R*cs)
            loops=[[vertex(p+R*sn*d,z,(*tuple(d*sn),side*cs)) for p,arc in zip(corners,arcs) for d in arc]]
            for x,r in holes:
                loops.append([vertex([x,0]+(r+R-R*sn)*d,z,(-d[0]*sn,-d[1]*sn,side*cs)) for d in unit])
            for b,c in zip(prev,loops):connect(b,c)
            prev=loops
        ends.append(prev)
        for b,c in zip(top,prev):
            for i,j in zip(b,c):
                delta=(np.float32(points[i]).astype(float)-np.float32(points[j]))@rot.T*1000
                widths.extend([np.linalg.norm(delta[:2]),abs(delta[2])])
        for ring,(x,r) in zip(prev[1:],holes):
            xy=((np.float32([points[i] for i in ring]).astype(float)*1000-origin)@rot.T)[:,:2]-[x,0]
            for sample in (xy,(xy+np.roll(xy,1,axis=0))*.5):
                errors.extend(abs(np.linalg.norm(sample,axis=1)-r))
    for b,c in zip(*ends):connect(b,c)

def rebuild():
    for frame in extract():plate(*frame)
    mat=M['Spoke_Steel']
    mat.diffuse_color=(.72,.73,.75,1)
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=mat.diffuse_color
    me=bpy.data.meshes.new('Polished steel spokes')
    me.from_pydata(points,[],faces)
    me.update()
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold and v.link_faces for v in bm.verts)
    assert len(bm.verts)-len(bm.edges)+len(bm.faces)==-6
    assert len({tuple(v.co) for v in bm.verts})==len(points)
    assert len({frozenset(f.verts) for f in bm.faces})==len(faces)
    assert min(f.calc_area() for f in bm.faces)>1e-12
    bm.verts.index_update()
    for f in bm.faces:
        if f.normal.dot(Vector(normals[f.verts[0].index]))<0:f.normal_flip()
    assert all(e.is_contiguous for e in bm.edges)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    attr=me.attributes.new('Spoke grain','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.asarray(brush,dtype=np.float32).ravel())
    me.normals_split_custom_set_from_vertices(normals)
    me.update()
    ob=O.new('D31 | Steel spokes',me)
    wheel.users_collection[0].objects.link(ob)
    ob.parent=wheel
    assert max(errors)<.1 and min(widths)>.6 and max(widths)<.8
    report('faces',len(faces),'loose 0 doubled 0 nonmanifold 0, max radial error %.6f mm, fillet %.6f to %.6f mm'%(max(errors),min(widths),max(widths)))

if build:
    rebuild()
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_steel2.blend'),compress=True)
if len(args)>1:
    # Run the unchanged steel camera and detail pipeline with new output names.
    pipeline=(D/'steel_suv.py').read_text(encoding='utf-8-sig').split('# Use the original temporary rig')[1]
    pipeline=pipeline[pipeline.index('preview=False'):]
    exec(pipeline.replace("'cockpit_steel'","'cockpit_steel2'").replace("'steel_close'","'steel_close2'"))

