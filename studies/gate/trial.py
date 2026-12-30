"""Make an isolated two-scene layout study. Run with factory startup, see README."""
from pathlib import Path
import sys
import math
import bpy
from mathutils import Matrix, Vector

# Each move is a rigid rotation about world Z followed by XY translation.
# These offsets are a test fixture. They are not surveyed game distances.
GROUPS = {
    'Hotel': (('Hôtel • mur ', 'Hôtel • vantaux ', 'Hôtel • marquise ', 'Hôtel • lanternes ',
               'Hôtel • pavage ', 'Hôtel • toiture', 'Hôtel • revers', 'Hôtel • banc '), (0, 56, 0)),
    'Bakery': (('Grand-Rue • Boulangerie ', 'Grand-Rue • Maison aux trois baies ',
                'Grand-Rue • Ruelle gauche ', 'Grand-Rue • Maisons en retrait '), (0, 0, 0)),
    'Notary': (('Étude • perron ', 'Étude • double porte ', 'Étude • portier ',
                'Étude • banc ', 'Étude • maçonnerie ', 'Étude • lanterne '), (180, -56, -16)),
    'Estate': (('Battant ', 'Pile 1 |', 'Pile -1 |', '061 · ', 'Seuil |', 'Cour • Bassin ',
                'Cour • Vasque', 'Cour • Vigie', 'Cour • Réverbères', 'Manufacture • ',
                '13 · Fabrique • rosace', 'Manoir • façade', 'Manoir • entrée ', 'Parvis • porches ',
                'Parvis • halle | brickS', 'Parvis • halle | paneS', 'Parvis • halle | roadS',
                'Allée.002', 'Allée.019', 'Allée.020', 'Allée.021'),
               (180, -14, -16)),
    'Bridge': (('Pont • chaussée ', 'Pont • ferronnerie ', 'Pont • tablier ',
                'Façade et campanile '), (0, 0, 0)),
}
KEYS = {
    'hotel': 'Hôtel • vantaux | ',
    'bakery': 'Grand-Rue • Boulangerie | glaceD',
    'notary': 'Étude • perron | escalier',
    'gate': 'Battant 1 | panel',
    'gate2': 'Battant -1 | panel',
    'fountain': 'Cour • Vasque | marbre',
    'rose': '13 · Fabrique • rosace',
    'manor': 'Manoir • façade | brique',
    'station': 'Parvis • halle | brickS',
    'bridge': 'Pont • chaussée | ',
}


def transfer(move):
    angle, x, y = move
    result = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(angle), 4, 'Z')
    assert abs(result.to_3x3().determinant() - 1) < 1e-5
    return result


def classify(name):
    return next((key for key, (prefix, _) in GROUPS.items() if name.startswith(prefix)), None)


def centre(objects, prefix):
    coords = [obj.matrix_world @ Vector(pt) for name, obj in objects.items()
              if name.startswith(prefix) for pt in obj.bound_box]
    if not coords:
        raise ValueError('Missing anchor ' + prefix)
    return Vector([(max(axis) + min(axis)) / 2 for axis in zip(*coords)])


def annotate(scene, pts, proposed):
    """Keep conjectural paving and keys separate from imported meshes."""
    group = bpy.data.collections.new(scene.name[0] + ' / Diagram only')
    scene.collection.children.link(group)

    def material(label, colour):
        mat = bpy.data.materials.new(label)
        mat.diffuse_color = (*colour, 1)
        return mat

    ink = material('Ink', (0.012, 0.025, 0.034))
    road = material('Hypothetical street', (0.72, 0.58, 0.37))
    ground = material('Paper', (0.89, 0.85, 0.76))
    estate = material('Estate', (0.20, 0.38, 0.37))
    houses = material('Houses', (0.48, 0.25, 0.14))
    for obj in list(scene.objects):
        if obj.type != 'MESH':
            continue
        key = classify(obj.name[4:])
        mat = estate if key == 'Estate' else houses
        obj.color = mat.diffuse_color

    def flat(label, x, y, w, h, z, mat):
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata([(x + i*w/2, y + j*h/2, z) for i,j in
                          [(-1,-1), (1,-1), (1,1), (-1,1)]], [], [(0,1,2,3)])
        obj = bpy.data.objects.new(label, mesh)
        group.objects.link(obj)
        obj.color = mat.diffuse_color
        mesh.materials.append(mat)

    def label(body, x, y, size=3.3):
        font = bpy.data.curves.new(body, 'FONT')
        font.body = body
        font.align_x = 'CENTER'
        font.align_y = 'CENTER'
        font.size = size
        obj = bpy.data.objects.new(body, font)
        obj.location = (x, y, 22)
        group.objects.link(obj)
        obj.color = ink.diffuse_color
        font.materials.append(ink)

    mid = scene.camera.location.y
    flat('Background', 0, mid, 250, 240, -6, ground)
    flat('Test road', -27, -8, 83, 7, -0.4, road)
    label('MAIN STREET', -36, -8, 2.1)
    label('Bridge', 34, -1)
    label('Church', 69, 24)
    label('B   /   Across the street' if proposed else 'A   /   Current positions', -6, mid + 87, 4.6)
    label('Selected meshes only   /   street width assumed   /   +Y up', 0, mid - 89, 2.6)
    for tag, key, dy in [('Hotel', 'hotel', 19), ('Bakery', 'bakery', 15),
                         ('Notary', 'notary', 16 if proposed else -14),

                         ('Factory', 'rose', -25 if proposed else 25),
                         ('Manor', 'manor', -13 if proposed else 13),
                         ('Station', 'station', -33 if proposed else 33),
                         ('Fountain', 'fountain', -14 if proposed else 14)]:
        label(tag, pts[key].x, pts[key].y + dy)
    label('Gate', pts['gate'].x + 7, pts['gate'].y + (-5 if proposed else 5))
    scene.display.shading.color_type = 'OBJECT'
    scene.display.shading.show_shadows = False
    scene.display.shading.light = 'FLAT'
    scene.view_settings.view_transform = 'Standard'
    scene.display.shading.cavity_type = 'WORLD'


