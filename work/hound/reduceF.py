import sys,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
def reduce():
    bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
    o=bpy.data.objects['Hound']
    bpy.context.view_layer.objects.active=o
    src=o.data.copy()
    src.calc_loop_triangles()
    vs=[v.co.copy() for v in src.vertices]
    ns=[v.normal.copy() for v in src.vertices]
    ts=[tuple(t.vertices) for t in src.loop_triangles]
    tree=BVHTree.FromPolygons(vs,ts,all_triangles=True)
    print('src',len(ts),flush=True)
    for l,n in [('garage',29600),('drive',3800)]:
        m=o.modifiers.new('Game','DECIMATE')
        m.ratio=n/len(o.data.loop_triangles)
        m.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=m.name)
        me=o.data
        me.calc_loop_triangles()
        print(l,len(me.loop_triangles),time.time(),flush=True)
        positions=[];normals=[];colors=[]
        ao=me.color_attributes['AO'].data
        errors=[]
        for v in me.vertices:
            x,y,z=v.co
            p,normal,k,d=tree.find_nearest(v.co)
            a,b,c=ts[k]
            vn=barycentric_transform(p,vs[a],vs[b],vs[c],ns[a],ns[b],ns[c]).normalized()
            if vn.length<.95 or vn.dot(v.normal)<.15:vn=v.normal
            positions.append((-y,z,-x-9))
            normals.append((-vn.y,vn.z,-vn.x))
            colors.append(tuple(ao[v.index].color[:3]))
            errors.append(d)
        print('deviation mm',np.percentile(errors,[50,95,100]),'ao',np.percentile(colors,[0,50,95,100]),flush=True)
        np.savez(root/(l+'.npz'),p=np.array(positions,'f')*.001,n=np.array(normals,'f'),c=np.array(colors,'f'),f=np.array([t.vertices[:] for t in me.loop_triangles],'<H'))
if __name__=='__main__':reduce()
