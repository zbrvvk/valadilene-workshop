"""Back the two windows at the wheel end of the hall.

The original wall stops 1.12 m inside the last pair of panes. The long
wing concealed that edge. Retain every fitting, the main roof and the
existing wall. Add one closed brick return under the existing belt line,
bearing on the same quay. Its outer margin and depth are inferred.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HALL = 'Manufacture • façade de la rivière | '
WALL = HALL + 'briqueV'
GLASS = HALL + 'verreV'
QUAY = 'Passerelle • rive ouest | dalleV'
END = 'Hall · End bay masonry'
DETAIL = 'Rivière • relief | '


def _points(obj, n):
    assert not obj.parent and not obj.modifiers
    w = obj.matrix_basis
    return [w @ v.co for v in obj.data.vertices[:n]]


def _frame(wall):
    p, q, _, s = _points(wall, 4)
    assert abs((s-p).length - 4.) < .001 and abs((q-p).length - 8.78) < .001
    return p, (s-p).normalized(), (q-p).normalized()


def _first_block(obj):
    tris = [tuple(t.vertices) for t in obj.data.loop_triangles if max(t.vertices) < 8]
    assert len(tris) == 12
    return BVHTree.FromPolygons(_points(obj, 8), tris, all_triangles=True)


def check():
    objects = bpy.context.scene.objects
    wall, obj = objects[WALL], objects[END]
    assert set(obj.users_collection) == set(wall.users_collection)
    orig, back, along = _frame(wall)
    mesh = obj.data
    vertices = _points(obj, len(mesh.vertices))
    assert len(vertices) == 20 and len(mesh.polygons) == 18
    support = BVHTree.FromPolygons(vertices, [list(f.vertices) for f in mesh.polygons])
    assert support.overlap(_first_block(wall))
    base = _first_block(objects[QUAY])
    z = Vector((0, 0, 1))
    for i in range(19):
        for j in range(13):
            foot = vertices[0] + (vertices[3]-vertices[0])*i/18 + (vertices[1]-vertices[0])*j/12
            hit = base.ray_cast(foot+.05*z, -z, .06)[0]
            assert hit and .01 < hit.z-foot.z < .02

    panes = _points(objects[GLASS], 16)
    for offset in (0, 8):
        a, b, _, _, c = panes[offset:offset+5]
        assert abs((a-orig).dot(along) + 1.12) < .001
        for i in range(21):
            for j in range(41):
                pt = a + (b-a)*i/20 + (c-a)*j/40
                hit = support.ray_cast(pt, back, .09)[0]
                assert hit and .072 < (hit-pt).length < .076
    print('Hall end: 1722 pane probes, 247 quay bearings, both panes backed')


def build(reserve=None):
    # Additive only. Source meshes and the reserve stay untouched.
    objects = bpy.context.scene.objects
    wall = objects[WALL]
    assert END not in bpy.data.objects
    origin, back, along = _frame(wall)
    inv = wall.matrix_basis.inverted()
    up = Vector((0, 0, 1))
    vertices, faces, slots = [], [(3, 2, 1, 0)], [0]
    # Recess the brick behind the outer glass by 74 mm, catching the
    # 90 mm panes and both stone surrounds. Step the cap at the two
    # surviving courses, at about 9.63 and 9.82 m.
    for i, (z, lip, slot) in enumerate((
            (-.015, 0., 0), (9.628, 0., 0), (9.643, .065, 1),
            (9.684, .065, 1), (9.827, .075, 2))):
        x0, x1 = -.031-lip, 3.54+lip
        y0, y1 = -1.70-lip, .70+lip
        for x, y in ((x0,y0), (x0,y1), (x1,y1), (x1,y0)):
            vertices.append(inv @ (origin+x*back+y*along+z*up))
        if i:
            for j in range(4):
                a = 4*(i-1)+j
                b = 4*(i-1)+(j+1)%4
                faces.append((a,b,b+4,a+4))
                slots.append(slot)
    faces.append((16, 17, 18, 19))
    slots.append(2)
    mesh = bpy.data.meshes.new(END)
    mesh.from_pydata(vertices, [], faces)
    for name in (WALL, DETAIL+'humide', DETAIL+'ocre'):
        mesh.materials.append(objects[name].data.materials[0])
    for face, slot in zip(mesh.polygons, slots):
        face.material_index = slot
    mesh.update()
    obj = bpy.data.objects.new(END, mesh)
    obj.matrix_basis = wall.matrix_basis
    obj.color = wall.color
    for collection in wall.users_collection:
        collection.objects.link(obj)
    bpy.context.view_layer.update()
    check()
    return set()
