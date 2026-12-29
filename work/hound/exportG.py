import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
name='Emblem_Hound'
eye=name+'_Eyes'
scale=4/3
def joint(l,contact):
    # Cross-sections across the foot, with the long edges following the hood.
    k,steps=(9,24) if l=='garage' else (5,12)
    rows=[(-83-.01584*1000*math.cos(t),17.34+15.84*math.sin(t)) for t in np.arange(k)*math.pi/(2*k)]
    rows+= [(z,33.18) for z in np.linspace(-83,83,steps+1)]+[(-z,x) for z,x in reversed(rows)]
    P=[];F=[]
    def quad(a,b,c,d): F.extend([(a,b,c),(a,c,d)])
    for i,(z,x) in enumerate(rows):
        for X in (-x,x):
            h=contact(X*.001*scale,z*.001*scale)-.000045 if contact else 0.
            P.extend([(X*.001*scale,h,z*.001*scale),(X*.001*scale,.00136*scale,z*.001*scale)])
        a=i*4
        if i:
            quad(a-4,a-2,a+2,a)
            quad(a-3,a+1,a+3,a-1)
            quad(a-4,a,a+1,a-3)
            quad(a-2,a-1,a+3,a+2)
    quad(0,1,3,2)
    quad(a,a+2,a+3,a+1)
    P=np.array(P,'f')
    F=np.array(F,'<H')
    # Split normals at graphite top and bottom.
    idx=F.ravel()
    A,B,C=P[F].transpose(1,0,2)
    N=np.cross(B-A,C-A)
    N/=np.linalg.norm(N,axis=1)[:,None]
    return P[idx],np.repeat(N,3,axis=0),None,np.arange(len(idx),dtype='<H')
def mount(body):
    edge=max(v for v in np.arange(2.49,2.55,.00025) if hit(body,v)[1]=='Obsidian_clearcoat')
    z=round(edge-.133,3)
    y=hit(body,z)[0]
    angle=math.atan((hit(body,z-.096)[0]-hit(body,z+.096)[0])/.192)
    c,s=math.cos(angle),math.sin(angle)
    def contact(x,d):
        ok,p,n,i=body.ray_cast((x,-z-d*c-.01*s,y-d*s+.01*c),(0,s,-c))
        assert ok and body.data.materials[body.data.polygons[i].material_index].name=='Obsidian_clearcoat'
        return (p.z-y)*c+(-p.y-z)*s
    return dict(translation=[0,y,z],rotation=[math.sin(angle/2),0,0,math.cos(angle/2)]),contact
def transform(v):
    return np.column_stack((-v[:,1],v[:,2],-v[:,0])).astype('f')
def xyz(p):
    return transform(p+[9,0,0])*np.float32(scale*.001)
def save(l,finish,pose=None,foot=None):
    if pose:
        j,blob=read(car(l))
        path=root/('turbobreak-suv-'+l+'-hound.glb')
        j['nodes'][-1]['children'].append(len(j['nodes']))
    else:
        j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[],meshes=[],materials=[],buffers=[],bufferViews=[],accessors=[])
        blob=b''
        path=root/('hound-'+finish+'.glb')
    data=bytearray(blob)
    def view(raw,target=None):
        data.extend(bytes(-len(data)%4))
        b=dict(buffer=0,byteOffset=len(data),byteLength=len(raw))
        if target:b['target']=target
        j['bufferViews'].append(b)
        data.extend(raw)
        return len(j['bufferViews'])-1
    def attr(arr,typ):
        scalar=typ=='SCALAR'
        arr=np.ascontiguousarray(arr,dtype='<H' if scalar else '<f')
        assert np.isfinite(arr).all()
        ac=dict(bufferView=view(arr.tobytes(),34963 if scalar else 34962),componentType=5123 if scalar else 5126,count=len(arr),type=typ)
        if typ=='VEC3':ac.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        j['accessors'].append(ac)
        return len(j['accessors'])-1
    normal=(root/('normal_'+l+'.png')).read_bytes()
    j.setdefault('images',[]).append(dict(name='Hound_Normal',mimeType='image/png',bufferView=view(normal)))
    j.setdefault('textures',[]).append(dict(source=len(j['images'])-1))
    def material(label,col,metal,rough,**opts):
        j['materials'].append(dict(name=label,pbrMetallicRoughness=dict(baseColorFactor=col+[1],metallicFactor=metal,roughnessFactor=rough),**opts))
        return len(j['materials'])-1
    coat=material('Hound_'+finish.title(),*(([.85,.889,.945],1,.188) if finish=='silver' else ([.96,.525,.155],1,.192)),normalTexture=dict(index=len(j['textures'])-1))
    graphite=material('Joint | graphite',[.009,.012,.016],.27,.35)
    ext='KHR_materials_emissive_strength'
    if ext not in j.setdefault('extensionsUsed',[]):j['extensionsUsed'].append(ext)
    glass=material('Hound_Eyes',[.049,.00045,.0008],.12,.185,emissiveFactor=[1,0,0],extensions={ext:dict(emissiveStrength=0)})
    def primitive(P,N,F,mat,**attrs):
        assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.001) and F.max()<len(P)
        return dict(attributes=dict(POSITION=attr(P,'VEC3'),NORMAL=attr(N,'VEC3'),**attrs),indices=attr(F.ravel(),'SCALAR'),material=mat)
    a=np.load(root/(l+'G.npz'))
    t=a['t']
    tangent=np.column_stack((transform(t),t[:,3]))
    assert abs((a['n']*t[:,:3]).sum(1)).max()<.001
    dog=primitive(xyz(a['p']),transform(a['n']),a['f'],coat,TANGENT=attr(tangent,'VEC4'),TEXCOORD_0=attr(np.column_stack((a['u'][:,0],1-a['u'][:,1])),'VEC2'),COLOR_0=attr(a['c'],'VEC3'))
    P,N,_,F=joint(l,foot)
    gasket=primitive(P,N,F,graphite)
    eyes=primitive(xyz(a['ep']),transform(a['en']),a['ef'],glass)
    tris=(a['f'].size+F.size+a['ef'].size)//3
    assert tris<=(60000 if l=='garage' else 6000)
    j['nodes'].append(dict(name=name,mesh=len(j['meshes']),children=[len(j['nodes'])+1],**(pose or {})))
    j['meshes'].append(dict(name=name,primitives=[dog,gasket]))
    j['nodes'].append(dict(name=eye,mesh=len(j['meshes'])))
    j['meshes'].append(dict(name=eye,primitives=[eyes]))
    j['buffers']=[dict(byteLength=len(data))]
    raw=json.dumps(j,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    data.extend(bytes(-len(data)%4))
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)+28,len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
    return path,tris
