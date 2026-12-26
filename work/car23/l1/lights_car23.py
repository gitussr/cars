"""Switchable lamp and exhaust hardware for the painted race car. Units in metres."""
from math import pi, sin, cos, sqrt
import struct, zlib
import bpy
import numpy as np
from mathutils import Vector

# Linear RGB, emission multipliers and lamp power in W. Re-run paint_car23 after changes.
FRONT = dict(on=True, ice=(.46,.76,1), blue=(.085,.41,1), ring=10, core=22,
             fog=.42, halo=.59, mist=.83, pool=265, length=2.65)
TAIL = dict(on=True, red=(1,0,0), led=2.55, ribs=.34, spill=3.5, pool=135)
FIRE = dict(on=True, amber=(1,.135,.006), hot=(.18,.49,1), flame=10., throat=.83,
            spill=39, length=.445)
STUDIO = .69

Z=Vector((0,0,1))
cards=[]
def vertices(o):
    return np.array([o.matrix_world@v.co for v in o.data.vertices])
def vec(a):
    return Vector(tuple(a))
def direction(v):
    return vec(v).normalized()
def attach(name,data,pos):
    ob=bpy.data.objects.new(name,data)
    group.objects.link(ob)
    ob.location=pos
    return ob

def mesh(name,pos,verts,faces,material,uv=None,smooth=False):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.materials.append(material)
    if uv is not None:
        layer=m.uv_layers.new()
        for l in m.loops:layer.data[l.index].uv=uv[l.vertex_index]
    if smooth:
        for f in m.polygons:f.use_smooth=True
    m.update()
    return attach(name,m,pos)

def lathe(name,pos,axis,profile,material,n=96):
    u=axis.cross(Z).normalized()
    rings=[u*cos(2*pi*i/n)+Z*sin(2*pi*i/n) for i in range(n)]
    pts=[v*r+axis*d for r,d in profile for v in rings]
    faces=[(k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n)
           for k in range(len(profile)-1) for i in range(n)]
    return mesh(name,pos,pts,faces,material,smooth=True)

def tube(r,d,w):
    return [(r+w*cos(i*pi/8),d+w*sin(i*pi/8)) for i in range(17)]

