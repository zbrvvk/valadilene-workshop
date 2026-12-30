"""Clear the two approaches to the station after the estate turn.

Keep the original straight runs, lamp bases, gate, stair and terrace.
The paving joint and kerb positions are construction choices for this model.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from bridge import _read, _write
from kerb import _edit


WALK = ['Allée.%03d' % i for i in range(19, 22)]
RUNS = [WALK] + [['Bordure.%03d' % i for i in range(j, 44, 2)] for j in (38, 39)]
ROAD = 'Parvis • allées | roadS'
KERB = 'Parvis • allées | kerbS'
LIP = 'Parvis • perron | roadS'
STAIR = 'Parvis • perron | kerbS'
GRASS = ('17 · Parvis • sous-bois et feuilles d’automne',
         'Parvis • herbe | grassS', 'Parvis • herbe | leavesS')


def _cross(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def _meet(a, b, c, d):
    u, v = b-a, d-c
    assert abs(_cross(u, v)) > .01
    return a + u * (_cross(c-a, v)/_cross(u, v))


def _bends(objects):
    # Some source versions already have the six mitres. On earlier ones
    # intersect the original long edges of each paving and border strip.
    for run in RUNS:
        raw = [_read(objects[n]) for n in run]
        assert all(p.shape == (8, 3) for p in raw)
        points = [p.copy() for p in raw]
        for k in range(2):
            p, q = raw[k][:4, :2], raw[k+1][:4, :2]
            for start, end in ((0, 1), (3, 2)):
                if np.linalg.norm(p[end]-q[start]) < .00002:
                    continue
                corner = _meet(p[start], p[end], q[start], q[end])
                assert max(np.linalg.norm(t-corner) for t in (p[end], q[start])) < .825
                points[k][[end, end+4], :2] = corner
                points[k+1][[start, start+4], :2] = corner
        for name, source, fitted in zip(run, raw, points):
            if _write(objects[name], source, fitted, []):
                yield name


def _undersides(obj, height):
    # Some sources have upward-facing bottom triangles on the square
    # corner posts and their caps. Reverse only the affected triangles.
    pts = _read(obj)
    for face in obj.data.polygons:
        xyz = pts[list(face.vertices)]
        if np.all(np.abs(xyz[:, 2]-height) < .00001):
            a, b, c = xyz[:, :2]
            if _cross(b-a, c-a) > 0:
                face.flip()
    obj.data.update()


def _west(objects):
    obj = objects[ROAD]
    source = _read(obj)
    assert source.shape == (32, 3)
    assert np.allclose(source[:8, :2], source[24:, :2])
    p = source[:, :2]
    fitted = source.copy()
    # The western road used to cross itself where the two runs turn.
    # Keep their two grades and the capped posts between them.
    for i, j, k, h in ((0, 3, 4, 5), (1, 2, 7, 6)):
        fitted[[j, h, j+24, h+24], :2] = _meet(p[i], p[j], p[k], p[h])

    # The far tip can poke through the back of the crossing walk in v84.2.
    # Stop it 100 mm inside the walk, sliding along the same edge.
    a, b = _read(objects['Allée.015'])[:2, :2]
    depth = _cross(b-a, p-a)/np.linalg.norm(b-a)
    if depth[7] < 0:
        t = (.1-depth[7])/(depth[6]-depth[7])
        assert 0 < t < .1
        fitted[[7, 31], :2] = p[7] + t*(p[6]-p[7])
    if not _write(obj, source, fitted, []):
        raise ValueError('Expected the original western corner')
    _undersides(obj, .385)
    return obj.name


def _kerb(objects):
    obj = objects[KERB]
    src = _read(obj)
    if len(src) not in (352, 360) or not np.allclose(src[221], (-39.1677, -72.9136, .384), atol=.0001):
        raise ValueError('Unrecognised station kerb')
    # The first 42 blocks in the older file have diagonally crossed faces.
    # Preserve the two square posts at 336:352 on both sources.
    crossed = len(src) == 352
    drop = list(range(336)) if crossed else list(range(216, 224)) + list(range(352, 360))
    p = src[216:224]
    tread = _read(objects[STAIR])
    front = _read(objects[LIP])[0, 1] + .001
    rear = tread[16, 1] - .001
    low = tread[4, 2] - .015
    base, top = p[0, 2], p[4, 2]
    assert np.allclose((front, rear, low), (-73.889, -74.4735, .135), atol=.00001, rtol=0)
    with _edit(obj, drop) as solid:
        if crossed:
            for j in range(42):
                if j != 27:
                    box = src[8*j:8*j+8]
                    solid([box[[0, 2, 3, 1]], box[[4, 6, 7, 5]]])

        # Keep the recess supporting the first two treads. End the buried
        # part of the kerb at the nosing instead of raising a barrier there.
        def section(i):
            x, y = p[i, :2]
            dx, dy = p[i+1, :2] - p[i, :2]
            return [(x + (v-y)*dx/dy, v, z) for v, z in (
                (y, base), (front, base), (front, low), (rear, low),
                (rear, top), (y, top))]
        solid([section(0), section(2)])

        # Run the exposed stone outside the border of the last path.
        # Keep its width and project its leading corner onto that edge.
        edge = _read(objects['Bordure.042'])[:4, :2]
        u = edge[2] - edge[3]
        u /= np.linalg.norm(u)
        n = np.array([-u[1], u[0]])
        a = edge[3] + u * ((p[1, :2]-edge[3]) @ u)
        b = a + n * np.linalg.norm(p[2, :2]-p[0, :2])

        def end(v):
            return v + u * ((front-v[1])/u[1])
        solid([[(x, y, z) for x, y in (a, end(a), end(b), b)] for z in (base, top)])
    _undersides(obj, -.2355)
    return obj.name


def _pavement(objects):
    paths = [_read(objects[n])[:4, :2] for n in WALK]
    west = _read(objects[ROAD])[:, :2]
    return paths + [west[:4][::-1], west[4:8][::-1]]


def _blades(obj, pts, paths):
    # Use only isolated triangular blades rooted in the soil. The mixed
    # mesh also carries trunks, branches and airborne foliage.
    triangles = obj.data.loop_triangles
    f = np.empty((len(triangles), 3), np.int32)
    triangles.foreach_get('vertices', f.ravel())
    f = f[(np.bincount(f.ravel())[f] == 1).all(axis=1)]
    z = pts[f, 2]
    f = f[(z.min(1) < 0.) & (z.max(1) > .03) & (z.max(1) < .55)]
    xy = pts[f, :2]
    hit = np.zeros(len(f), bool)
    for poly in paths:
        # Test both sets of separating axes, including narrow blades that
        # cross a corner without any vertex lying inside the paving.
        inside = np.ones(len(f), bool)
        for a, b in zip(poly, np.roll(poly, -1, axis=0)):
            inside &= (_cross(b-a, xy-a) >= 0).any(axis=1)
        ids = np.flatnonzero(inside)
        for i in range(3):
            a = xy[ids, i]
            u = xy[ids, (i+1) % 3] - a
            s = _cross(u, xy[ids, i-1] - a)
            ids = ids[(_cross(u[:, None], poly-a[:, None]) * s[:, None] >= 0).any(axis=1)]
        hit[ids] = True
    return f[hit].ravel().tolist()


def check():
    objects = bpy.context.scene.objects
    for run in RUNS:
        for a, b in zip(run, run[1:]):
            p = _read(objects[a])[[1, 2, 5, 6]]
            q = _read(objects[b])[[0, 3, 4, 7]]
            assert np.max(np.abs(p-q)) < .00002
    paths = _pavement(objects)
    for poly in paths:
        d = np.roll(poly, -1, axis=0) - poly
        assert np.all(_cross(d, np.roll(d, -1, axis=0)) > 0)
    a, b = paths[-2:]
    assert np.allclose(a[:2], b[[2, 1]], atol=.00001, rtol=0)
    for name in GRASS:
        assert not _blades(objects[name], _read(objects[name]), paths), name

    # Check the actual kerb at the obstructed bend and across the notch.
    obj = objects[KERB]
    assert len(obj.data.vertices) == 364
    tree = BVHTree.FromPolygons(_read(obj), [tuple(f.vertices) for f in obj.data.polygons])
    for xy in np.linspace((-39.91, -72.09), (-38.61, -73.86), 100):
        for x, y in xy + np.linspace((-.32, 0), (.32, 0), 17):
            assert tree.ray_cast((x, y, .6), (0, 0, -1), .54)[0] is None
    for x, y in [(-38.28, -73.93), (-38.07, -74.24)]:
        assert abs(tree.ray_cast((x, y, .6), (0, 0, -1))[0].z-.135) < .00001
    print('Station approach: six joints, western turn, grass and stair kerb checked')


def build():
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    changed = set(_bends(objects))
    changed.add(_west(objects))
    changed.add(_kerb(objects))
    paths = _pavement(objects)
    for name in GRASS:
        obj = objects[name]
        pts = _read(obj)
        drop = _blades(obj, pts, paths)
        if _write(obj, pts, pts, drop):
            print('Cleared', name, len(drop)//3, 'isolated blades')
            changed.add(name)
    bpy.context.view_layer.update()
    check()
    return changed
