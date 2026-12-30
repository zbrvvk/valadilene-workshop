"""Move the mill fittings with the axle, after wheel.build.

The mixed river meshes contain rings, spoke collars, plates, bolts and
the bearing seat. They do not form a second working wheel. Verify their
attachment to the bevelled assembly, including indirect contacts via bolts.
"""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from bridge import _islands
from wheel import PARTS, BASIS, U, DROP


PREFIX = 'Rivière • relief | '
SAVE = 'Mill fittings · '
# Exclusive ends. These seven source meshes also hold unrelated masonry
# or ironwork. In particular, leave the river railings at their own height.
ROTOR = {
    'patine': (904, 1608),
    'laiton': (3396, 3588),
    'cuivre': (4464, 5444),
    'canon': (14992, 16340),
    'acier': (7566, 8078),
}
SEAT = {
    'usure': (3312, 3456),
    'fonte': (2024, 2072),
    'canon': (16340, 16404),
}
SLOTS = sorted(set(ROTOR) | set(SEAT))


def _positions(obj):
    p = np.empty((len(obj.data.vertices), 3), dtype='f')
    obj.data.vertices.foreach_get('co', p.ravel())
    m = np.asarray(obj.matrix_basis)
    return p @ m[:3, :3].T + m[:3, 3]


def _triangles(mesh):
    f = np.empty((len(mesh.loop_triangles), 3), dtype='i')
    mesh.loop_triangles.foreach_get('vertices', f.ravel())
    return f


def _mask(slot, count):
    kinds = np.zeros(count, 'i')
    for code, spans in enumerate((ROTOR, SEAT), 1):
        if slot in spans:
            a, b = spans[slot]
            assert 0 <= a < b <= count and not kinds[a:b].any()
            kinds[a:b] = code
    return kinds


def _tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def _assembly(objects):
    """One BVH over complete, separately labelled detail components."""
    vertices, faces, labels, tags = [], [], [], []
    offset = 0
    for slot in SLOTS:
        name = PREFIX+slot
        obj, old = objects[name], objects[SAVE+slot]
        assert all(c.hide_viewport and c.hide_render for c in old.users_collection)
        now, before = _positions(obj), _positions(old)
        kinds = _mask(slot, len(now))
        indices = np.flatnonzero(kinds)
        before[indices, 2] -= DROP
        assert np.max(np.abs(now-before)) < .00001
        assert np.array_equal(now[kinds == 0], before[kinds == 0])
        labels_by_vertex = np.full(len(now), -1, 'i')
        for group in _islands(obj.data):
            code = kinds[group[0]]
            if not code:
                continue
            assert np.all(kinds[group] == code)
            labels_by_vertex[group] = len(tags)
            tags.append(code)
        assert np.all(labels_by_vertex[indices] >= 0)
        tri = _triangles(obj.data)
        assert np.array_equal(tri, _triangles(old.data))
        tri = tri[kinds[tri[:, 0]] != 0]
        assert np.all(labels_by_vertex[tri] == labels_by_vertex[tri[:, :1]])
        labels.extend(labels_by_vertex[tri[:, 0]].tolist())
        local = np.full(len(now), -1, 'i')
        local[indices] = np.arange(offset, offset+len(indices))
        vertices.extend(now[indices])
        faces.extend(local[tri])
        offset += len(indices)
    assert len(vertices) == 3992 and tags.count(1) == 182 and tags.count(2) == 15
    return np.asarray(vertices), np.asarray(faces), labels, tags


def check():
    objects = bpy.context.scene.objects
    v, f, labels, tags = _assembly(objects)
    details = _tree(v, f)
    axle = objects[PARTS[0]]
    centre = np.asarray(axle.matrix_basis.translation)+.923054*U
    local = (v-centre) @ BASIS
    assert abs(centre[2]-.324) < .0001
    kinds = np.zeros(len(v), 'i')
    kinds[f] = np.asarray(tags)[labels, None]
    for code, lo, hi, radius in [(1, -1.36, -.74, 2.91), (2, 1.90, 2.32, .67)]:
        pts = local[kinds == code]
        assert pts[:, 0].min() > lo and pts[:, 0].max() < hi
        assert np.linalg.norm(pts[:, 1:], axis=1).max() < radius

    # Count direct contacts with the actual bevels. Trace the remaining
    # rivets and straps through connected components, not nearby vertices.
    neighbors = [set() for _ in tags]
    for i, j in details.overlap(details):
        if labels[i] != labels[j]:
            neighbors[labels[i]].add(labels[j])
            neighbors[labels[j]].add(labels[i])
    attached = set()
    deps = bpy.context.evaluated_depsgraph_get()
    for name in PARTS:
        obj = objects[name].evaluated_get(deps)
        mesh = _tree(_positions(obj), _triangles(obj.data))
        contacts = {labels[i] for i, _ in details.overlap(mesh)}
        if name == PARTS[0]:
            assert any(tags[i] == 2 for i in contacts)
        attached.update(contacts)
    direct = len(attached)
    queue = list(attached)
    for label in queue:
        for other in neighbors[label]-attached:
            attached.add(other)
            queue.append(other)
    assert len(attached) == len(tags), (len(attached), len(tags))
    brick = objects['Manufacture • tour des eaux | briqueV']
    wall = _tree(_positions(brick), _triangles(brick.data))
    assert any(tags[labels[i]] == 2 for i, _ in details.overlap(wall))
    print('Mill fittings:', direct, 'direct and', len(tags)-direct,
          'indirect contacts, 182 rotor parts, 15 bearing parts')


def build(reserve):
    objects = bpy.context.scene.objects
    for slot in SLOTS:
        obj = objects[PREFIX+slot]
        assert not obj.modifiers and not obj.parent and not obj.data.shape_keys
        old = obj.copy()
        old.name = SAVE+slot
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        verts = obj.data.vertices
        delta = obj.matrix_basis.to_3x3().inverted() @ Vector((0, 0, -DROP))
        for i in np.flatnonzero(_mask(slot, len(verts))):
            verts[int(i)].co += delta
        obj.data.update()
    bpy.context.view_layer.update()
    check()
    return {PREFIX+slot for slot in SLOTS}
