"""Rebuild the street and channel beds after the district transforms.

Use after district placement. Meshes in the reserve are excluded from the
linked overview scenes. Coordinates are metres in the town's (+X) road frame.
"""
import math

import bmesh
import bpy
from mathutils import Vector


def _rectangles(dx):
    """Tile the terraces around the exact voids of the previous foundations."""
    west, east = -103, max(101, 100 + dx)
    left, right = 27.23 + dx, 40.77 + dx
    a, b, c, d = (v + dx for v in (55.25, 58.516, 60.636, 63.9))
    lots = [
        (west, 7, -58.4, -21.4), (26, east, -58.4, -21.4),
        (west, east, -144.4, -58.4),
        (west, left, -21.4, 16), (right, east, -21.4, 16),
        (d, east, 16, 35.63), (west, a, 31.4, 35.63),
        (west, d, 35.63, 81.7), (west, 81.91, 81.7, 114),
        (west, east, 114, 128), (96.61, east, 81.7, 114),
        (a, b, 16, 26.8), (c, d, 16, 26.8), (d, east, 35.63, 81.7),
        (b, c, 16, 19.52), (b, c, 25.62, 26.8), (west, east, 128, 139),
        (west, 26.8 + dx, 16, 31.4), (49.25 + dx, a, 16, 31.4),
    ]
    cuts = [
        (7, 26, -58.4, -21.4), (left, right, -21.4, 16),
        (26.8 + dx, 49.25 + dx, 16, 31.4),
        (b, c, 19.52, 25.62), (a, d, 26.8, 35.63),
        (81.91, 96.61, 81.7, 114),
    ]
    # A gap on the plan would expose a void below grade. Check the whole
    # partition, including the tiny strip between the crypt and its entrance.
    total = 0
    for i, (x0, x1, y0, y1) in enumerate(lots + cuts):
        assert west <= x0 < x1 <= east and -144.4 <= y0 < y1 <= 139
        total += (x1 - x0) * (y1 - y0)
        for p, q, r, s in (lots + cuts)[:i]:
            assert q <= x0 or p >= x1 or s <= y0 or r >= y1
    assert abs(total - (east - west) * 283.4) < 1e-6
    return lots, cuts


def _sculpt(obj, cuts, dx):
    """Keep the valley slopes, easing them down near the relocated districts."""
    mesh, world = obj.data, obj.matrix_basis
    inverse = world.inverted()
    points = [world @ v.co for v in mesh.vertices]
    deep = set()
    for f in mesh.polygons:
        xs = [points[i].x for i in f.vertices]
        ys = [points[i].y for i in f.vertices]
        l, r, b, t = min(xs), max(xs), min(ys), max(ys)
        # Lower all three vertices, even if a triangle spans the whole stream.
        if any(l < x1 + .1 and r > x0 - .1 and b < y1 + .1 and t > y0 - .1
               for x0, x1, y0, y1 in cuts):
            deep.update(f.vertices)
    for i, p in enumerate(points):
        x, y, z = p
        if i in deep:
            p.z = min(z, -6)
        else:
            # Leave the southern railway cutting in its original local frame.
            street = max(-78-x, x-max(93, 101+dx), -52-y, y-38)
            forest = max(29-x, x-102, 54-y, y-133)
            u = min(1, max(0, min(street, forest) / 16))
            p.z = z + (min(-.51, z) - z) * (1 - u*u*(3-2*u))
        mesh.vertices[i].co = inverse @ p
    mesh.update()


def _trim(obj, line):
    """Remove the former blind end, leaving the northern outlet untouched."""
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        p = obj.matrix_basis.inverted() @ Vector((0, line, 0))
        n = obj.matrix_basis.to_3x3().transposed() @ Vector((0, 1, 0))
        result = bmesh.ops.bisect_plane(
            bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            dist=1e-5, plane_co=p, plane_no=n.normalized(), clear_inner=True)
        if obj.name != 'Canal • eau courante':
            edges = [e for e in result['geom_cut'] if isinstance(e, bmesh.types.BMEdge)
                     and e.is_valid and e.is_boundary]
            if edges:
                bmesh.ops.holes_fill(bm, edges=edges)
        assert bm.faces
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()


def _respan(obj, low, high, axis=0):
    assert low < high
    coords = [v.co[axis] for v in obj.data.vertices]
    a, b = min(coords), max(coords)
    obj.scale[axis] = (high - low) / (b - a)
    obj.location[axis] = low - a * obj.scale[axis]


def _notch(obj):
    """Transfer the entrance cutout to the factory pavement."""
    # The south edge has a slightly different setback from the north edge.
    left, right = -17.65, -10.65
    rim = [(-72.5, -16.906), (obj.location.x + max(p[0] for p in obj.bound_box)
                               * obj.scale.x, -16.906)]
    rim.extend([(rim[1][0], -13.106), (right, -13.106), (right, -16.37),
                (left, -16.37), (left, -13.106), (-72.5, -13.106)])
    inv = obj.matrix_basis.inverted()
    verts = [inv @ Vector((x, y, z)) for z in (-.159, -.019) for x, y in rim]
    faces = [tuple(reversed(range(8))), tuple(range(8, 16))]
    faces += [(i, (i+1) % 8, (i+1) % 8 + 8, i+8) for i in range(8)]
    obj.data.clear_geometry()
    obj.data.from_pydata(verts, [], faces)
    obj.data.update()


