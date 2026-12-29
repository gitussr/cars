"""Blender 4.5 background build. Optional arguments after -- are cockpit and close."""
import bpy, bmesh, sys, random, time, math
from pathlib import Path
from math import sin, cos, atan2, pi, exp, radians, hypot
from mathutils import Vector
from bisect import bisect_right

D = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'suv_doors.blend'), load_ui=False)
s = bpy.context.scene
driver = s.camera
wheel = s.objects['D31 Steering wheel | 350 mm']
old = next(o for o in s.objects if o.name.startswith(wheel.name+' ') and 'stitch' in o.name)
bm = bmesh.new()
bm.from_mesh(wheel.data)
bm.verts.ensure_lookup_table()
cream = next(f for f in bm.faces if f.material_index == 1)
rim = set(cream.verts)
queue = list(rim)
while queue:
    for e in queue.pop().link_edges:
        for v in e.verts:
            if v not in rim:
                rim.add(v)
                queue.append(v)
assert len(rim) == 3600
base = min(v.index for v in rim)
assert max(v.index for v in rim) == base+3599
rows = [[bm.verts[base+20*i+j].co.copy() for j in range(20)] for i in range(180)]
center = Vector(tuple(math.fsum(p[k] for row in rows for p in row)/3600 for k in range(3)))
front = Vector((0,cos(radians(20)),sin(radians(20))))
up = Vector((0,-front.z,front.y))
tau = 2*pi
def angle(p):
    t = p-center
    return atan2(t@up,t.x) % tau

# Follow the actual loft, including the oval grip and the narrower top panel.
rows.sort(key=lambda row:angle(row[5]))
angles = [angle(row[5]) for row in rows]
assert max(angles[i]-angles[i-1] for i in range(1,180)) < .12
assert (rows[0][5]-center)@front > .012
angles.append(angles[0]+tau)
def span(a):
    a = (a-angles[0])%tau+angles[0]
    i = min(179,bisect_right(angles,a)-1)
    return i,(a-angles[i])/(angles[i+1]-angles[i])

def profile(i,p):
    # Periodic cubic interpolation passes through every original profile point.
    x = p*20/tau
    j = math.floor(x)
    u = x-j
    a,b,c,d = (rows[i%180][k%20] for k in range(j-1,j+3))
    return b + .5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))

seam = radians(124)
panels = [radians(a+b)%tau for a in (9,171,270) for b in (-12,12)]
def dist(a,b):
    return abs((a-b+pi)%tau-pi)
def fold(a):
    return min(dist(a,b) for b in panels)*156
def surface(a,p):
    i,t = span(a)
    pos = profile(i,p).lerp(profile(i+1,p),t)
    radial = Vector((cos(a),0,0))+up*sin(a)
    n = (radial*cos(p)+front*sin(p)).normalized()
    mm = dist(p,seam)*17
    recess = .36*exp(-(mm/3.3)**4)+.42*exp(-(mm/.72)**2)+.71*exp(-(fold(a)/.83)**2)
    return pos-n*(recess*.001),n

