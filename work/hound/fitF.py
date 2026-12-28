import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from infoF import *
from mathutils import Vector
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p))
    bpy.context.view_layer.update()
    return bpy.data.objects['Body']
def hit(body,y,x=0):
    ok,p,n,i=body.ray_cast((x,-y,3),(0,0,-1))
    return (round(p.z,6),body.data.materials[body.data.polygons[i].material_index].name) if ok else (0,'')
if __name__=='__main__':
    for l in ('garage','drive'):
        j,b=read(car(l))
        print(j['nodes'][1],j['nodes'][-1])
        body=load(car(l))
        print(body.matrix_world,body.bound_box[0][:],body.bound_box[6][:])
        print([(round(y,3),*hit(body,y)) for y in np.arange(1.65,2.81,.025) if hit(body,y)[0]])
        if l=='garage':
            print([(m['name'],m.get('emissiveFactor'),m.get('extensions',{}).get('KHR_materials_emissive_strength')) for m in j['materials'] if m.get('emissiveFactor')])
            print(j['materials'][1])
