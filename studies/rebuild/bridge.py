"""Adapt the town bridge to the hotel and the proposed factory watercourse.

Run after the bridge and its landmarks have moved. Works on the main
assembly, leaving the independent crossing objects on their original meshes.
Uses world metres. The abutment, handrails, lanterns and deck stay rigid.
"""
import math

import bpy
import bmesh
import numpy as np


def _islands(mesh):
    edges = np.empty((len(mesh.edges), 2), dtype=np.int32)
    mesh.edges.foreach_get("vertices", edges.ravel())
    parent = list(range(len(mesh.vertices)))

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in edges.tolist():
        parent[root(a)] = root(b)
    groups = {}
    for i in range(len(parent)):
        groups.setdefault(root(i), []).append(i)
    return groups.values()


def _read(obj):
    vertices = obj.data.vertices
    xyz = np.empty((len(vertices), 3), dtype=np.float32)
    vertices.foreach_get('co', xyz.ravel())
    mat = np.asarray(obj.matrix_world)
    return xyz @ mat[:3, :3].T + mat[:3, 3]


def _write(obj, source, pts, drop):
    changed = (source != pts).any(axis=1)
    if not changed.any() and not drop:
        return False
    if len(drop) >= len(pts):
        raise ValueError('Unexpected empty object: ' + obj.name)
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    me = obj.data
    if me.shape_keys or obj.modifiers:
        raise ValueError('Expected a plain source mesh: ' + obj.name)
    inverse = np.asarray(obj.matrix_world.inverted())
    # Start from the original local coordinates to preserve untouched vertices.
    local = np.empty((len(pts), 3), dtype=np.float32)
    me.vertices.foreach_get('co', local.ravel())
    local[changed] = pts[changed] @ inverse[:3, :3].T + inverse[:3, 3]
    me.vertices.foreach_set('co', local.ravel())
    if drop:
        bm = bmesh.new()
        try:
            bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in drop], context='VERTS')
            bm.to_mesh(me)
        finally:
            bm.free()
    me.update()
    if len(me.vertices) != len(pts) - len(drop):
        raise ValueError('Incomplete edit: ' + obj.name)
    return True


def _bays(obj, points, slope):
    """Fit the hotel return while preserving the scale of both openings.

    The workshop's oblique wing previously ran through the hotel. Pivot the
    wall around the centre of the right grille. Slide the other opening only
    along the new facade plane. The angle is a provisional fit to view 102.
    """
    angle = math.radians(22.8)
    c, s = math.cos(angle), math.sin(angle)
    pivot = np.array([6.675, 5.7])
    turn = np.array([[c, s], [-s, c]])
    axis = np.array([1., slope]) @ turn
    axis /= np.linalg.norm(axis)
    if axis[0] < .5:
        raise ValueError('Unexpected two-bay orientation')
    for ids in _islands(obj.data):
        x = points[ids, 0]
        plane = (points[ids, :2] - pivot) @ turn + pivot
        if x.max() < 1.5:
            # Move the entire opening including glass, sill and ironwork.
            plane += axis * (3.60 * math.hypot(1., slope) - 3.23)
        elif x.min() < 1.5:
            # Shorten the long, closed boxes along their longitudinal edges.
            end = x < 1.5
            plane[end] += ((2.01 - plane[end, 0]) / axis[0])[:, None] * axis
        points[ids, :2] = plane
    if points[:, 0].min() < 2.009:
        raise ValueError('Hotel clearance lost: ' + obj.name)


def _margin(obj, pts, family, material):
    """Move the outcrops and trees to dry ground above the shared channel.

    Keep island geometry rigid. The upper bank and old stair landing used to
    be part of the same backdrop. Reuse the stones but leave the upstream
    view open and avoid pushing branches in front of the bridge.
    """
    if family == 'rock caps':
        family = material
    if family == 'enrochement amont':
        pts += (7.8, -5., 0.)
        return
    if family == 'falaise':
        line, offset = -11., (5.7, 0., 0.)
    elif family == 'rive nord' and material not in ('bordPont', 'rivePont'):
        line, offset = -15.7, (3.2, -1.2, 0.)
    elif family in ('végétation des rives', 'rive'):
        line, offset = -14., (0., -.9, 0.)
    else:
        return
    y = pts[:, 1]
    if y.min() >= line:
        return
    if y.max() < line:
        pts += offset
        return
    # The same mesh may also hold leaves near the windows or below the arch.
    for ids in _islands(obj.data):
        if y[ids].mean() < line:
            pts[ids] += offset


