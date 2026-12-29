"""Blender 4.5 -b -P steel_suv.py -- build cockpit_steel steel_close"""
import random, time, json
import bpy, bmesh, math, sys, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
build=args[0]=='build'
bpy.ops.wm.open_mainfile(filepath=str(D/('suv_final.blend' if build else 'suv_steel.blend')))
s=bpy.context.scene
O,M=bpy.data.objects,bpy.data.materials
driver=s.camera
rear=O['Second row view']
lamps=bpy.data.collections['BH  /  Cabin lights']
wheel=O['D31 Steering wheel | 350 mm']
def report(*a):print('STEEL',*a,flush=True)

def metal(name,color,rough):
    m=M.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=(*color,1)
    m.metallic=1
    m.roughness=rough
    for k,v in [('Base Color',m.diffuse_color),('Metallic',1),('Roughness',rough)]:
        p.inputs[k].default_value=v
    wheel.data.materials.append(m)
    return len(wheel.data.materials)-1,m.node_tree,p

def finish():
    idx,nt,p=metal('Spoke_Steel',(.62,.63,.65),.145)
    def node(typ,x):
        n=nt.nodes.new('ShaderNode'+typ)
        n.location=x,290
        return n
    a=node('Attribute',-1080)
    a.attribute_name='Spoke grain'
    noise=node('TexNoise',-855)
    noise.inputs['Scale'].default_value=1.
    noise.inputs['Detail'].default_value=2.
    nt.links.new(a.outputs['Vector'],noise.inputs['Vector'])
    remap=node('MapRange',-605)
    remap.inputs['To Min'].default_value=.105
    remap.inputs['To Max'].default_value=.185
    nt.links.new(noise.outputs['Fac'],remap.inputs[0])
    nt.links.new(remap.outputs[0],p.inputs['Roughness'])
    bump=node('Bump',-365)
    bump.location.y=-60
    bump.inputs['Strength'].default_value=.23
    bump.inputs['Distance'].default_value=.000012
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],p.inputs['Normal'])
    black=metal('Clamps | satin black metal',(.055,.061,.07),.295)[0]
    me=wheel.data
    bm=bmesh.new()
    bm.from_mesh(me)
    seen=set()
    frames=[]
    clamps=0
    for v in list(bm.verts):
        if v in seen:continue
        q=[v]
        seen.add(v)
        for w in q:
            for e in w.link_edges:
                z=e.other_vert(w)
                if z not in seen:seen.add(z);q.append(z)
        fs={f for w in q for f in w.link_faces}
        mats={f.material_index for f in fs}
        if (len(q),tuple(sorted(mats))) in [(226,(5,)),(224,(2,)),(104,(6,))]:
            for f in fs:f.material_index=black
            clamps+=1
        if mats!={3}:continue
        assert len(q)==494
        x=np.array([v.co for v in q])
        c=x.mean(0)
        axes=np.linalg.svd(x-c,full_matrices=False)[2]
        frames.append((Vector(c),Matrix(axes.tolist())))
        for f in fs:f.material_index=idx
    assert len(frames)==3 and clamps==12,(len(frames),clamps)
    edges=[e for e in bm.edges if e.link_faces and e.link_faces[0].material_index==idx and e.calc_face_angle(0)>.75]
    report('bevel edges',len(edges),'custom normals',me.has_custom_normals)
    bmesh.ops.bevel(bm,geom=edges,offset=.00079,segments=5,profile=.5,affect='EDGES',clamp_overlap=False)
    bm.normal_update()
    for f in bm.faces:
        if f.material_index==idx:f.smooth=True
    bm.to_mesh(me)
    bm.free()
    me.update()
    grain=me.attributes.new('Spoke grain','FLOAT_VECTOR','POINT')
    normals=[n.vector.copy() for n in me.corner_normals]
    # Tangency at each fillet end. The subtle crown in the face normals
    # spreads the cabin reflections without displacing the steel sheet.
    full={}
    for f in me.polygons:
        if f.material_index!=idx:continue
        if f.area<1e-13:continue
        c,r=min(frames,key=lambda cr:(f.center-cr[0]).length)
        n=r@f.normal
        if abs(n.z)>.9999 or abs(n.z)<.012:
            for i in f.vertices:full.setdefault(i,[]).append(f.normal.copy())
    for f in me.polygons:
        if f.material_index!=idx:continue
        c,r=min(frames,key=lambda cr:(f.center-cr[0]).length)
        for j in f.loop_indices:
            i=me.loops[j].vertex_index
            v=me.vertices[i]
            x,y,z=r@(v.co-c)
            grain.data[i].vector=(x*42,y*3700,z*3700)
            n=r@(sum(full[i],Vector()).normalized() if i in full else v.normal)
            n.x+=x*1.1*abs(n.z)
            n.y+=y*6.8*abs(n.z)
            normals[j]=r.transposed()@n.normalized()
    me.normals_split_custom_set(normals)
    me.update()
    report('steel faces',sum(f.material_index==idx for f in me.polygons),'clamp parts',clamps)
if build:
    finish()
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_steel.blend'),compress=True)
if len(args)==1:sys.exit()
# Use the original temporary rig and the driver leather detail pass.
preview=False
wide=True
photo=(D/'leather_suv.py').read_text(encoding='utf-8-sig')
exec(photo[photo.index("setup=(D/'finish_suv.py')"):photo.index('for shot in args[1:]:')])
for shot in args[1:]:
    assert shot in ('cockpit_steel','steel_close')
    s.render.resolution_x,s.render.resolution_y=1600,900
    s.cycles.samples=32
    if shot=='cockpit_steel':
        s.camera=driver
        s.cycles.filter_width=.59
        preserve_detail()
    else:
        s.camera=cam
        s.cycles.filter_width=.72
        s.render.use_compositing=False
        point=Vector((.450,-.282,1.254))
        cam.location=point+Vector((.075,.451,.186))
        aim(cam,point)
        cam.data.lens=cam.data.sensor_width* .495/.385
    s.camera.data.dof.use_dof=False
    s.render.filepath=str(D/(shot+'.png'))
    report('render',shot)
    bpy.ops.render.render(write_still=True)

