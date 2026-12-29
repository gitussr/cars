"""Part X. Additive cockpit hardware. Dimensions in mm, X right, Y forward, Z up."""
import ast
import os
from pathlib import Path
from math import sin, cos, pi, radians
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

I = np.eye(3)
FRONT = np.array(((1,0,0),(0,0,-1),(0,1,0)))
SIDE = np.array(((0,0,1),(1,0,0),(0,1,0)))
ROOT = Path(__file__).resolve().parent


def primitives():
    # Reuse just the original quad primitives and type outlines. Importing the
    # builder as a module would replace the scene and run its build pipeline.
    src = ROOT/'build_interior.py'
    tree = ast.parse(src.read_text(encoding='utf-8-sig'))
    tree.body = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))
                 and n.name in ('Mesh','turn','tilt','lettering')]
    font = bpy.data.fonts.load(str(Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'), check_existing=True)
    namespace = dict(globals(), identity=I, glyphs={}, scene=bpy.context.scene, bold=font, heavy=font)
    exec(compile(tree,str(src),'exec'),namespace)
    return (namespace[k] for k in ('Mesh','turn','tilt','lettering'))


def unit(a):
    return a/np.linalg.norm(a)


def frame(d):
    z = unit(np.array(d,float))
    x = unit(np.cross([0,1,0] if abs(z[1])<.9 else [1,0,0],z))
    return np.column_stack((x,np.cross(z,x),z))


def pipe(g,path,r,n=12):
    path = np.asarray(path,float)
    t = np.arange(n)*2*pi/n
    x = frame(path[1]-path[0])[:,0]
    rows = []
    for p,d in zip(path,np.gradient(path,axis=0)):
        z = unit(d)
        y = unit(np.cross(z,x))
        x = np.cross(y,z)
        rows.append(p+r*(np.outer(np.cos(t),x)+np.outer(np.sin(t),y)))
    g.loft(rows,n//4)


def add_details():
    scene = bpy.context.scene
    parent = bpy.data.objects['INTERIOR']
    if any(o.name.startswith('X23 | ') for o in scene.objects):
        return
    Mesh,turn,tilt,letters = primitives()
    collection = bpy.data.collections.new('X23  |  Cockpit fittings')
    scene.collection.children.link(collection)
    groups = {}
    def piece(title,mat,at=(0,0,0),basis=I,door=None):
        key = title,mat,door
        if key not in groups:
            groups[key] = Mesh('X23 | '+title+' | '+mat)
        g = groups[key]
        g.place(at,basis)
        return g

    def bolt(title,p,basis=I,r=4,door=None):
        g = piece(title,'metal',p,basis,door)
        g.disc(0,0,r,-1,2.4,16)
        g = piece(title,'dial',p,basis,door)
        g.disc(0,0,r*.47,1.32,.18,8,.04)

    # C09 already supplies the valve casting, handles, hose and cradle.
    A = np.array((452,296,173))
    head = '01  Valve and safety pin'
    g = piece(head,'chrome',A)
    for z,r,h in [(328,19,6),(336,14,4),(351,15,7)]:
        g.disc(0,0,r,z,h,24)
    g = piece(head,'metal',A+[-9,0,357],FRONT)
    g.disc(0,0,6,-12,24)
    g.ring(-13,-12,10,1.8,11,2,28)
    g = piece(head,'red',A)
    g.box(44,0,50,19,359,9,4,1.4)
    dial = '01  Manometer'
    g = piece(dial,'chrome',A+[0,-23,345],FRONT)
    g.ring(0,0,15.5,2.8,-3,9)
    g = piece(dial,'cream',A+[0,-23,345],FRONT)
    g.disc(0,0,13,2,2,36)
    for angle in range(-120,121,15):
        g = piece(dial,'red' if abs(angle)>75 else 'dial',A+[0,-23,345],FRONT@turn(angle))
        g.box(0,10,.75,3,4,.35,.28,.06)
    g = piece(dial,'needle',A+[0,-23,345],FRONT@turn(-23))
    g.box(0,3,1.2,12,4.3,.5,.5)
    g.disc(0,0,1.8,4,.95)
    g = piece(dial,'dial',A+[0,-23,345],FRONT)
    letters(g,'BAR',0,-6,4,7,2,.25)

    nozzle = '01  Discharge nozzle and clip'
    g = piece(nozzle,'rubber',(349,281,313),frame((3,-6,-127)))
    g.lathe(0,0,[(8,-9),(10,-7),(10,7),(9,9),(11,48),(14,66),(14,73),(11,73),(8,55),(6,5)],28,True)
    g = piece(nozzle,'metal',(349,281,313),frame((3,-6,-127)))
    for h in (-8,1,69):
        g.ring(0,0,15 if h==69 else 11.5,2,h,4,28)
    g = piece(nozzle,'steel',A)
    for z,x,y,r in [(247,-105,-10,9),(104,-102,-17,13)]:
        g.ring(x,y,r,2,z-6,12,32)
        g.box((x+r-52)/2,y,abs(x+r+52)+10,13,z-5,10,3)
        g.box(-54,y,9,21,z-9,18,3)
    for x in [416,426]:
        piece(nozzle,'chrome',(x,296,516),SIDE).disc(0,0,10,0,7,12)
    latch = '01  Over-centre catches'
    for h in (55,248):
        g = piece(latch,'chrome',A+[0,-62,h],FRONT)
        g.trim(0,0,36,21,5,0,5,3)
        g.box(2,0,20,10,2,5,2)
        bolt(latch,A+[-6,-69,h],FRONT,3)
        for angle in (-38,38):
            B = turn(angle)@FRONT
            bolt(latch,A+B@[0,h,57.5],B,3.7)

    label = '01  Bottle identification'
    # Wrap every vertex to the cylinder, including the outlined lettering.
    for mat in ('cream','dial','red'):
        g = piece(label,mat)
        if mat=='cream':
            g.box(0,0,87,119,53.3,1.2,4,.25,32,4,6)
        elif mat=='red':
            g.box(0,42,78,24,54.4,.38,1,.1,32,2)
            for z in (-47,22): g.box(0,z,74,2,54.4,.38,.8,.1,30,1)
        else:
            for txt,z,w,h in [('FIRE',42,49,15),('SUPPRESSION',12,69,10),('2.0 KG',-9,47,13),
                              ('PULL PIN',-27,46,6),('PRESS LEVER',-37,58,5)]:
                letters(g,txt,0,z,54.35,w,h,.65)
        u,v,d = np.array(g.v).T
        g.v = (A+np.column_stack((d*np.sin(u/54-.36),-d*np.cos(u/54-.36),v+152))).tolist()

    # The raised rim makes a real open pocket without cutting the tunnel.
    tray = '02  Coin tray'
    T = np.array((82,-269,394))
    B = tilt(8)
    g = piece(tray,'panel',T,B)
    g.trim(0,0,102,72,11,-7,23,6)
    g.box(0,0,95,66,-4,7,9)
    piece(tray,'steel',T,B).trim(0,0,101,71,11,15,2,3)
    g = piece(tray,'rubber',T,B)
    g.box(0,0,89,59,2,2,6)
    for i in range(-5,6): g.box(7*i,0,2,49,3.6,1.4,.9,.3)
    trim = '02  Tunnel piping'
    for s in (-1,1):
        line = [(x+s*(w-17),y,h-.5) for y,x,w,h in
                [(-330,72,35,383),(-300,72,35,390),
                 (-248,85,66,397),(-169,92,98,403),(-83,101,114,409),(22,106,121,420)]]
        pipe(piece(trim,'steel'),line,1.9)
        for x,y,h in line[1:-1]:
            bolt(trim,[x+6*s,y,h-1],tilt(5),4.4)
        for y in (-54,0,54):
            bolt(trim,[96,-152,404]+tilt(4)@[s*64,y,8],tilt(4),3.3)

    # Crown insert pitched towards the driver's eye, sunk into the ball.
    sh = '02  Selector inlay'
    B = turn(-20)@tilt(33)
    K = np.array([96,-152,431])+tilt(6)@[0,0,158]
    g = piece(sh,'steel',K,B)
    g.disc(0,0,17.5,26,7.3,48)
    piece(sh,'chrome',K,B).ring(0,0,17.7,1.4,30,3.9)
    g = piece(sh,'cream',K,B)
    for x,a,b in [(-9,'1','2'),(0,'3','4'),(9,'5','R')]:
        g.box(x,0,1,10,33.15,.33,.42,.08)
        letters(g,a,x,8.1,33.15,3.7,4.7,.33)
        letters(g,b,x,-8.1,33.15,4,4.7,.33)
    g.box(0,0,18,1,33.15,.32,.4,.08)
    brake = '02  Parking brake grip'
    H = [91,-405,365]
    B = tilt(-61)
    g = piece(brake,'rubber',H,B)
    for z in range(126,198,7): g.ring(0,0,15.5,2,z,4,32)
    g = piece(brake,'chrome',H,B)
    g.disc(0,0,7,213,14,32,1.6)
    g.ring(0,0,10,3,210,3)
    pipe(piece(brake,'strap'),[(102,-409,371),(114,-424,368),(116,-449,367),
                                (109,-474,361),(96,-494,351)],4)
    piece(brake,'metal',(111,-421,369),frame([5,-11,-2])).disc(0,0,6,-5,10)
    # Fascia coordinates match the local backplate, with depth into the cabin.
    D = np.array(next(o for o in scene.objects if o.name.startswith('D01 ')).location)*1000
    vent = '03  Air register'
    g = piece(vent,'metal',D,FRONT)
    g.trim(322,861,305,96,14,12,2.5,3,20,6)
    for x in (253,391):
        for z in (844,878):
            g.box(x,z,128,1.6,13.6,2,.7)
        g.box(x,861,32,5,18,2,2)
        for k in range(-3,4):
            piece(vent,'steel',D,FRONT).box(x+k*4,861,1.6,4,19.8,1,.7)
    lower = np.array([140,39,512])
    L = FRONT@tilt(-11)
    g = piece(vent,'metal',lower,L)
    g.trim(0,20,193,95,11,5,2,3)
    g.box(0,15,35,6,8,5,2)
    for i in range(-3,4):
        piece(vent,'steel',lower,L).box(i*4,15,1.4,5,12.8,.8,.6)
    rpm = '03  Tachometer'
    centre = D+FRONT@[-314,799,0]
    for i in range(50):
        B = FRONT@turn(130-5.2*(i+.5))
        piece(rpm,'white' if i<40 else 'needle',centre,B).box(0,79.6,.56,2.7,3.95,.74,.25,.07)
    g = piece(rpm,'needle',centre,FRONT)
    g.loft([[(r*sin(t),r*cos(t),d) for r,d in [(81.1,3.9),(83.1,3.9),(83.1,5.12),(81.1,5.12)]]
            for t in np.linspace(radians(77),radians(131),55)],1)
    for i in range(40,51):
        piece(rpm,'needle',centre,FRONT@turn(130-5.2*i)).box(0,78.5,1.35,5,4.6,.45,.4,.1)
    plaque = '03  Chassis plate'
    P = D+FRONT@[597,862,67]
    B = FRONT@tilt(-3)
    piece(plaque,'metal',P,B).box(0,0,102,26,-5,7,4,1)
    piece(plaque,'steel',P,B).box(0,0,98,22,1.7,.65,3,.25)
    letters(piece(plaque,'cream',P,B),'TURBOBREAK 23',0,0,2.24,77,8,.32,.14)
    for s in (-1,1): bolt(plaque,P+B@[s*44,0,2],B,2.5)
    # Trace a piping return across the crown using the actual upholstery.
    pad = next(o for o in scene.objects if o.name.startswith('D01 '))
    seam = []
    for x in range(-629,648,8):
        hit,pos,normal,_ = pad.ray_cast((x*.001,.074,.999),(0,0,-1))
        if hit: seam.append(D+np.array(pos)*1000)
    if len(seam)>1: pipe(piece('03  Hood seam','leather'),seam,1.65)

    cables = '04  Bulkhead looms'
    for j in range(3):
        z = 454+10*j
        pipe(piece(cables,'rubber'),[(-610,482,360),(-610,469,z-33),(-592,467,z-8),
             (-559,467,z),(-442,467,z),(-210,467,z),(-80,467,z),
             (-44,467,z+8),(-25,467,z+35),(-25,479,540)],4.8)
    for x in (-560,-440,-290,-140,-72):
        piece(cables,'steel',(x,480,464),FRONT).box(0,0,14,55,-2,22,4)
        for z in (443,485): bolt(cables,(x,458,z),FRONT,3.7)
    fuses = '04  Fuses'
    F = np.array([-552,480,355])
    piece(fuses,'panel',F,FRONT).box(0,0,121,96,-4,39,8,3)
    piece(fuses,'steel',F,FRONT).trim(0,0,114,89,7,38,4,3)
    letters(piece(fuses,'cream',F,FRONT),'FUSES',0,28,38.7,49,9,.7)
    for j in range(2):
        for i in range(-2,3):
            piece(fuses,'red' if (j+i)%4==0 else 'metal',F,FRONT).box(i*19,4-j*22,12,16,38,6,2)
    box = '04  Pedal return assembly'
    piece(box,'steel',(0,480,0),FRONT).box(-240,558,504,85,-2,9,7)
    for i,x in enumerate((-386,-238,-96)):
        g = piece(box,'steel')
        g.box(x+43,391,11,149,557,32,4)
        # Coiled around the carrier with two hooked ends.
        pts = [(x+21,313,495),(x+21,313,553)]
        pts.extend((x+21+t*.52,337-21*cos(t),573+21*sin(t)) for t in np.linspace(0,10*pi,121))
        pts.extend([(x+37,316,592),(x+37,338,593),(x+37,355,578)])
        pipe(piece(box,'metal'),pts,1.38,8)
        B = FRONT@tilt(-16)
        g = piece('04  Pedal grip strips','rubber',(x,211,311),B)
        for j in ([-52,-26,0,26,52] if i==2 else [-39,-13,13,39]):
            g.box(0,j,40 if i==2 else 62,6,9.6,2.7,2.7,.8)
    for x in (-264,408):
        for s in (-1,1):
            for y in (-140,-40,60,160,260):
                bolt('04  Heel plate fixings',[x+183*s,y,170],I,4.2)

    for s,key in [(-1,'L'),(1,'R')]:
        door = bpy.data.objects['Door_'+key]
        # Positive local depth points into the cabin on both doors.
        M = np.array(((0,0,-s),(1,0,0),(0,1,0)))
        def panel(name,mat):
            return piece('05  '+key+' '+name,mat,(0,0,0),M,door)
        def screw(y,z,d,r):
            bolt('05  '+key+' fixings',M@[y,z,d],M,r,door)
        g = panel('Scuff plate','metal')
        g.box(-73,451,899,68,-720,4,9,1.2,28,3)
        for z in (437,451,465):
            panel('Scuff plate','steel').box(-73,z,855,3,-716.3,1,.9)
        for i in range(-5,6):
            screw(-73+i*86,426,-716,4)
            if i%2: screw(-73+i*86,476,-716,3.6)
        g = panel('Latch lever','metal')
        g.box(166,768,143,16,-678,6,7,2)
        g.box(109,774,28,25,-686,12,6,2)
        for y,z,d in [(246,782,-677),(106,775,-674),(73,809,-707),(264,809,-707)]:
            screw(y,z,d,4.8)
        # Seen from inside, the right-hand badge reads rearward.
        g = panel('Embossed monogram','cream')
        g.place(M@[-212,778,-719.4],M@np.diag([-s,1,1]))
        letters(g,'TB',0,0,0,100,51,1.6,.2)
        g = panel('Pull stitching','thread')
        path = np.array([(701,646),(689,635),(675,615),(665,594),(660,573),
                         (659,547),(662,529),(668,521),(675,523),(682,531),(689,544),(701,557)])
        dx,dz = np.gradient(path,axis=0).T
        edge = path+3*np.column_stack((dz,-dx))/np.hypot(dx,dz)[:,None]
        for a,b in zip(edge,edge[1:]):
            n = max(1,round(np.linalg.norm(b-a)/6))
            for j in range(n):
                for y in (-12,12):
                    pipe(g,[(y,z,-x) for x,z in (a+(b-a)*t/n for t in [j+.06,j+.9])],.68,8)

    cage = '06  Roll cage joints'
    for s in (-1,1):
        for z in (372,608):
            C = np.array([668*s,429,z])
            # Saddle-shaped fillet follows the intersection of the tubes.
            for j in range(3):
                pts = []
                for t in np.linspace(0,2*pi,65):
                    x = 19*cos(t)
                    v = 19*sin(t)
                    pts.append(C+[x,-abs(v)-1.4*j,v/cos(radians(18.4 if z==608 else 0))
                                   -(abs(v)+1.4*j)*(.333 if z==608 else 0)])
                pipe(piece(cage,'cream'),pts,1.6,8)
        for p,q,f in [((668,429,372),(668,-575,372),.72),
                      ((668,429,608),(668,-64,444),.28),((668,429,608),(668,-64,444),.82),
                      ((668,-145,444),(668,-863,702),.29),((668,-145,444),(668,-863,702),.88),
                      ((547,287,1060),(504,157,1236),.55)]:
            c = (np.array(p)*(1-f)+np.array(q)*f)*[s,1,1]
            B = frame([-s,0,0])
            g = piece(cage,'steel',c,B)
            g.disc(0,0,7,21,4)
            bolt(cage,c+B@[0,0,25],B,5.1)
    padname = '06  Driver roof padding'
    C = np.array([-486,-336,1269])
    g = piece(padname,'rubber',C,FRONT)
    g.ring(0,0,29,10.3,-239,478)
    for d in (-232,219):
        piece(padname,'strap',C,FRONT).ring(0,0,30,2,d,13)
    for t in (-.65,-.82):
        g = piece(padname,'thread',C,FRONT)
        for d in range(-217,215,7): g.disc(29*cos(t),29*sin(t),.72,d,5,8)

    bpy.context.view_layer.update()
    for (title,mat,door),g in groups.items():
        mesh = bpy.data.meshes.new(g.name)
        mesh.from_pydata((np.array(g.v)*.001).tolist(),[],g.q)
        mesh.update()
        assert not mesh.validate() and all(f.loop_total==4 for f in mesh.polygons),title
        bm = bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges),title
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        for f in mesh.polygons: f.use_smooth=True
        mesh.set_sharp_from_angle(angle=radians(36))
        obj = bpy.data.objects.new(g.name,mesh)
        collection.objects.link(obj)
        obj.parent = door or parent
        if door: obj.matrix_parent_inverse = door.matrix_world.inverted() @ parent.matrix_world
        mesh.materials.append(bpy.data.materials['23 trim | '+mat])
    bpy.context.view_layer.update()
    print('Part X:',len(groups),'quad objects',flush=True)
    check_fit(collection)


def check_fit(collection):
    """Test new fittings against moving assemblies, including the door arc."""
    cache = {}
    def bounds(o,M):
        v = np.array([M @ Vector(p) for p in o.bound_box])
        return v.min(axis=0),v.max(axis=0)

    def tree(o,M):
        if o not in cache:
            cache[o] = BVHTree.FromPolygons([M @ p.co for p in o.data.vertices],
                                            [f.vertices[:] for f in o.data.polygons])
        return cache[o]

    def check(moving,fixed,angles):
        targets = [(o,*bounds(o,o.matrix_world)) for o in fixed]
        hits = set()
        for a in angles:
            for obj in moving:
                M = obj.matrix_world
                if a:
                    p = obj.parent.matrix_world.translation
                    M = Matrix.Translation(p) @ Matrix.Rotation(radians(a),4,'Z') @ Matrix.Translation(-p) @ M
                lo,hi = bounds(obj,M)
                for other,l,h in targets:
                    if (obj,other) in hits or (lo>h).any() or (l>hi).any(): continue
                    if tree(obj,M).overlap(tree(other,other.matrix_world)):
                        hits.add((obj,other))
                        print('X FIT',a,obj.name,other.name,flush=True)
                cache.pop(obj,None)

    objs = [o for o in bpy.context.scene.objects if o.type=='MESH' and o.parent]
    fixed = [o for o in collection.objects if o.parent.name=='INTERIOR']
    protected = [o for o in objs if o.name.startswith(('L  S','R  S','D30','D31','C05','C06'))]
    check([o for o in fixed if not o.name.startswith(('X23 | 02  Parking','X23 | 02  Selector'))],protected,[0])
    for side,s in [('L',-1),('R',1)]:
        door = bpy.data.objects['Door_'+side]
        added = [o for o in collection.objects if o.parent==door]
        targets = fixed+[o for o in objs if o.parent.name=='INTERIOR' and not o.name.startswith('X23')]
        check(added,targets,range(0,s*66,s))
        check([o for o in objs if o.parent==door and o not in added],fixed,range(0,s*66,s))
    print('X FIT finished',flush=True)
