"""Join the two reaches at the mill and support the existing west paving.

The opening shows both crossings. Bank outlines are provisional. Keep the drop and the wheel in
place. The oblique pool in the earlier bridge study was a second opaque
water sheet 28 mm higher than the mill surface, with no separate spill.
"""
from collections import Counter

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


POOL = 'Passerelle • rive ouest | rive'
STONE = 'Passerelle • rive ouest | dalleV'
DECK = 'Passerelle • rive ouest | cobble'
TURF = "Chemin de l'usine | herbeC"
BACKUP = 'Source · Mill pond'
RETURN = 'Mill · West bank return'
SPILL = 'Channel · spill'
TAIL = 'Canal • eau courante'


def _point(obj, i):
    return obj.matrix_basis @ obj.data.vertices[i].co


def _pond(obj, spill):
    # Use the same local frame as the weir. All 72 edges of its crest
    # coincide exactly, including the two ends hidden in the masonry.
    assert len(spill.data.vertices) == 73*21
    crest = [v.co.copy() for v in spill.data.vertices[:73]]
    assert all(p.z == crest[0].z and p.y == crest[0].y for p in crest)
    x, y, z = spill.matrix_basis.translation
    assert abs(x-16.60) < .001 and abs(y+21.40) < .001 and abs(z+3) < .001
    # Ten millimetres of bearing under Sol, Sol.001 and Quai.001. At the
    # north end use only the mouth between the canal banks.
    xs = [6.99-x, *(p.x for p in crest), 26.01-x]
    n = len(xs)
    points = [(u, v-y, crest[0].z) for v in (-56.195, -21.39) for u in xs]
    points.extend(map(tuple, crest))
    faces = [(i, i+1, n+i+1, n+i) for i in range(n-1)]
    faces += [(n+1+i, n+2+i, 2*n+1+i, 2*n+i) for i in range(n-3)]
    # Preserve a closed water volume, with no internal faces.
    rim = set()
    for face in faces:
        for a, b in zip(face, face[1:]+face[:1]):
            if (b, a) in rim:
                rim.remove((b, a))
            else:
                rim.add((a, b))
    count = len(points)
    points += [(u, v, -3.062-z) for u, v, _ in points]
    faces += [tuple(i+count for i in reversed(f)) for f in faces]
    faces += [(a+count, b+count, b, a) for a, b in sorted(rim)]
    mesh = bpy.data.meshes.new('Mill · Single water level')
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(obj.data.materials[0])
    mesh.update()
    obj.data = mesh
    obj.matrix_basis = spill.matrix_basis
    obj.color = spill.color


PREFIX = 'Passerelle • rive ouest | '
DETAIL = 'Rivière • relief | '
FENCE = PREFIX+'fonteV'
FINIAL = PREFIX+'cuivreV'
WALLS = [STONE] + [DETAIL+k for k in ('pierre', 'ocre', 'humide')]
RAILS = [FENCE, FINIAL] + [DETAIL+k for k in ('canon', 'acier', 'patine')]
GRASS = PREFIX+'herbeV'
CHANGES = [DECK, GRASS, *WALLS, *RAILS]
AXIS = Vector((10.95, -37.30, 0))
U = Vector((.924908666, -.380189368, 0)).normalized()
V = Vector((-U.y, U.x, 0))
BEND = .23


def _return_line(objects):
    # In the PC opening (00:01:49) the visible bank runs towards the street.
    # The precise corner and alignment are inferred from the two abutments.
    deck = objects[DECK]
    p = [_point(deck, i) for i in range(4)]
    edge = p[2] + V*(BEND-(p[2]-AXIS).dot(V))
    direction = (Vector((10, -21.4, edge.z))-edge).normalized()
    last = edge + direction*((p[3]-edge).dot(V)/direction.dot(V))
    assert 9.76 < last.x < 9.91 and -19 < last.y < -18.60, tuple(last)
    ring = p[:3]+[edge, last]
    rising = _point(deck, 4)-p[0]
    inv = deck.matrix_basis.inverted()
    deck.data.clear_geometry()
    deck.data.from_pydata([inv @ (a+d) for d in (Vector(), rising) for a in ring], [],
                          [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] +
                          [(i, (i+1)%5, 5+(i+1)%5, i+5) for i in range(5)])
    deck.data.update()
    return direction


