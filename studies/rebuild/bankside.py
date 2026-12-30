"""Place the two firs in the reservoir back on its north bank.

The local planting positions are an interpretation. Both trees move as
rigid assemblies, including the four groups of bark and needle geometry.
Only lower trunk rings change on the east bank and behind the chapel.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PREFIX = 'Barrage • pieds et abords | '
# Disjoint vertex ranges per tree, in source mesh order. Adjacent trees
# overlap in plan. A spatial cut would separate branchlets from needles.
RANGES = {
    'écorce': (14181, 2141, 2773, 3405),
    'aiguilles': (10914, 2616, 3708, 4905),
    'épines': (17469, 2214, 4401, 6573),
    'buissonEc': (9319, 2526, 3639, 4662),
}
BANK = 'Barrage • rives | mousse'
EAST = 'Barrage • rives | écorce'
TREES = 'Cimetière • allées | tronc'
ORIGINAL = ((86.280, 102.677), (86.444, 102.172))
PLANT = ((86.12, 104.84), (85.88, 104.04))
SOIL = ['Sol.004', 'Sol.005', 'Canal • assise de prairie.001']


def _height(names):
    points, faces = [], []
    for name in names:
        obj = bpy.context.scene.objects[name]
        assert not obj.modifiers
        start = len(points)
        points.extend(obj.matrix_basis @ v.co for v in obj.data.vertices)
        faces.extend(tuple(i+start for i in f.vertices) for f in obj.data.polygons)
    tree = BVHTree.FromPolygons(points, faces)

    def sample(p):
        point = tree.ray_cast((p.x, p.y, 10), (0, 0, -1), 18)[0]
        if point is None:
            raise ValueError(f'Missing ground at {p.x:.3f}, {p.y:.3f}')
        return point.z
    return sample


def _ring(obj, start, size):
    m = obj.matrix_basis
    v = obj.data.vertices
    low = [m @ v[j].co for j in range(start, start+size)]
    assert max(p.z for p in low)-min(p.z for p in low) < .02
    assert min((m @ v[j].co).z for j in range(start+size, start+2*size)) > low[0].z+4
    return [sum(low, Vector()) / size, *low, *(p.lerp(q, .5) for p, q in zip(low, low[1:]+low[:1]))]


def _move(obj, start, stop, delta):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    local = obj.matrix_basis.to_3x3().inverted() @ delta
    for i in range(start, stop):
        obj.data.vertices[i].co += local
    obj.data.update()


def _shift(edit):
    objects = bpy.context.scene.objects
    bank = _height([BANK])
    water = _height(['Barrage • chaussée | lac'])
    bark = objects[PREFIX+'écorce']
    changed = set()
    for i, xy in enumerate(PLANT):
        pts = _ring(bark, RANGES['écorce'][i+1], 11)
        expected = ORIGINAL[i] if edit else xy
        assert (pts[0].xy - Vector(expected)).length < .001
        delta = Vector((xy[0]-pts[0].x, xy[1]-pts[0].y, 0)) if edit else Vector()
        support = [bank(p+delta) for p in pts]
        assert min(support) > max(water(p+delta) for p in pts) + .4
        if edit:
            delta.z = min(support)-pts[0].z-.04
            for material, ranges in RANGES.items():
                obj = objects[PREFIX+material]
                assert len(obj.data.vertices) == ranges[0]
                a, b = ranges[i+1:i+3]
                assert all(len({a <= j < b for j in face.vertices}) == 1
                           for face in obj.data.polygons)
                _move(obj, a, b, delta)
                changed.add(obj.name)
        else:
            assert abs(min(support)-pts[0].z-.04) < .0001

    for name, starts, sides, soil in [
        (EAST, (2939, 5707), 11, bank),
        (TREES, (0, 834, 1668, 2502, 3336, 4170, 4504, 4838), 7, _height(SOIL)),
    ]:
        obj = objects[name]
        for start in starts:
            pts = _ring(obj, start, sides)
            gap = max(p.z - soil(p) for p in pts)
            if edit:
                assert 0 < gap < .55, (name, start, gap)
                _move(obj, start, start+sides, Vector((0, 0, -gap-.02)))
                changed.add(obj.name)
            else:
                assert abs(gap+.02) < .0001
    if not edit:
        print('Two reservoir firs and ten extended root rings: 212 support samples.')
    return changed


def check():
    _shift(False)


def build():
    changed = _shift(True)
    bpy.context.view_layer.update()
    check()
    return changed
