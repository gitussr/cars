import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
print('cpu',os.cpu_count())
bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    print(o.name,len(o.data.loop_triangles),o.bound_box[0][:],o.bound_box[6][:],o.location[:],o.scale[:],[(m.name,m.type) for m in o.modifiers],[m.name for m in o.data.materials])
    if o.name=='Hound':
        p=np.array([v.co[:] for v in o.data.vertices])
        for k in range(3):
            idx=set(i for f in o.data.polygons if f.material_index==k for i in f.vertices)
            if idx:print(k,len(idx),p[list(idx)].min(0),p[list(idx)].max(0))
        print('base levels',np.unique(np.round(p[p[:,2]<=10,2],3))[:30])
for l in ['garage','drive']:
    j,_=read(root/('turbobreak-suv-'+l+'-hound.glb'))
    print('old',j['nodes'][-1])
    b=load(car(l))
    for x in [0,.023,.045]:
        edge=max(v for v in np.arange(2.49,2.55,.00025) if hit(b,v,x)[1]=='Obsidian_clearcoat')
        print(x,edge,[hit(b,d,x)[0] for d in np.arange(2.26,2.55,.025)])
