"""Render a geometry check with the same canopy in copper in three views."""
import bpy
import sys
from pathlib import Path

out = Path('proofs').resolve()
out.mkdir(exist_ok=True)
mode, side, quality, *views = sys.argv[sys.argv.index('--')+1:]
for key in views:
    sid = {'145':'02', '146':'03'}.get(key, '01')
    s, = (s for s in bpy.data.scenes if s.name.startswith(sid+' '))
    bpy.context.window.scene = s
    s.camera, = (o for o in s.objects if o.type == 'CAMERA' and o.name.startswith(key+' '))
    s.render.engine = 'BLENDER_WORKBENCH'
    s.render.use_compositing = False
    s.render.use_sequencer = False
    s.render.use_border = False
    s.render.resolution_percentage = 100
    s.render.resolution_x = int(side)
    s.render.resolution_y = int(side)*3//4
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 96
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.view_settings.exposure = 0
    s.view_settings.gamma = 1
    shade = s.display.shading
    shade.light = 'STUDIO'
    shade.color_type = 'OBJECT'
    shade.show_shadows = False
    shade.show_cavity = True
    shade.cavity_type = 'BOTH'
    shade.curvature_ridge_factor = 1.12
    shade.curvature_valley_factor = 1.5
    shade.show_object_outline = False
    shade.show_specular_highlight = False
    s.display.render_aa = '16'
    for o in s.objects:
        if o.type not in {'MESH', 'CURVE', 'FONT'}:
            continue
        if o.display_type in ('WIRE','BOUNDS'):
            o.hide_render = True
        o.color = (0.32, 0.39, 0.44, 1)
        if o.name == 'Manufacture • auvent | fonteV':
            o.color = (1.0, 0.217, 0.024, 1)
        elif o.name.startswith(('Manufacture • vantaux |',)):
            o.color = (0.065, 0.16, 0.19, 1)
    s.render.filepath = str(out/('cycles'+key+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)
