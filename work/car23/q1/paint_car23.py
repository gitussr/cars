"""Factory Racing. Run in Blender from this directory. Options after --:
   -- draft left right    or    -- front34 rear34    (default: all finals).
   -- --livery chocolate --views front34,rear34
System Python runs the artwork pass, using the same file and settings.
"""
import argparse, json, os, sys, math, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'paint'
SETTINGS=ROOT/'liveries.json'
looks=json.loads(SETTINGS.read_text(encoding='utf-8'))
parser=argparse.ArgumentParser()
parser.add_argument('--livery',choices=looks,default='01')
parser.add_argument('--views',default='')
parser.add_argument('--artwork',action='store_true')
parser.add_argument('views_pos',nargs='*')
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
opts=parser.parse_args(sys.argv[1:] if '--artwork' in sys.argv else argv)
look=opts.livery
C=looks[look]
prefix='' if look=='01' else look+'_'
def path(key):return OUT/C['files'][key]

def artwork():
    from PIL import Image, ImageDraw, ImageFont
    red,ivory,blue=[C[k] for k in ('body','cream','ink')]
    def letters(im,txt,box,fill,font='ariblk',slant=.20,stroke=0):
        # Shear before scaling. Keep identical bounds on either flank.
        f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',460)
        x,y,r,b=f.getbbox(txt)
        m=Image.new('L',(r-x+24,b-y+24))
        ImageDraw.Draw(m).text((12-x,12-y),txt,font=f,fill=255)
        m=m.crop(m.getbbox())
        d=round(slant*m.height)
        m=m.transform((m.width+d,m.height),Image.Transform.AFFINE,(1,slant,-d,0,1,0),Image.Resampling.BICUBIC)
        x,y,r,b=map(round,box)
        m=m.resize((r-x,b-y),Image.Resampling.LANCZOS)
        if stroke:
            for i in range(24):
                a=i*math.pi/12
                im.paste(ivory,(x+round(stroke*math.cos(a)),y+round(4*stroke*math.sin(a))),m)
        im.paste(fill,(x,y),m)
    im=Image.new('RGB',(2048,256),'#080C15')
    letters(im,C['word'],(275,46,1773,209),'white','ariblk',.33)
    im.save(path('banner'))
    if C['layout']=='plain':return
    im=Image.new('RGB',(4096,16),red)
    dr=ImageDraw.Draw(im)
    for w,c in [(352,ivory),(344,red),(328,ivory),(128,blue),(9,ivory)]:
        dr.rectangle((2048-2*w,0,2047+2*w,15),c)
    im.save(path('band'))
    im=Image.new('RGB',(1024,600),red)
    letters(im,C['number'],(273,185,742,416),ivory,'impact',.29)
    im.save(path('end'))
    for side in 'LR':
        im=Image.new('RGB',(4096,4096),red)
        dr=ImageDraw.Draw(im)
        def xy(y,z):return (2048-y if side=='L' else 2048+y,4*(1060-z))
        def poly(pts,c):
            # Four horizontal subpixel samples per texel, in bounded tiles.
            points=[xy(*p) for p in pts]
            top=max(0,int(min(v for u,v in points))-2)
            bottom=min(4096,int(max(v for u,v in points))+3)
            for left in range(0,4096,1000):
                w=min(1000,4096-left)
                mask=Image.new('L',(4*(w+8),bottom-top))
                ImageDraw.Draw(mask).polygon([(4*(u-left+4),v-top) for u,v in points],255)
                mask=mask.resize((w+8,bottom-top),Image.Resampling.LANCZOS)
                im.paste(c,(left,top,left+w,bottom),mask.crop((4,0,w+4,bottom-top)))
        def label(t,a,b,c,d,*args):
            l,r=sorted([xy(a,0)[0],xy(b,0)[0]])
            letters(im,t,(l,4*(1060-d),r,4*(1060-c)),*args)
        # Outline the haunch, kick up the rear of the door panel.
        upper=[(1670,839),(1440,865),(1080,883),(512,901),(-465,901),(-840,915),
               (-1200,924),(-1450,918),(-1650,891),(-1880,843),(-1988,806)]
        lower=[(-1880,751),(-1610,770),(-1420,782),(-1240,784),(-1070,760),
               (-966,725),(-888,679),(-830,613),(-749,506),(-698,484),
               (-161,459),(-98,377),(-50,353),(423,353),(470,377),(724,726),
               (879,785),(1140,814),(1450,828)]
        poly(upper+lower,ivory)
        for line,sign in [(upper,1),(lower,-1)]:
            for offset,width in [(17,5)]:
                poly([(y,z+sign*offset) for y,z in line]+[(y,z+sign*(offset+width)) for y,z in line[::-1]],ivory)
        label(C['number'],415,-84,389,848,blue,'impact',.36,8)
        label(C['word'],-108,-645,624,732,blue,'ariblk',.42)
        for i in range(3):
            a=-138-i*47
            poly([(a,526),(a-32,526),(a-64,593),(a-32,593)],red)
        poly([(-285,526),(-317,593),(-642,593),(-626,562)],red)
        poly([(-309,514),(-613,550),(-603,530)],blue)
        im.save(path(side))

