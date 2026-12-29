"""Run python work/badge/build_badge.py first, then run this file with Blender --background --factory-startup --python-exit-code 1 --python."""
import sys, json, struct, math, tempfile
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
fontdata = Path(tempfile.gettempdir()) / 'black_hound_gt_saira.json'

def font_instance():
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from fontTools.pens.basePen import BasePen
    font = TTFont(here/'font'/'Saira[wdth,wght].ttf')
    instantiateVariableFont(font, {'wght':800,'wdth':125}, inplace=True)
    assert font['post'].italicAngle == 0
    class Pen(BasePen):
        def _moveTo(self, p):
            self.path = [[p]]
        def _lineTo(self, p):
            self.path.append([p])
        def _qCurveToOne(self, control, p):
            self.path.append([control,p])
    letters = {}
    for letter in 'GT':
        pen = Pen(font.getGlyphSet())
        font.getGlyphSet()[font.getBestCmap()[ord(letter)]].draw(pen)
        letters[letter] = pen.path
        print(letter, len(pen.path), [p[0] for p in pen.path if len(p)==1])
    fontdata.write_text(json.dumps(letters))

if 'bpy' not in sys.modules and not hasattr(sys,'blender_version'):
    try:
        import bpy
    except ImportError:
        font_instance()
        sys.exit(0)

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0,str(here.parent/'hound'))
from fitF import read, load

def outlines(lod):
    paths = json.loads(fontdata.read_text())
    result = []
    for ch in 'GT':
        path = paths[ch]
        pts = [np.array(path[0][0])]
        for seg in path[1:]:
            if len(seg)==1:
                pts.append(np.array(seg[0]))
            else:
                a,b,end = pts[-1],np.array(seg[0]),np.array(seg[1])
                # Limit maximum quadratic chord error in font units.
                n = math.ceil(math.sqrt(np.linalg.norm(a-2*b+end)/(4*(.24 if lod=='garage' else 1.55))))
                for t in np.arange(1,n+1)/n:
                    pts.append((1-t)**2*a+2*t*(1-t)*b+t*t*end)
        if np.linalg.norm(pts[-1]-pts[0]) < .001:
            pts.pop()
        poly = np.array(pts,dtype=float)
        poly[:,0] -= poly[:,0].min()
        if area(poly)<0:
            poly = poly[::-1]
        result.append(poly)
    g,t = result
    scale = 96 / np.ptp(g[:,1])
    t[:,0] += g[:,0].max()+9/scale
    center = [t[:,0].max()/2,(g[:,1].min()+g[:,1].max())/2]
    return [(p-center)*scale for p in result]

def area(p):
    return np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))/2

class Panel:
    # Local mm frame. u points to the viewer's right at the rear, w out of the paint.
    def __init__(self,body):
        self.body = body
        def rear(x,y):
            ok,p,n,i = body.ray_cast((x/1000,3,y/1000),(0,-1,0))
            assert ok
            return p.y*1000,body.data.materials[body.data.polygons[i].material_index].name
        xs = range(-110,111,10)
        self.low = max(max((rear(x,y)[0],y) for y in range(1195,1216))[1] for x in xs)
        self.high = min(next(y for y in range(1340,1380) if not rear(x,y)[1].startswith('Obsidian')) for x in xs)
        cy = (self.high+self.low)/2-1
        depth = rear(0,cy)[0]
        slope = (rear(0,cy-45)[0]-rear(0,cy+45)[0])/90
        c = 1/math.hypot(1,slope)
        s = slope*c
        self.origin = np.array([0,cy,-depth])
        self.axes = np.array([[-1.,0,0],[0,c,s],[0,s,-c]])
        self.direction = Vector((0,-c,-s))
    def contact(self,u,v):
        x,y,z = self.origin + np.array([u,v,16]) @ self.axes
        ok,p,n,i = self.body.ray_cast((x*.001,-z*.001,y*.001), self.direction)
        assert ok and self.body.data.materials[self.body.data.polygons[i].material_index].name.startswith('Obsidian')
        return 16-(p-Vector((x*.001,-z*.001,y*.001))).length*1000

