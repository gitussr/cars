import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitF import *
for l in ('garage','drive'):
    load(root/('turbobreak-suv-'+l+'-hound.glb'))
    h=bpy.data.objects['Emblem_Hound']
    e=bpy.data.objects['Emblem_Hound_Eyes']
    for side in (-1,1):
        lens=[v.co for v in e.data.vertices if side*v.co.x>0]
        axis=Vector((side*.63,-.777,0)).normalized()
        top=max(lens,key=lambda v:v.dot(axis))
        counts=[]
        for direction in (axis,Vector((0,-1,0)),Vector((side,0,0))):
            vis=0
            for i in range(-5,6):
                for j in range(-5,6):
                    if i*i+j*j>25:continue
                    target=top+Vector((-axis.y,axis.x,0))*(.00017*i)+Vector((0,0,.00017*j))
                    origin=target+.05*direction
                    ok,eye,_,_=e.ray_cast(origin,-direction)
                    hitdog,dog,_,_=h.ray_cast(origin,-direction)
                    vis+=int(ok and (not hitdog or (eye-origin).length<(dog-origin).length))
            counts.append(vis)
        print(l,side,'lens visible rays angled/front/side',counts,'of 81')
