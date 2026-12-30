"""Rebuild a Blender town study from v84.2 or XCIII-Walls."""
import collections
import hashlib
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout import BLOCKS, district

DX = -17.4
SOURCE = '0740a0934a6ed6681f84f98510e0786fc7e2b8c7494c588a1cdb27c24b8b2327'
ESTATE = (-14, -16.4)
POSES = {'E': ESTATE, 'N': (-56, -16.4), 'H': (56, 2.75), 'P': (DX, 0)}


def pose(o, group):
    if group not in POSES or o.parent:
        return
    x, y = POSES[group]
    if group in ('E', 'N'):
        if o.rotation_mode != 'XYZ':
            raise ValueError((o.name, o.rotation_mode))
        o.location.x *= -1
        o.location.y *= -1
        o.rotation_euler.z += math.pi
    o.location += Vector((x, y, 0))


def reserve_item(o, dest):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    dest.objects.link(o)


def separate(town, rows):
    # The second arched bridge is visible from 101. Its link to 102 is uncertain.
    # Preserve the original view on independent transforms with shared mesh data.
    study = town.copy()
    study.name = '07 · Second arch · 101 (unplaced)'
    for c in list(study.collection.children):
        study.collection.children.unlink(c)
    for o in list(study.collection.objects):
        study.collection.objects.unlink(o)
    camera = next(o for o, i, g in rows if o.name.startswith('101 ·'))
    study.camera = camera
    for o, i, g in rows:
        if o == camera:
            continue
        if i in (2, 12, 13, 14, 17, 27, 29, 30, 32, 33, 35, 51, 63, 65) or o.name == 'Свет долины':
            if o.type not in ('MESH', 'LIGHT') or o.hide_render or not o.visible_get():
                continue
            if g == 'X' and i != 35 and i != 33 and i not in (13, 14, 51):
                continue
            # Keep the original geometry outside the editable master district.
            if g != 'X':
                obj = o.copy()
                obj.name = 'Study 101 · ' + o.name
                study.collection.objects.link(obj)
    return study


def fragments(o, reserve):
    # Street details, bridge ironwork and distant vegetation can share one mesh.
    # Classify connected components instead of bisecting ornaments and railings.
    old = o.copy()
    old.name = 'Source · ' + o.name
    reserve.objects.link(old)
    o.data = o.data.copy()
    mesh = bmesh.new()
    mesh.from_mesh(o.data)
    world = o.matrix_basis
    local = world.inverted()
    dead = []
    for v in mesh.verts:
        v.tag = False
    for start in mesh.verts:
        if start.tag:
            continue
        part = [start]
        start.tag = True
        for v in part:
            for edge in v.link_edges:
                w = edge.other_vert(v)
                if not w.tag:
                    part.append(w)
                    w.tag = True
        center = world @ (sum((v.co for v in part), Vector()) / len(part))
        x, y, z = center
        group = 'F'
        if o.name.startswith('XV 02'):
            if y < -10 or x > -14:
                group = 'X'
        elif o.name.startswith(('H8', '05 ·')):
            if y < -14 or (x > -14 and z > 0.05):
                group = 'X'
        elif o.name.startswith('Relief • pont'):
            if y < -20.9:
                group = 'X'
            elif y < 36 and x > 24:
                group = 'P'
            elif y > 145 or x < 0:
                group = 'E'
        else:
            if x > 46 and y < 40:
                group = 'P'
            elif y > 130 or (x < 45 and y > 10) or x < -80:
                group = 'E'
            elif -77 < x < 69 and -142 < y < 22:
                group = 'X'
        if group == 'X':
            dead.extend(part)
        elif group in POSES:
            tx, ty = POSES[group]
            sign = -1 if group == 'E' else 1
            for v in part:
                p = world @ v.co
                v.co = local @ Vector((sign*p.x+tx, sign*p.y+ty, p.z))
    bmesh.ops.delete(mesh, geom=dead, context='VERTS')
    mesh.to_mesh(o.data)
    mesh.free()
    o.data.update()


def maps():
    for name, center, direction, width, size in (
        ('05 · Town plan', (6, -5, 1), (0, 0, -1), 260, (2600, 2880)),
        ('06 · Factory and station', (-12, -46, 2), (.54, -1, -1.04), 204, (2304, 1440)),
    ):
        s = bpy.data.scenes[name]
        camera = s.camera
        v = Vector(direction).normalized()
        camera.location = Vector(center) - v * 220
        camera.rotation_euler = v.to_track_quat('-Z','Y').to_euler()
        camera.data.ortho_scale = width
        s.render.resolution_x, s.render.resolution_y = size


def collect(town):
    mapping = {c: BLOCKS.index(c.name) for c in [town.collection, *town.collection.children_recursive]
               if c.name in BLOCKS}
    rows = []
    for o in town.objects:
        i, = (mapping[c] for c in o.users_collection if c in mapping)
        mid = o.matrix_basis @ ((Vector(o.bound_box[0])+Vector(o.bound_box[6])) * 0.5)
        g = district(i, o.name, mid.x, mid.y)
        if i == 27 and g in POSES:
            # The old valley extended through the back of the rebuilt street.
            a,b = POSES[g]
            u,v = (a-mid.x,b-mid.y) if g == 'E' else (a+mid.x,b+mid.y)
            if (-77 < u < 68 and -19 < v < 21) or (33 < u < 59 and 15 < v < 38) or (5 < u < 34 and -21 < v < 32) or (4 < u < 29 and -62 < v < -16):
                g = 'X'
        rows.append((o, i, g))
    return rows


