"""Render a Workbench map in a disposable, background Blender session.

Choose 05 for the full plan, 06 for the saved view from above the hotel,
or tilt to keep the horizontal registration of the labelled plan. Never
save the Blender session. The source file retains all of its scenes.
"""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import LANDMARKS,project


def align(scene):
    # The labelled plan cuts 232 pixels from the left of the full frame.
    # Its 232 m span is centred at X = 15.2 m. Tip the camera about X
    # alone so every vertical through a landmark stays in its column.
    cam = scene.camera
    assert cam.parent is None and cam.data.type=='ORTHO'
    scene.render.resolution_x,scene.render.resolution_y = 2320,1440
    cam.data.ortho_scale = 232
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = (radians(42),0,0)
    cam.location = Vector((15.2,-48,0)) + cam.rotation_euler.to_matrix() @ Vector((0,0,240))
    bpy.context.view_layer.update()
    for name,x,y,*_ in LANDMARKS:
        column = project(x,y)[0]*2
        for height in (0,15):
            ndc = world_to_camera_view(scene,cam,Vector((x,y,height)))
            assert abs(ndc.x*2320-column)<.02 and 0<ndc.y<1,name
    print('Aligned',len(LANDMARKS),'landmark columns at ground level and at 15 m')


def main():
    mode,output = sys.argv[sys.argv.index('--')+1:]
    target = Path(output).absolute()
    if not bpy.app.background or mode not in ('05','06','tilt'):
        raise ValueError('Use Blender in background mode with 05, 06 or tilt')
    if target.suffix!='.png' or target.exists() or target.is_symlink() or not target.parent.is_dir():
        raise ValueError('Choose an unused .png path')
    slot = '05' if mode=='tilt' else mode
    scene, = (s for s in bpy.data.scenes if s.name.startswith(slot+' '))
    bpy.context.window.scene = scene
    assert scene.render.engine=='BLENDER_WORKBENCH' and scene.display.shading.color_type=='OBJECT'
    # Keep peak memory down on software renderers.
    for other in list(bpy.data.scenes):
        if other!=scene:
            bpy.data.scenes.remove(other)
    bpy.data.orphans_purge(do_recursive=True)
    scene.render.resolution_percentage = 100
    scene.display.render_aa = '5'
    if mode=='tilt':
        align(scene)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(target)
    if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not target.is_file():
        raise RuntimeError('No plate rendered')


if __name__=='__main__':
    main()
