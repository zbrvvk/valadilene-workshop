"""Trial depth for the mill wing, using the two hall windows behind it.

Keep the riverside gable, foundation, bearing and wheel. Pull the far end
back by two existing bays. The exposed yard is a hypothesis. Only the
visibility of the second upper pane in 067 is a reference constraint.
The street view 173 remains unresolved.
"""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from occlusion import WING, HALL, _tree, _grid, _points
from slope import _coords, _write

DETAIL = 'Rivière • relief | '
OLD = 'Long wing · '
CUT = 4.47


def _frame(objects):
    box = _coords(objects[WING+'briqueV'])[:8]
    u = box[3]-box[0]
    return box[0], u/np.linalg.norm(u), np.linalg.norm(u)


def build(reserve):
    objects = bpy.context.scene.objects
    origin, u, length = _frame(objects)
    assert abs(length-10) < .0002
    originals = set()

    def adjust(key, ends=(), blocks=()):
        obj = objects[key]
        old = obj.copy()
        old.name = OLD+key
        reserve.objects.link(old)
        originals.add(key)
        p = _coords(obj)
        along = (p-origin)@u
        delta = np.zeros(len(p))
        for start, stop in ends:
            end = np.arange(start,stop)
            select = along[end] > 9.5
            assert select.any() and (along[end[~select]] < .1).all()
            delta[end[select]] = CUT
        # Redistribute complete stanchions and gutter brackets. Retain
        # their sections and set both end offsets to their original values.
        for start, size, count in blocks:
            for i in range(count):
                piece = slice(start+i*size,start+(i+1)*size)
                assert np.ptp(along[piece]) < .46
                delta[piece] = i*CUT/(count-1)
        _write(obj,p,p-delta[:,None]*u)

    for slot in ('briqueV','fonteV'):
        name = WING+slot
        adjust(name, [(0,len(objects[name].data.vertices))])
    adjust(DETAIL+'ocre', [(4008,4032),(4276,4300)], [(3968,8,5),(4236,8,5)])
    adjust(DETAIL+'pierre', blocks=[(5664,24,5),(6048,24,5)])
    adjust(DETAIL+'acier', [(8270,8592)], [(8078,16,6),(8174,16,6)])
    adjust(DETAIL+'fonte', [(2072,2088)])
    bpy.context.view_layer.update()
    check()
    return originals


def _base(obj, start):
    vertices = _points(obj)[start:start+8]
    triangles = [tuple(i-start for i in tri.vertices) for tri in obj.data.loop_triangles
                 if min(tri.vertices)>=start and max(tri.vertices)<start+8]
    assert len(triangles) == 12
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True)


def _support(objects):
    stone = _base(objects[DETAIL+'humide'],3124)
    apron = _base(objects['Passerelle • rive ouest | dalleV'],0)
    blocks = (stone,apron)
    origin,b,_,d = _points(objects[WING+'briqueV'])[:4]
    up = Vector((0.,0.,1.))
    count = both = 0
    for i in range(112):
        for j in range(90):
            p = origin+(d-origin)*((i+.5)/112)+(b-origin)*((j+.5)/90)
            hits = sum(all(block.ray_cast(p,sign*up)[0] is not None for sign in (-1,1))
                       for block in blocks)
            assert hits > 0, p
            both += hits == 2
            count += 1
    assert both > 200
    print('Mill wing bearing:',count,'points,',both,'on both blocks')


def check():
    objects = bpy.context.scene.objects
    origin,u,length = _frame(objects)
    assert abs(length-(10-CUT)) < .0002
    _support(objects)
    # All transverse profiles and the whole water-facing end stay fixed.
    for key in (WING+'briqueV',WING+'fonteV'):
        before,after = _coords(objects[OLD+key]), _coords(objects[key])
        shift = before-after
        distance = (before-origin)@u
        assert np.max(abs(shift[distance < .1])) < .00001
        assert np.max(abs(shift[distance > 9.5]-u*CUT)) < .00001
    glass = _points(objects[HALL])
    for start in (0,8,16,24):
        assert min((np.asarray(p)-origin)@u for p in glass[start:start+8]) > length+3.9
    parts = [o for o in objects if o.name.startswith(WING)]
    assert len(parts)==5
    body = _tree(parts)
    for camera in ('067','173'):
        eye, = [o.matrix_basis.translation for o in objects if o.type=='CAMERA'
                and o.name.startswith(camera+' ·')]
        blocked = []
        for start in (32,16,0):
            rays = list(_grid(glass[start:start+8]))
            hits = 0
            for p in rays:
                v = p-eye
                hits += body.ray_cast(eye,v.normalized(),v.length-.0001)[0] is not None
            blocked.append(hits)
        print('Mill wing',camera,'rays blocked per 861 points, from rose:',blocked)
        if camera == '067':
            assert blocked[0] == 0 and blocked[1] < 130
