"""Seat the two factory gate rollers and fasten the moving pivot sleeves.

Use the existing 061, 185 and 186 positions. The strap joining the hinge to
the pier is visible in 186. Joint thicknesses and the small kerb rebates
are fits to the model. Keep the leaves, gearing, axes and camera poses fixed.
"""
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from turn import _coords, _faces


OLD = 'Old · '
PIVOT = 'Петли и нижняя направляющая'
TILES = '186 · проход к фонтану'
KERBS = ('Bordure.004', 'Bordure.005')
POSES = ('', '185 · ', '186 · ')
ROLLERS = 'Rail et tringlerie | cast'
RIMS = 'Rail et tringlerie | brushed'
AXLES = tuple('Тяги левой створки · '+k for k in ('0', '0.856', '1.556'))
GRADE = .027
RISE = GRADE-.006
DRUMS = ((0,40), (54,94))
RINGS = ((5350,5446), (6334,6430))
SHAFT = ((1524,1560),)


def _copy(keys, reserve):
    objects = [bpy.data.objects[n] for n in keys]
    source = objects[0].data
    copy = source.copy()
    for obj in objects:
        if obj.parent or obj.data != source or obj.data.shape_keys or OLD+obj.name in bpy.data.objects:
            raise ValueError('Unexpected gate component: '+obj.name)
        old = obj.copy()
        old.name = OLD+obj.name
        reserve.objects.link(old)
        obj.data = copy
    return objects[0]


def _raise(keys, spans, reserve):
    # The three poses share their castings. Shift complete islands in the
    # common local Z direction, including both hub profiles and the axle.
    obj = _copy(keys, reserve)
    mesh = obj.data
    move = {i for a,b in spans for i in range(a,b)}
    assert all((e.vertices[0] in move) == (e.vertices[1] in move) for e in mesh.edges)
    for i in move:
        mesh.vertices[i].co.z += RISE
    mesh.update()


def _stonework(reserve):
    # Two individual pavers under 185 sit 0.7 and 2 mm below the highest
    # setts. Adjust only their top corners. Keep the original edge bevel.
    obj = _copy([TILES], reserve)
    p = _coords(obj).reshape(-1,8,3)
    for j,xy in ((9,(-13.411,-16.876)), (27,(-13.587,-17.222))):
        tile = p[j]
        assert (tile[:,:2].min(0) < xy).all() and (tile[:,:2].max(0) > xy).all()
        assert .025 < tile[:,2].max() < GRADE
        top = np.flatnonzero(tile[:,2] > .02)
        assert len(top) == 4
        for i in top:
            obj.data.vertices[j*8+int(i)].co.z += GRADE-tile[i,2]
    obj.data.update()

    # The original kerbs penetrated the closed panels by 3.5 mm. Ease
    # the ends under the leaves and the longer run under the open rollers.
    for name,end in zip(KERBS, (-17.52,-16.48)):
        obj = _copy([name], reserve)
        p = _coords(obj)
        lo,hi = p.min(0),p.max(0)
        assert len(p)==8 and abs(hi[1]+16.35)<.001 and abs(hi[2]-.037)<.001
        inv = obj.matrix_basis.inverted()
        vertices,faces = [], [(3,2,1,0)]
        for y,h in ((lo[1],hi[2]), (end-.25,hi[2]), (end,GRADE), (hi[1],GRADE)):
            vertices.extend(inv @ Vector((x,y,z)) for x,z in
                            ((lo[0],lo[2]), (lo[0],h), (hi[0],h), (hi[0],lo[2])))
        for i in range(12):
            j = i-3 if i%4 == 3 else i+1
            faces.append((i,j,j+4,i+4))
        faces.append((12,13,14,15))
        obj.data.clear_geometry()
        obj.data.from_pydata(vertices, [], faces)
        obj.data.update()


def _straps(reserve):
    obj = _copy([PIVOT], reserve)
    mesh = obj.data
    assert len(mesh.vertices) == 208
    inv = obj.matrix_basis.inverted()
    # The first two solids are the short rails on the street sill.
    for i,p in enumerate(_coords(obj)[:16]):
        assert -.001 < p[2] < .019
        p[2] = GRADE if p[2] > .009 else -.041
        mesh.vertices[i].co = inv @ Vector(p)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        for sign in (1,-1):
            for low in (.443,2.043):
                for v in bmesh.ops.create_cube(bm, size=1.)['verts']:
                    a,b,c = v.co
                    v.co = inv @ Vector((-14+sign*(1.009+.090*a), -16.3135+.081*b,
                                         low+.054+.108*c))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()


def _tree(obj, span=None):
    if obj.modifiers:
        obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p,f = _coords(obj),_faces(obj)
    if span:
        start,end = span
        f = f[(f.min(1)>=start)&(f.max(1)<end)]
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)


def check():
    objects = bpy.data.objects
    for keys,spans in [([k+name for k in POSES],ranges) for name,ranges in
                       ((ROLLERS,DRUMS), (RIMS,RINGS))]+[([k],SHAFT) for k in AXLES]:
        for key in keys:
            obj,old = objects[key],objects[OLD+key]
            assert obj.data == objects[keys[0]].data and obj.data != old.data
            p = _coords(old)
            for a,b in spans:
                p[a:b,2] += RISE
            assert np.max(abs(_coords(obj)-p)) < .00001, key
    fixed = objects[PIVOT]
    assert len(fixed.data.vertices)==240
    # Each tab bridges the wall pin and the moving hinge in every pose.
    for j in range(4):
        tab = _tree(fixed, (208+8*j,216+8*j))
        pin = _tree(fixed, (16+48*j,64+48*j))
        pier = _tree(objects['Pile '+('-1' if j<2 else '1')+' | ashlar'])
        assert pin.overlap(pier) and tab.overlap(pin), j
        leaves = [k+'Battant -1' for k in POSES] if j<2 else ['Battant 1']
        for leaf in leaves:
            assert tab.overlap(_tree(objects[leaf+' | border'])), (j,leaf)
            assert not tab.overlap(_tree(objects[leaf+' | panel'])), (j,leaf)

    floor = {name:_tree(objects[name]) for name in (*KERBS,TILES,'Allée.002')}
    floor[PIVOT] = _tree(fixed,(0,16))
    for leaf in ['Battant 1']+[k+'Battant -1' for k in POSES]:
        panel = _tree(objects[leaf+' | panel'])
        assert not any(panel.overlap(tree) for tree in floor.values()), leaf
    for prefix,surface in zip(POSES, (PIVOT,TILES,KERBS[0])):
        p = _coords(objects[prefix+ROLLERS])
        for a,b in DRUMS:
            edge = p[a:b][p[a:b,2] < .028]
            assert len(edge) == 2 and abs(edge[:,2]-GRADE).max()<.00001
            contacts = 0
            for x,y,z in np.linspace(*edge,65):
                hit = floor[surface].ray_cast((x,y,.12),(0,0,-1),.155)[0]
                if hit is not None and abs(z-hit.z)<.00002:
                    contacts += 1
            assert contacts > 12, (prefix,a,contacts)
    print('Factory gate: four hinge tabs, six roller contacts, four clear panels')


def build(reserve):
    _stonework(reserve)
    _straps(reserve)
    changed = {PIVOT,TILES,*KERBS,*AXLES}
    for name,spans in ((ROLLERS,DRUMS), (RIMS,RINGS)):
        keys = [k+name for k in POSES]
        _raise(keys, spans, reserve)
        changed.update(keys)
    for name in AXLES:
        _raise([name], SHAFT, reserve)
    bpy.context.view_layer.update()
    check()
    return changed