def material(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    return m,t,t.nodes.new('ShaderNodeOutputMaterial')

def transparent(t,output,shader,weight=None):
    clear=t.nodes.new('ShaderNodeBsdfTransparent')
    mix=t.nodes.new('ShaderNodeAddShader' if weight is None else 'ShaderNodeMixShader')
    if weight is not None:mix.inputs[0].default_value=weight
    t.links.new(clear.outputs[0],mix.inputs[-2])
    t.links.new(shader.outputs[0],mix.inputs[-1])
    t.links.new(mix.outputs[0],output.inputs[0])

def emit(name,color,strength,image=None):
    m,t,out=material(name)
    e=t.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=(*color,1)
    e.inputs[1].default_value=strength
    m.diffuse_color=(*color,1)
    if image:
        tex=t.nodes.new('ShaderNodeTexImage')
        tex.image=image
        tex.extension='CLIP'
        mul=t.nodes.new('ShaderNodeMixRGB')
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        t.links.new(tex.outputs[0],mul.inputs[1])
        t.links.new(tex.outputs[1],mul.inputs[2])
        t.links.new(mul.outputs[0],e.inputs[0])
        transparent(t,out,e)
        m.cycles.emission_sampling='NONE'
    else:t.links.new(e.outputs[0],out.inputs[0])
    return m

def glass(name,weight,tint):
    m,t,out=material(name)
    g=t.nodes.new('ShaderNodeBsdfAnisotropic')
    g.inputs['Color'].default_value=(*tint,1)
    g.inputs['Roughness'].default_value=.115
    transparent(t,out,g,weight)
    return m

def lamp(name,pos,color,watts,size,aim=None,angle=1):
    data=bpy.data.lights.new(name,'SPOT' if aim else 'POINT')
    data.energy=watts
    data.color=color
    data.shadow_soft_size=size
    ob=attach(name,data,pos)
    ob.visible_glossy=False
    if aim:
        data.spot_size=angle
        data.spot_blend=.94
        ob.rotation_euler=direction(aim).to_track_quat('-Z','Y').to_euler()
    return ob

def texture(name,color,alpha):
    # Store straight alpha, independent of the scene's display transform.
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w=alpha.shape
    pixels=np.empty((h,w,4),dtype=np.uint8)
    pixels[:,:,:3]=np.clip(np.array(color),0,1)**(1/2.2)*255
    pixels[:,:,3]=np.clip(alpha,0,1)*255
    raw=b''.join(b'\0'+row.tobytes() for row in pixels[::-1])
    path=directory/(name+'.png')
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+
                     chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
    img=bpy.data.images.load(str(path))
    img.pack()
    return img

def grid(w,h):
    y,x=np.mgrid[-1:1:complex(h),0:1:complex(w)]
    return x,y

def card(name,p,m,start,end,r1,r2,lift=0):
    # Subdivide along the taper to keep the texture centred across triangulation.
    uv=[(i/40,j) for i in range(41) for j in (0,1)]
    verts=[(start+(end-start)*x,(2*y-1)*(r1+(r2-r1)*x),lift) for x,y in uv]
    ob=mesh(name,p,verts,[(i,i+2,i+3,i+1) for i in range(0,80,2)],m,uv)
    ob.visible_shadow=False
    ob.visible_diffuse=False
    ob.visible_glossy=False
    return ob

def face_camera(cam,ortho):
    from mathutils import Matrix
    for ob,axis in cards:
        view=cam.rotation_euler.to_matrix()@Z if ortho else (cam.location-ob.location).normalized()
        u=axis or view
        v=view.cross(u).normalized() if axis else view.cross(Z).normalized()
        if not axis:u=v.cross(view)
        ob.rotation_euler=Matrix((u,v,u.cross(v))).transposed().to_euler()

def optics():
    f=FRONT
    x,y=grid(384,384)
    r2=(x*2-1)**2+y*y
    halo=texture('optic_halo',f['blue'],np.exp(-5*r2)*(1-r2).clip(0))
    x,y=grid(768,256)
    a=(.81*np.exp(-3*y*y)+.19*np.exp(-14*y*y))*(1-x)**1.55/(1+6*x)
    a*=np.minimum(1,x*65)*(1-y*y)
    mist=texture('optic_mist',f['blue'],a)
    return (emit('Lens scatter',f['blue'],f['halo'],halo),
            emit('Low beam mist',f['blue'],f['mist'],mist))

def front(side,s,small,halo,mist):
    f=FRONT
    k=('Fog_' if small else 'Main_')+side
    base=bpy.data.objects[('Auxiliary_' if small else 'Headlamp_')+side]
    source=vertices(base)
    rim=source if small else vertices(bpy.data.objects['Bucket_'+side])
    axis=direction((s*.21,1,0))
    depth=rim@np.array(axis)
    center=vec(rim.mean(0))
    p=center+axis*(depth.max()-center.dot(axis)+(.001 if small else .006))
    base.hide_render=True
    base.hide_set(True)
    scale=np.ptp(source[:,2])/.212
    power=(f['fog'] if small else 1)*f['on']
    def part(label,profile,m):
        return lathe(label+'_'+k,p,axis,[(r*scale,d*scale) for r,d in profile],m)
    part('Lens_Bowl',[(.106,-.059),(.105,-.002),(.102,.001),(.098,0),(.087,-.005),
          (.083,-.013),(.077,-.020),(.065,-.029),(.044,-.038),(0,-.04)],carbon)
    part('Lens_Trim',tube(.102,0,.0023),chrome)
    part('Lens_Bezel',tube(.092,.001,.0074),titanium)
    for i in range(6):
        r=.055+i*.0055
        part('Lens_Flute%d'%i,tube(r,-.034+i*.0046,.00125),titanium)
    part('DRL_Edge',tube(.092,.004,.0057),emit(k+' blue edge',f['blue'],4*power))
    part('DRL_Ring',tube(.092,.008,.00365),emit(k+' running light',f['ice'],f['ring']*power))
    part('Projector_Hood',[(.054,-.04),(.053,-.013),(.049,-.004),(.044,-.004),(.04,-.008)],titanium)
    part('Projector_Collar',tube(.046,-.004,.003),chrome)
    part('Projector_Iris',tube(.039,-.005,.002),emit(k+' iris',f['blue'],power*1.7))
    # A convex projector with a narrow caustic below the optical axis.
    lens=part('Projector_Orb',[(.038*cos(i*pi/96),-.008+.025*sin(i*pi/96)) for i in range(-48,49)],orb)
    caustic=lens.data.color_attributes.new(name='Radiance',type='FLOAT_COLOR',domain='POINT')
    for i,pt in enumerate(lens.data.vertices):
        v=pt.co/scale
        r=(v-axis*v.dot(axis)+Z*.002).length/.038
        core=f['core']*max(0,1-(r/.59)**2)**3
        sky=2.4*max(0,1-r)**2+.63*max(0,1-abs(r-.84)*16)*max(0,-v.z/.038)
        caustic.data[i].color=(*(power*(a*core+b*sky) for a,b in zip(f['ice'],f['blue'])),1)
    part('Lens_Dome',[(.101*cos(i*pi/48),.001+.022*sin(i*pi/48)) for i in range(25)],cover)
    if power:
        r=.15*scale
        cards.append((card('Lens_Halo_'+k,p,halo,-r,r,r,r,.029*scale),None))
        if not small:
            beam=direction((s*.095,1,-.235))
            cards.append((card('Beam_Mist_'+side,p,mist,.017,f['length'],.06,.93),beam))
            lamp('Beam_Pool_'+side,p+beam*.066,(.32,.63,1),f['pool'],.055,beam,.78)
            lamp('Beam_Spread_'+side,p+beam*.29,(.27,.58,1),f['pool']*.56,.095,(s*.14,1,-.84),1.48)
    return p

def rear(side,s,index):
    t=TAIL
    key=side+str(index)
    a=vertices(bpy.data.objects['Taillight_'+key])
    c=(a.max(0)+a.min(0))/2
    # Measure the open recess independently of the surrounding raised frame.
    center=a[(abs(a[:,0]-c[0])<.028)&(abs(a[:,2]-c[2])<.065)]
    depth=np.min(center[:,1]-.10*(center[:,2]-c[2])-.06*s*(center[:,0]-c[0]))
    p=Vector((c[0],depth-.019,c[2]))
    def point(x,z,d):
        return (x,.10*z+.06*s*x-d,z)
    def outline(w,h,r,d):
        return [point(sx*(w-r)+r*cos(i*pi/16),sz*(h-r)+r*sin(i*pi/16),d)
                for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
                for i in range(j*8,j*8+9)]
    def strip(label,profiles,m,fill=False):
        verts=sum([outline(*q) for q in profiles],[])
        faces=[(i+k*36,(i+1)%36+k*36,(i+1)%36+(k+1)*36,i+(k+1)*36)
               for k in range(len(profiles)-1) for i in range(36)]
        if fill:faces.append(tuple(range(len(verts)-36,len(verts))))
        return mesh('TailGlow_'+label+'_'+key,p,verts,faces,m)
    strip('Inset',[(.032,.092,.017,-.024),(.031,.091,.016,0),(.028,.088,.014,.002)],ruby,True)
    strip('LED',[(.025,.085,.013,.0023),(.024,.084,.012,.004),(.016,.076,.007,.004),
                 (.015,.075,.006,.0023)],diode)
    strip('LightGuide',[(.011,.071,.006,.0025),(.009,.069,.005,.003)],guide,True)
    verts=[];faces=[]
    for j in range(-15,16):
        z=j*.00465
        i=len(verts)
        verts.extend(point(x,z+dz,d) for dz,d in [(-.0016,.003),(.0001,.005),(.0016,.003)] for x in [-.014,.014])
        faces.extend([(i,i+1,i+3,i+2),(i+2,i+3,i+5,i+4)])
    mesh('TailGlow_Prism_'+key,p,verts,faces,flute)
    strip('Glass',[(.029,.089,.014,.002),(.028,.088,.014,.006),(.025,.085,.012,.007)],redglass,True)
    if t['on']:
        lamp('TailGlow_Spill_'+key,p+Vector((0,-.059,-.035)),t['red'],t['spill'],.069)
        if index==2:
            lamp('TailGlow_Pool_'+side,p+Vector((0,-.18,-.13)),t['red'],t['pool'],.14,(.14*s,-.51,-1),1.85)
            bounce=lamp('TailGlow_Reflection_'+side,p+Vector((0,-.24,-.39)),t['red'],
                        t['pool']*.14,.165,(0,-.35,-1),2.32)
            bounce.visible_glossy=True
    return p

def flame_texture():
    # Stretch the turbulence along the gas flow. Warp two fields at different scales
    # to split the hot sheet into curved filaments and detached burning pockets.
    x,y=grid(1024,512)
    rng=np.random.default_rng(2308)
    def noise(x,y):
        table=rng.uniform(-1,1,(256,256))
        i=np.floor(x).astype(int);j=np.floor(y).astype(int)
        u=x-i;v=y-j
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        i%=255;j%=255
        return ((1-u)*table[j,i]+u*table[j,i+1])*(1-v)+((1-u)*table[j+1,i]+u*table[j+1,i+1])*v
    def fb(x,y):
        return sum(.53**j*noise(x*2**j,y*2**j) for j in range(6))
    def sat(v):return np.clip(v,0,1)
    warp=fb(5*x,3*y)
    u=x+.044*warp
    v=y+(.04+.17*x)*fb(6*x,3*y)+.08*np.sin(10*x)-.12*x*x
    fine=fb(13*u,10*v)
    w=v+.085*fine
    field=fb(6*u,8*w)
    width=.51-.32*x+.055*np.sin(15*x)
    burn=1.07-abs(w)/width-.97*x+.32*field+.13*fine
    streak=np.exp(-abs(field-.14)*6)
    intensity=sat(burn*1.38+.18*streak)
    blue=sat((.245-u-.23*abs(w)+.05*fine)*13)
    hot=sat((burn-.26)*2.8+.44*streak)
    amber=np.array(FIRE['amber'])
    color=amber+(np.array([1,.71,.048])-amber)*hot[:,:,None]
    color[:,:,1]*=sat(1.45-x*1.65)
    color=color*(1-blue[:,:,None])+blue[:,:,None]*(np.array(FIRE['hot'])*(.56+.44*hot[:,:,None]))
    alpha=(intensity**1.32*(.66+.32*streak)+.15*sat(burn+.32)**2)*sat(1.22-1.14*x)
    alpha+=.085*np.exp(-((y-.035)/.48)**2-4*x)
    for _ in range(38):
        a=rng.uniform(.28,.965);b=rng.uniform(-.61,.67)
        l=rng.uniform(.002,.014);r=rng.uniform(.002,.009)
        i=slice(max(0,int((a-l*3)*1024)),int((a+l*3)*1024)+1)
        dx=x[:,i]-a
        spark=np.exp(-(dx/l)**2-((y[:,i]-b-dx*(b+.2))/r)**2)
        alpha[:,i]+=spark*rng.uniform(.24,.92)
        color[:,i,1]+=spark*.35
    alpha*=sat((x-.016)*9+fine*.23)*sat((1-x)*16)*sat((1-abs(y))*8)
    return texture('anti_lag',color,alpha)

def exhaust(s,side,fire):
    f=FIRE
    ob=bpy.data.objects['Pipe_Rear_'+side]
    a=vertices(ob)
    front=vertices(bpy.data.objects['Pipe_Front_'+side])
    s=1 if front[:,0].mean()>0 else -1
    # The outlet is cut on the bias. Fit its tangent using opposed points on the rolled lip.
    tip=a[a[:,1].argmin()]
    outer=a[(a[:,1]<a[:,1].min()+.14)]
    lip=outer[np.argmax(outer[:,0]*s-outer[:,1]*.63)]
    axis=direction((s*(lip[1]-tip[1]),-abs(lip[0]-tip[0]),0))
    d=a@np.array(axis)
    edge=a[d>d.max()-.005]
    p=vec((edge.max(0)+edge.min(0))/2)
    p.z=(a[:,2].min()+a[:,2].max())*.5
    p+=axis*(d.max()-p.dot(axis))
    print('Outlet',side,tuple(round(t,4) for t in p),len(edge),flush=True)
    # Temper colours follow the distance from the cut, soft transitions across faces.
    attr=ob.data.color_attributes.new(name='Anneal',type='FLOAT_COLOR',domain='POINT')
    ramp=[(0,(.27,.19,.13)),(.008,(.09,.13,.29)),(.027,(.05,.09,.25)),
          (.046,(.2,.098,.226)),(.068,(.39,.244,.103)),(.10,(.462,.456,.44))]
    for k,value in enumerate(d.max()-d):
        attr.data[k].color=(*[float(np.interp(value,[q[0] for q in ramp],[q[1][j] for q in ramp])) for j in range(3)],1)
    ob.data.materials.clear()
    ob.data.materials.append(temper)
    if f['on']:
        cavity=lathe('Flame_Throat_'+side,p,axis,[(.069*i/24,-.028+.019*(i/24)**3) for i in range(24,-1,-1)],throat)
        attr=cavity.data.color_attributes.new(name='Heat',type='FLOAT_COLOR',domain='POINT')
        for i,row in enumerate(attr.data):
            r=1-(i//96)/24
            row.color=(.22+.68*r**6+.54*(1-r)**2,.011+.064*r**7,.001,1)
        lathe('Flame_Ember_'+side,p,axis,tube(.068,-.007,.0024),ember)
        # Two UV sheets cross on the jet axis, one nearly vertical for side views.
        flow=direction((s*.69,-1,.085))
        across=flow.cross(Z).normalized()
        up=across.cross(flow)
        verts=[];uv=[]
        for angle in (.32,1.76):
            v=up*cos(angle)+across*sin(angle)
            for x,y in [(0,-1),(1,-1),(1,1),(0,1)]:
                start=-.028 if angle<1 else .005
                verts.append(flow*((f['length']-.022-start)*x+start)+v*y*(.11+x*.024))
                uv.append((x,.5+(.5 if angle<1 else -.5)*y))
        jet=mesh('Flame_'+side,p,verts,[(0,1,2,3),(4,5,6,7)],fire,uv)
        jet.visible_shadow=False
        jet.visible_diffuse=False
        lamp('Flame_Light_'+side,p+flow*.185,f['amber'],f['spill'],.085)
        cards.append((card('Flame_Radiance_'+side,p,fireglow,-.16,.16,.16,.16,.09),None))
    return p

def tread(rubber):
    # Wheel-local physical coordinates keep the rings circular on both tyre sizes.
    for ob in bpy.context.scene.objects:
        if not ob.name.startswith('Tyre_'):continue
        a=vertices(ob)
        a-=(a.min(0)+a.max(0))/2
        r=np.hypot(a[:,1],a[:,2])
        attr=ob.data.attributes.new('Tread coordinates','FLOAT_VECTOR','POINT')
        for i,v in enumerate(a):attr.data[i].vector=(v[0],r[i],0)
    tree=rubber.node_tree
    def node(name):return tree.nodes.new('ShaderNode'+name)
    def op(name,a,b):
        n=node('Math');n.operation=name
        tree.links.new(a,n.inputs[0])
        if isinstance(b,(float,int)):n.inputs[1].default_value=b
        else:tree.links.new(b,n.inputs[1])
        return n.outputs[0]
    coords=node('Attribute');coords.attribute_name='Tread coordinates'
    xyz=node('SeparateXYZ');tree.links.new(coords.outputs['Vector'],xyz.inputs[0])
    x,r=xyz.outputs[:2]
    def stripe(v,freq):
        return op('POWER',op('MULTIPLY',op('ADD',op('COSINE',op('MULTIPLY',v,freq),0),1),.5),18)
    rings=op('MULTIPLY',stripe(r,185),.25)
    grooves=op('MULTIPLY',stripe(x,116),op('GREATER_THAN',r,.363))
    bump=node('Bump')
    bump.invert=True
    bump.inputs['Distance'].default_value=.0035
    bump.inputs['Strength'].default_value=.68
    tree.links.new(op('ADD',rings,grooves),bump.inputs['Height'])
    tree.links.new(bump.outputs[0],tree.nodes['Principled BSDF'].inputs['Normal'])

def install(scene,out,mat,nickel,smoke,rubber,components):
    global group,directory,chrome,titanium,carbon,orb,cover,ruby,diode,flute,guide,redglass
    global temper,throat,ember,fireglow
    group=bpy.data.collections.new('Optics and overrun')
    scene.collection.children.link(group)
    directory=out
    for ob in scene.objects:
        if ob.type=='LIGHT':ob.data.energy*=STUDIO
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=STUDIO
    scene.cycles.transparent_max_bounces=16
    chrome=nickel;titanium=smoke
    carbon=mat('Black reflector','#17202E',.25,.67)
    orb=mat('Projector sapphire','#0D213C',.105,.28,.45,em=1)
    radiance=orb.node_tree.nodes.new('ShaderNodeVertexColor')
    radiance.layer_name='Radiance'
    orb.node_tree.links.new(radiance.outputs[0],orb.node_tree.nodes['Principled BSDF'].inputs['Emission Color'])
    cover=glass('Optical polycarbonate',.13,(.77,.91,1))
    ruby=mat('Garnet','#670003',.26,.16,.08,em=.46*TAIL['on'])
    redglass=glass('Red filter',.16,(1,.002,.001))
    t=TAIL
    diode=emit('Red LED',t['red'],t['led']*t['on'])
    guide=emit('Red light guide',t['red'],t['ribs']*t['on'])
    flute=mat('Fresnel ribs','#A00003',.32,.5,em=.59*t['on'])
    bumper=bpy.data.objects['Rear_Bumper'].data
    bumper.materials.append(ruby)
    studs={i for part in components(bumper) if len(part)==66 for i in part}
    for face in bumper.polygons:
        if face.vertices[0] in studs:face.material_index=len(bumper.materials)-1
    temper=mat('Tempered steel','#B5B4B1',.27,.84)
    tree=temper.node_tree
    a=tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Anneal'
    tree.links.new(a.outputs[0],tree.nodes['Principled BSDF'].inputs[0])
    throat=emit('Glowing manifold',FIRE['amber'],FIRE['throat'])
    heat=throat.node_tree.nodes.new('ShaderNodeVertexColor')
    heat.layer_name='Heat'
    throat.node_tree.links.new(heat.outputs[0],throat.node_tree.nodes['Emission'].inputs[0])
    x,y=grid(256,256)
    fireglow=emit('Local haze',FIRE['amber'],.88,texture('overrun_glow',FIRE['amber'],np.exp(-5*((2*x-1)**2+y*y))))
    ember=emit('Hot lip',FIRE['amber'],FIRE['throat']*.56)
    fire=emit('Overrun',FIRE['amber'],FIRE['flame'],flame_texture())
    halo,mist=optics()
    tread(rubber)
    for s,side in [(1,'R'),(-1,'L')]:
        head=front(side,s,False,halo,mist)
        front(side,s,True,halo,mist)
        back=[rear(side,s,i) for i in (1,2,3)][1]
        pipe=exhaust(s,side,fire)
    return dict(light_front=(head+Vector((.07,0,-.082)),Vector((-.78,1.32,.175))),
                light_rear=(back+Vector((0,0,-.055)),Vector((-.48,-1.16,.145))),
                exhaust_flame=(pipe+Vector((-.063,-.10,.025)),Vector((-1.33,-.59,.29))))
