"""Blender 4.5 -b -t 4 -P leather_suv.py -- build cockpit_leather leather_close
Use -- render hub_close to photograph the saved file independently.
"""
import bpy, sys, math, random, time, json, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
build=args[0]=='build'
bpy.ops.wm.open_mainfile(filepath=str(D/('suv_complete.blend' if build else 'suv_final.blend')))
s=bpy.context.scene
O=bpy.data.objects
M=bpy.data.materials
driver=s.camera
rear=O['Second row view']
lamps=bpy.data.collections['BH  /  Cabin lights']
wheel=O['D31 Steering wheel | 350 mm']
def report(*a): print('LEATHER',*a,flush=True)

def hide_finish(m,grip=False,roll=False):
    # Rest space is in metres. All three axes use the same scale.
    t=m.node_tree
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    for n in list(t.nodes):
        if n.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED'):t.nodes.remove(n)
    b.location=(1130,380)
    next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(1460,380)
    def node(kind,label,x,y):
        n=t.nodes.new('ShaderNode'+kind)
        n.label=label
        n.location=(x,y)
        return n
    def put(value,sock):
        if isinstance(value,bpy.types.NodeSocket):t.links.new(value,sock)
        else:sock.default_value=value
    def calc(op,a,c,x,y):
        n=node('Math',op.title(),x,y)
        n.operation=op
        put(a,n.inputs[0]);put(c,n.inputs[1])
        return n.outputs[0]
    def vm(op,a,c,x,y):
        n=node('VectorMath',op.title(),x,y);n.operation=op
        put(a,n.inputs[0]);put(c,n.inputs[3 if op=='SCALE' else 1])
        return n.outputs[0]
    def remap(a,lo,hi,start,end,label,x,y):
        n=node('MapRange',label,x,y);n.interpolation_type='SMOOTHERSTEP'
        for i,v in enumerate((a,lo,hi,start,end)):put(v,n.inputs[i])
        return n.outputs[0]
    def noise(p,scale,detail,label,x,y):
        n=node('TexNoise',label,x,y)
        for key,val in [('Vector',p),('Scale',scale),('Detail',detail),('Roughness',.55)]:put(val,n.inputs[key])
        return n
    def blend(op,f,a,c,x,y):
        n=node('MixRGB',op.title(),x,y);n.blend_type=op
        for i,v in enumerate((f,a,c)):put(v,n.inputs[i])
        return n.outputs[0]
    rest=node('TexCoord','Local metres',-2250,100).outputs['Object']
    uvw=vm('SCALE',rest,695 if grip else 464,-2040,100)
    warp=noise(uvw,1.38,2.3,'Wavy cell walls',-1830,150)
    p=vm('ADD',uvw,vm('SCALE',warp.outputs['Color'],.4,-1620,120),-1440,170)
    v=node('TexVoronoi','Pebbles • 3D section',-1220,200)
    v.feature='DISTANCE_TO_EDGE'
    put(p,v.inputs[0]);put(1.,v.inputs['Scale'])
    d=v.outputs['Distance']
    skin=remap(d,0,.134,0.,1.,'Soft valleys',-1000,210)
    dome=remap(d,0,.39,0.,1.,'Rounded crowns',-1000,-70)
    h=calc('ADD',calc('MULTIPLY',skin,.68,-780,150),calc('MULTIPLY',dome,.32,-780,-60),-570,70)
    # Broken, meandering wrinkles across several cells, plus fine pores.
    ridge=noise(p,.28,2.,'Fine folds',-1190,-440).outputs[0]
    crease=remap(calc('ABSOLUTE',calc('SUBTRACT',ridge,.49,-950,-430),0,-780,-450),0,.032,-.29,0.,'Wrinkles',-580,-410)
    pore=noise(uvw,4.3,1.6,'Pore relief',-980,-790).outputs[0]
    h=calc('ADD',h,calc('ADD',crease,calc('MULTIPLY',pore,.43,-560,-710),-350,-420),-140,-110)
    bump=node('Bump','Fine embossed hide',580,-140)
    put(h,bump.inputs['Height']);put(.000094 if grip else .000135,bump.inputs['Distance'])
    put(.8,bump.inputs['Strength']);put(bump.outputs[0],b.inputs['Normal'])
    cloud=noise(uvw,.17,2.7,'Natural variation',-1100,735).outputs[0]
    tone=(.0284,.0081,.00285,1)
    if grip:
        attr=node('Attribute','Grip and thread recess',-430,1020)
        attr.attribute_name='Saddle shading'
        tone=blend('MULTIPLY',1.,attr.outputs[0],(.98,1.04,1.49,1),-190,970)
    if roll:
        geo=node('NewGeometry','Pad orientation',-1000,1160)
        z=node('SeparateXYZ','Crown',-795,1160);put(geo.outputs['Normal'],z.inputs[0])
        top=remap(z.outputs[2],.14,.88,0.,1.,'Cool the front roll',-580,1190)
        tone=blend('MIX',top,(.0198,.00765,.004,1),tone,-330,1160)
    natural=remap(cloud,.19,.81,.86,1.17,'Dye',-440,750)
    valley=remap(h,-.1,1.23,.73,1.16,'Crease colour',85,505)
    color=blend('MULTIPLY',1.,tone,calc('MULTIPLY',natural,valley,340,590),555,640)
    if roll:
        a=node('Attribute','Distance from stitch bed',125,1040)
        a.attribute_name='Pad seam offset'
        shade=remap(a.outputs['Fac'],0,.00135,.28,1.,'Welt shadow',400,1080)
        color=blend('MULTIPLY',1.,color,shade,800,820)
    put(color,b.inputs[0])
    put(remap(h,-.1,1.26,.614,.415,'Burnished tips',790,330),b.inputs['Roughness'])
    put(.079 if grip else .05,b.inputs['Specular IOR Level'])

