"""Close the two paper-thin paths at the station in view 072.

The top edges come from the model. The underside follows the existing
adjacent paving. It is an internal construction detail, not a PC measurement.
"""
import bpy
import bmesh
from mathutils import Vector


def seat_paths():
    ob = bpy.data.objects['Parvis • allées | roadS']
    mesh = ob.data
    assert (len(mesh.vertices), len(mesh.polygons), mesh.users) == (24, 28, 1)
    assert not ob.modifiers and not mesh.shape_keys and len(mesh.materials) == 1
    world = ob.matrix_basis.copy()
    local = world.inverted()
    vs = [world @ v.co for v in mesh.vertices]
    assert all(abs(v.z - 0.007) < 0.0001 for v in vs[:4])
    assert all(abs(v.z - 0.018) < 0.0001 for v in vs[4:8])
    assert all(p.normal.z < -0.999 for p in list(mesh.polygons)[:4])
    levels = []
    for name in ('Allée.015', 'Allée.016'):
        other = bpy.data.objects[name]
        levels.append(min((other.matrix_basis @ v.co).z for v in other.data.vertices))
    assert all(abs(z + 0.1) < 0.0001 for z in levels)
    soil = bpy.data.objects['Sol.006']
    datum = max((soil.matrix_basis @ v.co).z for v in soil.data.vertices)
    assert max(levels) < datum < min(v.z for v in vs[:8])
    topo = [tuple(p.vertices) for p in mesh.polygons]
    assert topo[:4] == [(0,1,2), (0,2,3), (4,5,6), (4,6,7)]
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    original = list(bm.verts)
    for k in (0, 4):
        top = original[k:k+4]
        bottom = [bm.verts.new(local @ Vector((v.x, v.y, min(levels)))) for v in vs[k:k+4]]
        bm.faces.new(bottom)
        for i in range(4):
            j = (i+1) % 4
            bm.faces.new((top[i], top[j], bottom[j], bottom[i]))
    # Face normals point outwards on each of the four independent solids.
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert (len(mesh.vertices),len(mesh.polygons)) == (32,38)
    assert all((world @ mesh.vertices[i].co - v).length < 0.00001 for i,v in enumerate(vs))
    assert all(p.normal.z > 0.999 for p in list(mesh.polygons)[:4])
    assert all(set(mesh.polygons[i].vertices) == set(f) for i,f in enumerate(topo))
    print('PAVING', len(vs), 'existing positions preserved. Underside', min(levels), 'terrain', datum)
