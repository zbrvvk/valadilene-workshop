"""Render a controlled comparison of the wing and the hall.

Run this optional study in a disposable background session. It links
a subset of objects, leaves the source files alone and writes PNGs.
Use the saved lenses for 067 and 173, plus a new parallel view for depth.
"""
import bpy
from mathutils import Vector
from pathlib import Path
import sys

HALL = 'Manufacture • façade de la rivière | '
WING = 'Manufacture • tour des eaux | '
END = 'Hall · End bay masonry'


def colour(name):
    if name.endswith('| verreV'):
        return (.04,.41,.55,1.)
    if name.startswith(WING):
        if name.endswith('fonteV'):
            return (.28,.095,.046,1.)
        return (.73,.33,.135,1.)
    if name.endswith(('fonteV','ardoise')):
        return (.082,.127,.152,1.)
    if name.endswith('cuivreV'):
        return (.30,.23,.13,1.)
    return (.63,.566,.443,1.)


def show(scene, out):
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.use_compositing = False
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = 'PNG'
    scene.world = bpy.data.worlds.new('Sketch')
    scene.world.color = (.79,.76,.69)
    shade = scene.display.shading
    shade.light = 'STUDIO'
    shade.color_type = 'OBJECT'
    shade.show_cavity = True
    shade.cavity_type = 'BOTH'
    shade.cavity_ridge_factor = 1.
    shade.cavity_valley_factor = 1.2
    shade.curvature_ridge_factor = .5
    shade.curvature_valley_factor = .9
    shade.show_shadows = False
    scene.display.render_aa = '8'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = .2
    for o in scene.objects:
        if o.type == 'MESH':
            o.color = colour(o.name)
    data = bpy.data.cameras.new('Study')
    data.type = 'ORTHO'
    data.ortho_scale = 22
    eye = bpy.data.objects.new('Study',data)
    scene.collection.objects.link(eye)
    centre = Vector((29,-39,4.4))
    eye.location = centre + Vector((-21,-11,33))
    eye.rotation_euler = (centre-eye.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    for number in ('067','173','Study'):
        scene.camera, = [o for o in scene.objects if o.type=='CAMERA' and
                         (o.name.startswith(number+' ·') or o.name==number)]
        scene.render.filepath = str(out / (number+'.png'))
        bpy.ops.render.render(write_still=True,scene=scene.name)


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('Use a new Blender background session')
    src, out = [Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:]]
    out.mkdir(exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(src)) as (data, chosen):
        chosen.objects = [n for n in data.objects
                          if n.startswith((WING,HALL,'067 ·','173 ·')) or n == END]
    scene = bpy.context.scene
    for obj in chosen.objects:
        if obj.type=='CAMERA' or obj.name.startswith((WING,HALL)) or obj.name == END:
            scene.collection.objects.link(obj)
    show(scene,out)