def cap(poly,grid=0):
    n = len(poly)
    points = list(map(Vector,poly))
    if grid:
        for x in np.arange(poly[:,0].min()+grid*.5,poly[:,0].max(),grid):
            for y in np.arange(poly[:,1].min()+grid*.5,poly[:,1].max(),grid):
                points.append(Vector((x,y)))
    v,e,f,src,_,_ = delaunay_2d_cdt(points,[],[list(range(n))],1,1e-5)
    # Only use triangles inside the original contour, including its concavities.
    coords = np.array([points[s[0]][:] for s in src])
    for k,s in enumerate(src):
        if s[0]<n:
            coords[k] = poly[s[0]]
    assert abs(sum(area(coords[tri]) for tri in f)-area(poly))<.01
    return coords,np.array(f),[s[0] for s in src]

def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)

def letter(poly,panel,lod):
    fine = lod=='garage'
    edges = np.roll(poly,-1,axis=0)-poly
    outward = unit(edges[:,[1,0]]*[1,-1])
    prev = np.roll(outward,1,axis=0)
    miters = (prev+outward)/(1+(prev*outward).sum(1)[:,None])
    # Split long edges without altering the font contour or its parallel bevel.
    points,offsets = [],[]
    for i,d in enumerate(edges):
        count = math.ceil(np.linalg.norm(d)/(6 if fine else 13))
        for t in np.arange(count)/count:
            points.append(poly[i]+d*t)
            offsets.append((1-t)*miters[i]+t*miters[(i+1)%len(poly)])
    uv = np.array(points)
    offset = np.array(offsets)
    center = (uv[:,0].min()+uv[:,0].max())/2
    def top(x):
        # Separate tangent planes keep both polished faces flat.
        return 9.85-.00035*center*(2*x-center)
    def ring(inset,drop):
        p = uv-inset*offset
        return np.column_stack((p,top(p[:,0])-drop))
    w = np.array([panel.contact(*p) for p in uv])
    back = np.column_stack((uv,w-.055))
    joint = np.column_stack((uv,w+1.22))
    profile = [(0,1.2),(.12,.88),(.88,.12),(1.2,0)] if fine else [(0,1.2),(1.2,0)]
    rings = [back,joint]+[ring(*r) for r in profile]
    pieces = []
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        n = len(a)
        faces,normals = [],[]
        mid = (a+b)*.5
        normal = unit(np.cross(np.roll(mid,-1,axis=0)-mid,b-a))
        def corner(j,k):
            return unit(normal[j]+normal[k]) if normal[j]@normal[k]>.87 else normal[k]
        for j in range(n):
            k = (j+1)%n
            left,right = corner(j-1,j),corner(k,j)
            faces.extend([[a[j],a[k],b[k]],[a[j],b[k],b[j]]])
            normals.extend([[left,right,right],[left,right,left]])
        pieces.append((int(i==0),np.array(faces),np.array(normals)))
    face = rings[-1]
    xy,idx,_ = cap(face[:,:2])
    front = np.column_stack((xy,top(xy[:,0])))[idx]
    normal = unit(np.array([.0007*center,0.,1.]))
    pieces.append((0,front,np.broadcast_to(normal,front.shape)))
    xy,idx,source = cap(uv,7 if fine else 15)
    base = np.array([back[i] if i<len(back) else [*p,panel.contact(*p)-.055] for i,p in zip(source,xy)])
    bottom = base[idx[:,::-1]]
    norm = unit(np.cross(bottom[:,1]-bottom[:,0],bottom[:,2]-bottom[:,0]))
    pieces.append((1,bottom,np.repeat(norm[:,None,:],3,axis=1)))
    return pieces,front,bottom

