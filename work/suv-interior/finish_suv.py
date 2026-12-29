"""Part P. Run in Blender 4.5 with -- inspect, -- draft [views], or -- final [views]."""
import sys, math, random, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(D/'suv_doors2.blend'))
s=bpy.context.scene
O=bpy.data.objects
driver=s.camera
rear=O['Second row view']
lamps=bpy.data.collections['BH  /  Cabin lights']
preview=args[0]=='draft'
wide=True
def report(*msg): print('P>',*msg,flush=True)
M=bpy.data.materials
def bs(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def node(m,kind,x,y):
    n=m.node_tree.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n
def link(m,out,inp):m.node_tree.links.new(out,inp)
def setcolour(m,c):
    m.diffuse_color=(*c,1)
    bs(m).inputs[0].default_value=(*c,1)
def copy(m,name):
    a=m.copy()
    a.name=name
    return a

def trim():
    wheel=M['Wheel_Leather_Brown']
    rgb=np.array([.0236,.00765,.00242])
    setcolour(wheel,rgb)
    for o in s.objects:
        if o.type!='MESH' or 'Saddle shading' not in o.data.attributes:continue
        for p in o.data.attributes['Saddle shading'].data:
            p.color=(*((p.color[0]/.035)*rgb),1)
    # Use the same hide texture. Compensate for the blue overhead key on horizontal surfaces.
    pad=copy(wheel,'Cocoa | padded trim')
    tone=(.0302,.0085,.00225)
    setcolour(pad,tone)
    t=pad.node_tree
    attr=next(n for n in t.nodes if n.type=='ATTRIBUTE')
    sock=attr.outputs[0].links[0].to_socket
    t.nodes.remove(attr)
    sock.default_value=(*tone,1)
    b=bs(pad)
    b.inputs['Specular IOR Level'].default_value=.039
    b.inputs['Sheen Weight'].default_value=.002
    b.inputs['Roughness'].default_value=.54
    bump=next(n for n in t.nodes if n.type=='BUMP')
    bump.inputs['Distance'].default_value=.00012
    # Trace the top row of saddle stitching, excluding the separate fascia loops.
    dash=O['D01 Dash pad and rolled binnacle']
    thread=O[dash.name+' • stitch']
    v=np.array([p.co[:] for p in thread.data.vertices])
    upper=v[(v[:,2]>1.14)&(v[:,1]>-.735)]
    xs=np.arange(-.86,.877,.005)
    samples=[(x,max(u[:,2])-.0004) for x in xs if len(u:=upper[abs(upper[:,0]-x)<.004])]
    def level(x):return np.interp(x,*table)
    table=np.array(samples).T
    report('seam',np.round(table[:,::35],4).tolist())
    me=dash.data
    me.materials.append(pad)
    delta=np.array([p.co.z-level(p.co.x) for p in me.vertices])
    # Signed distance to the existing sewing line, on the curved pad.
    # Fade the leather into a recessed dark channel under the cream stitches.
    dist=me.attributes.new('Pad seam offset','FLOAT','POINT')
    dist.data.foreach_set('value',delta.astype('f'))
    edge=copy(pad,'Cocoa | rolled edge')
    t=edge.node_tree
    a=node(edge,'Attribute',-1050,820)
    a.attribute_name=dist.name
    ramp=node(edge,'MapRange',-795,820)
    ramp.interpolation_type='SMOOTHERSTEP'
    ramp.inputs[2].default_value=.00145
    ramp.inputs[3].default_value=.23
    link(edge,a.outputs['Fac'],ramp.inputs[0])
    mul=node(edge,'MixRGB',-440,680)
    mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=1
    color=bs(edge).inputs[0]
    link(edge,color.links[0].from_socket,mul.inputs[1])
    link(edge,ramp.outputs[0],mul.inputs[2])
    link(edge,mul.outputs[0],color)
    crease=node(edge,'Bump',-220,-480)
    normal=bs(edge).inputs['Normal']
    link(edge,normal.links[0].from_socket,crease.inputs['Normal'])
    link(edge,ramp.outputs[0],crease.inputs['Height'])
    crease.inputs['Distance'].default_value=.00032
    crease.inputs['Strength'].default_value=.6
    link(edge,crease.outputs[0],normal)
    me.materials[len(me.materials)-1]=edge
    for f in me.polygons:
        if delta[list(f.vertices)].mean()>0:f.material_index=len(me.materials)-1
    report('pad',sum(p.material_index!=0 for p in me.polygons),len(me.polygons))
    for o in s.objects:
        if o.name.startswith('Waist rail') and not o.name.endswith('.002'):
            o.active_material=pad
    for name in ['Scuttle infill','E01 Windscreen apron']:
        O[name].active_material=pad
    # Recess the hidden backing surfaces that used to break through the crown.
    for p in O['Scuttle infill'].data.vertices:
        if p.co.z>1.3:p.co.z-=.037
    for p in O['03 Hood seam | leather'].data.vertices:
        if p.co.z>1.25:p.co.z-=.025
    for p in O['E01 Windscreen apron'].data.vertices:
        x,y,z=p.co
        edge=1.075-.117*(x/.85)**2
        u=min(1,max(0,(edge+y-.044)/.094))
        p.co.z-=.021*u*u*(3-2*u)
    # A narrow welt below the thread on each rail, anchored to the moving part.
    rail_thread=M['23 trim | thread']
    for o in list(s.objects):
        if not o.name.startswith('Waist rail') or o.name.endswith('.002'):continue
        v=np.array([(o.matrix_world@p.co)[:] for p in o.data.vertices])
        sign=np.sign(v[:,0].mean())
        face=v[abs(v[:,0]*sign-.827)<.0001]
        if not len(face):continue
        start,end=face[:,1].min()+.005,face[:,1].max()-.005
        def profile(y):
            return 1.335+.012*y+.006*math.cos(1.6*y)-.026
        def stitch(name,r,mat,from_x,step):
            cu=bpy.data.curves.new(name,'CURVE')
            cu.dimensions='3D'
            cu.bevel_depth=r
            cu.bevel_resolution=1
            cu.materials.append(mat)
            for y in np.arange(start,end,step):
                length=min(end-y,.0042 if step<1 else end-start)
                n=2 if step<1 else 32
                line=cu.splines.new('POLY')
                line.points.add(n-1)
                for p,t in zip(line.points,np.linspace(y,y+length,n)):
                    p.co=(sign*from_x,t,profile(t),1)
            a=bpy.data.objects.new(name,cu)
            o.users_collection[0].objects.link(a)
            a.parent=o
            a.matrix_parent_inverse=o.matrix_world.inverted()
        stitch('Waist | seam bed',.00125,M['23 trim | rubber'],.82798,2)
        stitch('Waist | saddle thread',.00039,rail_thread,.82665,.0056)
    # Brushed highlights on bare fittings only.
    bright=copy(M['23 trim | metal'],'Brushed nickel | moving hardware')
    setcolour(bright,(.37,.38,.4))
    metal=bs(bright)
    metal.inputs['Metallic'].default_value=.94
    next(i for i in metal.inputs if i.name.startswith('Anisotropic')).default_value=.48
    for o in s.objects:
        if o.name.startswith(('Hinge leaf','Hinge barrel','Latch face','Striker')):o.active_material=bright
    lining=O['Headlining']
    suede=lining.active_material=copy(lining.active_material,'Suede | roof')
    for name in ('Normal','Roughness'):
        for l in list(bs(suede).inputs[name].links):suede.node_tree.links.remove(l)
    bs(suede).inputs['Specular IOR Level'].default_value=.025
    bs(suede).inputs['Sheen Weight'].default_value=.01

trim()
bpy.context.view_layer.update()
report('badge',[o.name for o in s.objects if 'badge' in o.name.lower()][:8])
if args[0]=='final':
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_complete.blend'),compress=True)
# Reuse the SUV photography setup, without its model import or save operations.
source=(D/'colour_suv.py').read_text(encoding='utf-8-sig')
def rig_code(a,b):
    exec(source[source.index(a):source.index(b,source.index(a))],globals())
rig_code('def panel(', "panel('Map light'")
rig_code('# The photography rig', 'def exterior_model')
# Barn doors on the overhead strips only for the windscreen.
flag=bpy.data.collections.new('Windscreen flag')
flag.objects.link(O['Windscreen'])
flag.collection_objects[0].light_linking.link_state='EXCLUDE'
for o in s.objects:
    if o.type=='LIGHT' and o.name.startswith('Softbox') and o.location.z>=5:
        o.light_linking.receiver_collection=flag
if not args[1:] or any(k.startswith(('doors_','outside')) for k in args[1:]):
    # Isolate the original grille lettering for the photos only.
    before=set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(D.parent/'hound/turbobreak-suv-garage-hound.glb'))
    bpy.context.view_layer.update()
    imported=set(s.objects)-before
    badge=next(o for o in imported if o.name=='Badge_Front')
    transform=badge.matrix_world.copy()
    badge.parent=None
    badge.matrix_world=transform
    report('Badge',badge.dimensions[:],(transform@Vector(badge.bound_box[0]))[:])
    for item in imported-{badge}:bpy.data.objects.remove(item,do_unlink=True)