def build(source, proposed):
    title = 'B - Crossing test' if proposed else 'A - Current positions'
    scene = bpy.data.scenes.new(title)
    bpy.context.window.scene = scene
    groups = {}
    for key in GROUPS:
        collection = bpy.data.collections.new(title[0] + ' / ' + key)
        scene.collection.children.link(collection)
        groups[key] = collection
    objects = {}
    for old in source:
        key = classify(old.name)
        if not key or old.type != 'MESH' or old.hide_render:
            continue
        move = transfer(GROUPS[key][1]) if proposed else Matrix.Identity(4)
        obj = bpy.data.objects.new(title[0] + ' / ' + old.name, old.data)
        groups[key].objects.link(obj)
        obj.matrix_world = move @ old.matrix_world
        objects[old.name] = obj
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1450
    scene.render.resolution_percentage = 100
    camera = bpy.data.cameras.new(title)
    camera.type = 'ORTHO'
    camera.ortho_scale = 210
    scene.camera = bpy.data.objects.new(title, camera)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = (0, -60 if proposed else 45, 185)
    camera.clip_end = 400
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'OBJECT'
    scene.display.shading.show_cavity = True
    bpy.context.view_layer.update()
    pts = {k: centre(objects, prefix) for k, prefix in KEYS.items()}
    pts['gate'] = (pts['gate'] + pts.pop('gate2')) / 2
    for k, p in pts.items():
        print(title[0], k, [round(v, 2) for v in p])
    annotate(scene, pts, proposed)
    return scene, pts


def audit(p):
    # X increases toward the church bridge. Y = -8 is a test street axis.
    def left(key):
        return p[key].y > -8
    order = ['notary', 'bakery', 'hotel', 'bridge']
    return {
        'ordered': all(p[a].x < p[b].x for a, b in zip(order, order[1:])),
        'frontage': all(left(k) for k in order[:3]),
        'across': left('gate') != left('hotel'),
        'inward': p['fountain'].y < p['gate'].y < -8,
        'rose forward on right from gate longitude': p['rose'].x > p['gate'].x and not left('rose'),
    }


def main():
    src, dst = map(Path, sys.argv[sys.argv.index('--') + 1:])
    if bpy.data.filepath or dst.exists() or dst.suffix != '.blend' or src.resolve() == dst.resolve():
        raise ValueError('Use factory startup and a fresh output path')
    base = bpy.context.scene
    with bpy.data.libraries.load(str(src.resolve()), link=False) as (library, loaded):
        loaded.objects = [name for name in library.objects if classify(name)]
    source = [obj for obj in loaded.objects if obj]
    for item in source:
        base.collection.objects.link(item)
    bpy.context.view_layer.update()
    _, a = build(source, False)
    scene, b = build(source, True)
    print('A', audit(a))
    print('B', audit(b))
    assert not audit(a)['across'] and all(audit(b).values())
    for key in ('rose', 'fountain', 'manor', 'station'):
        assert (transfer(GROUPS['Estate'][1]) @ a[key] - b[key]).length < 0.001
    # Save mesh studies only. The two scenes share mesh data.
    bpy.data.scenes.remove(base)
    for original in source:
        if original.users == 0:
            bpy.data.objects.remove(original)
    bpy.data.orphans_purge(do_recursive=True)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.light = 'FLAT'
            area.spaces.active.shading.color_type = 'OBJECT'
    assert bpy.context.scene == scene
    bpy.ops.wm.save_as_mainfile(filepath=str(dst.resolve()), compress=True)


if __name__ == '__main__':
    main()