def verify(p,t,l,finish,orig=None):
    j,b=read(p)
    if orig:
        old,src=read(car(l))
        old['nodes'][-1]['children'].append(len(old['nodes']))
        assert b.startswith(src)
        for key in ('nodes','meshes','materials','accessors','bufferViews'):assert j[key][:len(old[key])]==old[key]
        body=load(p)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(p))
    o=bpy.data.objects[name];e=bpy.data.objects[eye]
    assert e.parent==o and e.active_material.name=='Hound_Eyes'
    assert e.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value==0
    assert all(tuple(x.scale)==(1,1,1) for x in (e,o))
    assert o.data.materials[0].name=='Hound_'+finish.title()
    assert len(o.data.loop_triangles)+len(e.data.loop_triangles)==t
    assert abs(o.dimensions.y-.320)<.0004
    img=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(img.size)==((2048,2048) if l=='garage' else (1024,1024))
    print('OK',p.name,t,round(o.dimensions.y*1000,3),tuple(img.size),flush=True)
    if not orig:return
    assert orig=={x.name:len(x.data.loop_triangles) if x.type=='MESH' else 0 for x in bpy.data.objects if x not in (o,e)}
    assert o.parent.name=='Turbobreak_Car'
    gaps=[];clear=[]
    for tri in o.data.polygons:
        vs=[o.data.vertices[v].co for v in tri.vertices]
        if tri.material_index==1 and max(v.z for v in vs)<.00025:
            for v in vs+[(vs[i]+vs[i-1])/2 for i in range(3)]+[tri.center]:
                w=o.matrix_world@v
                h,m=hit(body,-w.y,w.x)
                assert m=='Obsidian_clearcoat'
                gaps.append(1000*(w.z-h))
        if tri.material_index==0 and min(v.y for v in vs)<-.126 and max(v.z for v in vs)<.016:
            for v in vs:
                w=o.matrix_world@v
                assert hit(body,-w.y,w.x)[1]=='Obsidian_clearcoat'
                clear.append(-w.y)
    edge=max(v for v in np.arange(2.53,2.55,.0001) if hit(body,v,.03)[1]=='Obsidian_clearcoat')
    print('mount',tuple(o.location),'gasket signed mm',min(gaps),max(gaps),'front margin mm',1000*(edge-max(clear)),flush=True)
    assert max(gaps)<.015 and min(gaps)>-.32 and edge>max(clear)
for finish in ('silver','gold'):
    verify(*save('garage',finish),'garage',finish)
for l in ('garage','drive'):
    body=load(car(l))
    orig={o.name:len(o.data.loop_triangles) if o.type=='MESH' else 0 for o in bpy.data.objects}
    verify(*save(l,'silver',*mount(body)),l,'silver',orig)

