"""Join the v84.2 pavement patches before moving the church.

Use the 348 original upper triangles. The new side shelves extend only under
the adjoining curb blocks. Later models already have the resulting profile.
"""
import bpy
import bmesh
from mathutils import Vector


def _finish(bm, data, count):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    assert len(bm.faces) == count
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert min(f.calc_area() for f in bm.faces) > 1.e-6
    assert bm.calc_volume(signed=True) > 0
    bm.to_mesh(data)
    bm.free()
    data.update()


def _paving(road, curb):
    data = road.data
    assert len(data.vertices) == 696 and len(data.polygons) == 348
    assert not data.uv_layers and not data.shape_keys
    assert road.rotation_euler.z == 0 and tuple(road.scale) == (1., 1., 1.)
    points = [tuple(v.co) for v in data.vertices]
    edge = [curb.matrix_basis @ v.co for v in curb.data.vertices]
    rows = [[j*8+1, j*8, j*8+5] for j in range(87)] + [[690, 691, 694]]
    verts, lookup, base = [], {}, []
    for j, row in enumerate(rows):
        bearing, outside = [], []
        for side in (0, 1):
            centres = []
            for step, shift in ((j-1, 0), (j, 2)):
                if not 0 <= step < 87:
                    continue
                i = 8+16*step+8*side+shift
                bearing.append(edge[i].z)
                centres.append((edge[i].x+edge[i+1].x)/2)
            p = Vector(points[row[side*2]])
            x = sum(centres)/len(centres) - road.location.x
            assert .03 < (p.x-x)*(1-2*side) < .121
            p.x = x
            outside.append(p)
        verts.append(outside[0])
        for k in row:
            lookup[points[k]] = len(verts)
            verts.append(Vector(points[k]))
        verts.append(outside[1])
        base.append(min(bearing) - road.location.z)
    assert len(verts) == 440 and len(lookup) == 264
    faces = []
    for poly in data.polygons:
        a, b, c = (lookup[points[k]] for k in poly.vertices)
        up = (verts[b]-verts[a]).cross(verts[c]-verts[a]).z > 0
        faces.append((a, b, c) if up else (a, c, b))
    for i in range(0, 435, 5):
        faces.extend(((i+1, i, i+5), (i+1, i+5, i+6),
                      (i+3, i+9, i+4), (i+3, i+8, i+9)))
    lower = []
    for i, p in enumerate(verts):
        z = base[i//5]
        assert .015 < p.z-z < .038
        lower.append(Vector((p.x, p.y, z)))
    verts.extend(lower)
    faces += [tuple(i+440 for i in reversed(f)) for f in faces]
    loop = [*range(5), *range(9, 440, 5), *range(438, 434, -1), *range(430, 0, -5)]
    for j, a in enumerate(loop):
        b = loop[j-1]
        faces.extend(((a, b, b+440), (a, b+440, a+440)))
    loc, size = data.texspace_location.copy(), data.texspace_size.copy()
    data.clear_geometry()
    data.from_pydata(verts, [], faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    _finish(bm, data, 1756)
    data.use_auto_texspace = False
    data.texspace_location, data.texspace_size = loc, size
    assert all(tuple(data.vertices[k].co) == pos for pos, k in lookup.items())


def _curbs(curb):
    data = curb.data
    assert len(data.vertices) == 1400 and len(data.polygons) == 2092
    bm = bmesh.new()
    bm.from_mesh(data)
    vertices = list(bm.verts)
    for side in (0, 1):
        start = [vertices[4*side+i] for i in (0, 1, 3, 2)]
        end = [vertices[8+8*side+i] for i in (3, 2, 6, 7)]
        assert all(.0019 < a.co.y-b.co.y < .0022 for a,b in zip(start, end))
        old = [f for f in bm.faces if all(v in end for v in f.verts)]
        assert len(old) == 2
        for f in old:
            bm.faces.remove(f)
        for e in list(bm.edges):
            if not e.link_faces and all(v in end for v in e.verts):
                bm.edges.remove(e)
        for i in range(4):
            a, b, c, d = start[i-1], start[i], end[i], end[i-1]
            bm.faces.new((a, b, c))
            bm.faces.new((a, c, d))
    _finish(bm, data, 2104)


def build(objects):
    road = objects['Beffroi • lacets | Paves']
    curb = objects['Beffroi • lacets | Dalle']
    if len(road.data.vertices) == 880:
        return set()
    for obj in (road, curb):
        obj.data = obj.data.copy()
    _paving(road, curb)
    _curbs(curb)
    bpy.context.view_layer.update()
    return {road.name, curb.name}
