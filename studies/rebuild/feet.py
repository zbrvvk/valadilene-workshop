"""Close the exposed parts of two gate-light bases and one hillside tree.

Keep the upper silhouettes fixed. Fit only the original bottom rings.
The pavement is bevelled, so use the evaluated mesh for the support rays.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _fit(edit):
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    changed = set()
    # Both releases use two equally sized posts, each with its own first
    # 24-vertex ring. The earlier ironwork has an extra 574 vertices per post.
    posts = 'Réverbères doubles | Fonte'
    count_iron = len(scene.objects[posts].data.vertices)
    assert count_iron in (10936, 12084)
    for name, count, rings, surfaces in [
            (posts, count_iron, [(0, 24), (count_iron // 2, 24)],
             ['Perron de la grille | Paves', 'Perron de la grille | Schiste']),
            ('Ель · 4570', 81822, [(0, 9)], ['Beffroi • lacets | Lichen'])]:
        verts, faces = [], []
        for key in surfaces:
            ob = scene.objects[key].evaluated_get(deps)
            offset = len(verts)
            verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
            faces.extend(tuple(i+offset for i in p.vertices) for p in ob.data.polygons)
        tree = BVHTree.FromPolygons(verts, faces)
        obj = scene.objects[name]
        assert len(obj.data.vertices) == count and not obj.parent
        m = obj.matrix_basis
        if edit and obj.data.users > 1:
            obj.data = obj.data.copy()
        for start, sides in rings:
            ids = range(start, start + sides)
            p = [m @ obj.data.vertices[j].co for j in ids]
            assert max(v.z for v in p) - min(v.z for v in p) < .002
            samples = [sum(p, Vector()) / sides]
            for a, b in zip(p, p[1:] + p[:1]):
                samples.extend(a.lerp(b, i / 8) for i in range(8))
            gaps = []
            for v in samples:
                surface = tree.ray_cast(v + Vector((0, 0, 1)), (0, 0, -1), 2)[0]
                assert surface, (name, v)
                gaps.append(v.z - surface.z)
            gap = max(gaps)
            print(name, start, 'samples', len(samples), 'max gap (mm)', round(gap*1000, 3))
            if edit:
                assert .025 < gap < .045
                delta = m.to_3x3().inverted() @ Vector((0, 0, -gap-.003))
                for i in ids:
                    obj.data.vertices[i].co += delta
                changed.add(name)
            else:
                assert abs(gap + .003) < .0001
        if edit:
            obj.data.update()
    return changed


def check():
    _fit(False)


def build():
    bpy.context.view_layer.update()
    result = _fit(True)
    bpy.context.view_layer.update()
    check()
    return result
