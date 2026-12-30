"""Repair the four-light standard opposite the bakery, after the street split.

Only the south pavement carries this detached set of 58 ornamental pieces.
Keep the existing three-light bakery lamp on the other side of the street.
The stored XXXII parts are read-only templates. Work in world metres.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from bridge import _read, _write

TRIM = '05 · Grand-Rue • lanternes, boucles et consoles'
REFERENCE = 'XXXII · 5250 · 05 · Grand-Rue • lanternes, boucles et cons'
BASE = 'Grand-Rue • Réverbères | '
# Archive ID, material, number of existing and reinstated vertices.
PARTS = ((674, 'fonteD', 8376, 4220), (675, 'inoxD', 680, 340), (676, 'laitD', 288, 144))
FLAG = 'Grand-Rue • Chaussée | pierreD'
# The original toe straddled a 20.5 mm joint. Move the entire standard
# 60 mm west and 140 mm toward the road, clear of the grass at the seam.
ORIGINAL = np.array([-8.18, 0., 0.])
PLAN = ORIGINAL + [-.06, .14, 0.]
EMBED = .0015


def _template(objects, part):
    number, material, _, size = part
    obj = objects[f'XXXII · {number} · ' + BASE + material]
    if obj.parent or obj.modifiers or len(obj.data.vertices) != size:
        raise ValueError('Unexpected stored lamp part: ' + obj.name)
    return obj


def _basis(obj):
    # Stored objects may be excluded from the active dependency graph.
    return np.array([obj.matrix_basis @ v.co for v in obj.data.vertices])


def _contacts(objects, foot):
    flag = objects[FLAG].evaluated_get(bpy.context.evaluated_depsgraph_get())
    bvh = BVHTree.FromPolygons([flag.matrix_world @ v.co for v in flag.data.vertices],
                               [tuple(f.vertices) for f in flag.data.polygons])
    if foot.shape != (18, 3) or np.ptp(foot[:, 2]) > .000005:
        raise ValueError('Expected one level eighteen-sided foot')
    samples = [foot.mean(axis=0)]
    for a, b in zip(foot, np.roll(foot, -1, axis=0)):
        samples.extend(a + (b-a) * (j/8) for j in range(8))
    depths = []
    for p in samples:
        hit = bvh.ray_cast(Vector((p[0], p[1], .20)), Vector((0, 0, -1)), .3)[0]
        if hit is None:
            raise ValueError('Lamp foot crosses a paving joint')
        depths.append(hit.z - p[2])
    return np.array(depths)


def _append(obj, template, offset):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    if obj.modifiers or obj.data.shape_keys or len(obj.data.materials) != 1:
        raise ValueError('Expected a plain lamp mesh: ' + obj.name)
    inverse = obj.matrix_world.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        new = [bm.verts.new(inverse @ Vector(p + offset)) for p in _basis(template)]
        # All three original standard meshes wind inward. Reverse the
        # reinstated parts only. The ornamental trim is already outward.
        for face in template.data.polygons:
            added = bm.faces.new([new[i] for i in reversed(list(face.vertices))])
            added.smooth = face.use_smooth
        bm.normal_update()
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _crown(points, objects, delta):
    selected = points[:, 0] < -31.
    ref = _basis(objects[REFERENCE])
    if selected.sum() != 848 or not np.allclose(points[selected], ref + delta, rtol=0, atol=.00001):
        raise ValueError('Crown does not match the four-light standard')
    return selected


def check():
    objects = bpy.context.scene.objects
    points = _read(objects[TRIM])
    assert len(points) == 1706 and points[:, 2].min() > 2.70 - .03
    iron = _read(objects[BASE + 'fonteD'])
    foot = iron[(iron[:, 0] < -31.) & (iron[:, 2] < .01)]
    depths = _contacts(objects, foot)
    assert np.allclose(depths, EMBED, rtol=0, atol=.000005)
    delta = PLAN.copy()
    delta[2] = foot[:, 2].mean() - _basis(_template(objects, PARTS[0]))[:18, 2].mean()
    _crown(points, objects, delta)
    for part in PARTS:
        _, material, existing, count = part
        obj = objects[BASE + material]
        p = _read(obj)
        new = p[:, 0] < -31.
        assert len(p) == existing + count and new.sum() == count
        assert np.allclose(p[new], _basis(_template(objects, part)) + delta, atol=.00001, rtol=0)
    print('Bakery standard:', len(depths), 'foot samples, embedment (mm)',
          round(depths.min()*1000, 4), round(depths.max()*1000, 4))


def build() -> set[str]:
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    lamp = objects[TRIM]
    points = _read(lamp)
    crown = _crown(points, objects, ORIGINAL)
    scrap = (np.abs(points[:, 0] + 14.) < .021) & (points[:, 1] < -13.)
    collapsed = (points[:, 2] < -11.99)
    if len(points) != 2564 or scrap.sum() != 10 or collapsed.sum() != 848:
        raise ValueError('Unexpected fragments in the active street trim')
    # Retain only complete components. The source copy remains in reserve.
    remove = scrap | collapsed
    for face in lamp.data.polygons:
        ids = list(face.vertices)
        if np.ptp(remove[ids].astype(int)) or np.ptp(crown[ids].astype(int)):
            raise ValueError('Unexpected connection across trim groups')
    delta = PLAN.copy()
    foot = _basis(_template(objects, PARTS[0]))[:18] + delta
    delta[2] = _contacts(objects, foot).min() - EMBED
    fitted = points.copy()
    fitted[crown] += delta - ORIGINAL
    _write(lamp, points, fitted, np.flatnonzero(remove).tolist())
    changed = {lamp.name}
    for part in PARTS:
        obj = objects[BASE + part[1]]
        if len(obj.data.vertices) != part[2]:
            raise ValueError('Unexpected existing street lamps')
        _append(obj, _template(objects, part), delta)
        changed.add(obj.name)
    bpy.context.view_layer.update()
    check()
    return changed
