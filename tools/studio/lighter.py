"""Add two inspection scenes. The town meshes stay linked to scene 01."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

PLATES = (
    ('05 · Town plan', 'Map · Plan', (10, 36, 1), (0, 0, -1), 208, 2496, 2184),
    ('06 · Factory and station', 'Map · Rooftops', (3, 24, 2), (-0.67, 1, -1.07), 199, 2304, 1296),
)


def visible_geometry(town):
    # Workbench draws the Cycles fog volumes as opaque prisms in F12 renders.
    # Link just the visible surface objects into the inspection scenes.
    return {obj for obj in town.view_layers[0].objects
            if obj.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')
            and obj.display_type not in ('WIRE', 'BOUNDS')
            and not obj.hide_render and not obj.hide_viewport and obj.visible_camera}


def create(town):
    assert town.name.startswith('01 ') and len(bpy.data.scenes) == 4
    surfaces = bpy.data.collections.new('Map · Shared town surfaces')
    members = visible_geometry(town)
    assert len(members) > 2500
    for ob in sorted(members, key=lambda x: x.name):
        surfaces.objects.link(ob)
    print('LINKED', len(members))
    for name, title, focus, direction, width, x, y in PLATES:
        scene = bpy.data.scenes.new(name)
        scene.collection.children.link(surfaces)
        assert scene.name == name and title not in bpy.data.objects
        camera = bpy.data.objects.new(title, bpy.data.cameras.new(title))
        scene.collection.objects.link(camera)
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = width
        camera.data.sensor_fit = 'HORIZONTAL'
        camera.data.clip_start = 0.1
        camera.data.clip_end = 580
        camera.data.passepartout_alpha = 0.94
        camera.location = Vector(focus) - Vector(direction).normalized() * 190
        if name.startswith('06'):
            camera.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
        scene.camera = camera
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.use_nodes = False
        scene.render.use_compositing = False
        scene.render.resolution_x = x
        scene.render.resolution_y = y
        scene.render.resolution_percentage = 100
        scene.render.filepath = '//renders/'
        scene.render.image_settings.file_format = 'PNG'
        shade = scene.display.shading
        shade.light = 'STUDIO'
        shade.color_type = 'SINGLE'
        shade.single_color = (0.63, 0.59, 0.52)
        shade.show_cavity = True
        shade.cavity_type = 'WORLD'
        shade.cavity_ridge_factor = 1.15
        shade.cavity_valley_factor = 1.9
        scene.display.matcap_ssao_distance = 1.2
        scene.display.matcap_ssao_samples = 12
        shade.show_shadows = False
        shade.shadow_intensity = 0.36
        scene.display.render_aa = 'FXAA'
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'
        scene.view_settings.exposure = 0
        scene.view_settings.gamma = 1
        scene.view_layers[0].objects.active = camera
    check(town)


def check(town):
    assert len(bpy.data.scenes) == 6 and len(bpy.data.cameras) == 62
    assert town.camera.name.startswith('067 ') and town.render.engine == 'CYCLES'
    for name, title, focus, direction, width, x, y in PLATES:
        scene = bpy.data.scenes[name]
        bpy.context.window.scene = scene
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()
        camera = scene.camera
        assert camera.name == title and camera.data.type == 'ORTHO'
        assert camera.data.ortho_scale == width and camera.data.sensor_fit == 'HORIZONTAL'
        assert (camera.matrix_basis.translation + Vector(direction).normalized()*190 - Vector(focus)).length < 0.00005
        assert camera.name not in town.objects
        assert set(scene.objects) == visible_geometry(town) | {camera}
        assert set(scene.view_layers[0].objects) == visible_geometry(town) | {camera}
        assert (scene.render.resolution_x, scene.render.resolution_y) == (x, y)
        assert scene.render.engine == 'BLENDER_WORKBENCH' and not scene.render.use_compositing
        if name.startswith('05'):
            cam = camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
            assert (cam.matrix_world.translation - Vector((10, 36, 191))).length < 0.00005
            angles = [o for o in town.objects if o.type == 'CAMERA']
            assert len(angles) == 58
            for obj in angles:
                p = obj.matrix_basis.translation
                u, v, z = world_to_camera_view(scene, cam, p)
                assert 0 < u < 1 and 0 < v < 1 and z > 0
                assert abs(u*x - 12*(p.x+94)) < 0.002
                assert abs((1-v)*y - 12*(127-p.y)) < 0.002
            print('PLAN: verified all 58 camera positions.')
        print('MAP', scene.name, camera.name, x, y)
    bpy.context.window.scene = town
    bpy.context.view_layer.update()
