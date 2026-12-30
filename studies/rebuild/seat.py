"""Seat the bridge bench beside the return wall on the rebuilt south pavement.

For the assembled street. Run before saving, after the channel and hotel bend.
Run verify() alone on a reopened result. Distances are model metres.
"""
import bpy
import numpy as np
from mathutils import Vector

PREFIX = 'Pont • mobilier des rives | '
COUNTS = {'fonte': 5124, 'ferrurePont': 604, 'écorce': 40}
MOVE = np.array([-.29, -2.08, -.049])
EMBED = .00065


def _world(obj):
    return np.asarray([obj.matrix_basis @ v.co for v in obj.data.vertices])


def _seat(pts, material, moved=False):
    x, y, z = (pts - MOVE if moved else pts).T
    selected = (x > 7.5) & (x < 9.56) & (y > -12.8) & (y < -11.9)
    if material == 'écorce':
        selected &= z > .45
    if selected.sum() != COUNTS[material]:
        raise ValueError('Unexpected bench geometry: ' + material)
    return selected


def _contacts(obj, pts, mask):
    """Identify the four seven-sided legs by the bottom and top rings."""
    result = []
    lower = set(np.flatnonzero(mask & (pts[:, 2] < .06)))
    while lower:
        start = min(lower)
        ids = np.arange(start, start + 7)
        assert set(ids) <= lower
        lower.difference_update(ids)
        leg = set(range(start, start + 14))
        faces = [f for f in obj.data.polygons if f.vertices[0] in leg]
        assert len(faces) == 24 and all(set(f.vertices) <= leg for f in faces)
        assert np.all(pts[ids + 7, 2] - pts[ids, 2] > .45)
        result.append((ids, faces))
    assert len(result) == 4
    return result


def _height(obj, p):
    inv = obj.matrix_basis.inverted()
    top = inv @ Vector((p[0], p[1], .25))
    ok, hit, _, _ = obj.ray_cast(top, inv.to_3x3() @ Vector((0, 0, -1)))
    if not ok:
        raise ValueError('Bench misses its support: ' + obj.name)
    return (obj.matrix_basis @ hit).z


def verify():
    scene = bpy.context.scene
    deck = scene.objects['Trottoir.001']
    iron = scene.objects[PREFIX + 'fonte']
    pts = _world(iron)
    mask = _seat(pts, 'fonte', moved=True)
    checks = []
    for ids, faces in _contacts(iron, pts, mask):
        foot = pts[ids]
        for point in np.vstack((foot, (foot + np.roll(foot, 1, axis=0)) / 2, foot.mean(axis=0))):
            checks.append(_height(deck, point) - point[2])
        centre = pts[np.r_[ids, ids + 7]].mean(axis=0)
        for face in faces:
            a, b, c = pts[list(face.vertices)]
            assert np.cross(b - a, c - a) @ (a - centre) > 0
    assert len(checks) == 60 and np.allclose(checks, EMBED, atol=3e-6, rtol=0)
    print('Bench, 60 foot samples below pavement (mm):', round(1000 * min(checks), 4),
          round(1000 * max(checks), 4))


def build():
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    deck = scene.objects['Trottoir.001']
    road = scene.objects['Chemin']
    old_gaps = []
    changed = set()
    for material in COUNTS:
        obj = scene.objects[PREFIX + material]
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        assert not obj.modifiers and not obj.data.shape_keys
        pts = _world(obj)
        chosen = _seat(pts, material)
        for f in obj.data.polygons:
            assert chosen[list(f.vertices)].all() or not chosen[list(f.vertices)].any()
        final = pts.copy()
        final[chosen] += MOVE
        if material == 'fonte':
            for ids, faces in _contacts(obj, pts, chosen):
                # Cut across the four inclined rods, preserving each side line.
                old_gaps += [p[2] - _height(road, p) for p in pts[ids]]
                for i in ids:
                    axis = final[i + 7] - final[i]
                    z = _height(deck, final[i]) - EMBED
                    final[i] += axis * ((z - final[i, 2]) / axis[2])
                centre = final[np.r_[ids, ids + 7]].mean(axis=0)
                for face in faces:
                    a, b, c = final[list(face.vertices)]
                    if np.cross(b - a, c - a) @ (a - centre) < 0:
                        face.flip()
        inv = obj.matrix_basis.inverted()
        for idx in np.flatnonzero(chosen):
            obj.data.vertices[int(idx)].co = inv @ Vector(final[idx])
        obj.data.update()
        changed.add(obj.name)
    bpy.context.view_layer.update()
    print('Bench, previous 28 end gaps (mm):', round(1000 * min(old_gaps), 4),
          round(1000 * max(old_gaps), 4))
    verify()
    return changed
