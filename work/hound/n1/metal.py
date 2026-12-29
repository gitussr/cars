import runpy,sys,time,bpy,numpy as np,math,bmesh
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
start=time.time()
mode=sys.argv[-1]
sys.argv=['build_hound.py','--','metal']
data=runpy.run_path(str(root/'build_hound.py'))
obj=data['obj']
P=data['pos']
print('bounds',P.min(0),P.max(0))
for a in (-1,1):
    for b in (-1,1):
        foot=P[(P[:,0]*a>0)&(P[:,1]*b>0)&(P[:,2]<2)]
        print('foot',foot.min(0),foot.max(0))
scene=bpy.context.scene
for ob in list(scene.objects):
    if ob!=obj:bpy.data.objects.remove(ob,do_unlink=True)
obj.data.materials.clear()
obj.data.name='Hound | polished casting'
obj.name='Hound | Silver'
k=240/np.ptp(P[:,0])
P*=k
P[:,0]-=.5*(P[:,0].min()+P[:,0].max())
P[:,2]+=8.85
mesh=obj.data
# Taubin fairing of the sampling grid, preserving the low-frequency profile.
x,y,z=P.T
weight=np.clip((x+93)/28,0,1)*np.clip((z-15)/9,0,1)
weight=np.maximum(weight,.56*np.clip((-x-104)/6,0,1))
for _ in range(5):
    data['fair'](P,data['quads'],weight*.5,1)
    data['fair'](P,data['quads'],-weight*.43,1)
# Feather the transition from the orbital loops into the cheek and brow.
u=(x/k+96.206)*.63+(abs(y)/k-11.1)*.777
h=(z-8.85)/k-99.45-.22*u
w=np.clip((np.hypot(u/4.1,h/1.95)-1.02)*3,0,1)
w*=np.exp(-((x+93)/12)**4-((z-105)/10)**4)
for _ in range(13):
    data['fair'](P,data['quads'],w*.52,1)
for _ in range(4):
    data['fair'](P,data['quads'],weight*.49,1)
    data['fair'](P,data['quads'],-weight*.38,1)
mesh.vertices.foreach_set('co',P.astype('f').ravel())
mesh.update()
def paint(me,tint):
    col=me.color_attributes.new(name='AO',type='BYTE_COLOR',domain='POINT')
    rgba=np.ones((len(me.vertices),4),'f')
    rgba[:,:3]=np.asarray(tint).reshape(-1,1)
    col.data.foreach_set('color',rgba.ravel())
    me.color_attributes.active_color=col
# Cosine-weighted ambient visibility in the local tangent frame.
def visibility():
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(P.tolist(),data['quads'].tolist())
    normals=np.empty(P.shape,'f')
    mesh.vertices.foreach_get('normal',normals.ravel())
    U=np.cross(normals,np.where((abs(normals[:,2])<.92)[:,None],[0,0,1],[1,0,0]))
    U/=np.maximum(np.linalg.norm(U,axis=1)[:,None],1.e-7)
    V=np.cross(normals,U)
    O=list(map(Vector,P+normals*.035))
    ao=np.zeros(len(P))
    for i in range(20):
        a=i*2.399963
        r=(i+.5)/20
        ray=(np.cos(a)*U+np.sin(a)*V)*np.sqrt(r)+normals*np.sqrt(1-r)
        ao+=np.array([1-(tree.ray_cast(p,d,16)[3] or 16)/16 for p,d in zip(O,ray)])
    vals=(ao/20)[:,None]
    data['fair'](vals,data['quads'],np.full(len(P),.55),4)
    tint=np.clip(1-vals[:,0]*1.52,.15,1)
    # Shade only the recessed gums, preserving polished speculars on enamel.
    X=x/k+data['origin_x']
    Y=abs(y)/k
    Z=(z-8.85)/k+data['floor_z']
    upper=np.clip((82.65-Z)/9.2,0,1)
    lower=np.clip((Z-75.1)/5.85,0,1)
    a=np.hypot(X+6.77-2*upper**2,Y-9.26-2.44*np.sin(1.98*upper))-1.91*(1-upper)**.88-.24*upper
    b=np.hypot(X+10.97+.32*np.sin(3.1*lower)-.79*lower**2,Y-7.65-2.82*lower*(2-lower))-1.44*(1-lower)**.86-.21*lower
    gap=np.minimum(a,b)
    gum=np.clip((gap-.02)*3,0,1)*np.clip((2.7-gap)/1.3,0,1)
    gum*=np.clip((83.8-Z)/1.4,0,1)*np.clip((Z-72.8)/1.8,0,1)
    tint*=1-.93*gum
    # Blacken the inner wall of the eye socket only.
    U=.63*(X-10.25)+np.sqrt(1-.63**2)*(Y-11.1)
    R=np.hypot(U+.76,Z-99.25)
    tint[(R<1.005)&(abs(X-11)<3)]*=.014
    return tint
