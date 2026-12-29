"""Interior paint. Run in Blender with -- cockpit, -- dash or -- seat.

apply_interior() works on the loaded interior and leaves exterior paint,
lighting and cameras alone. All dimensions used for detailing are in mm.
"""
import math
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
PALETTE = {
    'cream':'F2DCB6', 'chocolate':'351B0F', 'white':'FAFBFF',
    'dash':'1B1C1E', 'leather':'15161A', 'suede':'222225', 'rim':'101115',
    'panel':'191C20', 'rubber':'0E1013', 'strap':'141518',
    'carbon':'101216', 'twill':'33373B', 'floor':'303135',
    'metal':'BFC3C7', 'chrome':'E7EAED', 'steel':'464A50',
    'dial':'090B0F', 'red':'E41116', 'needle':'FF241B',
    'glass':'F9FDFF', 'mirror':'EBF2F6', 'sky':'EAF2FF',
    'key':'FFF5E8', 'studio':'DBDDE0'
}
PREFIX = '23 trim | '
BLEND = ROOT / 'car23_interior_painted.blend'


def rgb(key):
    def linear(v):
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return tuple(linear(i/255) for i in bytes.fromhex(PALETTE[key]))


def finish(name, rough, metal=0, grain=0, colour=None, coat=0, sheen=0):
    title = PREFIX + name
    if title in bpy.data.materials:
        return bpy.data.materials[title]
    mat = bpy.data.materials.new(title)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb(colour or name), 1)
    mat.roughness, mat.metallic = rough, metal
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    for k,v in [('Base Color',mat.diffuse_color), ('Roughness',rough),
                ('Metallic',metal), ('Coat Weight',coat), ('Coat Roughness',.1),
                ('Sheen Weight',sheen)]:
        bs.inputs[k].default_value = v
    def new(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n
    if name in ('lens','glass'):
        clear = new('BsdfTransparent',0,-310)
        mix = new('MixShader',310,220)
        nodes['Material Output'].location.x = 560
        mix.inputs[0].default_value = .011 if name=='lens' else .038
        link(clear.outputs[0],mix.inputs[1])
        link(bs.outputs[0],mix.inputs[2])
        link(mix.outputs[0],nodes['Material Output'].inputs['Surface'])
    if name in ('suede','dash','strap','dial'):
        bs.inputs['Specular IOR Level'].default_value = .18
    if name=='rim':
        bs.inputs['Specular IOR Level'].default_value = .105
    if name in ('hide','dash','webbing'):
        # Coordinates in metres for hide, millimetres along and across each belt.
        if name=='webbing':
            attr = new('Attribute',-1470,300)
            attr.attribute_name = 'Belt_mm'
            vec = attr.outputs['Vector']
            threads = []
            for j,axis in enumerate('XY'):
                wave = new('TexWave',-1180,450-j*540)
                wave.bands_direction = axis
                wave.inputs['Scale'].default_value = math.tau/(20*(1.46 if j else 1.02))
                link(vec,wave.inputs['Vector'])
                threads.append(wave.outputs['Fac'])
            # Interlace the longitudinal ribs with transverse picks.
            weave = new('Math',-850,300)
            weave.operation = 'PINGPONG'
            weave.inputs[1].default_value = 1
            pair = new('Math',-850,80)
            pair.operation = 'ADD'
            for i,t in enumerate(threads): link(t,pair.inputs[i])
            link(pair.outputs[0],weave.inputs[0])
            relief = weave.outputs[0]
            depth,spread,contrast = .000146,.13,.48
        else:
            vec = new('TexCoord',-1550,100).outputs['Object']
            noise = new('TexNoise',-1320,100)
            link(vec,noise.inputs['Vector'])
            noise.inputs['Scale'].default_value = 640
            noise.inputs['Detail'].default_value = 2
            warp = new('VectorMath',-1100,100)
            warp.operation = 'MULTIPLY_ADD'
            link(noise.outputs['Color'],warp.inputs[0])
            warp.inputs[1].default_value = (.00048,)*3
            link(vec,warp.inputs[2])
            cell = new('TexVoronoi',-880,100)
            cell.feature = 'DISTANCE_TO_EDGE'
            cell.inputs['Scale'].default_value = 705
            link(warp.outputs[0],cell.inputs['Vector'])
            dome = new('MapRange',-660,100)
            dome.interpolation_type = 'SMOOTHSTEP'
            dome.inputs['From Max'].default_value = .235
            link(cell.outputs['Distance'],dome.inputs[0])
            relief = dome.outputs[0]
            depth,spread,contrast = .000136,.092,.24
        gloss = new('MapRange',-390,470)
        gloss.inputs['To Min'].default_value = rough+spread
        gloss.inputs['To Max'].default_value = rough-spread*.65
        link(relief,gloss.inputs[0])
        link(gloss.outputs[0],bs.inputs['Roughness'])
        tone = new('MixRGB',-390,160)
        for i,k in enumerate((1-contrast,1+contrast),1):
            tone.inputs[i].default_value = (*(v*k for v in mat.diffuse_color[:3]),1)
        link(relief,tone.inputs[0])
        link(tone.outputs[0],bs.inputs['Base Color'])
        bump = new('Bump',-390,-110)
        bump.inputs['Strength'].default_value = .62
        bump.inputs['Distance'].default_value = depth
        link(relief,bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    elif grain:
        coords = new('TexCoord',-1150,100)
        vec = coords.outputs['Object']
        if name in ('metal','strap','carbon'):
            mapping = new('Mapping',-950,100)
            mapping.inputs['Rotation'].default_value[1] = .77 if name=='carbon' else .08
            mapping.inputs['Scale'].default_value = {
                'metal':(.055,1,1), 'strap':(1,1,.21), 'carbon':(1,1,1)}[name]
            link(vec,mapping.inputs[0])
            vec = mapping.outputs[0]
        tex = new('TexChecker' if name=='carbon' else 'TexNoise',-680,100)
        link(vec,tex.inputs['Vector'])
        tex.inputs['Scale'].default_value = grain
        if name=='carbon':
            tex.inputs['Color1'].default_value = mat.diffuse_color
            tex.inputs['Color2'].default_value = (*rgb('twill'),1)
            link(tex.outputs['Color'],bs.inputs['Base Color'])
        else:
            tex.inputs['Detail'].default_value = 2
            variation = new('MapRange',-390,320)
            variation.inputs['To Min'].default_value = rough-.115
            variation.inputs['To Max'].default_value = rough+.115
            link(tex.outputs['Fac'],variation.inputs[0])
            link(variation.outputs[0],bs.inputs['Roughness'])
        bump = new('Bump',-350,-180)
        bump.inputs['Strength'].default_value = .33
        bump.inputs['Distance'].default_value = .13/grain
        link(tex.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def finishes():
    return {m.name[len(PREFIX):]:m for m in (
        finish('cream',.34,.08),finish('thread',.53,colour='cream',sheen=.09),
        finish('white',.38),finish('dash',.625),
        finish('hide',.525,colour='leather'),finish('rim',.82,grain=2150,sheen=.008),
        finish('webbing',.54,colour='strap',sheen=.017),
        finish('leather',.46,grain=1150),finish('suede',.78,grain=2150,sheen=.043),
        finish('rubber',.57),finish('panel',.42,.27,1700),
        finish('strap',.53,grain=2100,sheen=.03),finish('carbon',.33,.32,405,coat=.22),
        finish('metal',.325,.88,2600),finish('chrome',.17,.96),
        finish('steel',.31,.78),finish('floor',.84,grain=635),
        finish('red',.26,.06,coat=.35),finish('needle',.35),
        finish('dial',.53),finish('mirror',.025,1),finish('lens',.08,.95,colour='glass'))}


def islands(mesh):
    """Number disconnected parts in original construction order."""
    v = np.empty(len(mesh.vertices)*3,'f')
    mesh.vertices.foreach_get('co',v)
    v = v.reshape(-1,3)*1000
    edges = np.empty(len(mesh.edges)*2,'i')
    mesh.edges.foreach_get('vertices',edges)
    a,b = edges.reshape(-1,2).T
    ids = np.arange(len(v))
    while np.any(ids[a]!=ids[b]):
        low = np.minimum(ids[a],ids[b])
        np.minimum.at(ids,a,low)
        np.minimum.at(ids,b,low)
        ids = ids[ids]
    _,part = np.unique(ids,return_inverse=True)
    part = part.ravel()
    q = np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',q)
    offset = np.empty(len(mesh.polygons),'i')
    mesh.polygons.foreach_get('loop_start',offset)
    return v,part,part[q[offset]],np.add.reduceat(v[q],offset,axis=0)/np.diff(np.r_[offset,len(q)])[:,None]


def assign(o,materials,keys):
    m = o.data
    m.materials.clear()
    if isinstance(keys,str):
        m.materials.append(materials[keys])
        return
    names,idx = np.unique(keys,return_inverse=True)
    for k in names:
        m.materials.append(materials[str(k)])
    m.polygons.foreach_set('material_index',np.asarray(idx,'i').ravel())
    m.update()


def materials_for(code,v,part,face,centres):
    count = part.max()+1
    keys = np.full(count,'panel','U12')
    x,y,z = centres.T
    if code in ('D02','D04','D20'):
        keys[1] = 'steel'
        end = count if code=='D02' else 14
        keys[2:end] = ['steel','metal','rubber']*((end-2)//3)
        if code=='D04':
            keys[14:] = 'cream'
        if code=='D20':
            keys[14:] = 'white'
            for j in (17,26,35,44):
                keys[j:j+5] = ['chrome','red','rubber','metal','chrome']
            keys[53:] = ['rubber','metal','chrome','chrome','steel','steel']
    elif code=='D03':
        keys[:2] = ['rubber','steel']
        keys[[9,24,-1]] = 'steel'
    elif code=='D11':
        keys[:4] = ['rubber','chrome','dial','steel']
        keys[4:-1] = 'white'
        keys[-1] = 'steel'
    elif code=='D12':
        keys[:] = ['steel','needle','chrome']
    elif code=='D31':
        keys[0] = 'rim'
        for j in (1,6,11):
            keys[j:j+5] = ['metal','rim','leather','steel','steel']
        keys[17:23] = 'steel'
        keys[23] = 'leather'
        keys[24::2],keys[25::2] = 'steel','chrome'
        names = keys[face]
        names[(face==0)&(z>0)&(abs(x)<z*math.tan(math.radians(3)))] = 'cream'
        return names
    elif code=='C01':
        size = np.zeros(count)
        for axis in v.T:
            lo,hi = np.full(count,np.inf),np.full(count,-np.inf)
            np.minimum.at(lo,part,axis)
            np.maximum.at(hi,part,axis)
            size = np.maximum(size,hi-lo)
        keys[:] = 'steel'
        keys[size<17] = 'metal'
        keys[size>105] = 'cream'
    elif code=='C02':
        keys[:10],keys[10:] = 'floor','metal'
    elif code=='C03':
        keys[0],keys[2],keys[3] = 'floor','steel','rubber'
        keys[13:17],keys[18:23],keys[-1] = 'metal','metal','steel'
    elif code=='C06':
        keys[:] = ['leather','metal','metal','steel']
        names = keys[face]
        names[(face==0)&((y<96)|(y>185))] = 'metal'
        return names
    elif code=='C09':
        keys[:] = 'metal'
        keys[0],keys[-1],keys[-3] = 'red','rubber','dial'
    elif code=='C10':
        names = keys[face]
        names[(face==1)&(y<15.25)] = 'mirror'
        return names
    elif code=='S04':
        keys[:] = 'suede'
        keys[-1] = 'leather'
    elif code=='S06':
        return np.where(abs(x)<112,'suede','hide')
    elif code=='S09':
        keys[:18],keys[18:] = 'metal','cream'
    elif code=='S13':
        keys[:] = 'metal'
        keys[-5:] = ['steel','chrome','red','steel','red']
    elif code=='Panel':
        keys[:10],keys[10::2],keys[11::2] = 'leather','steel','metal'
    elif code=='Recess':
        keys[:] = 'metal'
        keys[:2] = ['rubber','steel']
    elif code=='Pull':
        keys[:] = 'steel'
        keys[2:10:2] = 'metal'
        keys[-1] = 'strap'
    return keys[face]


def child(o,data,title,mat):
    ob = bpy.data.objects.new(PREFIX+title+' | '+o.name,data)
    o.users_collection[0].objects.link(ob)
    ob.parent = o
    data.materials.append(mat)
    return ob


def lens(o,v,part,mat):
    # Optically thin watch crystal inside the original bezel.
    radius = np.max(v[part==2,0])+.4
    mesh = bpy.data.meshes.new('Instrument glass')
    a = np.arange(80)*math.tau/80
    mesh.from_pydata([(radius*math.cos(t)*.001,-.01035,radius*math.sin(t)*.001)
                      for t in a],[],[list(range(len(a)))])
    child(o,mesh,'Glass',mat)


def thread(o,code,v,part,mat):
    curve = bpy.data.curves.new('Lockstitch','CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = .00061 if code!='D31' else .00049
    curve.bevel_resolution = 1
    curve.use_fill_caps = True
    def sew(path,pitch=5.25):
        p = np.array(path)
        t = np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        n = max(1,round(t[-1]/pitch))
        u = (np.arange(n)[:,None]+[.095,.50,.905])*t[-1]/n
        samples = np.stack([np.interp(u,t,d) for d in p.T],axis=-1)*.001
        for points in samples:
            line = curve.splines.new('POLY')
            line.points.add(2)
            for pt,pos,r in zip(line.points,points,(.63,1,.63)):
                pt.co = (*pos,1)
                pt.radius = r
    if code=='D31':
        sew([(149.1*math.cos(t),-38.98,149.1*math.sin(t))
             for t in np.linspace(0,math.tau,361)],4.5)
    elif code=='D01':
        # Row 31 is the front tangent of the rolled pad, before its end caps.
        edge = v[:121*66].reshape(121,66,3)[:,31].copy()
        edge[:,1] -= .32
        sew(edge,5.6)
        lip = v[part==1]
        # The forward-most course follows the raised instrument hood.
        n = np.flatnonzero(np.linalg.norm(lip[1:,:1]-lip[0,:1],axis=1)<.001)
        width = next(i+1 for i in n if abs(lip[i+1,2]-lip[0,2])<.01)
        line = lip[4*width:5*width].copy()
        line[:,1] -= .18
        sew(np.vstack((line,line[0])))
    elif code=='Panel':
        for i in (4,6,7):
            p = v[part==i]
            mid = (p.min(0)+p.max(0))/2
            mid[0] = np.sign(mid[0])*(np.min(abs(p[:,0]))-.1)
            sew([mid+[0,t,0] for t in (-460,460)],6)
    elif code=='S07':
        for i in range(part.max()+1):
            p = v[part==i]
            # Each eight-vertex welt section is followed by two capped ends.
            rows = p[:(45 if i%8<2 else 13)*8].reshape(-1,8,3)
            line = rows.mean(axis=1)
            if i%8<2:
                normal = np.cross([1,0,0],np.gradient(line,axis=0))
                normal /= np.linalg.norm(normal,axis=1)[:,None]
                line += normal*2.13
            else:
                line[:,1] += 1.68
            sew(line,4.8)
    elif code in ('S03','S04','S06'):
        tree = BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons])
        def trace(inputs,direction):
            line = []
            for pos in inputs:
                hit,n,_,_ = tree.ray_cast(pos,direction)
                if line and (hit is None or (hit-line[-1]).length>12):
                    if len(line)>3: sew(line)
                    line = []
                if hit is not None: line.append(hit+n*.18)
            if len(line)>3: sew(line)
        for s in (-1,1):
            if code=='S03':
                # Follow the crest of the wing at each height.
                path = []
                for z in np.arange(213,923,3):
                    near = v[(s*v[:,0]>0)&(abs(v[:,2]-z)<14)]
                    if len(near):
                        path.append((near[near[:,1].argmax(),0],z))
                if path:
                    u,h = np.array(path).T
                    u = np.convolve(np.pad(u,10,mode='edge'),np.ones(21)/21,'valid')
                    trace([(a,600,b) for a,b in zip(u,h)],(0,-1,0))
            elif code=='S04':
                for j in range(6):
                    trace([(x,600,209+j*65+s*22) for x in range(-54,55,2)],(0,-1,0))
                arc = [(s*(83+32*math.cos(a)),600,850+42+32*math.sin(a))
                       for a in np.linspace(0,math.pi/2,25)]
                trace([(s*115,600,z) for z in range(808,892,2)]+arc,(0,-1,0))
                trace([(x,600,850+s*74) for x in range(-83,84,2)],(0,-1,0))
                trace([(a,600,1700-b) for a,_,b in arc],(0,-1,0))
            else:
                # Follow one continuous section over the crest and around the nose.
                # The inner seam is already carried by the raised S07 welt.
                rows = v[:85*104].reshape(85,104,3)
                j = 42+s*27
                line = rows[j,3:52]
                n = np.cross(rows[j+1,3:52]-rows[j-1,3:52],np.gradient(line,axis=0))
                sew(line+.36*n/np.linalg.norm(n,axis=1)[:,None],4.8)
    if len(curve.splines):
        child(o,curve,'Thread',mat)


def belt_coordinates(mesh,v,part):
    # Two 13-point faces per cross-section. Use arc length through the folds.
    coords = np.zeros_like(v)
    for i in range(part.max()+1):
        rows = v[part==i].reshape(-1,26,3)
        centre = rows.mean(axis=1)
        length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
        across = rows[:,12]-rows[:,0]
        across /= np.linalg.norm(across,axis=1)[:,None]
        coords[part==i,0] = np.einsum('ijk,ik->ij',rows-centre[:,None],across).ravel()
        coords[part==i,1] = np.repeat(length,26)
    attr = mesh.attributes.get('Belt_mm') or mesh.attributes.new('Belt_mm','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',coords.ravel())


def apply_interior():
    mats = finishes()
    simple = dict(E01='dash',E02='rubber',D21='chrome',D22='red',D30='steel',
                  C01b='rubber',C04='leather',C05='chrome',C07='steel',C08='metal',
                  S01='carbon',S02='rubber',S03='hide',S05='cream',S07='leather',
                  S08='panel',S10='steel',S11='metal',S12='webbing',Scuff='steel',
                  D01='dash')
    detail = {'D01','D31','S03','S04','S06','S07','Panel'}
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or o.name.startswith(PREFIX): continue
        words = o.name.split()
        code = words[1] if words[0] in ('O','L','R') and len(words)>1 else words[0]
        if code not in simple and code not in {
            'D02','D03','D04','D11','D12','D20','D31','C01','C02','C03','C06',
            'C09','C10','S04','S06','S09','S13','Panel','Recess','Pull'}: continue
        o.show_wire = o.show_all_edges = False
        if code not in simple or code in detail or code=='S12':
            v,part,face,centres = islands(o.data)
        if code=='S12': belt_coordinates(o.data,v,part)
        keys = simple[code] if code in simple else materials_for(code,v,part,face,centres)
        assign(o,mats,keys)
        if code not in ('S05','S09','D12'):
            o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
        if code in ('D31','C07','C08','S08','S10','S11'):
            # Split the bore chamfers from the flat stock, keep radii smooth.
            o.data.set_sharp_from_angle(angle=math.radians(35))
        if any(c.name.startswith(PREFIX) for c in o.children): continue
        if code in detail: thread(o,code,v,part,mats['thread'])
        if code=='D11': lens(o,v,part,mats['lens'])
    bpy.context.view_layer.update()


def stand_in():
    paint = finish('chocolate',.19,.08,coat=.5)
    glass = finish('glass',.065,.96)
    black = finish('rubber',.57)
    mirror = finish('mirror',.025,1)
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        mat = black if any(tag in o.name for tag in ('Trim','Tyre','Wiper','Seam','Grille','Belt')) else paint
        if o.name=='Windscreen': mat = glass
        o.data.materials.clear()
        o.data.materials.append(mat)
        if o.name.startswith('Mirror_'):
            o.data.materials.append(mirror)
            for p in o.data.polygons:
                if (o.matrix_world.to_3x3() @ p.normal).y < -.94:
                    p.material_index = 1
        o.show_wire = o.show_all_edges = False


def orient(o,eye,aim):
    o.location = eye
    o.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()


def softbox(name,eye,aim,w,h,watts,colour):
    data = bpy.data.lights.new(name,'AREA')
    data.shape = 'RECTANGLE'
    data.size,data.size_y,data.energy = w,h,watts
    data.color = rgb(colour)
    if 'bounce' in name:
        data.specular_factor = 0
    obj = bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    if 'bounce' in name: obj.visible_glossy = False
    orient(obj,eye,aim)


def setup(scene):
    for ob in scene.objects:
        if ob.type=='LIGHT': ob.hide_render = True
    scene.world = bpy.data.worlds.new('Soft daylight')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (*rgb('sky'),1)
    bg.inputs[1].default_value = 1.15
    softbox('Screen daylight',(0,.89,1.82),(0,-.48,.69),1.5,1,105,'sky')
    softbox('Driver window',(-1.02,-.31,1.23),(.15,.1,.56),1.14,.53,66,'key')
    softbox('Passenger window',(1.12,-.18,1.23),(0,-.25,.63),1.1,.56,52,'sky')
    softbox('Cabin bounce',(-.09,-.81,1.05),(0,.12,.63),1.15,.55,15,'key')
    softbox('Footwell bounce',(-.21,-.38,.55),(-.1,.28,.26),.7,.25,3.5,'sky')
    scene.render.engine = 'CYCLES'
    cy = scene.cycles
    cy.samples,cy.max_bounces,cy.diffuse_bounces,cy.glossy_bounces = 36,4,2,3
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.adaptive_threshold = .027
    cy.sample_clamp_indirect = 3
    cy.time_limit = 375
    scene.render.resolution_x,scene.render.resolution_y = 1600,900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0
    cam = bpy.data.objects.new('Cabin camera',bpy.data.cameras.new('Cockpit'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.clip_start = .455
    cam.data.sensor_fit = 'HORIZONTAL'
    camera(scene,'cockpit')


def camera(scene,view):
    cam = scene.camera
    if view=='seat':
        objs = [o for o in scene.objects if o.name.startswith('L  S')]
        for o in scene.objects:
            if o==cam: continue
            o.hide_render = o not in objs and o.parent not in objs
        bg = scene.world.node_tree.nodes.get('Background')
        bg.inputs[0].default_value = (*rgb('studio'),1)
        bg.inputs[1].default_value = .83
        centre = Vector((-.228,-.625,.64))
        axis = Vector((.63,1,.51)).normalized()
        orient(cam,centre+axis*3,centre)
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 2.16
        softbox('Seat key',(1.15,.41,2.05),centre,1,1.55,93,'key')
        softbox('Seat rim',(-1.26,-1.31,1.78),centre,.53,1.4,105,'sky')
        softbox('Seat fill',(-1.03,.45,.98),centre,1,.75,32,'sky')
        bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,.1649))
        bpy.context.object.data.materials.append(finish('studio',.86))
        return
    y = next(o.location.y for o in scene.objects if o.name.startswith('D01 '))
    if view=='console':
        eye,aim,width = (.397,-.836,.873),(.185,-.098,.426),1.085
        softbox('Console bounce',(.26,-.36,.74),(.37,.23,.35),.48,.23,4,'studio')
    elif view=='door':
        eye,aim,width = (.078,-.224,.812),(-.714,-.074,.64),1.31
        for ob in scene.objects:
            source = ob.parent if ob.name.startswith(PREFIX) and ob.parent else ob
            if source.name.startswith(('D0','D1','D2','D3','X23 | 03')):
                ob.visible_camera = False
        softbox('Door bounce',(-.27,-.43,1.055),(-.7,-.03,.62),.65,.30,5,'studio')
    elif view=='dash':
        eye,aim,width = (-.228,y-.94,1.15),(-.228,y,.787),1.48
        cam.data.shift_x = (800-553)/1600
    else:
        eye,aim,width = (-.228,-1.045,1.15),(-.139,.08,.73),2.26
    orient(cam,eye,aim)
    cam.data.lens = cam.data.sensor_width*(Vector(aim)-Vector(eye)).length/width


def cutaway(scene,view):
    # Match the original wireframe's per-seat camera cut, keeping reflections.
    copies = {}
    for o in scene.objects:
        if o.type not in ('MESH','CURVE'): continue
        parent = o.parent if o.name.startswith(PREFIX) else o
        if not parent or not parent.name.startswith(('L  S','R  S')): continue
        if view in ('dash','door','console'):
            o.visible_camera = False
            continue
        side = parent.name[0]
        for slot in o.material_slots:
            m = slot.material
            if not m: continue
            key = m.name,side
            if key not in copies:
                cp = copies[key] = m.copy()
                tree = cp.node_tree
                new,link = tree.nodes.new,tree.links.new
                out = tree.nodes['Material Output'].inputs[0]
                mix = new('ShaderNodeMixShader')
                xyz = new('ShaderNodeSeparateXYZ')
                cmp = new('ShaderNodeMath')
                cmp.operation = 'LESS_THAN'
                cmp.inputs[1].default_value = -.642 if side=='L' else -.752
                mul = new('ShaderNodeMath')
                mul.operation = 'MULTIPLY'
                geom = new('ShaderNodeNewGeometry')
                link(geom.outputs['Position'],xyz.inputs[0])
                link(xyz.outputs['Y'],cmp.inputs[0])
                # A cut through a closed bolster would expose its unlit inside.
                masked = new('ShaderNodeMath')
                masked.operation = 'MAXIMUM'
                link(cmp.outputs[0],masked.inputs[0])
                link(geom.outputs['Backfacing'],masked.inputs[1])
                link(masked.outputs[0],mul.inputs[0])
                link(new('ShaderNodeLightPath').outputs['Is Camera Ray'],mul.inputs[1])
                link(mul.outputs[0],mix.inputs[0])
                link(out.links[0].from_socket,mix.inputs[1])
                link(new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
                link(mix.outputs[0],out)
            slot.link = 'OBJECT'
            slot.material = copies[key]
    scene.cycles.transparent_max_bounces = 48


def main():
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    view = args[0] if args else 'cockpit'
    assert view in ('cockpit','dash','seat','console','door')
    draft = 'draft' in args
    build = 'build' in args or (view=='cockpit' and 'reuse' not in args) or not BLEND.exists()
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'car23_interior.blend' if build else BLEND))
    scene = bpy.context.scene
    if build:
        stand_in()
        apply_interior()
        if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
        from detail_interior import add_details
        add_details()
        setup(scene)
        bpy.context.preferences.filepaths.save_version = 0
        if not draft: bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    if view!='cockpit': camera(scene,view)
    scene.camera.data.clip_start = .035
    if view!='seat': cutaway(scene,view)
    if draft:
        scene.cycles.samples = 4
        scene.render.resolution_percentage = 50
    folder = ROOT/'interior'
    folder.mkdir(exist_ok=True)
    prefix = 'detail_' if view in ('console','door') else 'paint_'
    scene.render.filepath = str(folder/(('draft_' if draft else prefix)+view+'.png'))
    bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    main()