def material(name,rgb,rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough
    return m,b

leather,bs=material('Wheel_Leather_Brown',(.156,.0482,.01445),.46)
bs.inputs['Sheen Weight'].default_value=.085
bs.inputs['Specular IOR Level'].default_value=.33
nt=leather.node_tree
def node(kind,x,y):
    n=nt.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n
link=nt.links.new
coord=node('TexCoord',-1250,-260)
def noise(scale,detail,y):
    n=node('TexNoise',-1000,y)
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=.68
    link(coord.outputs['Object'],n.inputs['Vector'])
    return n.outputs[0]
grain=noise(1050,3,-300)
fine=noise(4300,2,-680)
mottle=noise(76,4,100)
attr=node('Attribute',-980,410)
attr.attribute_name='Saddle shading'
def multiply(a,b,factor,x,y):
    m=node('MixRGB',x,y)
    m.blend_type='MULTIPLY'
    m.inputs[0].default_value=factor
    link(a,m.inputs[1])
    link(b,m.inputs[2])
    return m.outputs[0]
col=multiply(attr.outputs[0],mottle,.19,-700,390)
link(col,bs.inputs['Base Color'])
link(col,bs.inputs['Emission Color'])
bs.inputs['Emission Strength'].default_value=.145
height=multiply(grain,fine,.44,-640,-280)
bump=node('Bump',-350,-260)
bump.inputs['Strength'].default_value=.39
bump.inputs['Distance'].default_value=.00019
link(height,bump.inputs['Height'])
link(bump.outputs[0],bs.inputs['Normal'])

# Rebuild only the wrap. Keep the existing cream faces' angular boundaries.
mark=set()
for f in bm.faces:
    if f.material_index==1:
        indices={(v.index-base)//20 for v in f.verts}
        assert len(indices)==2
        mark.add(span(angle(f.calc_center_median()))[0])
assert len(mark)==4
wheel.data.materials.append(leather)
slot=len(wheel.data.materials)-1
bmesh.ops.delete(bm,geom=list(rim),context='VERTS')
shade=bm.verts.layers.float_color.new('Saddle shading')
aa=set(angles[:-1])
for a in panels:
    aa.update((a+offset/.156)%tau for offset in (-.0018,-.001,-.0005,0,.0005,.001,.0018))
aa=sorted(aa)
pp=sorted(set([tau*j/40 for j in range(40)]+[seam+mm/17 for mm in (-4,-3,-2,-1,-.5,0,.5,1,2,3,4)]))
grid=[]
for a in aa:
    line=[]
    hold=max(exp(-(dist(a,h)/.46)**4) for h in (radians(16),radians(164)))
    for p in pp:
        pos,n=surface(a,p)
        v=bm.verts.new(pos)
        tint=(1-.225*hold)*(1-.68*exp(-(fold(a)/.74)**2))*(1-.67*exp(-(dist(p,seam)*17/.85)**2))
        v[shade]=(.172*tint,.054*tint,.0168*tint,1)
        line.append(v)
    grid.append(line)
for i,a in enumerate(aa):
    idx=span(a-(a-aa[i-1])%tau/2)[0]
    for j,p in enumerate(pp):
        f=bm.faces.new((grid[i-1][j-1],grid[i-1][j],grid[i][j],grid[i][j-1]))
        f.material_index=1 if idx in mark else slot
        f.smooth=True
        f.normal_update()
        if f.normal@surface(a,p)[1]<0:
            f.normal_flip()
bm.to_mesh(wheel.data)
bm.free()
wheel.data.update()

# Two continuous rows of needle holes. Each strand dives into the wrap at
# both ends, with the second diagonal riding over the first at the crossing.
thread,tbs=material('Waxed flax | Ivory',(.95,.78,.51),.57)
tbs.inputs['Sheen Weight'].default_value=.24
tbs.inputs['Emission Color'].default_value=(.96,.78,.52,1)
tbs.inputs['Emission Strength'].default_value=.24
verts,faces=[],[]
samples=1440
path=[surface(tau*i/samples,seam)[0] for i in range(samples+1)]
length=[0.]
for a,b in zip(path,path[1:]):
    length.append(length[-1]+(a-b).length)
count=round(length[-1]/.00665)
pitch=length[-1]/count
def arc(x):
    d=(x%count)*pitch
    i=min(samples-1,bisect_right(length,d)-1)
    return tau*(i+(d-length[i])/(length[i+1]-length[i]))/samples
for k in range(count):
    for sign in (-1,1):
        points=[]
        for j in range(17):
            t=j/16
            a=arc(k+.085+.83*t)
            p=seam+sign*(2*t-1)*.145
            pos,n=surface(a,p)
            lift=.47+(.98 if sign>0 else -.09)*exp(-((t-.5)/.195)**2)-1.36*abs(2*t-1)**8
            points.append((pos+n*(lift*.001),n))
        for j,(pt,n) in enumerate(points):
            tangent=(points[min(j+1,16)][0]-points[max(j-1,0)][0]).normalized()
            side=tangent.cross(n).normalized()
            axis=side.cross(tangent)
            start=len(verts)
            for h in range(8):
                q=tau*h/8
                verts.append(pt+.00069*cos(q)*side+.00054*sin(q)*axis)
                if j:
                    v=start+h
                    w=start+(h+1)%8
                    faces.append((v-8,v,w,w-8))
me=bpy.data.meshes.new('Saddle cross stitch')
me.from_pydata(verts,[],faces)
me.materials.append(thread)
me.polygons.foreach_set('use_smooth',[True]*len(faces))
me.update()
old.data=me
old.matrix_world=wheel.matrix_world.copy()
old['Pitch mm']=pitch*1000
print('WRAP',count,pitch*1000,center,flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'suv_wheel.blend'),compress=True)

# Only construct the original temporary photography set after saving.
shots=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if shots:
    source=(D/'colour_suv.py').read_text(encoding='utf-8')
    preview=False
    wide=True
    lamps=bpy.data.collections['BH  /  Cabin lights']
    rear=s.objects.get('Second row view')
    rig_scope=globals().copy()
    exec(source[source.index('def panel('):source.index('    return o\n')+13],rig_scope)
    exec(source[source.index('# The photography rig'):source.index('def exterior_model(')],rig_scope)
    s.camera=driver
    s.view_settings.exposure=-.12
    c=driver.data
    c.dof.use_dof=True
    c.dof.focus_distance=.92
    c.dof.aperture_fstop=1.5
    for shot in shots:
        assert shot in ('cockpit','close')
        if shot=='close':
            target=surface(radians(48),seam)[0]
            radial=Vector((cos(radians(48)),0,0))+up*sin(radians(48))
            loc=target+front*.355-radial*.103
            c.dof.use_dof=False
            c.lens=49
            c.sensor_width=36
            c.clip_start=.01
            c.shift_x=c.shift_y=0
            driver.location=loc
            driver.rotation_euler=(target-loc).to_track_quat('-Z','Y').to_euler()
            s.cycles.samples=24
        s.render.filepath=str(D/('cockpit_brown.png' if shot=='cockpit' else 'wheel_close.png'))
        bpy.ops.render.render(write_still=True)