paint(mesh,visibility() if mode!='contact' else 1.)
print('AO',time.time()-start,flush=True)
def material(name,c,metal,rough,ao=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.metallic=metal
    mat.roughness=rough
    mat.diffuse_color=(*c,1)
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    for socket,val in [('Metallic',metal),('Roughness',rough),('Base Color',(*c,1))]:
        bs.inputs[socket].default_value=val
    if ao:
        rgb=nt.nodes.new('ShaderNodeVertexColor')
        rgb.layer_name='AO'
        rgb.location=(-720,320)
        mul=nt.nodes.new('ShaderNodeMix')
        mul.data_type='RGBA'
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        mul.inputs[6].default_value=(*c,1)
        mul.location=(-485,320)
        nt.links.new(rgb.outputs['Color'],mul.inputs[7])
        nt.links.new(mul.outputs[2],bs.inputs['Base Color'])
    return mat
silver=material('Hound_Silver',(.85,.889,.945),1,.188,True)
gold=material('Hound_Gold',(.96,.525,.155),1,.192,True)
black=material('Joint | graphite',(.009,.012,.016),.27,.35)
mesh.materials.append(silver)
sub=obj.modifiers.new('Polish','SUBSURF')
sub.levels=1
sub.render_levels=2
# Rounded rectangular footprint with a continuous shoulder bevel.
def plinth(name,profile,mat):
    verts=[]
    faces=[]
    m=128
    for z,l,w,r in profile:
        for j in range(m):
            side,jj=divmod(j,m//4)
            a=(side+jj/31)*math.pi/2
            verts.append((-9+(l-r)*(1 if side in (0,3) else -1)+r*math.cos(a),
                       (w-r)*(1 if side<2 else -1)+r*math.sin(a),z))
    for i in range(len(profile)-1):
        for j in range(m):
            a=i*m+j
            b=i*m+(j+1)%m
            faces.append((a,b,b+m,a+m))
    faces.extend([list(reversed(range(m))),list(range(len(verts)-m,len(verts)))])
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    me.polygons.foreach_set('use_smooth',np.array([True]*(len(faces)-2)+[False,False]))
    ob=bpy.data.objects.new(name,me)
    scene.collection.objects.link(ob)
    me.materials.append(mat)
    paint(me,1.)
    return ob
base=plinth('Plinth | Silver',[(0,98.54,32.88,15.54),(.17,98.84,33.18,15.84),(.89,98.84,33.18,15.84),(.98,98.88,33.21,15.85),(1,99.3,33.45,16),(1.05,99.7,33.85,16.4),(1.32,99.96,34.11,16.66),
 (1.66,100,34.15,16.7),(2,99.94,34.11,16.64),(8.98,97.62,33.37,14.32),
 (9.4,97.38,33.22,14.08),(9.73,97,32.94,13.7),(9.94,96.56,32.54,13.26),(10,96.12,32.1,12.82)],silver)
# The graphite gasket and the stepped edge are continuous with the plinth.
# Clip the soles at the top face before subdividing. Only the contact strip
# and the planar cap require new edge flow.
obj.name='Hound'
obj.modifiers.remove(sub)
union=obj.modifiers.new('Join paws','BOOLEAN')
union.operation='UNION'
union.solver='EXACT'
union.object=base
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bpy.context.view_layer.update()
bpy.ops.object.modifier_apply(modifier=union.name)
bpy.data.objects.remove(base,do_unlink=True)
mesh=obj.data
mesh.materials.append(gold)
mesh.materials.append(black)
def quad_contacts(me):
    bm=bmesh.new()
    bm.from_mesh(me)
    bot=max((f for f in bm.faces if f.calc_center_median().z<.01),key=lambda f:len(f.verts))
    ring=list(bot.verts)
    center=bm.verts.new(bot.calc_center_median())
    bm.faces.remove(bot)
    for j in range(0,len(ring),2):
        bm.faces.new([ring[j],ring[j+1],ring[(j+2)%len(ring)],center])
    # Only triangulate coplanar faces. The clipped paw polygons must
    # keep their intermediate vertices along the contact edge.
    def on_top(v):return abs(v.co.z-10)<.00001
    caps=[f for f in bm.faces if len(f.verts)>5 and all(on_top(v) for v in f.verts)]
    bmesh.ops.triangulate(bm,faces=caps,ngon_method='BEAUTY')
    print('CHECK issues',[(tuple(round(t,4) for t in e.verts[0].co),len(e.link_faces)) for e in bm.edges if not e.is_manifold][:4])
    print('CHECK before',len(bm.faces),sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts))
    bm.edges.index_update()
    bm.faces.index_update()
    border={f for f in bm.faces if (min(v.co.z for v in f.verts)<11.85 and min(v.co.z for v in f.verts)>9.999) or len(f.verts)!=4}
    # Leave the bevel alone. Distribute edge splits in pairs along a
    # spanning tree, so every remaining face has an even boundary.
    links={}
    for f in border:
        links[f]=[(e,g) for e in f.edges 
                  for g in e.link_faces if g!=f and g in border]
    parent={}
    splits=set()
    for seed in sorted(border,key=lambda f:f.index):
        if seed in parent:continue
        queue=[seed]
        parent[seed]=None
        for f in queue:
            for e,g in links[f]:
                if g not in parent:
                    parent[g]=e
                    queue.append(g)
        for f in reversed(queue):
            if (len(f.verts)+sum(e in splits for e in f.edges))%2:
                assert parent[f] is not None,('unpaired boundary',len(queue),f.index,[tuple(v.co) for v in f.verts])
                splits.add(parent[f])
    # Retain the midpoint positions on existing boundaries.
    print('CHECK parity',len(splits),sum((len(f.verts)+sum(e in splits for e in f.edges))%2 for f in border))
    mid=set()
    for e in sorted(splits,key=lambda e:e.index):
        _,v=bmesh.utils.edge_split(e,e.verts[0],.5)
        mid.add(v)
    assert all(len(f.verts)%2==0 for f in border)
    bm.normal_update()
    for f in sorted(border,key=lambda f:f.index):
        n=len(f.verts)
        if n==4:continue
        assert n>=6 and n%2==0,(n,f.index)
        vs=list(f.verts)
        ctr=bm.verts.new(f.calc_center_median())
        ctr.copy_from_face_interp(f)
        offset=int(sum(v in mid for v in vs[1::2])>sum(v in mid for v in vs[::2]))
        smooth=f.smooth
        bm.faces.remove(f)
        for j in range(offset,n,2):
            t=bm.faces.new([vs[j],vs[(j+1)%n],vs[(j+2)%n],ctr])
            t.smooth=smooth
    # Pin the level surface at the sole seam. The curved bevel remains smooth.
    # Keep Catmull-Clark from pulling thin contact faces across the
    # plane. Midpoints of coplanar edges must stay on those edges.
    edge_crease=bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        if all(on_top(v) or v.co.z<.01 for v in e.verts):e[edge_crease]=1.
    crease=bm.verts.layers.float.new('crease_vert')
    tint=bm.verts.layers.color.get('AO')
    for v in bm.verts:
        if tint and v.co.z<=10.00001:v[tint]=(1.,1.,1.,1.)
        if on_top(v) or v.co.z<.01:v[crease]=1.
    for f in bm.faces:
        if max(v.co.z for v in f.verts)<1.01:f.material_index=2
        if all(on_top(v) for v in f.verts):f.smooth=False
    bm.normal_update()
    print('CHECK orient',sum(not e.is_contiguous for e in bm.edges),'small area',sum(f.calc_area()<1e-9 for f in bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
quad_contacts(mesh)
bm=bmesh.new()
bm.from_mesh(mesh)
from mathutils.bvhtree import BVHTree
bm.faces.ensure_lookup_table()
tree=BVHTree.FromBMesh(bm)
bad=[i for i,j in tree.overlap(tree) if not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
print('CHECK metal',len(bm.faces),'nonquads',sum(len(f.verts)!=4 for f in bm.faces),'nonmanifold',sum(not v.is_manifold for v in bm.verts),'intersections',len(bad),[tuple(round(v,3) for v in bm.faces[i].calc_center_median()) for i in bad[:3]],flush=True)
sub=obj.modifiers.new('Polish','SUBSURF')
sub.levels=1
sub.render_levels=1

print('CONTACT',len(bm.faces),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'Euler',len(bm.verts)-len(bm.edges)+len(bm.faces), 'slots',list(mesh.materials),time.time()-start,flush=True)
assert not bad and len(bm.faces)<=140000
assert all(len(f.verts)==4 for f in bm.faces)
assert all(v.is_manifold for v in bm.verts)
assert all(e.is_contiguous for e in bm.edges)
bm.free()
from math import sin,cos,pi,sqrt
def lenses():
    # One matched pair. The back flange seats inside the casting. Radius and
    # sag are relative to the curved metal iris in build_hound.orbit.
    verts,faces,heat=[],[],[]
    count=48
    axis=.63
    side=sqrt(1-axis**2)
    profile=[(.24,-.50),(.84,-.49),(1.02,-.44),(1.02,-.36),(.884,-.23),
             (.884,-.073),(.878,-.018),(.844,.024),(.771,.068),(.62,.135),
             (.46,.182),(.30,.213),(.15,.230)]
    for s in [-1,1]:
        start=len(verts)
        for j,(radius,sag) in enumerate(profile):
            for i in range(count):
                angle=-s*2*pi*i/count
                u=-.76+radius*cos(angle)
                v=-.20+radius*sin(angle)
                n=-1.39-.094*(u*u+v*v)-.205*(v-.22*u)+sag
                verts.append(((10.25+axis*u-side*n-data['origin_x'])*k,
                              s*(11.1+side*u+axis*n)*k,
                              8.85+(99.45+v-data['floor_z'])*k))
                heat.append((.045+.955*(1-(radius/.884)**2)**1.8 if j>=5 else 0,0,0,1))
                if j:
                    prev=start+(j-1)*count
                    p,q=prev+i,prev+(i+1)%count
                    faces.append([p,q,q+count,p+count])
        for ring,reverse,sag in [(start,True,-.50),(len(verts)-count,False,.235)]:
            center=len(verts)
            p=np.mean(verts[ring:ring+count],axis=0)
            d=sag-(-.50 if reverse else .23)+.094*(.24 if reverse else .15)**2
            verts.append(p+k*d*np.array([-side,s*axis,0]))
            heat.append((0 if reverse else 1,0,0,1))
            for j in range(0,count,2):
                loop=[ring+j,ring+j+1,ring+(j+2)%count,center]
                faces.append(loop[::-1] if reverse else loop)
    me=bpy.data.meshes.new('Smoked ruby lenses')
    me.from_pydata(verts,[],faces)
    me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    bm=bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free()
    eye=bpy.data.objects.new('Emblem_Hound_Eyes',me)
    scene.collection.objects.link(eye)
    eye.parent=obj
    col=me.color_attributes.new(name='Glow',type='FLOAT_COLOR',domain='POINT')
    col.data.foreach_set('color',np.array(heat,'f').ravel())
    glass=material('Hound_Eyes',(.049,.00045,.0008),.12,.185)
    me.materials.append(glass)
    nt=glass.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['IOR'].default_value=1.49
    bs.inputs['Transmission Weight'].default_value=.27
    bs.inputs['Emission Color'].default_value=(1,0,0,1)
    bs.inputs['Emission Strength'].default_value=0
    gradient=nt.nodes.new('ShaderNodeVertexColor')
    gradient.layer_name='Glow'
    gradient.location=(-350,-340)
    nt.links.new(gradient.outputs['Color'],bs.inputs['Emission Color'])
    return eye
eyes=lenses()
stage=bpy.data.collections.new('Studio')
scene.collection.children.link(stage)
def place(name,d):
    ob=bpy.data.objects.new(name,d)
    stage.objects.link(ob)
    return ob
def aim(ob,pt):
    ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
def strip(name,loc,w,h,power,target=(0,0,65),roll=0,color=(1,1,1)):
    d=bpy.data.lights.new(name,'AREA')
    d.shape='RECTANGLE'
    d.energy=power
    d.size=w
    d.size_y=h
    d.color=color
    ob=place(name,d)
    ob.location=loc
    aim(ob,target)
    ob.rotation_euler.rotate_axis('Z',math.radians(roll))
world=bpy.data.worlds.new('Studio | slate')
scene.world=world
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.052,.065,.092,1)
floor=bpy.data.meshes.new('Ground')
floor.from_pydata([(-5000,-5000,0),(5000,-5000,0),(5000,5000,0),(-5000,5000,0)],[],[(0,1,2,3)])
floor.materials.append(material('Smoked slate',(.022,.026,.034),.38,.315))
place('Ground',floor)
strip('Silk | key',(-115,-200,280),346,52,995000,roll=-15)
strip('Rim | high',(35,126,206),360,21,1430000,color=(.86,.92,1))
strip('Edge | face',(-233,19,129),25,201,590000,(-80,0,82),color=(1,.965,.91))
strip('Silk | side',(230,-96,92),32,207,560000)
strip('Line | low',(-42,-155,30),290,8,164000,roll=6)
strip('Ceiling',(40,8,335),245,46,456000,roll=65)
cam=place('Camera',bpy.data.cameras.new('Orthographic'))
cam.data.type='ORTHO'
cam.data.clip_end=6000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=1
scene.cycles.glossy_bounces=4
scene.cycles.sample_clamp_indirect=8
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.53
def frame(head=False,front=False):
    target,direction,width=((-88,0,97),(-1.34,-1,.155),110) if head else ((-7,0,66),(-.49,-1,.265),302)
    if front:target,direction,width=(-91,0,98),(-1,0,.015),105
    cam.location=Vector(target)+Vector(direction)*500
    aim(cam,target)
    cam.data.ortho_scale=width
frame()
scene.render.filepath='//silver.png'
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
stage.hide_viewport=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        region=area.spaces.active.region_3d
        region.view_distance=270
        region.view_location=(0,0,60)
        region.view_rotation=cam.rotation_euler.to_quaternion()
        area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
if mode in ('master','silver'):bpy.ops.wm.save_as_mainfile(filepath=str(root/'hound_metal.blend'))
if mode=='silver':
    scene.render.filepath=str(root/'silver.png')
    bpy.ops.render.render(write_still=True)
if 'test' in mode:
    scene.render.resolution_percentage=58
    scene.cycles.samples=3
    frame('head' in mode,'front' in mode)
    scene.render.filepath=str(root/(mode+'.png'))
    bpy.ops.render.render(write_still=True)
print('Finished',time.time()-start)
