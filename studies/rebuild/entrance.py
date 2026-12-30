"""Set the pair at the top of the station steps open, as seen in view 074.

The exact swing and joinery are a model fit. The other entrance retains
its original state. Run after the estate turn and before making the maps.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from bridge import _read
from kerb import _edit

RIM, RAIL, GLASS = ['Parvis • vantaux | ' + m for m in ('rimS', 'ironS', 'paneS')]
SILL = 'Parvis • seuils des portes | kerbS'
SOURCE = 'Source · 074 · '
MID = -36.445
# The jamb faces are at MID +/- .7335. The hinge stile is 77 mm thick.
HINGE, Y = .695, -82.366
HALF, FREE = .024, .025
NEAR, FAR = Y-HALF, Y-HINGE+FREE+HALF
# The platform tiles reach 2.157 and the lintel begins at 3.979.
LOW, HIGH = 2.170, 3.967


def _swing(points):
    """Rotate each leaf a quarter turn inward around its own upright."""
    x, y, z = points.T
    hand = np.sign(x-MID)
    return np.column_stack((MID + hand*(HINGE-(y+82.225)),
                            Y + np.abs(x-MID)-HINGE, z))


def _rim(p):
    # Retain the pull handles, rosettes and engraved diagonal strips as
    # rigid groups. Move the hinge stiles out to the actual jamb faces.
    post = np.abs(p[:, 0]-MID) > .59
    assert post.sum() == 16
    p[post, 0] += np.sign(p[post, 0]-MID)*(HINGE-.626)
    p[post, 2] = np.where(p[post, 2] < 3, 2.007, 3.979)
    return _swing(p)


def _rails(p):
    # The old horizontal bars continued past the hinges into the sidelights.
    # End them at the two stiles and lift the bottom rail off the platform.
    x = p[:, 0] - MID
    assert np.allclose(np.unique(np.round(abs(x), 4)), [.025, 1.227])
    p[:, 0] = MID + np.sign(x)*np.where(abs(x) > 1, HINGE-HALF, FREE+HALF)
    p[:, 1] = np.clip(p[:, 1], -82.2635, -82.1865)
    p[p[:, 2] < 2.3, 2] += LOW-2.150
    return _swing(p)


def _frame(obj, transform):
    p = _read(obj)
    ids = np.flatnonzero(p[:, 0] < -30)
    assert len(ids) == (544 if obj.name == RIM else 32)
    moved = transform(p[ids])
    inv = obj.matrix_world.inverted()
    for i, world in zip(ids, moved):
        obj.data.vertices[int(i)].co = inv @ Vector(world)
    obj.data.update()
    # Fit matching meeting stiles to the free ends and a top rail just
    # beneath the transom. Connect to the existing bars face to face.
    with _edit(obj) as solid:
        for sign in (-1, 1):
            x = MID + sign*HINGE
            if obj.name == RIM:
                a, b, z0, z1 = FAR-2*HALF, FAR, LOW, HIGH
            else:
                a, b, z0, z1 = FAR, NEAR, HIGH-.038, HIGH
            solid([[(x-.0385, a, z), (x+.0385, a, z),
                    (x+.0385, b, z), (x-.0385, b, z)] for z in (z0, z1)])

    # Each rosette in the original pair had 14 coincident vertices at
    # each pole. Close the poles and orient only the turned components.
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        world = obj.matrix_world
        if obj.name == RIM:
            active = [v for v in bm.verts if (world @ v.co).x < -30]
            bmesh.ops.remove_doubles(bm, verts=active, dist=.000001)
        faces = [f for f in bm.faces if (world @ f.verts[0].co).x < -30]
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        assert all(e.is_manifold and e.is_contiguous for f in faces for e in f.edges)
        bm.normal_update()
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _sill(obj):
    # In the earlier release the marble strip and the stone beneath it
    # share a top face. Recess the stone only under the entrance in use.
    p = _read(obj)
    ids = np.flatnonzero(p[:, 0] < -30)
    assert len(ids) == 8
    lo, hi = p[ids].min(axis=0), p[ids].max(axis=0)
    assert np.allclose(lo, (-37.21, -82.4, 1.829)) and np.allclose(hi, (-35.68, -82.092, 2.007))
    with _edit(obj, ids.tolist()) as solid:
        solid([[(x, y, z) for y, z in (
            (lo[1], lo[2]), (hi[1], lo[2]), (hi[1], 1.983),
            (-82.13, 1.983), (-82.13, hi[2]), (lo[1], hi[2]))] for x in (lo[0], hi[0])])


def _glaze(obj):
    # Split the single sheet covering this entrance into lights carried by
    # the two moving frames. Keep the sheet at the far entrance intact.
    ids = np.flatnonzero(_read(obj)[:, 0] < -30)
    assert len(ids) == 4
    inv = obj.matrix_world.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in ids], context='VERTS')
        for sign in (-1, 1):
            x = MID + sign*(HINGE-.001)
            for lo, hi in ((LOW+.062, 3.752), (3.790, HIGH-.038)):
                yz = [(FAR, lo), (NEAR, lo), (NEAR, hi), (FAR, hi)]
                verts = [bm.verts.new(inv @ Vector((x, y, z))) for y, z in yz]
                bm.faces.new(verts if sign < 0 else verts[::-1])
        bm.normal_update()
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def check():
    objects = bpy.context.scene.objects
    for name, count in ((RIM, 1000), (RAIL, 80), (GLASS, 20)):
        obj = objects[name]
        old = objects[SOURCE+name]
        assert old.data != obj.data and not old.visible_get()
        # Hidden collections are not evaluated on file open.
        assert old.parent is None
        mat = np.array(old.matrix_basis)
        original = np.array([v.co[:] for v in old.data.vertices]) @ mat[:3, :3].T + mat[:3, 3]
        p = _read(obj)
        assert len(p) == count
        assert np.array_equal(p[p[:, 0] > -30], original[original[:, 0] > -30])
        near = p[p[:, 0] < -30]
        if name != GLASS:
            # Both source halves, including the pulls, must still be there.
            before = original[original[:, 0] < -30]
            moved = (_rim if name == RIM else _rails)(before)
            error = np.max(abs(near[None, :, :]-moved[:, None, :]), axis=2)
            assert error.min(axis=1).max() < .00002
        if name == RIM:
            assert np.allclose(near[:, 2].min(), 2.007)
            assert np.allclose(near[:, 2].max(), 3.979)
            assert np.allclose(np.abs(near[:, 0]-MID).max(), .7335, atol=.00001)
        else:
            assert near[:, 2].min() > 2.16 and near[:, 2].max() < 3.97
        for sign in (-1, 1):
            side = near[sign*(near[:, 0]-MID) > 0]
            assert np.ptp(side[:, 1]) > NEAR-FAR-.00001 and np.min(abs(side[:, 0]-MID)) > .61
    for name in (GLASS, RAIL, RIM, 'Parvis • porches | paneS', 'Parvis • porches | ironS'):
        obj = objects[name]
        tree = BVHTree.FromPolygons(_read(obj), [tuple(f.vertices) for f in obj.data.polygons])
        for x in np.linspace(MID-.60, MID+.60, 49):
            for z in np.linspace(2.17, 3.95, 37):
                assert tree.ray_cast((x, -81.9, z), (0, -1, 0), 1.5)[0] is None, name
    print('Station entrance: both leaves turned inward, 1.20 m clear across the frames')


def build(reserve):
    objects = bpy.context.scene.objects
    if not reserve.hide_viewport or not reserve.hide_render:
        raise ValueError('Expected a hidden source collection')
    names = [RIM, RAIL, GLASS]
    if len(objects[SILL].data.vertices) == 16:
        names.append(SILL)
    for name in names:
        obj = objects[name]
        if obj.modifiers or obj.data.shape_keys or SOURCE+name in objects:
            raise ValueError('Expected the original closed doorway')
        old = obj.copy()
        old.name = SOURCE+name
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        if name == SILL:
            _sill(obj)
        elif name == GLASS:
            _glaze(obj)
        else:
            _frame(obj, _rim if name == RIM else _rails)
    bpy.context.view_layer.update()
    check()
    return set(names)
