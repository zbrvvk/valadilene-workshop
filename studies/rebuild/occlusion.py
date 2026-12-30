"""Read-only test of the mill wing against the upper hall glazing in CI.

Run with Blender 4.3.2, e.g. blender -b MODEL.blend -P occlusion.py
The PC plates are 00:32:15 (067) and 01:26:45 (173). Count from the rose
towards the wheel. Each grid samples the outward glass face in world space,
not pixels. A blocked ray hits one of the five wing meshes before the glass.
An unblocked ray can still meet the bridge, wheel, window frame or scenery.
"""

import bpy
from mathutils.bvhtree import BVHTree

WING = 'Manufacture • tour des eaux | '
HALL = 'Manufacture • façade de la rivière | verreV'
BAYS = (('nearest', 32), ('next', 16))


def _points(obj):
    assert obj.type == 'MESH' and not obj.parent and not obj.modifiers
    world = obj.matrix_basis
    return [world @ v.co for v in obj.data.vertices]


def _tree(parts):
    vertices, triangles = [], []
    for obj in parts:
        start = len(vertices)
        vertices.extend(_points(obj))
        triangles.extend(tuple(start + j for j in tri.vertices)
                         for tri in obj.data.loop_triangles)
    assert triangles
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True)


def _grid(p):
    # Keep the probes half a percent inside each edge.
    for i in range(21):
        t = .005 + .99*i/20
        low, high = p[0].lerp(p[1], t), p[4].lerp(p[5], t)
        for j in range(41):
            yield low.lerp(high, .005 + .99*j/40)


def _burial(box, pane):
    # First eight vertices of briqueV form the solid rectangular core
    # below the gable. Exclude the curved roof from this lower bound.
    extents = []
    for j in (3, 1, 4):  # from front to rear, across the wing, up
        edge = box[j] - box[0]
        axis = edge.normalized()
        length = edge.length
        assert all(min(abs(h), abs(h-length)) < .0001
                   for h in ((p-box[0]).dot(axis) for p in box))
        distances = [(p-box[0]).dot(axis) for p in pane]
        extents.append((min(distances), max(distances), length))
    (u0, u1, depth), (v0, v1, width), (z0, z1, height) = extents
    margins = (u0, depth-u1, v0, width-v1)
    if v0 >= width or v1 <= 0:
        return f'{max(v0-width,-v1):.3f} m clear of the brick core laterally'
    if min(margins) < 0:
        return 'outside or straddling the brick footprint'
    buried = max(0., min(height, z1) - max(0., z0))
    return (f'{buried:.3f} m of {z1-z0:.3f} m height inside the brick core, '
            f'full width {v1-v0:.3f} m, minimum side cover {min(v0,width-v1):.3f} m, '
            f'front glass face {u0:.3f} m behind the wing front')


def report():
    scene, = [s for s in bpy.data.scenes if s.name.startswith('01 ')]
    parts = [ob for ob in scene.objects if ob.name.startswith(WING)]
    assert len(parts) == 5
    tree = _tree(parts)
    box = _points(scene.objects[WING + 'briqueV'])[:8]
    glass = _points(scene.objects[HALL])
    assert len(glass) == 288
    for name, start in BAYS:
        pane = glass[start:start+8]
        print('Upper hall bay', name, '-', _burial(box, pane))
        samples = list(_grid(pane))
        for number in ('067', '173'):
            camera, = [ob for ob in scene.objects if ob.type == 'CAMERA'
                       and ob.name.startswith(number + ' ·')]
            assert not camera.parent and camera.data.type == 'PERSP'
            eye = camera.matrix_basis.translation
            blocked = 0
            for pt in samples:
                ray = pt-eye
                hit = tree.ray_cast(eye, ray.normalized(), ray.length-.0001)
                blocked += hit[0] is not None
            print(f'  {number}: wing blocks {blocked}/{len(samples)} rays')


if __name__ == '__main__':
    report()