s.cycles.samples=4 if preview else 18
s.cycles.denoising_prefilter='ACCURATE'
s.render.resolution_percentage=50 if preview else 100
for shot in args[1:] or ['cockpit_cocoa','rear_seats','doors_open','doors_closed','outside_front34']:
    exterior=shot.startswith('doors_') or shot=='outside_front34'
    # The extra city cards are for the view out of the cabin only.
    for card in extra:card.hide_render=exterior
    opening=shot=='doors_open'
    for k in ('FL','FR','RL','RR'):
        O['Door_'+k].rotation_euler.z=math.radians((-65 if k[1]=='L' else 65) if opening else 0)
    bpy.context.view_layer.update()
    rig.hide_render=exterior
    lamps.hide_render=exterior and not opening
    s.camera=cam if exterior else (rear if shot=='rear_seats' else driver)
    if exterior:
        cam.location=(8.05,-8.55,4.52)
        cam.data.lens=67
        aim(cam,(0,-.18,.93))
        cam.data.dof.focus_distance=10.2
        cam.data.dof.aperture_fstop=2.6
        if shot=='outside_front34':
            cam.location=(3.85,-10.7,1.43)
            cam.data.lens=74
            aim(cam,(0,-.45,.915))
            cam.data.dof.focus_distance=9.9
            cam.data.dof.aperture_fstop=1.22
    else:
        c=s.camera.data
        c.dof.use_dof=True
        c.dof.focus_distance=.92 if s.camera==driver else .84
        c.dof.aperture_fstop=1.5
    s.view_settings.exposure=-.4 if exterior else -.12
    s.render.filepath=str(D/(shot+'.png'))
    if preview:
        import tempfile
        s.render.filepath=str(Path(tempfile.gettempdir())/('bh_'+shot+'.png'))
    report('render',s.render.filepath)
    bpy.ops.render.render(write_still=True)