def check_closed(tris):
    from collections import Counter
    _,ids = np.unique(tris.reshape(-1,3).astype('f'),axis=0,return_inverse=True)
    faces = ids.reshape(-1,3)
    edges = Counter((a,b) for face in faces for a,b in zip(face,np.roll(face,-1)))
    assert all(a!=b and count==1 and edges[b,a]==1 for (a,b),count in edges.items())
    assert np.sum(np.cross(tris[:,0],tris[:,1])*tris[:,2])>0

def make(lod,panel):
    pieces = []
    low,high,gap,minimum = 1e9,-1e9,-1e9,1e9
    for ch,poly in zip('GT',outlines(lod)):
        part,front,bottom = letter(poly,panel,lod)
        combined = np.concatenate([p[1] for p in part])
        check_closed(combined)
        world = panel.origin+combined@panel.axes
        assert (world[:,:,0]>0).all() if ch=='G' else (world[:,:,0]<0).all()
        low = min(low,world[:,:,1].min())
        high = max(high,world[:,:,1].max())
        for i in range(9):
            for j in range(9-i):
                weights = np.array([i,j,8-i-j])/8
                for u,v,w in weights@bottom:
                    gap = max(gap,w-panel.contact(u,v))
                for u,v,w in weights@front:
                    minimum = min(minimum,w-panel.contact(u,v))
        pieces.extend(part)
    xs = np.concatenate([p[1][:,:,0] for p in pieces])
    count = sum(len(p[1]) for p in pieces)
    print('CHECK',lod,'triangles',count,'bounds',xs.min(),xs.max(),'origin',panel.origin,'strip',panel.low,panel.high,'margins',low-panel.low,panel.high-high,'gap',max(0,gap),'face',minimum,flush=True)
    assert abs(xs.min()+xs.max())<1 and low>panel.low and high<panel.high and gap<.1 and minimum>7
    assert count <= (6000 if lod=='garage' else 1200)
    return pieces

def save(lod,pieces,panel=None):
    if panel:
        src = here.parent/'hound'/('turbobreak-suv-'+lod+'-hound.glb')
        doc,blob = read(src)
        parent = next(i for i,n in enumerate(doc['nodes']) if n['name']=='Turbobreak_Car')
        doc['nodes'][parent]['children'].append(len(doc['nodes']))
        path = here/('turbobreak-suv-'+lod+'-gt.glb')
    else:
        doc = dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[{}])
        blob = b''
        path = here/'gt-silver.glb'
    data = bytearray(blob)
    def attr(a,scalar=False):
        data.extend(bytes(-len(data)%4))
        a = np.ascontiguousarray(a,dtype='<H' if scalar else '<f')
        assert np.isfinite(a).all()
        ac = dict(bufferView=len(doc['bufferViews']),componentType=5123 if scalar else 5126,count=len(a),type='SCALAR' if scalar else 'VEC3')
        if not scalar:
            ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34963 if scalar else 34962))
        data.extend(a.tobytes())
        doc['accessors'].append(ac)
        return len(doc['accessors'])-1
    prims = []
    for mat,(name,color,metal,rough) in enumerate([('GT_Silver',[.85,.889,.945],1,.188),('GT_Joint',[.009,.012,.016],.27,.35)]):
        doc['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=color+[1],metallicFactor=metal,roughnessFactor=rough)))
        vals = np.concatenate([np.concatenate((p,n),axis=2) for m,p,n in pieces if m==mat]).reshape(-1,6)
        rows,indices = np.unique(vals,axis=0,return_inverse=True)
        axes = panel.axes if panel else np.diag([-1.,1.,-1.])
        pos = rows[:,:3]@axes*.001
        normals = rows[:,3:]@axes
        assert np.allclose(np.linalg.norm(normals,axis=1),1) and indices.max()<65536
        prims.append(dict(attributes=dict(POSITION=attr(pos),NORMAL=attr(normals)),indices=attr(indices.ravel(),True),material=len(doc['materials'])-1))
    node = dict(name='Emblem_GT',mesh=len(doc['meshes']))
    if panel:
        node['translation'] = (panel.origin*.001).tolist()
    doc['nodes'].append(node)
    doc['meshes'].append(dict(name='Emblem_GT',primitives=prims))
    doc['buffers'][0]['byteLength'] = len(data)
    raw = json.dumps(doc,separators=(',',':')).encode()
    raw += b' '*(-len(raw)%4)
    data.extend(bytes(-len(data)%4))
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)+28,len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
    verify,binary = read(path)
    assert verify==doc and binary.startswith(blob)
    if panel:
        original,_ = read(src)
        assert verify['nodes'].pop()==node
        assert verify['nodes'][parent]['children'].pop()==len(original['nodes'])
        for key in ('materials','meshes','accessors','bufferViews'):
            verify[key] = verify[key][:len(original[key])]
        verify['buffers'] = original['buffers']
        assert original==verify
    print('CHECK verified',path.name,flush=True)
    return path