def trim():
    dash=O['D01 Dash pad and rolled binnacle'].data
    # The main loft has 121 stations. Point 31 is the traced sewing path.
    for f in dash.polygons:
        k=min(f.vertices)
        if max(f.vertices)<121*66 and len(f.vertices)==4 and 26<=k%66<=38:
            f.material_index=int(k%66>=31)
    dist=dash.attributes['Pad seam offset']
    for i in range(121):
        seam=dash.vertices[i*66+31].co
        for j in range(31,41):
            k=i*66+j
            dist.data[k].value=(dash.vertices[k].co-seam).length
    hide_finish(M['Wheel_Leather_Brown'],grip=True)
    hide_finish(M['Cocoa | rolled edge'],roll=True)
    hide_finish(M['Cocoa | padded trim'])

# Wheel right, up, and out as seen from the driver.
angle=math.radians(20)
F=Vector((0,math.cos(angle),math.sin(angle)))
U=Vector((0,-F.z,F.y))
R=Vector((-1,0,0))
basis=Matrix((R,U,F)).transposed()
origin=Vector((.45,0,0))+1.31476935*U+.1655422*F
def height(r):
    return float(np.interp(r,[0,9,14,19,23,25,26],[0,0,-.6,-1.6,-3.6,-5.6,-7.6]))

