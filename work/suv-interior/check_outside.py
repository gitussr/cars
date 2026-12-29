# Draws the closed car plain grey from fixed cameras: blender -b --factory-startup --python check_outside.py -- <file.blend> <tag>
# Pictures go to work/suv-interior/outside_check/<tag>_{side,top,q}.png. Then: python check_outside_diff.py <tagA> <tagB>
import bpy,math,sys
from pathlib import Path
D=Path(__file__).resolve().parent;f,tag=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(D/f))
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.use_nodes=False;sc.render.film_transparent=True
sh=sc.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.7,.7,.7);sh.show_cavity=True;sc.display.render_aa='8'
sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.render.resolution_percentage=100;sc.render.use_motion_blur=False
for o in bpy.data.objects:
    if any(k in o.name.lower() for k in('studio','ground','light card','tower','floor plane','street')):o.hide_render=True
c=bpy.data.cameras.new('c');c.type='ORTHO';c.clip_end=60;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o
for n,loc,rot,k in(('side',(4,.2,1),(90,0,90),3.9),('top',(0,.2,6),(0,0,0),6.5),('q',(3.2,-1.6,1.9),(74,0,64),3.4)):
    o.location=loc;o.rotation_euler=[math.radians(a) for a in rot];c.ortho_scale=k;sc.render.filepath=str(D/'outside_check'/f'{tag}_{n}.png');bpy.ops.render.render(write_still=True)
