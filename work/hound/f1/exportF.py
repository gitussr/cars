import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
name='Emblem_Hound'
def joint(l,contact):
    # Cross-sections across the foot, with the long edges following the hood.
    k,steps=(9,24) if l=='garage' else (5,12)
    rows=[(-83-.01584*1000*math.cos(t),17.34+15.84*math.sin(t)) for t in np.arange(k)*math.pi/(2*k)]
    rows+= [(z,33.18) for z in np.linspace(-83,83,steps+1)]+[(-z,x) for z,x in reversed(rows)]
    P=[];F=[]
    def quad(a,b,c,d): F.extend([(a,b,c),(a,c,d)])
    for i,(z,x) in enumerate(rows):
        for X in (-x,x):
            h=contact(X*.001,z*.001)-.000055 if contact else 0.
            P.extend([(X*.001,h,z*.001),(X*.001,.00108,z*.001)])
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
    print('FIT',edge,z,y,math.degrees(angle),np.round([contact(0,d)*1000 for d in (-.098,0,.098)],3))
    return dict(translation=[0,y,z],rotation=[math.sin(angle/2),0,0,math.cos(angle/2)]),contact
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
    def attr(arr,typ,component=5126,pos=False):
        data.extend(bytes(-len(data)%4))
        ac=dict(bufferView=len(j['bufferViews']),componentType=component,count=len(arr),type=typ)
        if pos:ac.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=arr.nbytes,target=34963 if typ=='SCALAR' else 34962))
        data.extend(arr.tobytes())
        j['accessors'].append(ac)
        return len(j['accessors'])-1
    prim=[]
    src=np.load(root/(l+'.npz'))
    tris=0
    for i,(P,N,C,F) in enumerate([(src['p'],src['n'],src['c'],src['f']),joint(l,foot)]):
        assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.001)
        A=dict(POSITION=attr(P,'VEC3',pos=True),NORMAL=attr(N,'VEC3'))
        if C is not None:A['COLOR_0']=attr(C,'VEC3')
        prim.append(dict(attributes=A,indices=attr(F.ravel(),'SCALAR',5123),material=len(j['materials'])))
        tris+=F.size//3
        col,metal,r=([.009,.012,.016],.27,.35) if i else (([.85,.889,.945],1,.188) if finish=='silver' else ([.96,.525,.155],1,.192))
        j['materials'].append(dict(name='Joint | graphite' if i else 'Hound_'+finish.title(),pbrMetallicRoughness=dict(baseColorFactor=col+[1],metallicFactor=metal,roughnessFactor=r)))
    assert tris<=(30000 if l=='garage' else 4000)
    j['nodes'].append(dict(name=name,mesh=len(j['meshes']),**(pose or {})))
    j['meshes'].append(dict(name=name,primitives=prim))
    j['buffers']=[dict(byteLength=len(data))]
    raw=json.dumps(j,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    data.extend(bytes(-len(data)%4))
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)+28,len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
    return path,tris
for f in ('silver','gold'):
    p,t=save('garage',f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p))
    assert len(bpy.data.objects)==1 and len(bpy.data.objects[name].data.loop_triangles)==t
    print('OK',p.name,t)
for l in ('garage','drive'):
    body=load(car(l))
    orig={o.name:len(o.data.loop_triangles) if o.type=='MESH' else 0 for o in bpy.data.objects}
    pose,foot=mount(body)
    p,t=save(l,'silver',pose,foot)
    j,b=read(p)
    old,src=read(car(l))
    old['nodes'][-1]['children'].append(len(old['nodes']))
    assert b.startswith(src)
    for key in ('nodes','meshes','materials','accessors','bufferViews'):assert j[key][:-1 if key=='nodes' else len(old[key])]==old[key]
    body=load(p)
    orig[name]=t
    assert orig=={o.name:len(o.data.loop_triangles) if o.type=='MESH' else 0 for o in bpy.data.objects}
    o=bpy.data.objects[name]
    assert o.parent.name=='Turbobreak_Car' and o.matrix_world.col[1].y>.97
    assert (o.location-Vector((0,-pose['translation'][2],pose['translation'][1]))).length<1e-6
    gaps=[]
    for tri in o.data.polygons:
        if tri.material_index!=1:continue
        vs=[o.data.vertices[v].co for v in tri.vertices]
        if max(v.z for v in vs)>.0001:continue
        for v in vs+[(vs[i]+vs[i-1])/2 for i in range(3)]+[tri.center]:
            w=o.matrix_world@v
            gaps.append(1000*(w.z-hit(body,-w.y,w.x)[0]))
    print('OK',p.name,len(orig),sum(orig.values()),t,tuple(o.location),'joint min/max mm',min(gaps),max(gaps))