# Preserve the exact Saira 800/125 source contours from build_badge.py's font_instance.
font_paths={"G": [[[416.69832402234636, -8]], [[327.7549880287311, -8], [265.4154030327215, 2.367916999201915]], [[203.0758180367119, 12.73583399840383], [162.10415003990423, 36.83958499600958]], [[121.13248204309657, 60.94333599361532], [98.39664804469274, 101.44333599361534]], [[75.6608140462889, 141.94333599361534], [66.42498004788507, 201.7075019952115]], [[57.189146049481245, 261.47166799680764], [57.189146049481245, 344]], [[57.189146049481245, 426.7924980047885], [66.18914604948125, 486.55666400638466]], [[75.18914604948125, 546.3208300079808], [97.92498004788507, 586.6887470071828]], [[120.6608140462889, 627.0566640063847], [160.76456504389466, 651.2924980047885]], [[200.8683160415004, 675.5283320031923], [262.20790103750994, 685.7641660015961]], [[323.54748603351953, 696], [410.7549880287311, 696]], [[452.4341580207502, 696], [502.84916201117323, 692.632083000798]], [[553.2641660015962, 689.2641660015962], [604.415003990423, 683.8962490023943]], [[655.5658419792499, 678.5283320031923], [698.7166799680766, 671.0566640063847]], [[698.7166799680766, 522.5482841181165]], [[661.8675179569034, 526.8124501197127], [622.2637669592976, 530.3124501197127]], [[582.6600159616919, 533.8124501197127], [548.3487629688747, 535.8124501197127]], [[514.0375099760574, 537.8124501197127], [492.30167597765364, 537.8124501197127]], [[433.3391859537111, 537.8124501197127], [394.2729449321628, 535.6803671189145]], [[355.2067039106145, 533.5482841181165], [332.6687948922586, 524.255786113328]], [[310.1308858739026, 514.9632881085395], [299.01755786113324, 493.9820430965682]], [[287.9042298483639, 473.00079808459697], [284.71548284118114, 436.6703910614525]], [[281.5267358339984, 400.33998403830805], [281.5267358339984, 344]], [[281.5267358339984, 294.9241819632881], [284.18715083798884, 260.22585794094175]], [[286.8475658419793, 225.52753391859537], [295.1967278531524, 203.414205905826]], [[303.5458898643256, 181.30087789305668], [319.7158818834796, 169.00837988826817]], [[335.88587390263365, 156.71588188347965], [362.037110933759, 151.9517158818835]], [[388.18834796488426, 147.18754988028732], [426.8491620111732, 147.18754988028732]], [[435.3966480446927, 147.18754988028732], [448.5195530726257, 147.8196328810854]], [[461.64245810055866, 148.45171588188347], [475.8124501197127, 148.71588188347965]], [[489.98244213886676, 148.9800478850758], [501.0391061452514, 149.244213886672]], [[501.0391061452514, 264.33998403830805]], [[399.37749401436554, 264.33998403830805]], [[399.37749401436554, 406.2825219473264]], [[702.4525139664804, 406.2825219473264]], [[702.4525139664804, 12.52833200319234]], [[658.5091779728651, 7.26416600159617], [607.462090981644, 2.2641660015961698]], [[556.415003990423, -2.7358339984038307], [506.63208300079805, -5.367916999201915]], [[456.8491620111732, -8], [416.69832402234636, -8]]], "T": [[[230.9066241021548, 0]], [[230.9066241021548, 520.1899441340782]], [[20.69832402234637, 520.1899441340782]], [[20.69832402234637, 688]], [[671.0750199521149, 688]], [[671.0750199521149, 520.1899441340782]], [[459.3950518754988, 520.1899441340782]], [[459.3950518754988, 0]]]}
def emblem():
    code=(D.parent/'badge/build_badge.py').read_text(encoding='utf-8-sig')
    scope={'np':np,'math':math,'font_paths':font_paths}
    exec(code[code.index('def outlines'):code.index('class Panel')].replace('json.loads(fontdata.read_text())','font_paths'),scope)
    letters=scope['outlines']('road')
    scale=28.6/np.ptp(np.concatenate(letters)[:,0])
    silver=M.get('GT_Silver') or M.new('GT_Silver')
    silver.use_nodes=True
    b=next(n for n in silver.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    silver.diffuse_color=(.85,.889,.945,1)
    b.inputs[0].default_value=silver.diffuse_color
    b.inputs['Metallic'].default_value=1.
    b.inputs['Roughness'].default_value=.188
    verts=[];faces=[];smooth=[]
    def vertex(x,y,z):
        verts.append((x*.001,y*.001,(z+height(math.hypot(x,y)))*.001))
        return len(verts)-1
    def band(one,two,soft=True):
        for j in range(len(one)):
            if soft:smooth.append(len(faces))
            faces.append((one[j-1],one[j],two[j],two[j-1]))
    def install(name):
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(silver)
        for i in smooth:me.polygons[i].use_smooth=True
        me.update()
        o=O.new(name,me);wheel.users_collection[0].objects.link(o)
        o.parent=wheel;o.matrix_local=Matrix.Translation(origin)@basis.to_4x4()
        return len(me.loop_triangles)
    for xy in letters:
        xy=xy*scale
        # Short chords keep the flanks seated on the radiused shoulder.
        pts=np.array([a+(b-a)*t/n for a,b in zip(xy,np.roll(xy,-1,axis=0)) for n in [math.ceil(np.linalg.norm(b-a)/2.9)] for t in range(n)])
        e=np.roll(pts,-1,axis=0)-pts
        e=e/np.linalg.norm(e,axis=1)[:,None]
        normal=np.stack((-e[:,1],e[:,0]),axis=1)
        bis=normal+np.roll(normal,1,axis=0)
        inner=pts+.135*bis/(bis*normal).sum(axis=1)[:,None]
        base=[vertex(x,y,-.16) for x,y in pts]
        shoulder=[vertex(x,y,1.05) for x,y in pts]
        lip=[vertex(x,y,1.2) for x,y in inner]
        band(base,shoulder);band(shoulder,lip,False)
        faces.append(tuple(reversed(base)))
        # Constrain the triangulation to the Saira contours, including the open G.
        points=[Vector(q) for q in inner]+[Vector((x,y)) for x in np.arange(-13.1,14,2.5) for y in np.arange(-6.1,7,2.4)]
        vs,_,tris,src,_,inside=delaunay_2d_cdt(points,[],[list(range(len(inner)))],1,.00001)
        ids={}
        for tri,match in zip(tris,inside):
            if not match:continue
            for j in tri:
                if j not in ids:
                    k=src[j][0];ids[j]=lip[k] if k<len(lip) else vertex(*vs[j],1.2)
            smooth.append(len(faces));faces.append(tuple(ids[j] for j in tri))
    low=np.min(verts,axis=0);high=np.max(verts,axis=0)
    n=install('GT | Saira • horn button')
    report('mm',np.round((high-low)[:2]*1000,4),'centre error mm',np.linalg.norm((high+low)[:2])*500,'triangles',n)
    verts.clear();faces.clear();smooth.clear()
    rings=[]
    count=min(88,(1500-n)//12)
    for r,z in [(24.42,-.18),(24.42,.27),(24.26,.47),(23.57,.47),(23.42,.26),(23.42,-.18)]:
        rings.append([vertex(r*math.cos(t),r*math.sin(t),z) for t in np.arange(count)*(2*math.pi/count)])
    for j in range(len(rings)):band(rings[j-1],rings[j])
    n+=install('GT | silver perimeter')
    report('total triangles',n)
    assert n<=1500
if build:
    trim();emblem()
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_final.blend'),compress=True)
if len(args)==1:sys.exit()

# Run only finish_suv's photo setup. It creates no permanent scene objects.
preview=False
wide=True
setup=(D/'finish_suv.py').read_text(encoding='utf-8-sig')
exec(setup[setup.index('source=(D/'):setup.index('if not args[1:]')])
for k in ('FL','FR','RL','RR'):O['Door_'+k].rotation_euler.z=0.
rig.hide_render=lamps.hide_render=False
s.view_settings.exposure=-.12
s.cycles.denoising_prefilter='ACCURATE'
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.render.resolution_percentage=100
s.cycles.filter_width=.85
def preserve_detail():
    # The driver sees only 1-2 pixels per pebble. Retain a noise-free
    # high-frequency pass of the hide instead of sharpening the entire photo.
    s.use_nodes=True
    tree=s.node_tree
    layer=bpy.context.view_layer
    for key in ('Hide relief','Hide coverage'):
        aov=layer.aovs.add();aov.name=key;aov.type='VALUE'
    for name in ('Wheel_Leather_Brown','Cocoa | padded trim','Cocoa | rolled edge'):
        mat=M[name];nt=mat.node_tree
        height=next(n for n in nt.nodes if n.type=='BUMP').inputs['Height'].links[0].from_socket
        for key in ('Hide relief','Hide coverage'):
            out=nt.nodes.new('ShaderNodeOutputAOV');out.aov_name=key
            if key=='Hide relief':nt.links.new(height,out.inputs['Value'])
            else:out.inputs['Value'].default_value=1. if name.startswith('Wheel') else .35
    layer.update_render_passes()
    rl=tree.nodes.new('CompositorNodeRLayers')
    bpy.context.view_layer.update()
    result=next(n for n in tree.nodes if n.type=='COMPOSITE')
    src=result.inputs[0].links[0].from_socket if result.inputs[0].is_linked else rl.outputs['Image']
    def put(a,b):
        if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
        else:b.default_value=a
    def mathnode(op,x,y):
        n=tree.nodes.new('CompositorNodeMath');n.operation=op
        put(x,n.inputs[0]);put(y,n.inputs[1])
        return n.outputs[0]
    h=rl.outputs['Hide relief']
    coverage=rl.outputs['Hide coverage']
    blur=tree.nodes.new('CompositorNodeBlur')
    blur.filter_type='GAUSS'
    blur.size_x=blur.size_y=3
    put(h,blur.inputs[0])
    grain=mathnode('SUBTRACT',h,blur.outputs[0])
    grain=mathnode('MAXIMUM',-.31,mathnode('MINIMUM',.31,grain))
    mask=mathnode('MINIMUM',1.,mathnode('MULTIPLY',coverage,3.))
    contrast=mathnode('MULTIPLY',grain,mask)
    gain=mathnode('ADD',mathnode('SUBTRACT',1.,mathnode('MULTIPLY',coverage,.138)),contrast)
    mix=tree.nodes.new('CompositorNodeMixRGB');mix.blend_type='MULTIPLY'
    put(1.,mix.inputs[0]);put(src,mix.inputs[1]);put(gain,mix.inputs[2])
    put(mix.outputs[0],result.inputs[0])

for shot in args[1:]: 
    assert shot in ('cockpit_leather','leather_close','hub_close')
    s.camera=driver if shot=='cockpit_leather' else cam
    s.camera.data.dof.use_dof=False
    s.cycles.samples=32 if shot=='cockpit_leather' else 20
    if shot=='cockpit_leather':
        s.cycles.filter_width=.59
        preserve_detail()
    else:
        s.cycles.filter_width=.85
        if s.node_tree:
            for n in s.node_tree.nodes:
                if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and n.outputs[0].is_linked and n.outputs[0].links[0].to_node.type=='COMPOSITE':
                    s.node_tree.links.new(n.inputs[1].links[0].from_socket,n.outputs[0].links[0].to_socket)
    if shot=='leather_close':
        # Upper quadrant and the sewing line beyond it.
        point=origin+U*.140+R*.074
        cam.location=point+Vector((.063,.405,.214))
        aim(cam,point+Vector((0,0,.015)))
        cam.data.lens=119
    if shot=='hub_close':
        s.render.use_compositing=False
        s.view_settings.exposure=-.62
        for light in set(o.data for o in s.objects if o.type=='LIGHT'):
            light.energy*=.055
        cam.location=origin+F*.217+R*.019+U*.013
        cam.data.lens=133
        aim(cam,origin)
        card=panel('Silver reflection',origin+F*.17-R*.026-U*.023,origin,.218,.159,.155,white,rig)
        card.data.diffuse_factor=0.
        card.visible_diffuse=False
        card.rotation_euler.rotate_axis('X',.33)
        panel('Pencil edge',origin+F*.042+R*.172+U*.025,origin,.035,.22,.17,ice,rig)
        card.visible_camera=False
    s.render.filepath=str(D/(shot+'.png'))
    report('render',shot)
    bpy.ops.render.render(write_still=True)
