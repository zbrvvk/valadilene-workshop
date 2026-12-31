"""CIV. Reunite the upstream bank with its small stones and grass.

The mixed material meshes stayed behind when bridge._margin translated
enrochement amont. Use the same translation first. Where roots or stone
fragments miss the irregular surface, seat each island as a rigid unit.
"""
from collections import defaultdict, Counter

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from slope import _coords, _faces, _write

PREFIX = 'Relief • pont et berges | '
OLD = 'CIII · Cover · '
SLICES = {'gneiss': (3884,4532), 'bruyère': (3283,4768), 'aulne 0': (3285,4743),
          'aulne 1': (372,1854), 'aulne 2': (1680,2511)}
OFFSET = np.array([7.8,-5.,0.])
BANK = ('Pont • enrochement amont | roc', 'Pont • enrochement amont | mousse',
        'XCI • Rocs | enrochement amont')


def _groups(triangles):
    # Stone facets have independent indices, including across materials.
    parent = list(range(len(triangles)))
    seen = {}
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i,tri in enumerate(triangles):
        for v in tri:
            key = tuple(v.round(4))
            parent[root(i)] = root(seen.setdefault(key,i))
    groups = defaultdict(list)
    for i in range(len(triangles)):
        groups[root(i)].append(i)
    assert Counter(map(len,groups.values())) == {1:1065, 5:180, 3:1}
    return list(groups.values())


def _rocks(objects):
    points, faces = [], []
    for key in BANK:
        # The public build has no separate XCI cap object.
        if key == BANK[2] and key not in objects:
            continue
        obj = objects[key]
        assert obj.visible_get() and not obj.hide_render
        indices = _faces(obj)
        if key == BANK[0] and BANK[2] not in objects:
            # The public copy retains the upper stone in the original
            # roc slot. The mousse object also contains canopy faces.
            assert obj.data.materials[0].name.endswith('120 roc')
        elif key.startswith('Pont'):
            # Retain only schist, excluding foliage in the same object.
            assert obj.data.materials[1].name == 'Bank · weathered schist'
            mask = [obj.data.polygons[t.polygon_index].material_index == 1
                    for t in obj.data.loop_triangles]
            indices = indices[mask]
        faces.extend(indices+len(points))
        points.extend(_coords(obj))
    vertices,tri = np.array(points),np.array(faces)
    return BVHTree.FromPolygons(vertices,tri,all_triangles=True),vertices[tri].mean(1)


def _read(objects, old=False):
    pieces = []
    for slot,(a,b) in SLICES.items():
        obj = objects[(OLD if old else PREFIX)+slot]
        p = _coords(obj)
        faces = _faces(obj)
        mask = (faces>=a)&(faces<b)
        assert not np.any(mask.any(1)!=mask.all(1))
        ids = np.sort(faces[mask.all(1)],axis=1)
        assert np.array_equal(ids[ids[:,0].argsort()].ravel(),np.arange(a,b))
        pieces.append(p[a:b].reshape(-1,3,3))
    return np.concatenate(pieces)


def _touch(rock,p):
    tree = BVHTree.FromPolygons(p.reshape(-1,3),np.arange(p.size//3).reshape(-1,3),
                                all_triangles=True)
    return {i for i,j in tree.overlap(rock)}


def _seat(p,groups,rock,centres):
    q = p+OFFSET
    hits = _touch(rock,q)
    for group in groups:
        if hits.intersection(group):
            continue
        if len(group)==1:
            a,b,c = q[group[0]]
            assert abs(a[2]-b[2])<.00001 and c[2]>a[2]
            anchors = [.49*(a+b)+.02*c]
        else:
            anchors = q[group].mean(1)
        choices = []
        for anchor in anchors:
            point,normal,index,distance = rock.find_nearest(anchor)
            # Keep the contact just inside the triangle even on a ridge.
            target = .98*np.asarray(point)+.02*centres[index]
            choices.append((distance,target-anchor))
        q[group] += min(choices,key=lambda c:c[0])[1]
    return q


def build(reserve):
    objects = bpy.context.scene.objects
    rock,centres = _rocks(objects)
    source = _read(objects)
    groups = _groups(source)
    result = _seat(source,groups,rock,centres)
    start = 0
    for slot,(a,b) in SLICES.items():
        obj = objects[PREFIX+slot]
        assert OLD+slot not in objects
        old = obj.copy()
        old.name = OLD+slot
        reserve.objects.link(old)
        p = _coords(obj)
        q = p.copy()
        q[a:b] = result.reshape(-1,3)[start:start+b-a]
        start += b-a
        _write(obj,p,q)
    assert start == result.size//3
    bpy.context.view_layer.update()
    check()


def check():
    objects = bpy.context.scene.objects
    rock,centres = _rocks(objects)
    p,q = _read(objects,True),_read(objects)
    groups = _groups(p)
    for slot,(a,b) in SLICES.items():
        before,after = _coords(objects[OLD+slot]),_coords(objects[PREFIX+slot])
        assert np.array_equal(before[:a],after[:a]) and np.array_equal(before[b:],after[b:])
    for label,trial in [('CIII',p),('Bank offset',p+OFFSET),('CIV',q)]:
        hits = _touch(rock,trial)
        missing = [g for g in groups if not hits.intersection(g)]
        print(label, 'direct rock contacts',len(groups)-len(missing),'of',len(groups))
    assert not missing,missing[:5]
    corrections = []
    for g in groups:
        delta = (q[g]-p[g]-OFFSET).reshape(-1,3)
        assert np.ptp(delta,axis=0).max()<.00002
        corrections.append(np.linalg.norm(delta[0]))
    print('Bank adjustments (m)',np.quantile(corrections,[.5,.95,1]).round(5))
    assert max(corrections)<.45
