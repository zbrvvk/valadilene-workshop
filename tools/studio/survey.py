"""Read the public community scene to select cameras and check dimensions."""
import bpy
import json
from mathutils import Vector

def vec(v):
    return [round(float(x), 4) for x in v]

print('STUDIO', bpy.app.version)
for s in bpy.data.scenes:
    print('SCENE',s.name,len(s.objects),s.render.engine,s.render.resolution_x,s.render.resolution_y,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure, s.render.pixel_aspect_x,s.render.pixel_aspect_y)
    if len(s.objects)<100:
        continue
    for c in s.collection.children_recursive:
        print('GROUP',c.name,len(c.objects),c.hide_render,c.hide_viewport)
    for o in s.objects:
        if o.type=='CAMERA':
            print('CAM',o.name,vec(o.location),vec(o.rotation_euler),o.data.lens,o.data.shift_x,o.data.shift_y, o.data.clip_end)
        if o.type=='MESH' and any(x in o.name.lower() for x in ('allée','pont','grille','escalier','cimetière','fenêtre','enseigne')):
            points=[o.matrix_world @ Vector(p) for p in o.bound_box]
            print('BOX',o.name,vec(map(min,zip(*points))),vec(map(max,zip(*points))))
