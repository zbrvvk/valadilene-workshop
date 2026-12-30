"""Add two inspection scenes. The town meshes stay linked to scene 01."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

PLATES = (
    ('05 · Town plan', 'Map · Plan', (10, 36, 1), (0, 0, -1), 208, 2496, 2184),
    ('06 · Factory and station', 'Map · Rooftops', (3, 24, 2), (-0.67, 1, -1.07), 199, 2304, 1296),
)


def fine_detail(obj):
    name = obj.name.lower()
    if name.startswith(('cour • parterres | ', "chemin de l'usine | ", "tilleuls | ", "jardin ouest | ")):
        return name.endswith(('if3', 'if0', 'herbec', 'herbes'))
    return name.startswith(('lxxx · cour • brins', 'parvis • herbe |', 'x 11 · gare • friche',
                            'lxxx · pluie au pied des réverbères', 'labyrinthe • prairie | moussem',
                            'labyrinthe • croisements | moussem', 'passerelle • rive ouest | cobble',
                            'labyrinthe • allée | moussem'))


def tint(ob):
    # Object display colour. Main materials and their rendered colours stay intact.
    hint = ob.name.lower()
    mats = ' '.join(slot.name for slot in ob.material_slots).lower()
    if ob.name in ('Canal', 'Canal • eau courante') or any(t in mats for t in
          (' lac', ' eau', 'water', 'canal • eau', ' onde', 'rivière • onde')):
        return (0.105, 0.245, 0.288, 1)
    if any(t in hint for t in ('ель ·', 'épicéa', 'aulne', 'érable', 'pin ', 'pin.', 'fougère',
                               'tilleuls', 'ветви', 'sapin', 'хвоя', 'feuillage', ' conif',
                               'дерев', 'сосна', 'haie', 'ветки', 'подлес', 'лес ·', 'aiguilles')):
        return (0.315, 0.371, 0.344, 1)
    if (hint.startswith(('sol.', 'sol ', 'fond de vallée', 'cour • fond', 'crête ')) or
            any(t in mats for t in ('terre ', 'herbe', 'sol ', 'pelous', 'gazon', 'mousse',
                                     'grass', 'humus', 'prairie', 'herb', 'lichen'))):
        return (0.49, 0.485, 0.424, 1)
    if any(t in mats for t in ('toled', 'tôle', 'zinc', 'plomb', 'bronze', 'acier', 'cuivre',
                                'черепица', 'кровл', 'крыша', 'fonte', 'iron')):
        return (0.56, 0.444, 0.343, 1)
    return (0.85, 0.785, 0.657, 1)


def visible_geometry(town):
    # Workbench draws the Cycles fog volumes as opaque prisms in F12 renders.
    # Link just the visible surface objects into the inspection scenes.
    return {obj for obj in town.view_layers[0].objects
            if obj.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')
            and obj.display_type not in ('WIRE', 'BOUNDS')
            and not obj.hide_render and not obj.hide_viewport and obj.visible_camera and not fine_detail(obj)}


def create(town):
    assert town.name.startswith('01 ') and len(bpy.data.scenes) == 4
    surfaces = bpy.data.collections.new('Map · Shared town surfaces')
    members = visible_geometry(town)
    assert len(members) > 2500
    for ob in sorted(members, key=lambda x: x.name):
        surfaces.objects.link(ob)
        # Interpolating a shared normal across the edges of a rectangular
        # ground slab creates artificial ridges, most visible from above.
        if (ob.type == 'MESH' and ob.name.startswith(('Sol.', 'Canal • assise de prairie', 'Plateforme'))
                and len(ob.data.vertices) == 8 and len(ob.data.polygons) == 12
                and all(max(abs(n) for n in p.normal) > 0.99999 for p in ob.data.polygons)):
            for p in ob.data.polygons:
                p.use_smooth = False
            ob.data.update()
            print('LEVEL', ob.name)
        if all(not slot.material or not slot.material.node_tree or
               not any(n.type == 'OBJECT_INFO' and n.outputs['Color'].is_linked
                       for n in slot.material.node_tree.nodes) for slot in ob.material_slots):
            ob.color = tint(ob)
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
        shade.light = 'FLAT' if name.startswith('05') else 'STUDIO'
        shade.color_type = 'OBJECT'
        shade.single_color = (0.63, 0.59, 0.52)
        shade.show_cavity = True
        shade.cavity_type = 'BOTH'
        shade.cavity_ridge_factor = 1.15
        shade.cavity_valley_factor = 1.45
        shade.curvature_ridge_factor = 0.6
        shade.curvature_valley_factor = 1.25
        scene.display.matcap_ssao_distance = 1.9
        scene.display.matcap_ssao_samples = 12
        shade.show_shadows = False
        shade.shadow_intensity = 0.36
        scene.display.render_aa = 'FXAA'
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'
        scene.view_settings.exposure = -0.46 if name.startswith('05') else 0.37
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
