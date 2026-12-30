"""Seat the Grand-Rue building shells. Preserve the full street study.

The isolated shafts in the bench mesh are absent from the 053 forecourt.
Keep both complete three-light standards and the canopied entrance intact.
Run on the main scene after the street study has been separated.
"""
import bmesh
import bpy
from mathutils import Vector


WALLS = {
    'Grand-Rue • Boulangerie | chamois': 12,
    'Grand-Rue • Maison aux trois baies | chamois': 12,
    'Retour • Maison aux trois baies | 2': 24,
    'Grand-Rue • Maison aux trois baies | chaume': 6,
    'Grand-Rue • Maisons en retrait | chaume': 12,
    'Hôtel • mur | htStone': 8,
    'Hôtel • retour | htStone': 4,
    'Hôtel • refend': 4,
    'Hôtel • refend.001': 4,
    'Hôtel • revers': 4,
    'Grand-Rue • Boulangerie | pierreD': 4,
    'Grand-Rue • Maison aux trois baies | brunD': 4,
}
# Lower only the underside of the central bakery step and the recessed pad
# under the next house's stone sill. The bakery side door has its own pad
# already bedded in the paving. Keep all walking surfaces at their old Z.
STEPS = {
    'Grand-Rue • Boulangerie | pierreD': (772, .021795),
    'Grand-Rue • Maison aux trois baies | brunD': (3684, -.008975),
}
POSTS = 'XIV 07 · Grand-Rue • banc et consoles'
STUDY = 'Study 101 · ' + POSTS
GROUND = ('Sol.003', 'Canal • assise de prairie')


def _feet(obj):
    if obj.parent or obj.modifiers or obj.data.shape_keys:
        raise ValueError('Expected static geometry on ' + obj.name)
    world = obj.matrix_basis
    points = [(v.index, world @ v.co) for v in obj.data.vertices]
    # Leave the existing deeper footing (-.08974) and plinth alone.
    keep = [(i, p) for i, p in points if -.07 < p.z < .06]
    count, target = WALLS[obj.name], -.060
    if obj.name in STEPS:
        start, z0 = STEPS[obj.name]
        keep = [(i, p) for i, p in keep if start <= i < start + count and
                min(abs(p.z - z0), abs(p.z - target)) < .00001]
    if len(keep) != count:
        raise ValueError(f'{obj.name}: expected {count} base vertices, got {len(keep)}')
    return keep, target


def _deck(obj, p):
    # Object-space ray casting works even when the active scene changes.
    m = obj.matrix_basis
    inv = m.inverted()
    origin = inv @ Vector((p.x, p.y, .30))
    direction = inv.to_3x3() @ Vector((0, 0, -1))
    hit, co, _, _ = obj.ray_cast(origin, direction)
    return (m @ co).z if hit else float('-inf')


def _bench_only():
    obj = bpy.context.scene.objects[POSTS]
    original = bpy.data.objects[STUDY]
    if obj.parent or obj.modifiers or obj.data.shape_keys:
        raise ValueError('Expected a static bench mesh')
    if len(original.data.vertices) != 760 or len(obj.data.vertices) != 760:
        raise ValueError('Unexpected bench or study topology')
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        shafts = []
        for v in bm.verts:
            x, y, z = obj.matrix_basis @ v.co
            if (-11.0 < x < -10.6 or -8.0 < x < -7.6) and .20 < y < .51 and .03 < z < 2.59:
                shafts.append(v)
            elif x > -27.9:
                raise ValueError('Unexpected geometry near hotel')
        if len(shafts) != 384 or {v.index for v in shafts} != set(range(376, 760)):
            raise ValueError('Expected two separate 192-vertex posts')
        if any(min(v.index for v in edge.verts) < 376 <= max(v.index for v in edge.verts)
               for edge in bm.edges):
            raise ValueError('Posts connected to bench')
        bmesh.ops.delete(bm, geom=shafts, context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _verify_bench(obj):
    original = bpy.data.objects[STUDY].data
    data = obj.data
    assert len(data.vertices) == 376 and len(original.vertices) == 760
    for v in data.vertices:
        assert (v.co - original.vertices[v.index].co).length < .000001
    def faces(mesh):
        return [(tuple(p.vertices), p.material_index, p.use_smooth)
                for p in mesh.polygons if max(p.vertices) < 376]
    assert faces(data) == faces(original)


def check():
    objects = bpy.context.scene.objects
    _verify_bench(objects[POSTS])
    checked = 0
    for name in WALLS:
        points, target = _feet(objects[name])
        for _, point in points:
            z = max(_deck(objects[key], point) for key in GROUND)
            if abs(point.z - target) > .00002 or not .001 < z - point.z < .012:
                raise ValueError(f'{name}: invalid contact at {tuple(point)}, deck {z}')
            checked += 1
    print('Grand-Rue base vertices in contact:', checked)


def build():
    objects = bpy.context.scene.objects
    for name in WALLS:
        obj = objects[name]
        points, target = _feet(obj)
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        inv = obj.matrix_basis.inverted()
        for i, p in points:
            p.z = target
            obj.data.vertices[i].co = inv @ p
        obj.data.update()
    _bench_only()
    bpy.context.view_layer.update()
    check()
    return {*WALLS, POSTS}
