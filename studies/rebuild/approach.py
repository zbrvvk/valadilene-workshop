"""Join the east end of the bridge to the church climb in the town model.

The approach, church, graveyard and crypt share a single clockwise quarter
turn. The game frames establish the sequence. Azimuth and distances between
the bridge and the foot of the climb are an interpretation. Apply last, after
the original local mesh repairs. The separate bridge study is untouched.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ORIGIN = (87.24, 41.32)
TURN = Matrix(((0, 1, 0, ORIGIN[0]), (-1, 0, 0, ORIGIN[1]),
               (0, 0, 1, 0), (0, 0, 0, 1)))
CAMERAS = ('060', '075', '076', '077', '078', '105',
           '152', '153', '163', '164', '175', '179')
SLOTS = ((106.76, 114.04, -1.914, .206), (114.04, 122.87, -5.18, 3.47))
RANGE = 44.
GRADE = -.0505
RAMP = 'East approach · sill'
RIM = 'East approach · kerbs'
FLAG = 'church_quarter_turn'


def _turn(obj):
    if obj.parent or obj.rotation_mode != 'XYZ':
        raise ValueError('Unsupported local transform: ' + obj.name)
    obj.location = TURN @ obj.location
    obj.rotation_euler.z -= math.pi / 2


def _move(obj, i, group):
    """The bridge masonry, canal and reference 102 keep their original pose."""
    name = obj.name
    if i in (27, 63) and group in ('P', 'E'):
        x, y, _ = obj.matrix_basis @ ((Vector(obj.bound_box[0])+Vector(obj.bound_box[6])) * .5)
        return name.startswith(('Ель ', 'Sapins • vallée', 'Sapin modèle')) and (
            48 < x < 86 and -31 < y < 37)
    if group != 'P':
        return False
    if i == 2:
        return not name.startswith('Canal •')
    if i == 30:
        return name != 'LXXXIX • Joints du mur' and not name.startswith('Enceinte • 61.02')
    if i in (52, 53, 57):
        return name[:3] in CAMERAS
    return i in (3, 17, 22, 23, 28, 29, 46, 59, 65, 66)


def _duplicate(obj, title):
    other = obj.copy()
    other.name = title
    for coll in obj.users_collection:
        coll.objects.link(other)
    return other


def _flat(obj, boxes):
    """Closed, aligned rectangular solids with a shared grade."""
    obj.data = obj.data.copy()
    data = obj.data
    inverse = obj.matrix_basis.inverted()
    v, f = [], []
    for a, b, c, d in boxes:
        offset = len(v)
        assert a < b and c < d
        v.extend(inverse @ Vector((x, y, z)) for z in (-5.9, GRADE)
                 for x, y in ((a, c), (b, c), (b, d), (a, d)))
        f.extend(tuple(i+offset for i in face) for face in
                 ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                  (2, 3, 7, 6), (3, 0, 4, 7)))
    data.clear_geometry()
    data.from_pydata(v, [], f)
    data.update()


def _offset(y):
    t = min(1., max(0., (54-abs(y))/15))
    return RANGE*t*t*(3-2*t)


def _ground(objs):
    from bank import _respan
    import roots
    # Fill the old two openings without covering the upstream river bend.
    # The receiving slab retains a slot for the stair and a larger crypt void.
    changed = set()
    for i in (1, 5, 13):
        obj = objs[f'Sol.{i:03}']
        _respan(obj, 26 if i == 1 else 46.5, 101+RANGE)
        changed.add(obj.name)
    for i, x0, x1, y0, y1 in (
            (11, 37.85, 41.116, 16, 35.63),
            (12, 43.236, 46.5, 16, 35.63),
            (14, 41.116, 43.236, 16, 25.62),
            (15, 41.116, 43.236, 25.62, 35.63)):
        obj = objs[f'Sol.{i:03}']
        _respan(obj, x0, x1)
        _respan(obj, y0, y1, 1)
        changed.add(obj.name)
    a, b, c, d = SLOTS[0]
    e, f, g, h = SLOTS[1]
    # The gallery continues beneath Couverture galerie up to the rotunda.
    assert b == e
    rectangles = [(23.37, a, -21.4, 16), (a, b, -21.4, c), (a, b, d, 16),
                  (e, f, -21.4, g), (e, f, h, 16),
                  (f, 101+RANGE, -21.4, 16)]
    assert abs(sum((b-a)*(d-c) for a,b,c,d in rectangles+list(SLOTS))
               - (101+RANGE-23.37)*37.4) < 1e-6
    _flat(objs['Sol.004'], rectangles)
    changed.add('Sol.004')

    terrain = objs['Relief • versants et gorge']
    m = terrain.matrix_basis
    inverse = m.inverted()
    if terrain.data.users > 1:
        terrain.data = terrain.data.copy()
    p = [m @ v.co for v in terrain.data.vertices]
    for v in p:
        # Stretch only the meadow between the escarpments. Keep the dam and
        # lake fixed. The eastern range translates with its trees.
        v.x += _offset(v.y) * min(1, max(0, (v.x-66)/15))
    for poly in terrain.data.polygons:
        pts = [p[j] for j in poly.vertices]
        if any(min(v.x for v in pts) < b and max(v.x for v in pts) > a and
               min(v.y for v in pts) < d and max(v.y for v in pts) > c
               for a, b, c, d in SLOTS):
            for v in pts:
                v.z = min(v.z, -6.)
    for v, pos in zip(terrain.data.vertices, p):
        v.co = inverse @ pos
    terrain.data.update()
    changed.add(terrain.name)
    bpy.context.view_layer.update()
    return changed


def _points(obj):
    p = np.empty((len(obj.data.vertices), 3), np.float32)
    obj.data.vertices.foreach_get('co', p.ravel())
    mat = np.asarray(obj.matrix_basis)
    return p @ mat[:3, :3].T + mat[:3, 3]


def _translate(obj, ids, delta):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    mesh = obj.data
    p = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get('co', p.ravel())
    p[ids] += np.asarray(delta) @ np.asarray(obj.matrix_basis.to_3x3().inverted()).T
    mesh.vertices.foreach_set('co', p.ravel())
    mesh.update()


def _grove(objects):
    """Register crown triangles to the trunk axis before moving the range."""
    import roots
    soil = roots._bed(roots.SOIL)
    wood = objects[roots.SHARED]
    v = _points(wood)[:724*8].reshape(-1, 8, 3)
    low, top = v[:, :4].mean(1), v[:, 4:].mean(1)
    shifts = np.zeros_like(low)
    for j, (x, y, z) in enumerate(low):
        if x <= 78 or abs(y) >= 54:
            continue
        shifts[j, 0] = _offset(y)
        ring = v[j, :4] + shifts[j]
        samples = np.vstack((ring, (ring+np.roll(ring, -1, 0))/2, ring.mean(0)))
        gap = max(p[2]-soil(p) for p in samples)
        if gap > 0:
            shifts[j, 2] = -gap-.04
    chosen = np.where((low[:, 0] > 67) & (abs(low[:, 1]) < 63))[0]
    base, peak = low[chosen], top[chosen]
    changed = {wood.name}
    matched = np.zeros(len(low), int)
    for j in range(4):
        obj = objects[f'Relief • lisières | pin {j}']
        pts = _points(obj).reshape(-1, 3, 3)
        tip = pts[np.arange(len(pts)), pts[:, :, 2].argmax(1)]
        mask = np.where((tip[:, 0] > 70) & (abs(tip[:, 1]) < 60))[0]
        x, y, z = (tip[mask, i, None] for i in range(3))
        f = (z-base[:, 2]) / (peak[:, 2]-base[:, 2])
        d = np.hypot(x-base[:, 0]-f*(peak[:, 0]-base[:, 0]),
                     y-base[:, 1]-f*(peak[:, 1]-base[:, 1]))
        d[(f < 0) | (f > 1.35)] = np.inf
        assert d.min(1).max() < .175 and np.partition(d, 1, axis=1)[:, 1].min() > .178
        ids = chosen[d.argmin(1)]
        matched += np.bincount(ids, minlength=len(low))
        inds = mask[:, None]*3 + np.arange(3)
        _translate(obj, inds.ravel(), np.repeat(shifts[ids], 3, axis=0))
        changed.add(obj.name)
    selected = shifts[:, 0] > 0
    assert matched[selected].min() >= 7
    _translate(wood, slice(0, 724*8), np.repeat(shifts, 8, axis=0))
    print('Range:', int(selected.sum()), 'firs and', matched[selected].sum(), 'crown triangles')
    return changed


def _alders(objects):
    import alders
    keys = [alders.STEMS] + [alders.BASE + f'aulne {n}' for n in range(6)]
    for name in keys:
        obj = objects[name]
        pts = _points(obj)
        mask = pts[:, 0] > 40
        if name == alders.STEMS:
            mask[:alders.FIRST] = False
        assert all(len({bool(mask[i]) for i in p.vertices}) == 1 for p in obj.data.polygons)
        delta = pts[mask] @ np.asarray(TURN.to_3x3()).T + ORIGIN3 - pts[mask]
        _translate(obj, mask, delta)
    return set(keys)


ORIGIN3 = np.array((*ORIGIN, 0.))


def build(rows, groups, reserve):
    """Use after the local stem, lantern, cemetery and road corrections."""
    scene = bpy.context.scene
    assert not scene.get(FLAG)
    objs = scene.objects
    import rise
    changed = rise.build(objs)
    changed.update(_ground(objs))
    _bridge_bays(objs)
    changed.update(_cuttings(objs, reserve))
    changed.update(_grove(objs))
    changed.update(_alders(objs))
    scene[FLAG] = True
    for obj, i, group in rows:
        if _move(obj, i, group):
            _turn(obj)
            if group == 'P':
                groups[obj.name] = 'C'
            else:
                changed.add(obj.name)
    bpy.context.view_layer.update()
    changed.update(_roadbed(objs))
    bpy.context.view_layer.update()
    return changed


def _bridge_bays(objs):
    """Preserve the existing cobbles along the road left by the church."""
    from bank import _respan
    # The ground sits just above the original street bed. Provide a stone
    # bedding course under the joints at each end instead of exposed grass.
    for label, box in (('west', (40.92, 46.5, -12.96, -3.27)),
                       ('east', (74.28, 83.97, -15.87, 4.09))):
        slab = _duplicate(objs['Grand-Rue.001'], 'East approach · bedding '+label)
        _respan(slab, *box[:2])
        _respan(slab, *box[2:], 1)
        _respan(slab, -.086, -.047, 2)
    for n in range(42, 48):
        source = objs[f'Pavage • Grès.{n:03}']
        copy = _duplicate(source, f'East approach · paving {n}')
        start = 40.92 + (n-42)//3 * 2.78
        _respan(copy, start-.053, start+2.833)


def _mesh(title, anchor, vertices, faces, material):
    data = bpy.data.meshes.new(title)
    data.from_pydata(vertices, [], faces)
    data.materials.append(material)
    data.update()
    obj = bpy.data.objects.new(title, data)
    obj.color = anchor.color
    for coll in anchor.users_collection:
        coll.objects.link(obj)
    return obj


def _roadbed(objs):
    """Put a solid subgrade under the thin road. Preserve the original summit."""
    from bank import _respan
    for key in ('Trottoir.002', 'Trottoir.003'):
        _respan(objs[key], 23.37, 46.5)
    road = objs['Beffroi • lacets | Paves']
    curb = objs['Beffroi • lacets | Dalle']
    edge = _points(road)
    assert edge.shape == (880, 3)
    # The bevel modifier is retained. The first 88 rings are the top,
    # the second 88 the underside. Ring centres run downhill to the bridge.
    upper, lower = edge.reshape(2, 88, 5, 3)[:, ::-1]
    assert abs(upper[0, 2, 0] - 49.001) < .0001
    assert abs(upper[-1, 2, 0] - 77.018) < .0001
    assert np.all(np.diff(upper[:, 2, 0]) > .3)
    assert np.max(np.ptp(lower[:, :, 2], axis=1)) < .0001
    verts, faces = [], []
    # Cross sections in the YZ plane. The top is buried 2 mm into the
    # existing road. The toe sits below local grade throughout the bend.
    for ring in lower:
        x, a, z = ring[0]
        b = ring[-1, 1]
        offset = len(verts)
        verts.extend(((x, a+.04, z+.002), (x, b-.04, z+.002),
                      (x, b-.24, -.095), (x, a+.24, -.095)))
        if offset:
            for k in range(4):
                j, r = offset+k, offset+(k+1)%4
                faces.append((j-4, r-4, r, j))
    end = len(verts)-4
    faces.extend(((3, 2, 1, 0), (end, end+1, end+2, end+3)))
    _mesh('East approach · roadbed', road, verts, faces, curb.data.materials[0])

    # Two short flares ease the transition to the existing stone courses.
    # Midpoint sag and edge heights are taken from the undisturbed sections.
    verts, faces = [], []
    rims, sides = [], []
    for ring, x0, mid, width, stone, sign in (
            (upper[0], 46.4, -8.19, 2.06, -.029, 1),
            (upper[-1], 78.25, -12.1, 1.78, -.029, -1)):
        x1, y1, height = ring[2]
        start = len(verts)
        for j in range(7):
            u = j/6
            blend = u*u*(3-2*u)
            x = (1-u)*x0 + u*(x1 + sign*.009)
            y = mid + u*(y1-mid)
            w = width + u*((ring[1,1]-ring[3,1])*.5-width)
            z = stone+(height-stone)*blend
            rim = z + (ring[1,2]-height)*blend
            ids = len(verts)
            verts.extend(((x, y+w, rim), (x, y, z), (x, y-w, rim),
                          (x, y-w, -.1), (x, y+w, -.1)))
            if j:
                for k in range(5):
                    a, b = ids+k, ids+(k+1)%5
                    face = (a-5, b-5, b, a)
                    faces.append(face if sign > 0 else face[::-1])
            if j not in (0, 6):
                continue
            cap = tuple(range(ids, ids+5))
            faces.append(cap[::-1] if (j == 0) == (sign > 0) else cap)
        for side in (-1, 1):
            for j in range(8):
                x0rim = len(rims)
                for u in (j/8+.0015, (j+1)/8-.0015):
                    blend = u*u*(3-2*u)
                    x = (1-u)*x0 + u*(x1 - sign*.003)
                    y = mid + u*(y1-mid)
                    w = width + u*((ring[1,1]-ring[3,1])*.5-width)
                    z = stone+(ring[1,2]-stone)*blend
                    for lateral, top in ((.17, True), (0, True), (0, False), (.17, False)):
                        rims.append((x, y+side*(w+lateral), z+.059 if top else -.10))
                for face in ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5),
                             (2,3,7,6), (3,0,4,7)):
                    ids = tuple(i+x0rim for i in face)
                    sides.append(ids if side*sign > 0 else ids[::-1])
    _mesh(RAMP, road, verts, faces, road.data.materials[0])
    rim_obj = _mesh(RIM, curb, rims, sides, curb.data.materials[0])
    bevel = rim_obj.modifiers.new('Stone edge', 'BEVEL')
    bevel.width, bevel.segments = .004, 2
    return {'Trottoir.002', 'Trottoir.003'}


def _sample_meshes(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    v, f = [], []
    for obj in objects:
        evaluated = obj.evaluated_get(deps)
        m, data = evaluated.matrix_world, evaluated.data
        offset = len(v)
        v.extend(m @ vertex.co for vertex in data.vertices)
        f.extend(tuple(i+offset for i in face.vertices) for face in data.polygons)
    return BVHTree.FromPolygons(v, f)


def _traces(scene):
    """Walk the bend along the measured crown of each original course."""
    road = scene.objects['Beffroi • lacets | Paves']
    mid = _points(road)[:440].reshape(88, 5, 3)[::-1, 2, :2]
    # Coordinates below use the pre-turn plan for the old, unchanged gate.
    def plan(x, y):
        return (ORIGIN[0]+y, ORIGIN[1]-x)
    main = [(23.7, -8.19), (46.4, -8.19), *mid, (78.25, -12.1),
            plan(52.94, -6), plan(52.94, 1.35), plan(52.4, 5.05)]
    stairs = [main[-1], plan(52.4, 8.85)]
    cemetery = [main[-1], plan(45.75, 5.05), plan(45.75, 13.5),
                plan(42.18, 14.86), plan(42.18, 19.4)]
    for name, chain in (('bridge to churchyard', main), ('front steps', stairs),
                        ('graveyard to crypt', cemetery)):
        line = np.asarray(chain)
        samples = []
        for a, b in zip(line, line[1:]):
            delta = b-a
            direction = delta/np.linalg.norm(delta)
            normal = np.array([-direction[1], direction[0]])
            count = int(math.ceil(np.linalg.norm(delta)/.04))
            samples.extend(np.linspace(a, b, count, endpoint=False)[:, None, :] +
                           normal * np.linspace(-.24, .24, 5)[None, :, None])
        yield name, np.asarray(samples)


def check():
    """Sample the surface and aperture. This is not a character simulation."""
    scene = bpy.context.scene
    assert scene.get(FLAG)
    objects = scene.objects
    from roots import SOIL
    names = set(SOIL + [
        'Pont • canal | voiePont', 'Pont • canal | schistePont',
        'Grand-Rue.001', 'Allée.004', 'Bordure.008', 'Bordure.009',
        'Beffroi • lacets | Paves', 'Beffroi • lacets | Dalle',
        'Perron de la grille | Paves', 'Cimetière • allées | Schiste',
        'Parvis • ardoise', 'Parvis • calcaire', 'Parvis • arase mouillée',
        'Parvis • lichen gris', 'Parvis • acier bruni',
        'Caveau • seuil', 'Caveau • seuil.001', 'Caveau • seuil.002', RAMP,
    ] + [f'Pavage • Grès.{i:03}' for i in range(39, 54)] +
        [f'East approach · paving {i}' for i in range(42, 48)])
    surface = _sample_meshes(objects[n] for n in sorted(names))
    counters = []
    for name, rows in _traces(scene):
        high = 5 if name == 'bridge to churchyard' else 1.03
        heights = []
        for x, y in rows.reshape(-1, 2):
            p = surface.ray_cast((x, y, high), (0, 0, -1), high+.15)[0]
            if p is None:
                raise ValueError(f'No support on {name} at {x:.3f}, {y:.3f}')
            heights.append(p.z)
        z = np.array(heights).reshape(-1, 5)
        d = np.abs(np.diff(z, axis=0))
        worst = np.unravel_index(d.argmax(), d.shape)
        print(name, len(heights), 'samples, elevation range', round(z.min(), 3),
              round(z.max(), 3), 'largest interval', round(d.max(), 3),
              'at', rows[worst].round(3))
        counters.append((z.min(), z.max(), d.max()))
    gate = _sample_meshes(objects['Grille de la chapelle | '+m] for m in ('Fonte', 'Fers'))
    for y in np.linspace(-11.86, -11.38, 25):
        for z in np.linspace(.09, 1.93, 47):
            assert gate.ray_cast((86.5, y, z), (1, 0, 0), 2.2)[0] is None
    print('Church gate: 1175 clear rays inside the open leaf')
    for (low, high, step), (lo, hi, limit) in zip(counters, (
            (-.052, 3.03, .092), (-.052, .94, .205), (-.052, .34, .2))):
        assert lo < low and high <= hi and step < limit, (low, high, step)
    assert counters[0][1] > 3 and counters[1][1] > .9 and counters[2][1] > .32
    return counters


def _cuttings(objs, reserve):
    """Recover the shoulder where an earlier cut left open stone fragments."""
    import bmesh
    from slope import _faces
    pair = [objs['Pont • chemin des sources | '+m] for m in ('roc', 'mousse')]
    points = np.vstack([_points(o) for o in pair])
    split = len(pair[0].data.vertices)
    tris = np.vstack((_faces(pair[0]), _faces(pair[1])+split))
    # Rock faces are split across materials, sometimes down to individual
    # triangles. Eliminate only *whole* spatially connected fragments.
    keys, group = np.unique(points.round(4), axis=0, return_inverse=True)
    group = group.ravel()
    labels = np.arange(len(keys))
    faces = group[tris]
    while True:
        previous = labels.copy()
        np.minimum.at(labels, faces.ravel(), np.repeat(labels[faces].min(1), 3))
        labels = labels[labels]
        if np.array_equal(labels, previous):
            break
    region = (keys[:, 0] > 39.6) & (keys[:, 1] < -9.9)
    drop = np.setdiff1d(labels[region], labels[~region])
    selected = np.isin(labels[group], drop)
    assert np.all(np.ptp(selected[tris].astype(int), axis=1) == 0)
    assert selected.sum() == 244, selected.sum()
    for obj, mask in zip(pair, (selected[:split], selected[split:])):
        if reserve is not None:
            original = obj.copy()
            original.name = 'Old cut · '+obj.name
            reserve.objects.link(original)
        obj.data = obj.data.copy()
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            doomed = [v for v, remove in zip(bm.verts, mask, strict=True) if remove]
            bmesh.ops.delete(bm, geom=doomed, context='VERTS')
            bm.to_mesh(obj.data)
            obj.data.update()
            assert obj.data.has_custom_normals
        finally:
            bm.free()

    # The exact outline of the road cut is inferred. Use a low outcrop of
    # closed solids, with no vegetation or stone across the walking line.
    vertices, polygons, slots = [], [], []
    boulders = ((40.1, -12.4, 1.66, 1.65, 2.35), (41.65, -11.86, 1.50, 1.15, 1.47),
                (43.0, -12.87, 1.83, 1.78, 1.97), (44.22, -11.58, 1.27, 1.10, .92),
                (45.7, -12.47, 1.57, 1.49, 1.42), (47.34, -12.17, 1.42, 1.34, 1.11),
                (48.68, -12.46, 1.28, 1.45, 1.58))
    for i, (x, y, length, breadth, height) in enumerate(boulders):
        start = len(vertices)
        for j, (level, radius) in enumerate(((-.45, .89), (.14, 1), (.69, .83), (.91, .49))):
            for k in range(9):
                a = math.tau*k/9 + .29*i + .075*j
                r = radius*(.97+.09*math.sin(7*i+3*k+j))
                vertices.append((x+length*r*math.cos(a)+.04*j,
                                 y+breadth*r*math.sin(a)-.036*j,
                                 level*height+.084*math.cos(2*a+i+j)))
            if j:
                for k in range(9):
                    a = start+(j-1)*9+k
                    b = start+(j-1)*9+(k+1)%9
                    polygons.extend(((a, b, b+9), (a, b+9, a+9)))
                    slots.extend((int(j == 3 and (k+i)%3 != 1), int(j == 3)))
        apex = len(vertices)
        vertices.append((x+.15, y-.2, height+.03))
        for k in range(9):
            polygons.append((start+27+k, start+27+(k+1)%9, apex))
            slots.append(1)
        polygons.append(tuple(range(start+8, start-1, -1)))
        slots.append(0)
    outcrop = _mesh('East approach · road cut', pair[0], vertices, polygons,
                    pair[0].data.materials[0])
    outcrop.data.materials.append(pair[1].data.materials[0])
    for face, slot in zip(outcrop.data.polygons, slots, strict=True):
        face.material_index = slot
    outcrop.data.update()
    return {o.name for o in pair}