def build(dx):
    """Return the exact set of modified mesh object names."""
    if abs(dx + 17.4) > 1.e-4:
        raise ValueError('The bank joint uses a bridge centre at x=16.6 m')
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    wall = _read(objects['Pont • deux baies | chauxPont'])
    if wall.shape != (8, 3) or abs(wall[:, 0].min() + 7.69) > .01:
        raise ValueError('Expected the translated, untrimmed two-bay wing')
    edge = wall[1] - wall[0]
    slope = edge[1] / edge[0]
    edited = set()
    for obj in objects:
        name = obj.name
        if name == 'XIV 05 · Canal • belvédère':
            # Keep all four feet at the arch and remove the loose rails
            # that belonged to the unplaced staircase beyond the eastern end.
            source = _read(obj)
            drop = [v for island in _islands(obj.data)
                    if source[island, 0].min() > 24.5 for v in island]
            if _write(obj, source, source, drop):
                edited.add(name)
            continue
        if not name.startswith(('Pont • ', 'XCI • Rocs | ')):
            continue
        family, _, material = name[len('Pont • '):].partition(' | ')
        if family == "rive nord" and material == "chauxPont":
            continue
        if family == "végétation des rives" and material == "bordPont":
            continue
        if family == "lierre et tentures de mousse" and material != "schistePont":
            continue
        if name.startswith("XCI • Rocs | "):
            family = "rock caps"
        if family not in {
            'deux baies', 'canal', 'voûte', 'retour de pierre', 'rive nord',
            'falaise', 'végétation des rives', 'enrochement amont',
            'trottoir courbe', 'mobilier des rives',
            'lierre et tentures de mousse', 'rock caps',
        }:
            continue
        source = _read(obj)
        pts = source.copy()
        remove = []
        if family == 'deux baies':
            _bays(obj, pts, slope)
        elif family in ('canal', 'voûte') and material in ('rivePont', 'pavéPont', 'bordPont', 'roc'):
            # Keep full masonry units and shorten only boxes at the cut.
            # The two very long backing solids terminate at the new joint.
            for ids in _islands(obj.data):
                y = pts[ids, 1]
                if y.max() <= -21.399:
                    remove.extend(ids)
                elif y.min() < -21.4:
                    if len(ids) == 8 and np.ptp(y) > .05:
                        pts[ids, 1] = np.maximum(y, -21.4)
                    else:
                        remove.extend(ids)
        elif (family, material) in (('retour de pierre', 'rivePont'), ('rive nord', 'rivePont')):
            # The former stair return shared a material with the active bank.
            for ids in _islands(obj.data):
                if pts[ids, 0].min() > 32:
                    remove.extend(ids)
                elif pts[ids, 1].min() < -21.4:
                    pts[ids, 1] = np.maximum(pts[ids, 1], -21.4)
        elif family in ('falaise', 'végétation des rives', 'enrochement amont',
                        'rive nord', 'rock caps'):
            _margin(obj, pts, family, material)
        elif family in ('trottoir courbe', 'mobilier des rives', 'lierre et tentures de mousse'):
            # Remove complete pavers and posts inside the hotel side wall.
            for ids in _islands(obj.data):
                p = pts[ids]
                if p[:, 0].min() < 1.05 and p[:, 1].max() > -5.35 and p[:, 2].max() < .65:
                    remove.extend(ids)
        if _write(obj, source, pts, remove):
            check = _read(obj)
            kept = np.delete(pts, remove, axis=0)
            if (check.shape != kept.shape or not np.allclose(check, kept, rtol=0, atol=2e-5)):
                raise ValueError('Unexpected mesh coordinates: ' + name)
            edited.add(name)
    bpy.context.view_layer.update()
    print('Bridge edits', len(edited))
    return edited
