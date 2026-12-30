"""Build the canal and four gallery views in Blender 4.3.2."""
from pathlib import Path
import hashlib
import runpy
import sys
import bpy
import numpy as np
from mathutils import Vector

SOURCE = '9ca6a63470ebd10ca4c5c17e9c79eb076c5aeb95123f84139102f3bf675ac9df'
GEOMETRY = 'bd1df4941e9441afc3feccd32a8a1069ac07eb896c0b122f034417f5053a8627'
OUT = Path('Valadilene-v84.3.blend')
CHECK = Path('v84.3-geometry.txt')
VIEWS = (
    ('07 · Main street', 'street'),
    ('08 · Grand Hôtel', 'hotel'),
    ('09 · Covered bridge', 'bridge'),
    ('10 · Station clock', 'station'),
)


def load(name):
    return runpy.run_path(str(Path(__file__).with_name(name)))


def visible(town):
    return {o for o in town.view_layers[0].objects
            if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')
            and o.display_type not in ('WIRE', 'BOUNDS')
            and not o.hide_render and not o.hide_viewport and o.visible_camera}


def gallery(town):
    shared = bpy.data.collections.new('Gallery · Town surfaces')
    members = visible(town)
    print('SHARED', len(members))
    for ob in sorted(members, key=lambda x: x.name):
        shared.objects.link(ob)
    for name, key in VIEWS:
        scene = bpy.data.scenes.new(name)
        scene.collection.children.link(shared)
        recipe = stills['RECIPES'][key]
        cam = stills['camera'](town, recipe)
        scene.collection.objects.link(cam)
        town.collection.objects.unlink(cam)
        cam.name = cam.data.name = 'Gallery · ' + key.title()
        cam.data.passepartout_alpha = 0.88
        scene.camera = cam
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.use_nodes = False
        scene.render.use_compositing = False
        scene.render.resolution_x = 1920
        scene.render.resolution_y = 1080
        scene.render.resolution_percentage = 100
        scene.render.filepath = '//renders/'
        scene.render.image_settings.file_format = 'PNG'
        shade = scene.display.shading
        shade.light = 'STUDIO'
        shade.color_type = 'SINGLE'
        shade.single_color = (0.62, 0.585, 0.54)
        shade.show_cavity = True
        shade.cavity_type = 'BOTH'
        shade.cavity_ridge_factor = 1.1
        shade.cavity_valley_factor = 1.55
        shade.curvature_ridge_factor = 0.62
        shade.curvature_valley_factor = 1.2
        scene.display.matcap_ssao_distance = 0.28
        scene.display.matcap_ssao_samples = 12
        shade.show_shadows = False
        scene.display.render_aa = 'FXAA'
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'
        scene.view_settings.exposure = 0.18
        scene.view_layers[0].objects.active = cam


def validate(town):
    assert town.name.startswith('01 ') and len(town.objects) == 5293
    assert len(bpy.data.meshes) == 3775 and len(bpy.data.cameras) == 66 and len(bpy.data.scenes) == 10
    assert not any((bpy.data.texts, bpy.data.sounds, bpy.data.movieclips, bpy.data.libraries))
    assert not any(c.background_images for c in bpy.data.cameras)
    assert not any(bpy.utils.blend_paths(absolute=False))
    disabled, = (c for c in bpy.data.collections if c.name.startswith('99 '))
    assert disabled.hide_render and disabled.hide_viewport
    assert town.camera.name.startswith('067 ')
    assert np.max(np.abs(stone['settle'](town, False) - 0.00002)) < 1e-6
    assert stone['faces'](town, False) == (3544, 0)
    assert town.objects['Pont • voûte | voiePont'].data.materials[0].name == 'Canal · Stone courses · 102'
    members = visible(town)
    for name, key in VIEWS:
        scene = bpy.data.scenes[name]
        bpy.context.window.scene = scene
        bpy.context.view_layer.update()
        cam = scene.camera
        recipe = stills['RECIPES'][key]
        assert cam.name == 'Gallery · ' + key.title() and cam.name not in town.objects
        assert set(scene.objects) == set(scene.view_layers[0].objects) == members | {cam}
        assert (cam.matrix_world.translation - Vector(recipe['eye'])).length < 0.0001
        assert (Vector(cam.rotation_euler) - Vector(recipe['rotation'])).length < 0.00001
        assert abs(cam.data.lens - recipe['lens']) < 0.00001
        assert cam.data.sensor_width == 36 and not cam.data.shift_x and not cam.data.shift_y
        assert scene.render.engine == 'BLENDER_WORKBENCH'
        assert (scene.render.resolution_x, scene.render.resolution_y) == (1920, 1080)
        print('PLATE', name, cam.name, len(scene.objects))
    bpy.context.window.scene = town
    bpy.context.view_layer.update()
    assert fingerprint() == CHECK.read_text().strip()
    print('VALIDATED', CHECK.read_text().strip())


if __name__ == '__main__':
    town = bpy.context.scene
    assert town.name.startswith('01 ') and bpy.app.version == (4, 3, 2)
    mode, = sys.argv[sys.argv.index('--') + 1:]
    fingerprint = load('geometry_digest.py')['fingerprint']
    stone = load('bridge_stone.py')
    stills = load('stills.py')
    if mode == 'build':
        with open(bpy.data.filepath, 'rb') as src:
            assert hashlib.file_digest(src, 'sha256').hexdigest() == SOURCE
        for path in (OUT, CHECK):
            assert not path.exists() and not path.is_symlink()
        assert fingerprint() == GEOMETRY
        labels = list(stone['STONE']) + ['voûte | voiePont', 'chaussée | mousse',
                                         'chaussée | écorce', 'chaussée | rouillePont']
        edited = [town.objects['Pont • ' + n].data for n in labels]
        edited.extend(town.objects['Relief • pont et berges | '+n].data for n in stone['BANK'])
        before = fingerprint(exclude=edited)
        stone['apply'](town)
        gallery(town)
        extra = [bpy.data.scenes[name].camera.name for name, _ in VIEWS]
        assert fingerprint(exclude=edited, skip_objects=extra) == before
        CHECK.write_text(fingerprint() + '\n')
        validate(town)
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()), compress=True, copy=True)
    elif mode == 'check':
        validate(town)
    else:
        raise ValueError('Choose build or check')