def _cut_flags(obj):
    """Trim only the flagstones in the apron. Keep the kerb on the far side."""
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        m = obj.matrix_basis
        # The meshes are made of disconnected paving stones. Clip along
        # two vertical joints and remove only the southern inner pieces.
        for x in (-17.65, -10.65):
            geom = [v for v in bm.verts if (m @ v.co).y < -13.02]
            edges = {e for v in geom for e in v.link_edges}
            faces = {f for e in edges for f in e.link_faces}
            bmesh.ops.bisect_plane(bm, geom=geom + list(edges) + list(faces),
                                   plane_co=(x - m.translation.x, 0, 0),
                                   plane_no=(1, 0, 0), dist=.00001)
        remove = []
        for f in bm.faces:
            p = m @ f.calc_center_median()
            if -17.65 < p.x < -10.65 and p.y < -13.014:
                remove.append(f)
        if remove:
            bmesh.ops.delete(bm, geom=remove, context='FACES')
            bm.to_mesh(obj.data)
            obj.data.update()
    finally:
        bm.free()


def _spill(source, dx):
    """Join the mill surface to the lower reach, a 0.42 m difference."""
    mesh = bpy.data.meshes.new('Channel · spill')
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.location = (34 + dx, -21.4, -3)
    obj.color = source.color
    mesh.materials.append(source.material_slots[0].material)
    for collection in source.users_collection:
        collection.objects.link(obj)
    verts, faces = [], []
    nx, ny = 72, 20
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            x = 13.72 * (i / nx - .5)
            y = .093 + v * .73
            # Slip below the receiving water, with a small irregular crest.
            z = .0219 - .45 * v*v + .018 * math.sin(math.pi*v) * (
                math.sin(5*x + v) + .45*math.sin(19*x + 2*v))
            verts.append((x, y, z))
            if i and j:
                k = len(verts) - 1
                faces.append((k-nx-2, k-nx-1, k, k-1))
    mesh.from_pydata(verts, [], faces)
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.update()
    return obj


def build(dx):
    """Apply after the local poses. Return changed source object names."""
    lots, cuts = _rectangles(dx)
    if not (7 < 27.14 + dx < 40.86 + dx < 26):
        raise ValueError("The bridge mouth must fit within the mill channel")
    objects = bpy.data.objects
    reserve = bpy.data.collections.new('Terrain · XCIII reserve')
    reserve.hide_render = reserve.hide_viewport = True
    bpy.context.scene.collection.children.link(reserve)
    changed = set()

    def edit(name, mesh=False):
        obj = objects[name]
        assert name not in changed
        changed.add(name)
        old = obj.copy()
        old.name = 'XCIII · ' + name
        reserve.objects.link(old)
        if mesh:
            obj.data = obj.data.copy()
        return obj

    def store(name):
        obj = objects[name]
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        reserve.objects.link(obj)
        changed.add(name)

    names = ['Sol'] + [f'Sol.{i:03}' for i in range(1, 17)]
    names.extend(['Canal • assise de prairie', 'Canal • assise de prairie.001'])
    for name, (left, right, bottom, top) in zip(names, lots, strict=True):
        obj = edit(name)
        _respan(obj, left, right)
        _respan(obj, bottom, top, 1)
        _respan(obj, -5.9, -.0505, 2)
    _sculpt(edit('Relief • versants et gorge', mesh=True), cuts, dx)

    # The original southern end contained a cross wall, a second culvert and
    # the ends of the bed and abutments. The two reaches now meet here.
    for name in ('Quai', 'Retour • Quai arrière | 0'):
        store(name)
    for label in ('lit de schiste', 'grès piqué', 'fond de la voûte',
                  'fer noirci', 'assise 0', 'assise 1', 'assise 2',
                  'assise 3', 'eau courante'):
        obj = edit('Canal • ' + label, mesh=True)
        _trim(obj, -21.4)
    _spill(objects['Canal • eau courante'], dx)

    for name in ('Grand-Rue.001', 'Trottoir.002', 'Trottoir.003'):
        edit(name).location.x += dx
    for name in ('Grand-Rue', 'Chemin', 'Trottoir', 'Trottoir.001'):
        obj = edit(name, mesh=name == 'Trottoir.001')
        if name == 'Trottoir':
            # Restore the straight kerb where the entrance used to be.
            obj.data = objects['Trottoir.002'].data.copy()
        _respan(obj, -71.5 if name == 'Chemin' else -72.5,
                (27.20 if name == 'Chemin' else 27.23) + dx)
    _notch(objects['Trottoir.001'])
    for i in range(4):
        _cut_flags(edit(f'Retour • Trottoirs | {i}', mesh=True))

    # Hold the slab normals at right angles. Smooth shading used to
    # interpolate from the vertical river bank across the entire meadow.
    for name in [*names, 'Trottoir', 'Trottoir.001', 'Trottoir.002', 'Trottoir.003',
                 'Grand-Rue', 'Grand-Rue.001', 'Chemin']:
        obj = objects[name]
        if len(obj.data.vertices) <= 16 and any(p.use_smooth for p in obj.data.polygons):
            if obj.data.users > 1:
                obj.data = obj.data.copy()
            for face in obj.data.polygons:
                face.use_smooth = False
            obj.data.update()
    objects['Sol'].color = objects['Sol.001'].color
    # Reuse the original staggered sets of cobbles up to the bridge apron.
    start, stop = -15.78, 13.45 + dx
    count = round((stop - start) / 4.175)
    assert 1 <= count <= 7
    pitch = (stop - start) / count
    for i in range(21):
        name = f'Pavage • Grès.{18+i:03}'
        col = i // 3
        if col >= count:
            store(name)
        else:
            pad = .074 * pitch / 4.175
            _respan(edit(name), start + col*pitch - pad, start + (col+1)*pitch + pad)
    bpy.context.view_layer.update()
    print('Channel and roadway:', len(changed), 'source objects,', count, 'paving bays')
    return changed