if opts.artwork:
    for k in C['files']:path(k).parent.mkdir(parents=True,exist_ok=True)
    artwork()
    sys.exit(0)

import bpy,bmesh
from mathutils import Vector
from math import sin,cos,pi
inputs=[Path(__file__),SETTINGS,ROOT/'car23.blend',ROOT/'lights_car23.py']
art_time=max(p.stat().st_mtime_ns for p in inputs[:2])
if any(not path(k).exists() or path(k).stat().st_mtime_ns<art_time for k in C['files']):
    subprocess.run(['python',str(Path(__file__).resolve()),'--artwork','--livery',look],check=True,cwd=ROOT)
render_time=max(p.stat().st_mtime_ns for p in inputs+[path(k) for k in C['files']])
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'car23.blend'))
scene=bpy.context.scene
objects=bpy.data.objects
def rgb(h):
    def linear(n):
        f=int(n,16)/255
        return f/12.92 if f<=.04045 else ((f+.055)/1.055)**2.4
    return tuple(linear(h[i:i+2]) for i in (1,3,5))+(1,)
def mat(name,h,rough=.35,metal=0,coat=0,tex=None,em=0,coat_rough=.15):
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgb(h)
    m.use_nodes=True
    tree=m.node_tree
    p=tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',rgb(h)),('Metallic',metal),('Roughness',rough),
                ('Coat Weight',coat),('Coat Roughness',coat_rough),('Emission Color',rgb(h)),('Emission Strength',em)]:
        p.inputs[k].default_value=v
    if tex:
        t=tree.nodes.new('ShaderNodeTexImage')
        t.location=(-470,280)
        t.image=bpy.data.images.load(str(path(tex)))
        t.image.pack()
        t.extension='EXTEND'
        t.interpolation='Linear'
        tree.links.new(t.outputs[0],p.inputs['Base Color'])
    return m
def paint(tex=None):
    label=tex or ('Scarlet' if look=='01' else 'Body')
    return mat(C['name']+' / '+label,C['body'],tex=tex,**C['paint'])
body=paint()
paints={k:paint(k) for k in ('L','R','band','end')} if C['layout']=='racing' else {}
black=mat('Satin black','#14161B',.34,.32)
shadow=mat('Light trap','#040507',.74)
rubber=mat('Track rubber','#1A1B20',.63)
chrome=mat('Bright nickel','#E2DEDA',.18,.94)
steel=mat('Stainless steel','#B5B4B1',.29,.87)
iron=mat('Gunmetal','#40424A',.31,.8)
blade=mat('Smoked chrome','#646672',.24,.91)
bronze=mat('Cast bronze',**C['wheel'])
bumper=mat('Bumper',**C['bumper'])
glass=mat('Smoked glazing','#080C15',.19,.06,.04)
glass.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.27
banner=mat('Screen print','#11131A',.29,.06,.2,'banner')
darkred=mat('Ruby backing','#530003',.32,.1)

def smooth(obj,angle=38):
    mesh=obj.data
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(angle))
    obj.show_wire=obj.show_all_edges=False
    obj.display_type='TEXTURED'

