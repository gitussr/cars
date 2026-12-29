# Converts body.blend to GLB for ThreeJS. Reads the model only; never saves it.
import bpy,sys,mathutils
from pathlib import Path
kind,out=sys.argv[sys.argv.index('--')+1:]
light=kind=='drive'
D=bpy.data;C=bpy.context
# materials glTF cannot store: glass mixes and one view-dependent glow
GLASS={'Smoke • front':((.008,.009,.012),.76),'Smoke • privacy':((.008,.009,.012),.86),'Optical polycarbonate':((.87,.91,1),.12),'Blade window':((.45,.5,.6),.3),'Claret smoke.L':((.24,.05,.08),.3),'Claret smoke.R':((.24,.05,.08),.3)}
# tiny studio glow on metal parts, wrong at night
NOGLOW=('Black chrome chamfer','Forged cut','Forged edge','Piston housing','Rear • piston cover','Polished reflector')
for m in D.materials:
    if not m.use_nodes: continue
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    if m.name in GLASS:
        c,a=GLASS[m.name];o=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
        m.node_tree.links.new(b.outputs[0],o.inputs['Surface'])
        b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.05;b.inputs['Alpha'].default_value=a
        m.surface_render_method='BLENDED'
    e=b.inputs['Emission Strength']
    for l in list(e.links): m.node_tree.links.remove(l);e.default_value=1.0
    if m.name in NOGLOW: e.default_value=0
if light:
    for o in D.objects:
        for mod in list(o.modifiers):
            if mod.type=='SUBSURF': o.modifiers.remove(mod)
C.view_layer.update()
src=[o for o in D.objects if o.type=='MESH' and not o.hide_render]
CODE={'Front.L':'FL','Front.R':'FR','Rear.L':'RL','Rear.R':'RR'}
def group(o):
    p=o.parent
    while p:
        k=p.name.split('• ')[-1]
        if p.name.startswith('Spin'): return 'Wheel_'+CODE[k]
        if p.name.startswith(('Steer','Upright')): return 'Hub_'+CODE[k]
        p=p.parent
    return 'Body'
piv={}
for e in D.objects:
    if e.type=='EMPTY': piv[('Wheel_' if e.name.startswith('Spin') else 'Hub_')+CODE[e.name.split('• ')[-1]]]=mathutils.Matrix.Translation(e.matrix_world.translation)
piv['Body']=mathutils.Matrix.Identity(4)
dg=C.evaluated_depsgraph_get();new={}
for o in src:
    g=group(o);me=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
    M=piv[g].inverted()@o.matrix_world
    me.transform(M)
    if M.determinant()<0: me.flip_normals()
    n=D.objects.new('tmp',me);new.setdefault(g,[]).append((o.name,n))
coll=D.collections.new('Export');C.scene.collection.children.link(coll)
root=D.objects.new('Turbobreak_Car',None);coll.objects.link(root)
hubs={}
for c in ('FL','FR','RL','RR'):
    h=D.objects.new(('Steer_' if c[0]=='F' else 'Upright_')+c,None);h.location=piv['Hub_'+c].translation;h.parent=root;coll.objects.link(h);hubs[c]=h
# Front name badge: a separate node, so it can be renamed or removed on its own
NAME='BLACK HOUND';WIDTH=.66;CENTRE_Z=.945
f=D.curves.new('badge','FONT');f.body=NAME;f.font=D.fonts.load('C:/Windows/Fonts/ariblk.ttf')
f.align_x='CENTER';f.align_y='CENTER';f.size=.09;f.space_character=1.12;f.space_word=.8;f.extrude=.0055;f.bevel_depth=.0008;f.bevel_resolution=1;f.resolution_u=6
t=D.objects.new('badge',f);C.scene.collection.objects.link(t);C.view_layer.update()
dg2=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(t.evaluated_get(dg2),depsgraph=dg2);D.objects.remove(t)
xs=[v.co.x for v in me.vertices];ys=[v.co.y for v in me.vertices];k=WIDTH/(max(xs)-min(xs));mx=(max(xs)+min(xs))/2;my=(max(ys)+min(ys))/2
for v in me.vertices:
    x=(v.co.x-mx)*k;v.co=(x,-2.534+.28*x*x-v.co.z,CENTRE_Z+(v.co.y-my)*.066/(max(ys)-min(ys)))
me.materials.clear();bm=D.materials.new('Badge_chrome');bm.use_nodes=True;b=bm.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(.82,.84,.88,1);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=.2
me.materials.append(bm)
piv['Badge_Front']=mathutils.Matrix.Identity(4);new['Badge_Front']=[('badge',D.objects.new('tmp',me))]
total=0;lowest=[]
for g,L in new.items():
    for name,o in L:
        coll.objects.link(o)
        if light and g not in ('Body','Badge_Front'):
            t=len(o.data.polygons)
            r=.06 if name.startswith('Tyre • casing') else (.3 if t>200 else 1)
            if r<1:
                C.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=r
                bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
        lowest.append((min((piv[g]@v.co).z for v in o.data.vertices),name))
    bpy.ops.object.select_all(action='DESELECT')
    for _,o in L:o.select_set(True)
    a=L[0][1];C.view_layer.objects.active=a;bpy.ops.object.join()
    a.name=g;a.data.name=a.name
    a.parent=root if g in ('Body','Badge_Front') else hubs[g[-2:]]
    a.data.calc_loop_triangles();n=len(a.data.loop_triangles);total+=n
    print('X',g,'tris',n,'mats',len(a.data.materials))
    # plain names, safe in ThreeJS
for m in D.materials: m.name=m.name.replace(' • ','_').replace(' ','_').replace('.','_')
print('X total tris',total,'lowest',sorted(lowest)[:6])
bpy.ops.object.select_all(action='DESELECT')
for o in coll.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_apply=False,export_texcoords=False,export_animations=False,export_yup=True,export_cameras=False,export_lights=False)
print('X MB',Path(out).stat().st_size/1e6)
