"""Test a shorter set of floats on the original wheel and axle line.

The heights and radius are provisional. Keep the direction normal to the
masonry, both rims, the hub, and contact with the water.
The two measured views have incompatible apparent radii.
"""
import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bridge import _islands, _read as _coords
from slope import _faces, _write

PARTS = ('LXXXIII · Arbre et palier du moulin',
         'LXXXIII · Seize rayons doubles et jantes',
         'LXXXIII · Trente-deux aubes et frettes')
U = np.array([.92490866,-.3801894,0.])
V = np.array([.3801894,.92490866,0.])
BASIS = np.array([U,V,[0.,0.,1.]]).T
DROP = .520
CUT = .593


def _shorten(floats):
    original = _coords(floats)
    centre = np.asarray(floats.matrix_basis.translation)+.923054*U
    local = (original-centre) @ BASIS
    pieces = list(_islands(floats.data))
    assert len(pieces) == 32*11
    for group in pieces:
        # Resolve the radial direction of the entire board once. Preserve
        # the tangential thickness, bevels, bolt diameters and axial span.
        yz = local[group,1:]
        turn = round(math.atan2(*yz.mean(0)[::-1])*16/math.pi)
        a = turn*math.pi/16
        unit = np.array([math.cos(a), math.sin(a)])
        r = yz @ unit
        assert np.max(abs(yz @ np.array([-unit[1],unit[0]]))) < .061
        assert len(group) in (8,12)
        if len(group) == 12:
            # Rivets move with the centre of their boards.
            s = np.full(len(group), (r.mean()-2.570)/(3.947-2.570))
        elif r.min() > 3.9:
            s = np.ones(len(group))
        elif np.ptp(r) > 1.:
            s = (r > r.mean()).astype(float)
        else:
            # Retain the gap between each pair of boards.
            n = round((r.mean()-2.875)/.3155)
            assert 0 <= n < 4
            s = (n+(r>r.mean()).astype(float))/4
        d = -.041 + (.041-CUT)*s
        local[group,1:] += d[:,None]*unit
    _write(floats, original, local @ BASIS.T + centre)


def build(reserve):
    objects = bpy.context.scene.objects
    for key, count in zip(PARTS, (1104,3200,3328)):
        obj = objects[key]
        assert len(obj.data.vertices) == count and obj.parent is None
        assert [m.type for m in obj.modifiers] == ['BEVEL']
        old = obj.copy()
        old.name = 'Earlier · '+key
        reserve.objects.link(old)
        if key == PARTS[2]:
            _shorten(obj)
        obj.location.z -= DROP
    bpy.context.view_layer.update()
    return set(PARTS)


def _measure(obj):
    ob = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p, t = _coords(ob), _faces(ob)
    return p, BVHTree.FromPolygons(p,t,all_triangles=True)


def _report(scene, end, tips):
    # Project the actual low-poly end of the boss and highest edges of
    # the bevelled floats. Numbers include portions occluded by the rail.
    cameras = [next(o for o in scene.objects if o.type == 'CAMERA' and o.name.startswith('067 ·')),
               bpy.data.objects['Street · Two crossings']]
    for camera in cameras:
        # Inactive scene 08 has no evaluated world matrix on reopening.
        assert not camera.parent and camera.data.type == 'PERSP'
        inv = camera.matrix_basis.inverted()
        tr, br, bl, tl = camera.data.view_frame(scene=scene)

        def xy(point):
            q = inv @ Vector(point)
            assert q.z < 0
            p = q * (tl.z / q.z)
            return (800*(p.x-tl.x)/(tr.x-tl.x),600*(tl.y-p.y)/(tl.y-bl.y))

        centre = xy(end)
        top = min(xy(p)[1] for p in tips[tips[:,2] > tips[:,2].max()-.3])
        print(camera.name, 'hub end', tuple(round(v,1) for v in centre),
              'top of paddles (px)', round(top,1))
        if camera == cameras[0]:
            assert 19 < centre[0] < 32 and 420 < centre[1] < 444
            assert 275 < top < 298
        else:
            assert 230 < centre[0] < 250 and 321 < centre[1] < 341
            assert 190 < top < 210


def check():
    scene = bpy.context.scene
    objects = scene.objects
    axle, rim, floats = [objects[key] for key in PARTS]
    a, shaft = _measure(axle)
    _, rings = _measure(rim)
    p, blades = _measure(floats)
    centre = np.asarray(axle.matrix_basis.translation)+.923054*U
    assert max(np.linalg.norm(np.asarray(o.matrix_basis.translation)-
               np.asarray(axle.matrix_basis.translation)) for o in (rim,floats)) < .0001
    assert len(_islands(floats.data)) == 352
    assert len(_islands(rim.data)) == 85
    z = _coords(objects['Canal'])[:,2].max()
    depth = z-p[:,2].min()
    assert .075 < depth < .105 and .322 < centre[2] < .326
    assert rings.overlap(blades) and shaft.overlap(rings)
    assert not blades.overlap(shaft)
    for k in ('briqueV','dalleV'):
        _, wall = _measure(objects['Manufacture • tour des eaux | '+k])
        assert not blades.overlap(wall) and not rings.overlap(wall)
        if k == 'briqueV':
            assert shaft.overlap(wall)
    for name in ('Passerelle • rive ouest | dalleV', 'Canal'):
        _, surface = _measure(objects[name])
        assert not rings.overlap(surface) and not shaft.overlap(surface)
        assert bool(blades.overlap(surface)) == (name == 'Canal')
    # Each float retains two radial straps. Test their contact with
    # the corresponding rims independently at all 32 angular stations.
    axial = (p-centre) @ U
    yz = (p-centre) @ BASIS[:,1:]
    sectors = np.rint(np.arctan2(yz[:,1], yz[:,0])*16/math.pi).astype(int)%32
    ids = np.array([i for i,j in blades.overlap(rings)])
    contacts = _faces(floats.evaluated_get(bpy.context.evaluated_depsgraph_get()))[ids,0]
    pairs = set(zip(sectors[contacts],axial[contacts]>0))
    print('Mill wheel:',len(pairs),'rim contacts, immersion',round(depth,4),'m')
    assert len(pairs) == 64
    end = a[(a-centre)@U < -1.319].mean(0)
    _report(scene, end, p)