def newmesh(name,verts,faces,material,parent=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    if parent:
        o.parent=parent
        o.matrix_parent_inverse=parent.matrix_world.inverted()
    data.materials.append(material)
    smooth(o)
    return o

def grid(name,rows,parent,normal):
    w=len(rows[0])
    faces=[]
    verts=[v for r in rows for v in r]
    for i in range(len(rows)-1):
        for j in range(w-1):
            k=i*w+j
            face=[k,k+1,k+w+1,k+w]
            if (verts[k+1]-verts[k]).cross(verts[k+w]-verts[k]).dot(Vector(normal))<0:face.reverse()
            faces.append(face)
    return newmesh(name,verts,faces,glass,parent)

def components(mesh):
    # Index by topology so welding or reordering the input is harmless.
    adj=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices
        adj[a].append(b)
        adj[b].append(a)
    seen=set()
    for i in range(len(adj)):
        if i in seen:continue
        group=[i];seen.add(i)
        for j in group:
            for k in adj[j]:
                if k not in seen:seen.add(k);group.append(k)
        yield group


def trim_loop(seed):
    # Follow an edge loop on the closed rear seal, averaging each round section.
    def onward(p,q):
        return next(e.other_vert(q) for e in q.link_edges if e.other_vert(q)!=p and
                    not any(p in f.verts for f in e.link_faces))
    def cycle(p,q):
        path=[p]
        while q!=path[0]:
            path.append(q)
            p,q=q,onward(p,q)
        return path
    loops=[cycle(seed,e.other_vert(seed)) for e in seed.link_edges]
    long=max(loops,key=len)
    result=[]
    for i,p in enumerate(long):
        q=next(e.other_vert(p) for e in p.link_edges if e.other_vert(p) not in (long[i-1],long[(i+1)%len(long)]))
        ring=cycle(p,q)
        result.append(sum((v.co for v in ring),Vector())/len(ring))
    return result

def fit_windows():
    b=bmesh.new()
    ob=objects['Window_Trim']
    b.from_mesh(ob.data);b.transform(ob.matrix_world)
    seal=trim_loop(min(b.verts,key=lambda v:v.co.y))
    # A Coons patch keeps all four bowed edges on the rubber.
    corner=max(range(len(seal)),key=lambda i:seal[i].x+seal[i].y)
    if seal[(corner+15)%len(seal)].x>seal[corner-15].x:
        seal=seal[::-1];corner=len(seal)-1-corner
    seal=seal[corner:]+seal[:corner]
    w=36;h=len(seal)//2-w
    rows=[]
    for j in range(h+1):
        row=[]
        for i in range(w+1):
            t=j/h;u=i/w
            a=seal[i].lerp(seal[-h-i],t)
            l=seal[0].lerp(seal[-h],t)
            r=seal[w].lerp(seal[w+h],t)
            row.append(a+(seal[-j]-l).lerp(seal[w+j]-r,u))
        rows.append(row)
    grid('Glass_Rear',rows,objects['BODY'],(0,-.45,1))
    for side,s in [('L',-1),('R',1)]:
        first=min((v for v in b.verts if v.is_boundary and v.co.x*s>0),key=lambda v:v.co.x*s)
        loop=[first]
        while True:
            nxt=next((e.other_vert(loop[-1]) for e in loop[-1].link_edges if e.is_boundary and e.other_vert(loop[-1]) not in loop),None)
            if not nxt:break
            loop.append(nxt)
        # Cut the smooth window surface under the centreline of the sloped B post.
        def coord(v):return v.y+.125*(1.3-v.z)
        vs=[v.co.copy() for v in loop]
        coords=sorted(coord(v) for v in vs)
        cut=-.618
        for a,z,n,par in [(coords[0]+.00001,cut,'Glass_Quarter_','BODY'),(cut,coords[-1]-.00001,'Glass_Door_','Door_'+side)]:
            rows=[]
            steps=sorted(set([a,z]+[k for k in coords if a<k<z]+[a+(z-a)*j/30 for j in range(1,30)]))
            for k in steps:
                hits=[p.lerp(q,(k-coord(p))/(coord(q)-coord(p))) for p,q in zip(vs,vs[1:]+vs[:1]) if min(coord(p),coord(q))<=k<max(coord(p),coord(q))]
                if len(hits)<2:continue
                hits.sort(key=lambda v:v.z)
                rows.append([hits[0].lerp(hits[-1],j/10) for j in range(11)])
            grid(n+side,rows,objects[par],(s,0,0))
    b.free()
    # Opaque insert, inside the glass line and below the roof skin.
    verts=[]
    for y,w,z in [(.38,.505,.976),(.044,.438,1.237),(-.86,.43,1.237),(-1.53,.46,.97)]:
        verts.extend([(-w,y,.36),(w,y,.36),(w,y,z),(-w,y,z)])
    faces=[(0,3,2,1),(12,13,14,15)]
    for i in (0,4,8):
        for j in range(4):
            a=i+j;d=i+(j+1)%4
            faces.append((a,d,d+4,a+4))
    newmesh('Interior_Blocker',verts,faces,shadow,objects['INTERIOR'])

def screen_print(o):
    # Mesh distances from the two upper corners give a grid parameter
    # independent of curvature, scale and vertex ordering.
    mesh=o.data
    b=bmesh.new();b.from_mesh(mesh)
    a,r=sorted(sorted([v for v in b.verts if len(v.link_edges)==2],key=lambda v:v.co.z)[-2:],key=lambda v:v.co.x)
    def dist(seed):
        q=[seed];d={seed.index:0}
        for v in q:
            for e in v.link_edges:
                u=e.other_vert(v)
                if u.index not in d:d[u.index]=d[v.index]+1;q.append(u)
        return d
    d,e=dist(a),dist(r)
    width=d[r.index]
    t=[(d[i]+e[i]-width)/2 for i in range(len(mesh.vertices))]
    b.free()
    mesh.materials.append(glass);mesh.materials.append(banner)
    uv=mesh.uv_layers.new(name='Sun strip')
    for p in mesh.polygons:
        p.material_index=int(sum(t[i] for i in p.vertices)/len(p.vertices)<5)
    for i,l in enumerate(mesh.loops):
        k=l.vertex_index
        uv.data[i].uv=(.5-mesh.vertices[k].co.x/1.06,1.26-1.38*t[k]/5)
    o.name='Glass_Windscreen'

def assign(o):
    n=o.name
    mesh=o.data
    # The cowl grid runs back to front relative to the bonnet.
    if n=='Cowl' and mesh.polygons[0].normal.z<0:
        mesh.flip_normals()
        mesh.update()
    smooth(o,44)
    mesh.materials.clear()
    if n=='Windscreen':
        screen_print(o)
        return
    key=n.split('_')[0]
    s=n[-1]
    sign=-1 if s=='L' else 1
    tex=None
    default=black
    if key in ('Fender','Shoulder','Door') and n!='Shoulder_Deck':tex=s
    if n in ('Nose','Roof','Trunk','Rear_Deck','Shoulder_Deck','Hood','Cowl','Hood_Scoop','Scoop_Ramp','Belt','Tail_Panel','Rear_Bumper','Air_Dam','Spoiler'):tex='band'
    if n=='Splitter':
        mesh.materials.append(black)
        return
    if key=='Endplate':tex='end'
    if key=='Mirror':default=body
    if n in ('Hood_Seam','Trunk_Seam') or key=='Door' and n.startswith('Door_Trim_'):
        default=shadow
    if n.startswith('Side_Scoop'):tex=s
    if key in ('Rivets','Disc','Pipe') or n.startswith('Side_Exhaust') or n in ('Hood_Pins','Splitter_Stays','Fuel_Cap'):default=steel
    if key=='Rim':default=bronze
    if key=='Caliper':default=body
    if key=='Tyre':default=rubber
    if key in ('Lugs','Hub'):default=iron
    if n=='Front_Bumper' or (n=='Rear_Bumper' and C['rear_bumper']=='bumper'):
        default=bumper
        tex=None
    if tex and C['layout']=='plain':
        default=body
        tex=None
    if tex:
        default=paints[tex]
        uv=mesh.uv_layers.new(name='Factory projection')
        points=[]
        for v in mesh.vertices:
            x,y,z=o.matrix_world@v.co
            if tex=='band':pt=(.5+x/2.048,.5+y/5)
            elif tex=='end':pt=(.5+sign*(y+2.16)/.40,.5+(z-1.258)/.234)
            else:pt=(.5+sign*y/4.096,(z-.036)/1.024)
            points.append(pt)
        for i,l in enumerate(mesh.loops):uv.data[i].uv=points[l.vertex_index]
    mesh.materials.append(default)
    if n=='Hood_Scoop' or key in ('Mirror','Endplate'):
        parts={}
        for group in components(mesh):
            for k in group:parts[k]=len(group)
        largest=max(parts.values())
    if key=='Rim':
        outer=max(abs((o.matrix_world@v.co).x) for v in mesh.vertices)
    if not (key in ('Rim','Taillight','Mirror','Endplate') or n in ('Hood_Scoop','Nose') or n.startswith(('Door_Trim','Side_Scoop'))):return
    for p in mesh.polygons:
        pt=o.matrix_world@p.center
        x,y,z=pt
        m=default
        if n=='Nose' and .506<z<.735 and y<2.105-.08*(x/.83)**2 and abs(x)<.806:m=black
        if n=='Hood_Scoop' and (parts[p.vertices[0]]!=largest or (y>1.31 and y<1.389 and abs(x)<.168 and z<1.08)):m=black
        if key=='Endplate' and x*sign<.826:m=body
        if key=='Endplate' and parts[p.vertices[0]]!=largest:m=steel
        if key=='Mirror':
            if parts[p.vertices[0]]!=largest:m=black
            elif p.normal.y<-.74 and y<.23:m=chrome
        if key=='Rim' and abs(x)>outer-.005:m=chrome
        if n.startswith('Door_Trim'):
            if -.67<y<-.47 and z>.819:m=blade
            elif z<.755 or abs(x)<.77:m=shadow
        if n.startswith('Side_Scoop') and abs(x)<.774:m=black
        if key=='Taillight':
            dx=abs(abs(x)-(.491+.101*(int(n[-1])-1)))
            dz=abs(z-.713)
            if dx<.0331 and dz<.0925 and math.hypot(max(dx-.013,0),max(dz-.072,0))<.0215:
                m=darkred
        if m!=default:
            idx=mesh.materials.find(m.name)
            if idx<0:idx=len(mesh.materials);mesh.materials.append(m)
            p.material_index=idx

for o in list(scene.objects):
    if o.type=='MESH':assign(o)

def fair_reflections(side):
    # Smooth along the long edges of the shoulder and upper flank only.
    # Keep the section curvature, the arch returns and the shut lines.
    import numpy as np
    shared={}
    for name in ('Shoulder_'+side,'Door_'+side,'Fender_F'+side,'Fender_R'+side,'Shoulder_Deck'):
        o=objects[name]
        m=o.data
        p=np.array([o.matrix_world@v.co for v in m.vertices])
        x,y,z=p.T
        normals=np.array([c.vector[:] for c in m.corner_normals])
        ids=np.array([l.vertex_index for l in m.loops])
        field=np.zeros_like(p)
        np.add.at(field,ids,normals)
        def unit(v):
            return v/np.maximum(1e-9,np.linalg.norm(v,axis=1,keepdims=True))
        field=unit(field)
        def fade(a):
            t=np.clip(a,0,1)
            return t*t*(3-2*t)
        w=fade((y+.27)/.32)*fade((1.36-y)/.34)+fade((-y-.35)/.30)*fade((1.72+y)/.36)
        w*=fade((z-.79)/.125)*fade((abs(x)-.609)/.076)
        if name=='Shoulder_Deck':
            w*=x<0 if side=='L' else x>0
        i,j=np.array([e.vertices[:] for e in m.edges]).T
        delta=abs(p[i]-p[j])
        ok=(delta[:,1]>1.8*np.hypot(delta[:,0],delta[:,2])) & ((field[i]*field[j]).sum(axis=1)>.966)
        a,b=i[ok],j[ok]
        src,dst=np.r_[a,b],np.r_[b,a]
        # Linear interpolation at each irregularly spaced station avoids
        # pulling the highlight towards the denser end of the rail.
        weight=1/np.maximum(abs(y[src]-y[dst]),.004)
        total=np.bincount(src,weight,minlength=len(p))
        two=np.bincount(src,minlength=len(p))==2
        reg=field.copy()
        for _ in range(9):
            avg=np.zeros_like(p)
            np.add.at(avg,src,reg[dst]*weight[:,None])
            reg[two]=.5*(reg[two]+avg[two]/total[two,None])
        target=unit(field+(unit(reg)-field)*w[:,None])
        for k in np.flatnonzero(w>0):
            key=tuple(p[k].round(6))
            if name.startswith('Shoulder_') and name!='Shoulder_Deck':
                shared[key]=target[k]
            elif key in shared and shared[key]@field[k]>.97:
                target[k]=shared[key]
        use=(w[ids]>0)&((normals*field[ids]).sum(axis=1)>.9999)
        normals[use]=target[ids[use]]
        m.normals_split_custom_set(normals.tolist())

for side in 'LR':fair_reflections(side)
fit_windows()



# Studio, kept separate from the vehicle hierarchy.
carpts=[o.matrix_world@v.co for o in scene.objects if o.type=='MESH' for v in o.data.vertices]
studio=bpy.data.collections.new('Studio')
scene.collection.children.link(studio)
def box(name,xyz,size,m,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
    o=bpy.context.object;o.name=name
    for col in list(o.users_collection):col.objects.unlink(o)
    studio.objects.link(o)
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Radius','BEVEL');mod.width=bevel;mod.segments=3
    return o
ground=mat('Honed basalt','#252830',.235,.32)
tree=ground.node_tree
p=tree.nodes.get('Principled BSDF')
noise=tree.nodes.new('ShaderNodeTexNoise');noise.location=(-740,0)
coord=tree.nodes.new('ShaderNodeTexCoord');coord.location=(-980,0)
tree.links.new(coord.outputs['Object'],noise.inputs['Vector'])
noise.inputs['Scale'].default_value=6
noise.inputs['Detail'].default_value=4
bump=tree.nodes.new('ShaderNodeBump');bump.location=(-260,-180)
bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.009
tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
tree.links.new(bump.outputs[0],p.inputs['Normal'])
rng=tree.nodes.new('ShaderNodeMapRange');rng.location=(-420,180)
rng.inputs['To Min'].default_value=.12;rng.inputs['To Max'].default_value=.36
tree.links.new(noise.outputs['Fac'],rng.inputs[0]);tree.links.new(rng.outputs[0],p.inputs['Roughness'])
box('Studio floor',(0,0,-.051),(36,36,.1),ground)
wall=mat('Graphite walls','#434B5B',.52,.18)
rail=mat('Powder coated steel','#161922',.38,.44)
bar=mat('Wall lamps','#BACEE4',.25,em=3)
for s in (-1,1):
    for flip in (True,False):
        def pos(x,y,z):return (y,x,z) if flip else (x,y,z)
        box('Wall',pos(s*14,0,3),pos(.15,28,6),wall)
        for i in range(-6,7):
            box('Post',pos(s*13.82,i*2.2,3),pos(.26,.115,6),rail,.014)
            if abs(i)%4==2:
                box('Guide light',pos(s*13.67,i*2.2,1.7),pos(.036,.044,1.45),bar,.009)
        for z in (.21,2.72,3.01):
            box('Wall trim',pos(s*13.85,0,z),pos(.13,28,.067),rail)
world=bpy.data.worlds.new('Twilight')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.20,.26,1)
scene.world=world
def area(name,xyz,power,w,h,color,target=(0,0,.65),along_y=True):
    d=bpy.data.lights.new(name,'AREA')
    o=bpy.data.objects.new(name,d);studio.objects.link(o)
    o.location=xyz
    direction=Vector(target)-o.location
    o.rotation_euler=direction.to_track_quat('-Z','Y' if along_y else 'X').to_euler()
    d.shape='RECTANGLE';d.size=w;d.size_y=h
    d.energy=power;d.color=color
    if name in ('Vertical fill','Rim'):o.visible_glossy=False
    return o
tyres=bpy.data.collections.new('Tyre light receivers')
for o in scene.objects:
    if o.name.startswith('Tyre_'):tyres.objects.link(o)
for s in [-1,1]:
    for end in [-1,1]:
        fill=area('Low satin strip',(s*2.05,end*2.55,.51),95,.86,.34,(.87,.92,1),(s*.82,end*1.31,.32))
        fill.light_linking.receiver_collection=tyres
    area('Shoulder strip',(s*3.25,0,3.5),390,5.8,.52,(1,.95,.91))
    area('Vertical fill',(s*4.9,.15,1.55),125,4.2,1.75,(.79,.88,1))
    area('Cross strip',(0,s*4.6,2.9),310,3.8,.68,(1,.92,.85))
    area('Rim',(s*2.6,-3.7,2.45),165,.36,2.2,(.74,.84,1))
area('Ceiling',(0,0,5.6),420,2.9,4.9,(.95,.97,1))
sys.path.insert(0,str(ROOT))
import lights_car23 as lights
details=lights.install(scene,OUT,mat,chrome,blade,rubber,components)
if look=='chocolate_plain':
    details['bonnet']=(Vector((-.18,1.51,.96)),Vector((-1.61,2.32,1.59)))

def tyre_lettering():
    import bmesh
    import numpy as np
    from math import sin,cos,pi
    white=mat('Tyre_Letters','#FFFFFF',.68)
    font=bpy.data.fonts.load('C:/Windows/Fonts/ariblk.ttf',check_existing=True)
    curve=bpy.data.curves.new('Sidewall type','FONT')
    curve.font=font
    curve.body='TURBOBREAK'
    curve.space_character=1.11
    curve.resolution_u=12
    curve.extrude=.01
    source=bpy.data.objects.new('Sidewall pattern',curve)
    scene.collection.objects.link(source)
    bpy.context.view_layer.update()
    bm=bmesh.new()
    bm.from_mesh(source.to_mesh())
    source.to_mesh_clear()
    bpy.data.objects.remove(source,do_unlink=True)
    bpy.data.curves.remove(curve)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    # Lay out the entire word in mm, then cut across the strokes before
    # bending them so even the long straight edges follow the circle.
    mid=301.5
    span=mid*pi*110/180
    coords=np.array([v.co[:] for v in bm.verts])
    lo,hi=coords.min(0),coords.max(0)
    for v in bm.verts:
        x,y,z=(np.array(v.co[:])-lo)/(hi-lo)-.5
        v.co=(x*span+y*45*.24,mid+y*45,z*1.2+.4)
    for cut in range(-292,293,5):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                               plane_co=(cut,0,0),plane_no=(1,0,0),dist=.00001)
    bm.verts.index_update()
    pattern=[v.co[:] for v in bm.verts]
    faces=[tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    for side,sign in [('L',-1),('R',1)]:
        for axle in 'FR':
            tyre=bpy.data.objects['Tyre_'+axle+side]
            wheel=tyre.parent
            wall=max(sign*v.co.x for v in tyre.data.vertices)
            vertices=[]
            polygons=[]
            for angle in (0,pi):
                base=len(vertices)
                for x,r,h in pattern:
                    a=angle+x/mid
                    vertices.append((sign*(wall+h*.001),sign*r*.001*sin(a),r*.001*cos(a)))
                polygons.extend(tuple(base+i for i in face) for face in faces)
            mesh=bpy.data.meshes.new('Sidewall_'+axle+side)
            mesh.from_pydata(vertices,[],polygons)
            mesh.update()
            mesh.materials.append(white)
            obj=bpy.data.objects.new(mesh.name,mesh)
            scene.collection.objects.link(obj)
            obj.parent=wheel
            if axle=='F':
                details['tyre_text' if sign<0 else 'tyre_text_right']=(
                    wheel.matrix_world.translation.copy(),Vector((sign*3.03,0,0)))
    bpy.context.view_layer.update()

tyre_lettering()
cam=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Studio lens'))
studio.objects.link(cam);scene.camera=cam
camera=cam.data
camera.clip_end=100
views={'front34':(-.70,1,.233),'rear34':(.84,-1,.263),'left':(-1,0,.067),'right':(1,0,.067),
       'front':(0,1,.092),'rear':(0,-1,.092),'top':(0,0,1)}
def compose(name):
    if name in details:
        center,offset=details[name]
        camera.type='PERSP'
        camera.lens=65
        camera.shift_x=camera.shift_y=0
        cam.location=center+offset
        cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
        lights.face_camera(cam,False)
        bpy.context.view_layer.update()
        return
    direction=Vector(views[name]).normalized()
    perspective=name.endswith('34')
    camera.type='PERSP' if perspective else 'ORTHO'
    camera.lens=56
    rot=(-direction).to_track_quat('-Z','Y')
    if name=='top':
        from mathutils import Quaternion
        rot=Quaternion((0,0,1),-pi/2)
    cam.rotation_euler=rot.to_euler()
    center=Vector((0,0,.712))
    right=rot@Vector((1,0,0));up=rot@Vector((0,1,0))
    pts=[((v-center).dot(right),(v-center).dot(up),(v-center).dot(direction)) for v in carpts]
    margin=.827 if perspective else .87
    if perspective:
        dist=8
        for _ in range(5):
            xx=[x/(dist-z) for x,y,z in pts];yy=[y/(dist-z) for x,y,z in pts]
            width=max(max(xx)-min(xx),(max(yy)-min(yy))*16/9)
            dist*=width*camera.lens/36/margin
        camera.shift_x=(min(xx)+max(xx))*.5*camera.lens/36
        camera.shift_y=(min(yy)+max(yy))*.5*camera.lens/36-.021
    else:
        dist=12.96
        xx,yy,zz=zip(*pts)
        camera.ortho_scale=max(max(xx)-min(xx),(max(yy)-min(yy))*16/9)/margin
        camera.shift_x=camera.shift_y=0
        center+=right*((max(xx)+min(xx))*.5)+up*((max(yy)+min(yy))*.5)
    cam.location=center+direction*dist
    lights.face_camera(cam,not perspective)
    bpy.context.view_layer.update()

scene.render.engine='CYCLES'
cy=scene.cycles
cy.device='CPU';cy.samples=32;cy.use_denoising=True;cy.use_adaptive_sampling=True
# Albedo from glossy paths at the vents reintroduced sample noise into
# otherwise clean reflections. Keep fine graphics through primary samples.
cy.denoising_input_passes='RGB'
cy.time_limit=0
cy.adaptive_threshold=.045;cy.adaptive_min_samples=16
cy.caustics_reflective=False
cy.caustics_refractive=False
cy.max_bounces=3;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.sample_clamp_indirect=4
cy.transparent_max_bounces=24
r=scene.render
r.threads_mode='FIXED';r.threads=max(1,(os.cpu_count() or 2)-1)
r.resolution_x=1600;r.resolution_y=900;r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-1.22
args=opts.views_pos+[k.strip() for k in opts.views.split(',') if k.strip()]
draft='draft' in args
jobs=[k for k in args if k in views or k in details]
if set(args)-{'draft',*jobs}:raise ValueError('Unknown view '+str(args))
if not jobs:jobs=['front34','front','rear34','rear','left',*details]
compose('front34')
r.filepath=str(OUT/(prefix+'front34.png'))
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=objects['Door_L']
bpy.context.preferences.filepaths.save_version=0
if look=='01':bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'car23_painted.blend'))
if draft:
    cy.samples=6;r.resolution_percentage=65
for name in jobs:
    compose(name)
    output=OUT/(prefix+('draft_' if draft else '')+name+'.png')
    if output.exists() and output.stat().st_mtime_ns>=render_time:
        print('Skipping',output.name,flush=True)
        continue
    r.filepath=str(output)
    print('Rendering',name,flush=True)
    bpy.ops.render.render(write_still=True)




