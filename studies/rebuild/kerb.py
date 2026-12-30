"""Close the curved pavement and face the exposed return of the east bank.

Apply once in the main town after bridge.build and seat.build. Work in world
metres. Shared meshes in the detached crossing study must remain unchanged.
"""
from contextlib import contextmanager
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from bridge import _islands, _read, _write

WALK = 'Pont • trottoir courbe | '
FURNITURE = 'Pont • mobilier des rives | '
BANK = 'Pont • voûte | rivePont'


@contextmanager
def _edit(obj, drop=()):
    if obj.modifiers or obj.data.shape_keys or len(obj.data.materials) != 1:
        raise ValueError('Expected single-material source: ' + obj.name)
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        if drop:
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in drop], context='VERTS')
        inv = obj.matrix_world.inverted()

        def solid(rings):
            """Loft closed sections, ordered counterclockwise along the axis."""
            prev = None
            for ring in rings:
                curr = [bm.verts.new(inv @ Vector(p)) for p in ring]
                if prev is None:
                    bm.faces.new(curr[::-1])
                else:
                    for i in range(len(curr)):
                        bm.faces.new((prev[i-1], prev[i], curr[i], curr[i-1]))
                prev = curr
            bm.faces.new(prev)

        yield solid
        bm.normal_update()
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()


def _stone(solid, xy, bottom, top, bevel):
    # xy follows the slant of each individual paving course.
    def section(z, inset=0.):
        return [(x + (inset if i in (0, 3) else -inset),
                 y + (inset if i in (0, 1) else -inset), z)
                for i, (x, y) in enumerate(xy)]
    solid([section(bottom), section(top-bevel), section(top, bevel)])


def _walk(objects):
    tiles, rim, bed = (objects[WALK + m] for m in ('pavéPont', 'bordPont', 'rivePont'))
    points = _read(rim)
    caps = [ids for ids in _islands(rim.data) if len(ids) == 4]
    if len(caps) != 38 or len(bed.data.vertices) != 152:
        raise ValueError('Unexpected kerb sections')
    # Front edge of each old L-shaped sheet, from the hotel to the bridge.
    rows = sorted([sorted(map(tuple, points[ids, :2])) for ids in caps])
    if abs(rows[0][0][0] - 1.17832) > .001 or abs(rows[-1][2][0] - 9.595) > .001:
        raise ValueError('Unexpected apron or bridge joint')
    with _edit(rim, [i for ids in caps for i in ids]) as solid:
        for a, b, c, d in rows:
            _stone(solid, [a, c, d, b], .005, .218, .005)
    yield rim.name

    # Continuous bedding just inside the exposed ends, including the short
    # transverse rise where the lower hotel apron meets the raised stones.
    with _edit(bed, list(range(len(bed.data.vertices)))) as solid:
        sections = []
        for a, b, c, d in rows:
            for x, y in (a, c):
                sections.append([(x, y+dy, z) for dy, z in (
                    (.119, .005), (1.031, .005), (1.031, .188), (.119, .188))])
        solid(sections)
    yield bed.name

    # The old tops are separate downward-facing sheets. Use their exact
    # footprints, preserving the original joints between adjacent stones.
    points = _read(tiles)
    parts = list(_islands(tiles.data))
    if len(parts) != 190 or any(len(ids) != 4 for ids in parts) or not np.allclose(points[:, 2], .239):
        raise ValueError('Unexpected pavement')
    with _edit(tiles, list(range(len(points)))) as solid:
        for ids in parts:
            a, b, c, d = sorted(map(tuple, points[ids, :2]))
            _stone(solid, [(a[0], a[1]+.001), (c[0], c[1]+.001), d, b], .187, .239, .003)
    yield tiles.name

    # The straight row previously poked up 16 mm through the curve.
    # Interleave shorter markers along the planted side of the existing row.
    obj = objects[FURNITURE + 'roc']
    points = _read(obj)
    posts = list(_islands(obj.data))
    if len(posts) != 17 or any(len(ids) != 8 for ids in posts):
        raise ValueError('Unexpected pavement posts')
    with _edit(obj, list(range(len(points)))) as solid:
        for i in range(0, 38, 4):
            x, y = rows[i][0]
            y += 1.08
            _stone(solid, [(x-.036, y-.042), (x+.036, y-.042),
                           (x+.036, y+.042), (x-.036, y+.042)], -.017, .44, .007)
    yield obj.name


def _bollard(objects):
    """Fit the low round end stop on one actual paving slab beside the step."""
    slab = objects['Pont • chaussée | pavéPont']
    points = _read(slab)
    block, = [points[ids] for ids in _islands(slab.data)
              if np.all(points[ids, 0] > 1.27) and np.all(points[ids, 0] < 1.91)
              and np.all(points[ids, 1] > -5.26) and np.all(points[ids, 1] < -4.48)]
    x = block[:, 0].mean()
    y = block[:, 1].max() - .252
    base = block[:, 2].max() - .00065
    # Remove only the 18 external rods, keep all ironwork of the nearby seat.
    for material, count in [('fonte', 252), ('ferrurePont', 48), ('schistePont', 144)]:
        obj = objects[FURNITURE + material]
        points = _read(obj)
        mask = np.linalg.norm(points[:, :2] - [3.49, -4.77], axis=1) < .24
        mask &= points[:, 2] < .43
        if mask.sum() != count or any(mask[ids].any() != mask[ids].all() for ids in _islands(obj.data)):
            raise ValueError('Unexpected end stop: ' + material)
        drop = np.flatnonzero(mask).tolist()
        if material == 'fonte':
            _write(obj, points, points, drop)
        else:
            # A tapered body, a shallow foot and a flared cap. No air gaps
            # between the parts. The wider lip overhangs the base by 47 mm.
            profile = ([(.223, .025), (.234, .31)] if material == 'ferrurePont' else None)
            profiles = [profile] if profile else [
                [(.214, 0.), (.231, .008), (.231, .044), (.222, .050)],
                [(.233, .295), (.269, .308), (.269, .339), (.258, .349)]]
            with _edit(obj, drop) as solid:
                for section in profiles:
                    solid([[(x+r*math.cos(a), y+r*math.sin(a), base+h)
                            for a in np.arange(32) * math.tau/32] for r, h in section])
        yield obj.name


def _return(objects):
    """Continue the stone lining around the change of width, to the tower."""
    obj = objects[BANK]
    soil = _read(objects['Sol.001']).min(axis=0)[0]
    if abs(soil - 26.) > .001:
        raise ValueError('Unexpected east bank')
    with _edit(obj) as solid:
        # Match the 379 mm pitch of the adjacent masonry. End the first
        # course beneath the existing rocks and stop short of the tower.
        for row in range(9):
            top = -.052 - row * .379
            for col in range(18):
                end = -21.74 - .678 * (col - .5*(row % 2))
                hi, lo = min(end, -21.74), max(end - .659, -33.3)
                if hi-lo < .04:
                    continue
                face = soil - .136 - .014 * math.sin(19*row + 7*col)
                _stone(solid, [(face, lo), (soil+.03, lo), (soil+.03, hi), (face, hi)],
                       top-.361, top, .008)
    yield obj.name


def build() -> set[str]:
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    edited = set(_walk(objects)) | set(_bollard(objects)) | set(_return(objects))
    bpy.context.view_layer.update()
    return edited
