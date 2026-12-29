import bpy,struct,json,os,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):
    with open(p,'rb') as f:
        f.seek(12)
        n,t=struct.unpack('<II',f.read(8))
        j=json.loads(f.read(n))
        f.read(8)
        return j,f.read()
def car(lod): return root.parent.parent/'game-export'/('turbobreak-suv-'+lod+'.glb')
if __name__=='__main__':
    print(os.cpu_count())
    bpy.ops.wm.open_mainfile(filepath=str(root/'hound_metal.blend'))
    for o in bpy.context.scene.objects:
        if o.type=='MESH':print(o.name, len(o.data.polygons),o.dimensions[:],o.location[:],o.bound_box[0][:],o.bound_box[6][:], [a.name for a in o.data.attributes], [m.name for m in o.data.materials])
    for l in ('garage','drive'):
        j,b=read(car(l))
        print(l,j.keys(),j['scenes'].__str__()[:180],len(j['nodes']),len(j['materials']),j.get('extensionsUsed'))
        if l=='garage':
            print([n.get('name') for n in j['nodes']][:95])
            print([m['name'] for m in j['materials']][:75])
            print(str(j['nodes'][0])[:250],str(j['meshes'][0])[:300])
