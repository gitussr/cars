import bpy,bmesh,numpy as np,sys,time,math
from pathlib import Path
root=Path(__file__).resolve().parent
start=time.monotonic()
def report(*a):print(round(time.monotonic()-start,2),*a,flush=True)
def array(data,prop,width=3,dtype='f'):
    a=np.empty((len(data),width),dtype)
    data.foreach_get(prop,a.ravel())
    return a
def reduce(l):
    garage=l=='garage'
    bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
    o=bpy.data.objects['Hound']
    e=bpy.data.objects['Emblem_Hound_Eyes'].data
    ep=array(e.vertices,'co')
    en=array(e.vertices,'normal')
    ef=array(e.loop_triangles,'vertices',3,'i')
    if not garage:
        # Sample both original domes and retain the back flanges.
        ids=[];faces=[]
        for start in (0,626):
            a=len(ids)
            for j in (2,5,9,12):
                t=len(ids)
                ids.extend(range(start+j*48,start+(j+1)*48,4))
                if t>a:
                    for i in range(12):
                        p=t+i;q=t+(i+1)%12
                        faces.extend([(p-12,q-12,q),(p-12,q,p)])
            for i in range(12):
                p=a+i;q=a+(i+1)%12
                faces.extend([(q,p,a+48),(p+36,q+36,a+49)])
            ids.extend([start+624,start+625])
        ep,en,ef=ep[ids],en[ids],np.array(faces)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    o.modifiers.clear()
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.99999],context='VERTS')
    edge=[a for a in bm.edges if a.is_boundary]
    cap=bmesh.ops.holes_fill(bm,edges=edge,sides=0)['faces']
    assert len(cap)==1
    cap[0].material_index=0
    cap[0].smooth=False
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free()
    group=o.vertex_groups.new(name='Socket')
    p=array(me.vertices,'co')
    r=np.linalg.norm(np.abs(p)-[92,9.3,104.34],axis=1)
    group.add(np.where(r<2.1)[0].tolist(),.8 if garage else .35,'REPLACE')
    # Higher collapse costs for the narrow eyelids.
    mod=o.modifiers.new('Game','DECIMATE')
    mod.vertex_group=group.name
    mod.invert_vertex_group=True
    mod.vertex_group_factor=1.5 if garage else .5
    mod.ratio=57080/len(me.loop_triangles)
    mod.use_collapse_triangulate=True
    report('decimating',l,len(me.loop_triangles))
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if not garage:
        mod=o.modifiers.new('Road','DECIMATE')
        mod.ratio=5600/len(o.data.loop_triangles)
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    for edge in list(bm.edges):
        if edge.is_valid and not edge.is_manifold:
            assert edge.calc_length()<.01
            bmesh.ops.pointmerge(bm,verts=list(edge.verts),merge_co=edge.verts[0].co.copy())
    if not garage:
        for v in bm.verts:
            if v.co.z<5:v.co.z=1
    for face in bm.faces:
        if face.normal.z<-.99 and max(v.co.z for v in face.verts)<1.04:face.smooth=False
        else:face.smooth=True
    bm.to_mesh(me);bm.free()
    me.update()
    p=array(me.vertices,'co')
    f=array(me.loop_triangles,'vertices',3,'i')
    report('low',len(f),'eyes',len(ef),'limits',p.min(0),p.max(0))
    bm=bmesh.new();bm.from_mesh(me)
    report('bad edges',sum(not e.is_manifold for e in bm.edges),'eye verts',sum(np.linalg.norm(np.abs(p)-[92,9.3,104.34],axis=1)<2.1))
    bm.free()
    assert len(f)==len(me.polygons)
    n=array(me.vertices,'normal')
    c=array(me.color_attributes['AO'].data,'color',4)[:,:3]
    assert len(c)==len(p)
    me.uv_layers.new()
    bpy.context.tool_settings.mesh_select_mode=(False,False,True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    mask=p[f,2].max(1)>10.0001
    me.polygons.foreach_set('select',mask)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(63),island_margin=.0018 if garage else .004,margin_method='ADD',area_weight=.18,correct_aspect=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    report('unwrap',int(mask.sum()))
    uv=me.uv_layers.active
    u=array(uv.data,'uv',2)
    u.reshape(-1,3,2)[~mask]=.00025
    uv.data.foreach_set('uv',u.ravel())
    me.calc_tangents()
    t=np.column_stack((array(me.loops,'tangent'),array(me.loops,'bitangent_sign',1)))
    corner=array(me.corner_normals,'vector')
    # Keep the true Mikk tangent frame at every chart boundary.
    key=np.column_stack((f.ravel(),u,t,corner))
    _,first,remap=np.unique(key,axis=0,return_index=True,return_inverse=True)
    idx=f.ravel()[first]
    t=t[first];u=u[first]
    n=corner[first]
    t[:,:3]-=(n*t[:,:3]).sum(1)[:,None]*n
    bad=np.linalg.norm(t[:,:3],axis=1)<.9
    t[bad,:3]=np.cross(n[bad],np.eye(3)[np.abs(n[bad]).argmin(1)])
    t[:,:3]/=np.linalg.norm(t[:,:3],axis=1)[:,None]
    t[:,3]=np.where(t[:,3]<0,-1,1)
    ff=remap.reshape(-1,3)
    d=u[ff[:,1:]]-u[ff[:,0:1]]
    area=np.abs(np.cross(d[:,0],d[:,1]))*.5
    report('split',len(idx),'UV fill',area.sum(),'zero',sum(area[mask]<1e-13),'ao',np.percentile(c,[0,50,100]))
    np.savez(root/(l+'G.npz'),p=p[idx],n=n,c=c[idx],u=u,t=t,f=ff.astype('<H'),ep=ep,en=en,ef=ef.astype('<H'))
if __name__=='__main__':reduce('garage');reduce('drive')