def _align(objects, reserve):
    for k in CHANGES:
        obj = objects[k]
        assert not obj.parent and not obj.modifiers
        old = obj.copy()
        old.name = 'Bend · ' + k
        reserve.objects.link(old)
        obj.data = obj.data.copy()
    axis = _return_line(objects)
    # Fold the outer wall at the same section as the paving. Split the
    # faces crossing the crease so the old south stretch stays in place.
    for key in WALLS:
        obj = objects[key]
        m = obj.matrix_basis
        inv = m.inverted()
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            verts = [v for v in bm.verts if abs((m@v.co-AXIS).dot(U)) < 1.]
            edges = {e for v in verts for e in v.link_edges}
            faces = {f for e in edges for f in e.link_faces}
            assert all(v in verts for f in faces for v in f.verts)
            bmesh.ops.bisect_plane(bm, geom=verts+list(edges)+list(faces),
                                   plane_co=inv @ (AXIS+BEND*V),
                                   plane_no=m.to_3x3().transposed() @ V, dist=.00001)
            for v in bm.verts:
                p = m @ v.co
                t = (p-AXIS).dot(V)-BEND
                if abs((p-AXIS).dot(U)) < 1. and t > .00001:
                    v.co = inv @ (p+t*(axis-V))
            bm.to_mesh(obj.data)
        finally:
            bm.free()
        obj.data.update()

    # Turn the six complete railing bays as a rigid unit about their
    # first standard. The rest of the mixed meshes belong to the bridge.
    upright = Vector((axis.y, -axis.x, 0))
    pivot = AXIS-.409*U+.094*V
    for key in RAILS+[GRASS]:
        obj = objects[key]
        m = obj.matrix_basis
        inv = m.inverted()
        selected = set()
        for v in obj.data.vertices:
            p = m @ v.co
            u, t = (p-AXIS).dot(U), (p-AXIS).dot(V)
            if key == GRASS:
                if -2.1 < u < 0 and t > BEND:
                    v.co = inv @ (p+(t-BEND)*(axis-V))
                continue
            if key == FENCE:
                pick = 4472 <= v.index < 6740
            elif key == FINIAL:
                pick = -.47 < u < -.35 and .8 < t < 6.8
            else:
                pick = -.55 < u < -.25 and .8 < t < 6.8
            if pick:
                assert -.56 < u < -.25 and 0 < t < 6.8, (key, v.index, u, t)
                selected.add(v.index)
                q = p-pivot
                v.co = inv @ (p + q.dot(U)*(upright-U) + q.dot(V)*(axis-V))
        if key != GRASS:
            assert selected and all((e.vertices[0] in selected) == (e.vertices[1] in selected)
                                    for e in obj.data.edges), key
        obj.data.update()


def _bank(objects):
    """Close the hollow beneath the slanted yard and its narrow turf strip."""
    deck, turf, stone = (objects[k] for k in (DECK, TURF, STONE))

    def line(obj, i, j):
        a, b = _point(obj, i), _point(obj, j)
        return lambda x: a.y + (x-a.x)*(b.y-a.y)/(b.x-a.x)

    south, north = line(deck, 2, 3), line(deck, 4, 0)
    grass = line(turf, 9, 10)
    # Close only the space below the remaining paving.
    left, elbow, nose = 6.98, _point(turf, 10).x-.02, _point(deck, 3).x-.055
    end = _point(deck, 4).x-.055
    xy = [(left, grass(left)+.03), (elbow, grass(elbow)+.03),
          (elbow, south(elbow)+.10), (nose, south(nose)+.10),
          (end, north(end)-.03), (left, north(left)-.03),
          (left, south(left)+.10)]
    # Stepped top, 5 mm into each existing slab. Use a single solid so
    # there are no shared internal walls between the two bearing levels.
    low, high = _point(deck, 2).z+.005, _point(turf, 10).z+.005
    points = [(x, y, -4.10) for x, y in xy]
    points += [(*xy[i], low) for i in (2, 3, 4, 5, 6)]
    points += [(*xy[i], high) for i in (0, 1, 2, 6)]
    faces = [(6, 5, 4, 3, 2, 1, 0), (7, 8, 9, 10, 11), (12, 13, 14, 15),
             (0, 1, 13, 12), (1, 2, 7, 14, 13), (6, 0, 12, 15, 11),
             (7, 11, 15, 14)]
    faces += [(i, i+1, i+6, i+5) for i in range(2, 6)]
    mesh = bpy.data.meshes.new(RETURN)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(stone.data.materials[0])
    mesh.update()
    support = bpy.data.objects.new(RETURN, mesh)
    # The simplified plan omits paving and grass. Match its ground tint
    # there while keeping the same stone as the standing quay in town.
    support.color = objects['Sol'].color
    for collection in objects['Canal'].users_collection:
        collection.objects.link(support)


