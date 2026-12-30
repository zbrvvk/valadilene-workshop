"""Seat the two windows and the small door of 146 against the measured wall.
All coordinates below belong to the separate street study in scene 03.
"""
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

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
    # Force the inactive scene's unparented camera into its saved basis.
    assert not s.camera.constraints and not s.camera.animation_data
    s.camera.matrix_world = s.camera.matrix_basis.copy()
    assert (s.camera.matrix_world.translation - Vector((0, 0, 2.6))).length < 0.00001
    return s, ob


def repair():
    scene, ob = view()
    mesh = ob.data
    world = ob.matrix_basis.copy()
    local = world.inverted()
    vs = [world @ v.co for v in mesh.vertices]
    cam = scene.camera
    eye = cam.matrix_world.translation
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
        p = world_to_camera_view(scene, cam, v)
        return Vector((800 * p.x, 600 * (1 - p.y)))

    updates = {}
    for a, end, panel in FIXTURES:
        assert tag(faces[a]) == tag(faces[a + 1]) == 'stone.001'
        assert tag(faces[a + 69]) == panel
        assert len(faces[a].vertices) == len(faces[a + 1].vertices) == 21
        ids = {i for p in faces[a:end] for i in p.vertices}
        assert not any(i in ids for p in faces[:a] + faces[end:] for i in p.vertices)
        front, back = [[vs[i] for i in faces[n].vertices] for n in (a, a + 1)]
        print('GAPS', a, [round(hit(v)[1], 4) for v in back])
        assert max(hit(v)[1] for v in back) > 0.03
        base = sorted(back, key=lambda v: screen(v).y, reverse=True)[:2]
        crown = min(back, key=lambda v: screen(v).y)
        anchors = [*base, crown]
        a_mat = Matrix([uv(v) for v in anchors])
        assert abs(a_mat.determinant()) > 0.0001
        rhs = []
        for v in anchors:
            brick, _ = hit(v)
            rhs.append(1 / (brick.y + 0.014 - eye.y) - 1 / (v.y - eye.y))
        coefficients = a_mat.inverted() @ Vector(rhs)

        def warp(v):
            q = v - eye
            return eye + q / (1.0 + q.y * coefficients.dot(uv(v)))

        def samples(ring):
            for i, v in enumerate(ring):
                for k in range(10):
                    yield v.lerp(ring[i-1], k / 10)

        for label, ring in [('front', front), ('back', back)]:
            for fn in (lambda v: v, warp):
                d = [hit(fn(v))[1] for v in samples(ring)]
                print('CONTACT', a, label, round(min(d), 5), round(max(d), 5),
                      len([x for x in d if x > 0]), len(d))
        for i in sorted(ids):
            updates[i] = local @ warp(vs[i])
        error = max((screen(world @ updates[i]) - screen(vs[i])).length for i in ids)
        assert error < 0.001, error
        print('MOVEMENT', a, len(ids), error, max((world @ updates[i]-vs[i]).length for i in ids))
    for i, v in updates.items():
        mesh.vertices[i].co = v
    mesh.update()
    bpy.context.view_layer.update()
    print('UPDATED', len(updates))
    return scene, ob
