"""Check that the wing and redistributed trim remain connected.

Run check() on either the long wing or the shorter trial. Only full
components of the four mixed detail meshes are included. No geometry
or selection changes are made.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from bridge import _islands
from mill_depth import DETAIL, WING
from slope import _coords, _faces


# Independent vertex islands of the gable, cornices and gutters.
# Stops are exclusive. The shaft and its fittings have separate tests.
TRIM = {
    'ocre': [(3968, 4032), (4236, 4300)],
    'pierre': [(5664, 5784), (6048, 6168)],
    'acier': [(8078, 8592)],
    'fonte': [(2072, 2088)],
}


def check():
    objects = bpy.context.scene.objects
    tags, points, triangles, labels = [], [], [], []
    for slot in ('briqueV', 'fonteV', 'dalleV', 'cuivreV', 'verreV', *TRIM):
        obj = objects[(DETAIL if slot in TRIM else WING)+slot]
        p = _coords(obj)
        ids = np.full(len(p), -1, dtype='i')
        keep = np.full(len(p), slot not in TRIM)
        for a, b in TRIM.get(slot, ()):
            keep[a:b] = True
        for group in _islands(obj.data):
            if keep[group].any():
                assert keep[group].all()
                ids[group] = len(tags)
                tags.append((obj.name, min(group)))
        new = np.full(len(p), -1, dtype='i')
        new[keep] = len(points) + np.arange(keep.sum())
        f = _faces(obj)
        f = f[keep[f[:,0]]]
        points.extend(p[keep].tolist())
        triangles.extend(new[f].tolist())
        labels.extend(ids[f[:,0]])
    root = tags.index((WING+'briqueV', 0))
    tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    neighbors = [set() for _ in tags]
    for i, j in tree.overlap(tree):
        a, b = labels[i], labels[j]
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    seen, queue = {root}, [root]
    for i in queue:
        queue.extend(neighbors[i]-seen)
        seen.update(neighbors[i])
    missing = [t for i, t in enumerate(tags) if i not in seen]
    assert not missing, missing
    print('Mill wing: mesh islands connected by triangle contact',
          len(seen), 'including masonry, direct neighbors', len(neighbors[root]))