def render(path):
    load(path)
    scene = bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=8
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.resolution_x=1200
    scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    scene.render.filepath=str(here/'gt_close.png')
    scene.world=bpy.data.worlds.new('Studio')
    scene.world.use_nodes=True
    tree=scene.world.node_tree
    tex=tree.nodes.new('ShaderNodeTexCoord')
    sep=tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(tex.outputs['Normal'],sep.inputs[0])
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(sep.outputs['Z'],ramp.inputs[0])
    cr=ramp.color_ramp
    cr.elements[0].color=(.095,.105,.12,1)
    cr.elements[1].color=(.45,.49,.56,1)
    for k,v in [(.10,.14),(.22,.65),(.28,2.8),(.52,3.4),(.55,.22),(.72,.45),(.8,2.8)]:
        cr.elements.new(k).color=(v*.95,v*.98,v,1)
    # A diagonal softbox reflected in the polished plane of the lettering.
    dot=tree.nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(.46,0,1)
    tree.links.new(tex.outputs['Normal'],dot.inputs[0])
    absolute=tree.nodes.new('ShaderNodeMath')
    absolute.operation='ABSOLUTE'
    tree.links.new(dot.outputs['Value'],absolute.inputs[0])
    box=tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(absolute.outputs[0],box.inputs[0])
    colors=box.color_ramp
    colors.elements[1].color=(0,0,0,1)
    for k,v in [(.28,0),(.35,.24),(.445,1.35),(.475,.38),(.56,1.85),(.64,2.15),(.65,0)]:
        colors.elements.new(k).color=(v*.98,v,v*1.025,1)
    add=tree.nodes.new('ShaderNodeVectorMath')
    add.operation='ADD'
    tree.links.new(ramp.outputs[0],add.inputs[0])
    tree.links.new(box.outputs[0],add.inputs[1])
    tree.links.new(add.outputs[0],tree.nodes['Background'].inputs[0])
    target=Vector((0,2.72,1.282))
    def aim(o):
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(-.31,3.71,1.384))
    scene.camera=bpy.context.object
    scene.camera.data.lens=74
    aim(scene.camera)
    for pos,power,width,height in [((.95,3.3,1.78),24,.25,1.6),((-.8,3.1,1.7),14,.12,1.1),((0,3.2,2.55),32,2,.22)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        lamp=bpy.context.object
        lamp.data.shape='RECTANGLE'
        lamp.data.energy=power
        lamp.data.size=width
        lamp.data.size_y=height
        aim(lamp)
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    for lod in ('drive','garage'):
        panel=Panel(load(here.parent/'hound'/('turbobreak-suv-'+lod+'-hound.glb')))
        pieces=make(lod,panel)
        path=save(lod,pieces,panel)
    save('garage',pieces)
    render(path)

