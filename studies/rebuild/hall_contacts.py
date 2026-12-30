"""Verify that each piece of the last two hall windows meets the masonry.

Call check() after hall_end.build(). The BVH includes the original
glazing, surrounds, tracery and hardware of this pair only. Connected
means triangle contact, directly or through another component.
"""
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

from bridge import _islands
from hall_end import HALL, DETAIL, WALL, END, _frame
from slope import _coords, _faces


def check():
    objects = bpy.context.scene.objects
    origin, back, along = _frame(objects[WALL])
    axes = np.stack((back, along, (0., 0., 1.)), axis=1)
    vertices, triangles, labels = [], [], []
    keys = [END]
    for obj in objects:
        if obj.name != END and not obj.name.startswith((HALL, DETAIL)):
            continue
        p = (_coords(obj)-np.asarray(origin)) @ axes
        if obj.name == END:
            group = np.zeros(len(p), dtype='i')
        else:
            group = np.full(len(p), -1, dtype='i')
            # Select complete pieces of the upper and lower window
            # relative to the previous edge of the brickwork.
            inside = np.all((p >= [-.425, -1.42, 1.15]) &
                            (p <= [.125, .64, 9.24]), axis=1)
            if not inside.any():
                continue
            for index in _islands(obj.data):
                if inside[index].all():
                    group[index] = len(keys)
                    keys.append((obj.name, min(index)))
        selected = np.flatnonzero(group >= 0)
        if not len(selected):
            continue
        new = np.full(len(p), -1, dtype='i')
        new[selected] = len(vertices) + np.arange(len(selected))
        f = _faces(obj)
        f = f[group[f[:, 0]] >= 0]
        assert (new[f] >= 0).all()
        vertices.extend(p[selected].tolist())
        triangles.extend(new[f].tolist())
        labels.extend(group[f[:, 0]])
    assert len(keys) == 191
    tree = BVHTree.FromPolygons(vertices, triangles, all_triangles=True)
    contacts = [set() for _ in keys]
    for i, j in tree.overlap(tree):
        a, b = labels[i], labels[j]
        if a != b:
            contacts[a].add(b)
            contacts[b].add(a)
    seen, queue = {0}, [0]
    for k in queue:
        queue.extend(contacts[k]-seen)
        seen.update(contacts[k])
    detached = [key for k, key in enumerate(keys) if k not in seen]
    assert not detached, detached
    direct = len(contacts[0])
    print('Hall end fittings:', direct, 'direct and', len(seen)-direct-1, 'indirect contacts')