def assemble(output, manifest):
    src = Path(bpy.data.filepath)
    from runpy import run_path
    with src.open('rb') as fp:
        source_digest = hashlib.file_digest(fp, 'sha256').hexdigest()
    release = '9ca6a63470ebd10ca4c5c17e9c79eb076c5aeb95123f84139102f3bf675ac9df'
    if source_digest not in (SOURCE, release):
        # A local rebuild of the public download can have a different
        # compressed representation. Require the same measured geometry.
        tool = Path(__file__).resolve().parents[2] / 'tools' / 'geometry_digest.py'
        digest = run_path(str(tool))['fingerprint']()
        if digest != 'bd1df4941e9441afc3feccd32a8a1069ac07eb896c0b122f034417f5053a8627':
            raise ValueError('Expected the v84.2 release or XCIII-Walls')
    if output.exists() or manifest.exists() or output == manifest or output.suffix != '.blend':
        raise FileExistsError('Choose separate new output files')
    bpy.context.preferences.filepaths.save_version = 0
    town = bpy.context.scene
    assert len(town.objects) in (5293, 5312) and town.name.startswith('01 ')
    rows = collect(town)
    print('Districts', collections.Counter(g for o,i,g in rows), flush=True)
    study = separate(town, rows)
    reserve = bpy.data.collections.new('Reserve · Earlier street')
    town.collection.children.link(reserve)
    reserve.hide_render = reserve.hide_viewport = True
    groups = {o.name:g for o, i, g in rows}
    for o, i, g in rows:
        if g == 'X':
            reserve_item(o, study.collection if (o == study.camera or i in (13,14,33,35,51)) else reserve)
        elif g == 'T' and i in (13, 32, 33, 51):
            fragments(o, reserve)
        else:
            pose(o, g)
    # Re-aim the approach, retaining the original lens and sensor shift.
    street_camera = next(o for o in town.objects if o.name.startswith('173 ·'))
    street_camera.location = (-8.8, -1.85, 3.25)
    street_camera.rotation_euler.z = -math.pi / 2 - .46
    street_camera.rotation_euler.x = math.pi / 2 - .03
    bpy.context.view_layer.update()
    print('Rebuilding terrain', flush=True)
    import bank, bridge
    edits = bank.build(DX) | bridge.build(DX)
    import seat, garden, roots, lamps, observations, feet
    from frontage import extend, clean_links, end_pier
    edits.update(seat.build())
    import court, kerb
    edits.update(court.build())
    edits.update(kerb.build())
    import slope
    edits.update(slope.build())
    edits.update(garden.build(reserve))
    edits.update(roots.build())
    import alders, bankside, lake
    edits.update(alders.build())
    edits.update(bankside.build())
    lake.check()
    edits.update(lamps.build())
    edits.update(feet.build())
    import lampside, shop_clean, junction
    edits.update(lampside.build())
    edits.update(shop_clean.build())
    edits.update(junction.build())
    import apron
    edits.update(apron.build())
    import gable, station, entrance, turn, rear_turn
    edits.update(gable.build(reserve))
    import hotel_roof
    edits.update(hotel_roof.build(reserve))
    edits.update(station.build())
    edits.update(entrance.build(reserve))
    edits.update(turn.build(reserve))
    edits.update(rear_turn.build(reserve))
    end_pier()
    extend()
    bpy.context.view_layer.update()
    import mortar
    mortar.build()
    bpy.context.view_layer.update()
    edits.update(clean_links(town))
    import approach
    edits.update(approach.build(rows, groups, reserve))
    import verge
    edits.update(verge.build(town.objects))
    import sacristy, rear_grade, bend, canopy, ridge
    edits.update(sacristy.build(town.objects, reserve))
    edits.update(rear_grade.build(reserve))
    import garden_walk
    edits.update(garden_walk.build(reserve))
    import through, spillway, vestry_light
    edits.update(through.build(reserve))
    edits.update(bend.build(reserve))
    edits.update(spillway.build(reserve))
    import quayside, gate_foot, climb_edge
    edits.update(quayside.build(reserve))
    import mill_depth, hall_end
    edits.update(mill_depth.build(reserve))
    edits.update(hall_end.build(reserve))
    import wheel, bearing
    edits.update(wheel.build(reserve))
    edits.update(bearing.build(reserve))
    edits.update(gate_foot.build(reserve))
    import key_stem
    edits.update(key_stem.build(reserve))
    import street_apron
    edits.update(street_apron.build(reserve))
    edits.update(climb_edge.build(reserve))
    vestry_light.build(town)
    edits.update(canopy.build(reserve))
    import paving
    edits.update(paving.build(reserve))
    edits.update(ridge.build())
    edits.update(clean_links(town))
    for n in edits:
        if n in groups:
            groups[n] = 'T'
    maps()
    import crossing
    street = observations.build(town)
    crossing.build(street)
    groups.update({'Map · Plan':'T', 'Map · Rooftops':'T'})
    bpy.context.view_layer.update()
    town['street_layout'] = 'CII · Gate south of the road. Church climb east of the bridge. Test layout.'
    town['bridge_101'] = study.name
    assert study.camera in list(study.objects)
    for s in bpy.data.scenes:
        # Each copied scene must composite its own render.
        if s.node_tree:
            for node in s.node_tree.nodes:
                if node.type == 'R_LAYERS':
                    node.scene = s
    for s in bpy.data.scenes:
        print(s.name, len(s.objects), s.camera.name, flush=True)
    print('Groups', collections.Counter(groups.values()), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
    manifest.write_text(json.dumps(groups, ensure_ascii=False, sort_keys=True, indent=1), encoding='utf8')


if __name__ == '__main__':
    assemble(*(Path(arg).resolve() for arg in sys.argv[sys.argv.index('--')+1:]))
