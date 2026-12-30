"""Repair the covered bridge, dam finishes and view layers in a fresh v84.1 file.

Run in Blender 4.3.2 with --disable-autoexec. No animation or handlers.
"""
import hashlib
import runpy
from pathlib import Path
import sys
import bpy
import numpy as np

BASE = 'cb5f4f1be7e0a92f3909eb23f6bc9bd0828d2733e7d0949e733443d7e34635d3'
RIDGE = '11 · Хребет за колокольней · 179'
OUT = Path('Valadilene-v84.1.blend')
CHECK = Path('v84-geometry.txt')


def fingerprint(exclude=None):
    digest = hashlib.sha256()
    def add(*fields):
        digest.update((repr(fields) + '\n').encode())
    for obj in sorted(bpy.data.objects, key=lambda x: x.name):
        add(obj.name, obj.type, getattr(obj.data, 'name', None),
            tuple(obj.location), tuple(obj.rotation_euler), tuple(obj.scale),
            obj.hide_viewport, obj.hide_render, obj.visible_camera)
        if obj.type == 'CAMERA':
            d = obj.data
            add(d.lens, d.shift_x, d.shift_y, d.clip_start, d.clip_end,
                d.sensor_width, d.sensor_height, d.sensor_fit)
    for mesh in sorted(bpy.data.meshes, key=lambda x: x.name):
        if mesh == exclude:
            continue
        add(mesh.name, [m.name if m else None for m in mesh.materials])
        for attr, prop, width, dtype in (
            ('vertices', 'co', 3, np.float32), ('edges', 'vertices', 2, np.int32),
            ('loops', 'vertex_index', 1, np.int32), ('polygons', 'loop_start', 1, np.int32),
            ('polygons', 'material_index', 1, np.int32),
        ):
            data = getattr(mesh, attr)
            add(attr, prop, len(data))
            arr = np.empty(len(data) * width, dtype=dtype)
            data.foreach_get(prop, arr)
            digest.update(arr)
    return digest.hexdigest()


def layers(node):
    yield node
    for child in node.children:
        yield from layers(child)


def ridge(scene):
    layer, = (n for n in layers(scene.view_layers[0].layer_collection) if n.name == RIDGE)
    assert len(layer.collection.all_objects) == 1
    return layer


def setup(town):
    assert len(bpy.data.scenes) == 3 and town.camera.name.startswith('067 ')
    assert not ridge(town).exclude
    sky = town.copy()
    sky.name = '04 · Church skyline · 179'
    sky.camera, = (x for x in sky.objects if x.type == 'CAMERA' and x.name.startswith('179 '))
    ridge(town).exclude = True
    town['skyline'] = 'Use scene 04 for camera 179. Other camera views belong here or in the street studies.'
    sky['skyline'] = 'Only for camera 179. Objects are shared with scene 01. Use scene 01 for editing.'
    for scene in (town, sky):
        scene.render.filepath = '//renders/'
        scene.render.resolution_x = 1440
        scene.render.resolution_y = 1080
        scene.render.resolution_percentage = 100
        scene.cycles.samples = 40
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.024
        scene.cycles.adaptive_min_samples = 8
        scene.cycles.use_denoising = True
        # Smooth only the noisy mist factor from the Object Index mask.
        tree = scene.node_tree
        mix = tree.nodes['Mix']
        assert mix.type == 'MIX_RGB' and mix.inputs[0].is_linked
        source = mix.inputs[0].links[0].from_socket
        blur = tree.nodes.new('CompositorNodeBlur')
        blur.label = 'Soften mist mask'
        blur.location = (mix.location.x - 190, mix.location.y + 190)
        blur.filter_type = 'GAUSS'
        blur.size_x = blur.size_y = 9
        tree.links.new(source, blur.inputs[0])
        tree.links.new(blur.outputs[0], mix.inputs[0])
    area = max((a for a in bpy.context.screen.areas if a.type == 'VIEW_3D'), key=lambda a: a.width)
    space = area.spaces.active
    space.shading.type = 'SOLID'
    space.shading.light = 'STUDIO'
    space.shading.color_type = 'SINGLE'
    space.shading.single_color = (0.68, 0.65, 0.60)
    space.shading.show_cavity = True
    space.shading.cavity_type = 'SCREEN'
    space.shading.curvature_valley_factor = 1.4
    space.overlay.show_overlays = False
    space.clip_end = 650
    space.show_region_ui = False
    space.use_local_camera = False
    space.camera = town.camera
    space.region_3d.view_perspective = 'CAMERA'
    space.region_3d.view_camera_offset = (0, 0)
    space.region_3d.view_camera_zoom = 12
    town.camera.data.passepartout_alpha = 0.92
    bpy.context.view_layer.objects.active = town.camera
    bpy.context.view_layer.update()


def validate(town):
    assert len(bpy.data.scenes) == 4 and len(town.objects) == 5293
    sky, = (s for s in bpy.data.scenes if s.name.startswith('04 '))
    assert sky.camera.name.startswith('179 ') and town.camera.name.startswith('067 ')
    assert ridge(town).exclude and not ridge(sky).exclude
    backdrop = ridge(town).collection.all_objects[0]
    assert backdrop.name not in town.view_layers[0].objects
    assert backdrop.name in sky.view_layers[0].objects
    assert set(sky.objects) == set(town.objects)
    for scene in (town, sky):
        assert scene.node_tree.nodes['Render Layers'].scene == scene
        assert scene.node_tree.nodes['Mix'].inputs[0].links[0].from_node.type == 'BLUR'
        assert (scene.render.resolution_x, scene.render.resolution_y) == (1440, 1080)
    disabled, = (c for c in bpy.data.collections if c.name.startswith('99 '))
    assert disabled.hide_render and disabled.hide_viewport
    assert not any((bpy.data.texts, bpy.data.sounds, bpy.data.movieclips, bpy.data.libraries))
    assert not any(c.background_images for c in bpy.data.cameras)
    assert not any(bpy.utils.blend_paths(absolute=False))
    assert len(bpy.data.cameras) == 60 and len(bpy.data.meshes) == 3775
    mesh = bpy.data.objects['Rivière • relief | cuivre'].data
    assert (len(mesh.vertices), len(mesh.polygons)) == (5444, 7632)
    assert CHECK.read_text().strip() == fingerprint()
    print('VERIFIED', town.name, sky.name, CHECK.read_text().strip())


main = bpy.context.scene
assert main.name.startswith('01 ') and bpy.app.version == (4, 3, 2)
mode, = sys.argv[sys.argv.index('--') + 1:]
if mode == 'build':
    with open(bpy.data.filepath, 'rb') as src:
        assert hashlib.file_digest(src, 'sha256').hexdigest() == BASE
    assert not OUT.exists() and not OUT.is_symlink()
    assert fingerprint() == 'e752740ca97bb38b8a2679cf7dbfd56f356fa886deb386cd8ab94a32fb44e7c9'
    copper = bpy.data.objects['Rivière • relief | cuivre'].data
    before = fingerprint(exclude=copper)
    setup(main)
    runpy.run_path(str(Path(__file__).with_name('bridge_copper.py')))['clean']()
    runpy.run_path(str(Path(__file__).with_name('dam_finish.py')))
    assert before == fingerprint(exclude=copper)
    print('UNCHANGED', before)
    CHECK.write_text(fingerprint() + '\n')
    validate(main)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()), compress=True, copy=True)
elif mode == 'check':
    validate(main)
else:
    raise ValueError('Choose build or check')