def _solid(obj):
    counts = Counter()
    for p in obj.data.polygons:
        v = tuple(p.vertices)
        counts.update(zip(v, v[1:]+v[:1]))
    assert all(n == counts[b, a] == 1 for (a, b), n in counts.items())


def check():
    objects = bpy.context.scene.objects
    water, spill, tail, bank = (objects[k] for k in ('Canal', SPILL, TAIL, RETURN))
    for old in (objects[POOL], objects[BACKUP]):
        assert len(old.data.vertices) == 8
        assert all(c.hide_render and c.hide_viewport for c in old.users_collection)
    for obj in (water, bank):
        _solid(obj)
        assert obj.visible_get() and not obj.hide_render
    assert tuple(water.color) == tuple(spill.color) == tuple(tail.color)
    assert water.data.materials[0] == objects[BACKUP].data.materials[0]
    assert bank.data.materials[0] == objects[STONE].data.materials[0]
    assert tuple(bank.color) == tuple(objects['Sol'].color)
    for i in range(73):
        assert _point(water, 150+i) == _point(spill, i)

    def tree(obj):
        return BVHTree.FromPolygons(
            [obj.matrix_basis @ v.co for v in obj.data.vertices],
            [tuple(f.vertices) for f in obj.data.polygons])

    top = tree(water)
    # Cover both shoulders and all four margins, including directly under
    # the quays. The spill and tail retain their separate elevation checks.
    samples = 0
    for x0, x1, y0, y1, nx, ny in [(7, 26, -56.185, -21.4, 76, 140),
                                     (9.83, 23.37, -21.40, -21.3071, 72, 10)]:
        for i in range(nx+1):
            for j in range(ny+1):
                x, y = x0+(x1-x0)*i/nx, y0+(y1-y0)*j/ny
                p = top.ray_cast((x, y, 0), (0, 0, -1))[0]
                assert p and abs(p.z+2.9781) < .00001, (x, y, p)
                samples += 1
    # The unshared top boundary must terminate inside masonry. Check both
    # faces of each solid at the waterline, including the two narrow returns.
    blocks = [tree(objects[k]) for k in ('Sol', 'Sol.001', 'Quai.001', 'Pont • canal | rivePont')]
    points = [_point(water, i) for i in range(223)]
    edges = [(0, 74), (74, 149), (149, 148), (148, 222),
             (150, 76), (76, 75), (75, 0)]
    for i, j in edges:
        for k in range(161):
            p = points[i].lerp(points[j], k/160)
            assert any(b.ray_cast(p, (0, 0, 1))[0] and b.ray_cast(p, (0, 0, -1))[0]
                       for b in blocks), (i, j, p)
    # Both caps must fit entirely inside their original convex slabs.
    for cap, name, start in ((range(7, 12), DECK, 0), (range(12, 16), TURF, 8)):
        slab = [_point(objects[name], j) for j in range(start, start+(5 if name == DECK else 4))]
        for i in cap:
            p = _point(bank, i)
            assert abs(p.z-slab[0].z-.005) < .00001
            assert all((b-a).cross(p-a).z > 0 for a, b in zip(slab, slab[1:]+slab[:1]))
    assert max(_point(bank, i).x for i in range(16)) < 11.1
    print('Mill pond:', samples, 'heights, 1127 perimeter samples, 72 matching crest edges')


def build(reserve):
    objects = bpy.context.scene.objects
    water, pool = objects['Canal'], objects[POOL]
    assert not any(o.parent or o.modifiers or len(o.data.vertices) != 8 for o in (water, pool))
    assert abs(_point(pool, 4).z-_point(water, 4).z-.028) < .00001
    original = water.copy()
    original.name = BACKUP
    reserve.objects.link(original)
    for collection in list(pool.users_collection):
        collection.objects.unlink(pool)
    reserve.objects.link(pool)
    _pond(water, objects[SPILL])
    _align(objects, reserve)
    _bank(objects)
    bpy.context.view_layer.update()
    check()
    return {'Canal', POOL, RETURN, *CHANGES}
