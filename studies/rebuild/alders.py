"""Restore whole alder crowns from the source kept by assemble.fragments.

Run after the shared conifer trunks have been grounded. Material meshes
follow planting order. Keep the same trees across all materials, including
leaves that crossed a district boundary. All omissions remain in reserve.
"""
import bpy
import bmesh
from mathutils import Vector

BASE = 'Relief • lisières | '
STEMS = BASE + 'branches'
FIRST = 724 * 8  # retained conifers, including fitted roots
# Each source alder comprises ten trunk vertices and eight limbs of eight.
# Source trees 24, 34 and 36 (zero-based) were excluded with the old street.
# Tree 29, inside the boiler-house wall, remains entirely in reserve.
# The three ranges are estate, bridge, and a small shift of the estate tree
# beside the gallery. Ranges for each mesh are disjoint and end-exclusive.
WOOD = (9054, ((8018, 8314), (8388, 8536), (8610, 8684), (8758, 8832)),
        ((8906, 9054),), ((8536, 8610),))
LEAVES = (
    (3470, ((3050, 3338),), (), ()),
    (5266, ((4084, 4670),), (), ((4670, 4840),)),
    (5224, ((4362, 4764),), (), ((4764, 4931),)),
    (3444, ((2033, 2370), (2773, 3113)), ((3222, 3444),), ((2630, 2773),)),
    (1370, ((498, 675), (797, 1030)), ((1030, 1370),), ()),
    (1312, ((313, 443), (527, 914)), ((914, 1312),), ()),
)
# Interpretive clearance for tree 32. Keep its entire crown together while
# clearing the iron, glass, copper roof edge and buried lower-court slab.
SHIFT = Vector((.15, -.50, .055))


def _sample(name, spec):
    objs = bpy.context.scene.objects
    src = objs['Source · ' + name]
    assert len(src.data.vertices) == spec[0]
    groups = [0] * spec[0]
    for group, ranges in enumerate(spec[1:], 1):
        for a, b in ranges:
            assert 0 <= a < b <= len(groups) and not any(groups[a:b])
            groups[a:b] = [group] * (b-a)
    assert all(len({groups[i] for i in f.vertices}) == 1 for f in src.data.polygons)
    points = []
    from approach import FLAG, TURN
    turned = bpy.context.scene.get(FLAG)
    for vertex, group in zip(src.data.vertices, groups, strict=True):
        if not group:
            continue
        x, y, z = src.matrix_basis @ vertex.co
        if group == 2:
            p = Vector((x-17.4, y, z))
        else:
            p = Vector((-14-x, -16.4-y, z))
            if group == 3:
                p += SHIFT
        points.append(TURN @ p if turned and p.x > 40 else p)
    return src, groups, points


def _match(obj, pts, first=0):
    assert len(obj.data.vertices) == first+len(pts), obj.name
    assert max(((obj.matrix_basis @ obj.data.vertices[first+i].co) - p).length
               for i, p in enumerate(pts)) < .00005, obj.name


def check():
    objects = bpy.context.scene.objects
    _, _, wood = _sample(STEMS, WOOD)
    assert len(wood) == 11*74
    _match(objects[STEMS], wood, FIRST)
    total = 0
    for j, spec in enumerate(LEAVES):
        key = BASE + f'aulne {j}'
        _, _, leaves = _sample(key, spec)
        _match(objects[key], leaves)
        total += len(leaves)
    assert total == 4320
    print('Alders: 11 source stems, 88 limbs,', total, 'registered crown vertices')


def build():
    objects = bpy.context.scene.objects
    tree = objects[STEMS]
    changed = {STEMS}
    # Keep the first 724 fitted conifers exactly. Drop the boiler-house
    # alder and both stray limbs that survived the original street split.
    assert len(tree.data.vertices) == FIRST+904
    if tree.data.users > 1:
        tree.data = tree.data.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(tree.data)
        vs = list(bm.verts)
        drop = vs[6088:6162] + vs[6458:6466] + vs[6540:6548]
        assert all(all(w in drop for w in f.verts) for v in drop for f in v.link_faces)
        delta = tree.matrix_basis.to_3x3().inverted() @ SHIFT
        for vertex in vs[6310:6384]:
            vertex.co += delta
        bmesh.ops.delete(bm, geom=drop, context='VERTS')
        bm.to_mesh(tree.data)
        tree.data.update()
    finally:
        bm.free()

    for j, spec in enumerate(LEAVES):
        name = BASE + f'aulne {j}'
        target = objects[name]
        source, groups, points = _sample(name, spec)
        if target.data.users > 1:
            target.data = target.data.copy()
        bm = bmesh.new()
        try:
            bm.from_mesh(source.data)
            verts = list(bm.verts)
            remove = [v for v, group in zip(verts, groups) if not group]
            keep = [v for v, group in zip(verts, groups) if group]
            inverse = target.matrix_basis.inverted()
            for v, p in zip(keep, points, strict=True):
                v.co = inverse @ p
            bmesh.ops.delete(bm, geom=remove, context='VERTS')
            bm.to_mesh(target.data)
            target.data.update()
        finally:
            bm.free()
        changed.add(name)
    bpy.context.view_layer.update()
    check()
    return changed
