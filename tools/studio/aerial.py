"""Inspect the scene in the live Blender workspace, on an isolated X display."""
import bpy, sys, os, subprocess, traceback
from mathutils import Vector
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
s=max(bpy.data.scenes,key=lambda x:len(x.objects))
bpy.context.window.scene=s
area=max((a for a in bpy.context.window.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width)
space=area.spaces.active
rv=space.region_3d
space.shading.type='SOLID'
space.shading.light='STUDIO'
space.shading.color_type='SINGLE'
space.shading.single_color=(0.66,0.65,0.60)
space.shading.show_cavity=True
space.shading.cavity_type='SCREEN'
space.shading.curvature_ridge_factor=1.1
space.shading.curvature_valley_factor=1.45
space.shading.show_shadows=False
space.shading.shadow_intensity=0.36
space.shading.show_object_outline=False
space.overlay.show_overlays=False
space.show_region_ui=False
space.show_region_toolbar=True
space.clip_end=1400
space.clip_start=0.05
space.lens=50
for o in bpy.context.selected_objects:
    o.select_set(False)
for c in s.objects:
    if (c.display_type=='WIRE' or 'Гребень за колокольней' in c.name) and c.type=='MESH':
        c.hide_set(True)
def shoot():
    for k,target,direction,distance in [
        ('plain',(4,34,2),(-0.09,0.9,-1.22),160),
        ('town',(3,33,1),(-0.67,1,-1.04),142),
        ('birds',(3,33,1),(0.49,1,-1.20),137),
        ('high',(4,33,0),(0,0.14,-1),140),
        ('factory',(-17,24,4),(-0.75,1,-0.98),58),
        ('valley',(-6,29,4),(-0.31,1,-0.68),105),
        ('square',(-7,24,3),(0.28,1,-1.55),51),
        ('canal',(31,-11,2),(-0.45,0.95,-1.65),42),
        ('station',(23,62,4),(0.5,1,-0.80),46),
        ('church',(61,8,2),(-0.42,1,-1),55)
    ]:
        if k not in ('plain','town','factory','canal','birds','valley','station'):
            continue
        rv.view_perspective='ORTHO'
        rv.view_rotation=Vector(direction).to_track_quat('-Z','Y')
        rv.view_location=Vector(target)
        rv.view_distance=distance
        area.tag_redraw()
        yield 4.0
        print('SCREEN',k,list(rv.view_matrix[0]),flush=True)
        subprocess.run(['import','-window','root',str(out/(k+'.png'))],check=True)
        yield 0.4
    bpy.ops.wm.quit_blender()
sequence=shoot()
def advance():
    try:
        return next(sequence,None)
    except Exception:
        traceback.print_exc()
        os._exit(1)
bpy.app.timers.register(advance, first_interval=2)
