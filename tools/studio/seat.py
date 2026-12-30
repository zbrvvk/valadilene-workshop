"""Seat the two windows and the small door of 146 against the measured wall.
All coordinates below belong to the separate street study in scene 03.
"""
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# First and end-exclusive polygon, material of the decorative front panel.
FIXTURES = ((163, 495, 'rose'), (495, 827, 'rose'), (827, 1150, 'door.001'))


def view():
    s = next(x for x in bpy.data.scenes if x.name.startswith('03 '))
    ob = next(o for o in s.objects if o.name.startswith('146.04 '))
    assert ob.type == 'MESH' and ob.data.users == 1
    assert ob.parent is None and not ob.constraints
    assert s.camera.name.startswith('146 ') and s.camera.parent is None
    bpy.context.window.scene = s
    s.frame_set(s.frame_current)
    bpy.context.view_layer.update()
    # The world matrix can still be stale for an inactive scene in background mode.
    assert not s.camera.constraints and not s.camera.animation_data
    assert (s.camera.matrix_basis.translation - Vector((0, 0, 2.6))).length < 0.00001
    return s, ob


def repair():
    scene, ob = view()
    mesh = ob.data
    world = ob.matrix_basis.copy()
    local = world.inverted()
    vs = [world @ v.co for v in mesh.vertices]
    cam = scene.camera
    eye = cam.matrix_basis.translation
    inverse = cam.matrix_basis.inverted()
    frustum = cam.data.view_frame(scene=scene)
    left, bottom, plane = [min(values) for values in zip(*frustum)]
    right, top, _ = [max(values) for values in zip(*frustum)]
    faces = list(mesh.polygons)
    tag = lambda p: mesh.materials[p.material_index].name
    assert len(faces) > 1202 and all(tag(p) == 'brick.001' for p in faces[:144])
    wall = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in faces[:144]])

    def hit(v):
        pos, _, _, distance = wall.ray_cast(eye, (v - eye).normalized(), 50)
        assert pos is not None, tuple(v)
        return pos, distance - (v - eye).length

    # Perspective map. The reciprocal depth increment is affine in the
    # camera plane. Thus straight lines stay straight and a planar pane
    # stays planar. The view looks directly down the local street's +Y.
    def uv(v):
        q = v - eye
        return Vector((q.x / q.y, q.z / q.y, 1))

    def screen(v):
        p = inverse @ v
        assert p.z < 0
        return Vector((800 * (p.x * plane / p.z - left) / (right - left),
                       600 * (top - p.y * plane / p.z) / (top - bottom)))

    updates = {}
    for a, end, panel in FIXTURES:
        assert tag(faces[a]) == tag(faces[a + 1]) == 'stone.001'
        assert tag(faces[a + 69]) == panel
        assert len(faces[a].vertices) == len(faces[a + 1].vertices) == 21
        ids = {i for p in faces[a:end] for i in p.vertices}
        assert not any(i in ids for p in faces[:a] + faces[end:] for i in p.vertices)
        front, back = [[vs[i] for i in faces[n].vertices] for n in (a, a + 1)]
        print('MAX_GAP', a, max(hit(v)[1] for v in back))
        assert max(hit(v)[1] for v in back) > 0.03
        base = sorted(back, key=lambda v: screen(v).y, reverse=True)[:2]
        crown = min(back, key=lambda v: screen(v).y)
        anchors = [*base, crown]
        a_mat = Matrix([uv(v) for v in anchors])
        assert abs(a_mat.determinant()) > 0.0001
        # A flat surround spans a curved surface. Keep its front clear and
        # extend only the hidden rear rim into the brick. A positive offset
        # points away from the study camera.
        def fit(offset):
            rhs = []
            for v in anchors:
                brick, _ = hit(v)
                rhs.append(1 / (brick.y + offset - eye.y) - 1 / (v.y - eye.y))
            coefficients = a_mat.inverted() @ Vector(rhs)

            def warp(v):
                q = v - eye
                return eye + q / (1.0 + q.y * coefficients.dot(uv(v)))
            return warp

        warp = fit(-0.049 if panel == 'rose' else 0.014)
        seat = fit(0.012 if panel == 'rose' else 0.037)

        def samples(ring):
            for i, v in enumerate(ring):
                for k in range(10):
                    yield v.lerp(ring[i-1], k / 10)

        rear = set(faces[a+1].vertices)
        for i in sorted(ids):
            updates[i] = local @ (seat if i in rear else warp)(vs[i])
        for offset, label in enumerate(('front', 'back')):
            ring = [world @ updates[i] for i in faces[a + offset].vertices]
            d = [hit(v)[1] for v in samples(ring)]
            print('CONTACT', a, label, round(min(d), 5), round(max(d), 5), len(d))
            if label == 'front':
                assert min(d) > 0.006 and max(d) < 0.13
            else:
                assert max(d) < -0.003 and min(d) > -0.13
        error = max((screen(world @ updates[i]) - screen(vs[i])).length for i in ids)
        assert error < 0.001, error
        print('MOVEMENT', a, len(ids), error, max((world @ updates[i]-vs[i]).length for i in ids))
    for i, v in updates.items():
        mesh.vertices[i].co = v
    mesh.update()
    bpy.context.view_layer.update()
    print('UPDATED', len(updates))
    return scene, ob
