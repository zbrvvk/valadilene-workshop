"""Remove only the two obsolete copper rows in front of the covered bridge.

The source is pinned by rebuild.py. The release preserves the other islands,
including the bolts on the curved metalwork. No speculative replacement.
"""
import bpy
import bmesh
from mathutils import Vector

OBJECT = 'Rivière • relief | cuivre'
STARTS = (1608, 2040)


def clean():
    obj = bpy.data.objects[OBJECT]
    mesh = obj.data
    assert (len(mesh.vertices), len(mesh.polygons), mesh.users) == (5684, 7952, 1)
    assert mesh.shape_keys is None and len(mesh.materials) == 1
    remove = set()
    for start in STARTS:
        for i in range(10):
            base = start + i * 12
            ids = set(range(base, base + 12))
            faces = [set(p.vertices) for p in mesh.polygons if ids.intersection(p.vertices)]
            assert len(faces) == 16 and set.union(*faces) == ids
            assert not any(len(ids.intersection(e.vertices)) == 1 for e in mesh.edges)
            pts = [obj.matrix_world @ mesh.vertices[j].co for j in sorted(ids)]
            centre = sum(pts, Vector()) / len(pts)
            assert -24.4 < centre.x < -23.3 and 21.1 < centre.y < 23.4
            assert abs(centre.z - (0.233 + i * 0.276)) < 0.001
            remove.update(ids)
    assert len(remove) == 240
    # Compare remaining faces by their vertex coordinates, independent of index order.
    def signature(exclude):
        coords = [tuple(v.co) for v in mesh.vertices]
        return sorted(tuple(coords[j] for j in p.vertices) for p in mesh.polygons
                      if not exclude.intersection(p.vertices))
    keep = signature(remove)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[j] for j in sorted(remove)], context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert (len(mesh.vertices), len(mesh.polygons)) == (5444, 7632)
    assert signature(set()) == keep
    print('BRIDGE', obj.name, len(remove), 'vertices, 320 faces removed. Other faces unchanged.')


if __name__ == '__main__':
    clean()
