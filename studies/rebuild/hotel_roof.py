"""Fit the street face of the hotel roof after the short wing (gable.py).

The view at 00:17:21 shows a round attic light above the canopy and two
smaller arched lights above the bays. The widths, pitches and unseen joint
to the retained rear hip are model fits. The attic lights are exterior
details. No changes to the room, corridor, entrance canopy or cameras.
"""
from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Vector

from gable import PANEL, WING


OLD = 'Before roof · '
ROOF = 'Street · hotel roof · '
DECK = 'Hôtel • toiture'
WALL = 'Hôtel • mur | htStone'
HEAD = 'Hôtel • linteau'
JOIN = 'Hôtel • raccord haut'
# Count vertices to be moved, after gable.lower and shop_clean.
CHANGES = {
    WALL: 12, JOIN: 4, JOIN+'.001': 4, HEAD: 2, WING+'0': 12,
    DECK: 4, WING+'2': 48, WING+'3': 4,
}
AXIS = -5.977
BAYS = (-8.713, -3.738)
EAVE, KNEE = 6.112, 7.372
LOW, HIGH = 6.406, 9.307
PITCH = (HIGH-LOW)/(KNEE-EAVE)
FINISHES = ('roof', 'zinc', 'iron', 'brick', 'shade', 'light', 'sash')


def _height(y):
    return LOW + (y-EAVE)*PITCH


def _fit(reserve):
    """Set the old high parapet under the pitch. Keep the ridge and rear."""
    for key, count in CHANGES.items():
        obj = bpy.context.scene.objects[key]
        if obj.modifiers or obj.parent or obj.data.shape_keys or OLD+key in bpy.data.objects:
            raise ValueError('Expected the static post-gable shell: '+key)
        old = obj.copy()
        old.name = OLD+key
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        mat = obj.matrix_basis
        inv = mat.inverted()
        moved = 0
        for v in obj.data.vertices:
            p = mat @ v.co
            if key in (DECK, WING+'2', WING+'3'):
                if not (7.12 < p.y < 7.23 and p.z > 9):
                    continue
                # Preserve the overlap of the decking and the folded flashing.
                p.y += KNEE-7.174
            else:
                if p.z < 8.9 or p.z < _height(p.y)-.075:
                    continue
                p.z = _height(p.y)-.075
            v.co = inv @ p
            moved += 1
        if moved != count:
            raise ValueError(f'{key}: expected {count} roof vertices, got {moved}')
        obj.data.update()


def _front():
    parts = {finish: ([], []) for finish in FINISHES}

    def solid(key, rings):
        vertices, faces = parts[key]
        base = len(vertices)
        n = len(rings[0])
        for ring in rings:
            assert len(ring) == n
            vertices.extend(ring)
        faces.append(tuple(reversed(range(base, base+n))))
        for j in range(len(rings)-1):
            a = base+j*n
            for i in range(n):
                u, v = a+i, a+(i+1)%n
                faces.append((u, v, v+n, u+n))
        end = base+(len(rings)-1)*n
        faces.append(tuple(range(end, end+n)))

    def across(key, a, b, profile):
        solid(key, [[(x, y, z) for y, z in profile] for x in (a, b)])

    def box(key, x, width, front, back, bottom, top):
        across(key, x-width/2, x+width/2,
               [(front, bottom), (back, bottom), (back, top), (front, top)])

    def face(key, outline, a, b):
        solid(key, [[(x, y, z) for x, z in outline] for y in (a, b)])

    # The horizontal soffit lands on the top of the original cornice.
    # Splay its inner face up before the wall of the upstairs bedroom.
    across('roof', -12.997, 1.966, [
        (EAVE, LOW), (KNEE, HIGH), (KNEE+.022, 9.025),
        (6.823, 6.31), (EAVE, 6.31)])
    for a,b in ((-13.003, AXIS-.979), (AXIS+.979, -1.962)):
        box('iron', (a+b)/2, b-a, 6.053, 6.145, 6.272, 6.397)
    # Close the return where the smaller roof dies into the high wall.
    across('brick', 1.453, 1.643, [
        (6.774, 6.328), (7.206, 6.328), (7.206, 8.507), (6.774, 6.721)])
    box('brick', -5.50, 14.46, 7.29, 7.58, 8.55, 9.043)
    for a, b in ((-13.009, -12.919), (1.919, 2.009)):
        across('zinc', a, b, [(EAVE-.012, LOW-.106), (KNEE, HIGH-.106),
                              (KNEE, HIGH+.026), (EAVE-.012, LOW+.026)])
    for i in range(1, 16):
        y = EAVE + (KNEE-EAVE)*i/16
        z = _height(y)
        across('zinc', -12.964, 1.953,
               [(y-.006, z-.028), (y+.005, z-.003), (y+.005, z+.026), (y-.006, z+.001)])

    # Fold a pair of valleys along the actual intersection with gable.front.
    for sign in (-1, 1):
        folds = []
        for d in (1.990, .018):
            x = -.015+sign*d
            z = 8.344-1.931*d/1.999
            y = EAVE+(z-LOW)/PITCH
            folds.append([(x, y+b, z+h) for b,h in (
                (-.075, .032), (0, .032), (.049, .032+.049*PITCH),
                (.049, -.028+.049*PITCH), (0, -.028), (-.075, -.028))])
        solid('zinc', folds)

    angles = [pi*i/32 for i in range(-16, 17)]

    def arch(x, radius, z, height):
        return [(x+radius*sin(t), z+height*cos(t)) for t in angles]

    def cap(x, y, spring, radius, top, back, end, overhang):
        # The deep hood projects farthest over the centre of each opening.
        # Its back sinks under the slate rather than ending in a vertical cut.
        cover, edge = [], []
        thick = radius*.10
        for t in angles:
            s, c = sin(t), cos(t)
            front = y-.11-overhang*c
            def point(depth, inset, crown):
                return (x+(radius+inset)*s, depth, spring+(crown-spring+inset)*c)
            cover.append([point(depth, inset, crown) for depth, inset, crown in (
                (front, 0, top), (y, 0, top), (back, 0, end),
                (back, -thick, end), (y, -thick, top), (front, -thick, top))])
            edge.append([point(front+dy, inset, top) for dy, inset in (
                (-.013, .015), (.058, .015), (.058, -thick-.012), (-.013, -thick-.012))])
        solid('iron', cover)
        solid('zinc', edge)
        # Small finial over each curved lip.
        neck = y-.11-overhang+.056
        solid('iron', [[(x+r*cos(i*pi/8), neck+r*sin(i*pi/8), top+h)
                        for i in range(16)] for h,r in (
            (-.04, .058), (.047, .067), (.108, .033), (.159, .056),
            (.20, .045), (.27, .014))])

    # Continue the entrance piers to a bowed hood over the round light.
    x, y, spring = AXIS, 5.981, 7.64
    curve = [(5.391, 6.53), (5.68, 6.49), (5.90, 6.40),
             (6.13, 6.20), (6.31, 6.04), (6.47, y), (spring+.025, y)]
    across('brick', x-1.048, x+1.048,
           [(f+.009, z) for z,f in curve[:-1]]+[(7.03, 6.47), (7.03, 5.391)])
    for centre in (x-.991, x+.991):
        across('iron', centre-.074, centre+.074,
               [(f-.072, z) for z,f in curve]+[(6.79, spring+.025), (6.79, 5.391)])
    solid('brick', [[(x+1.064, depth, 6.451), (x-1.064, depth, 6.451),
                    *((a, depth, z) for a,z in arch(x, 1.064, spring, crown-spring))]
                   for depth, crown in ((y, 9.572), (7.415, 9.146))])
    cap(x, y, spring, 1.14, 9.63, 7.415, 9.21, .91)

    z = 7.70
    for material, radius, depth in (('shade', .590, .031), ('sash', .548, .081),
                                     ('iron', .490, .097), ('light', .423, .109)):
        face(material, [(x+radius*sin(t), z+radius*cos(t))
                        for t in (i*pi/24 for i in range(48))], y-depth, y+.020)
    box('sash', x, .062, y-.152, y-.085, z-.45, z+.45)
    box('sash', x, .893, y-.144, y-.087, z-.031, z+.031)

    for x in BAYS:
        y, spring = 6.338, 7.94
        for key, r, base, height, front, back in (
                ('shade', .480, 7.258, .592, y, 7.215),
                ('sash', .391, 7.335, .484, y-.044, y+.023),
                ('light', .321, 7.399, .405, y-.071, y-.015)):
            face(key, [(x+r, base), (x-r, base), *arch(x, r, spring, height)], front, back)
        box('zinc', x, .994, y-.082, 6.582, 7.233, 7.317)
        box('sash', x, .052, y-.106, y-.05, 7.369, 8.371)
        box('sash', x, .698, y-.116, y-.05, 7.774, 7.820)
        cap(x, y, spring, .519, 8.562, 7.215, 8.562, .205)

    for finish, (vertices, faces) in parts.items():
        name = ROOF+finish
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.update()
        source = bpy.context.scene.objects[PANEL+finish]
        mesh.materials.append(source.data.materials[0])
        item = bpy.data.objects.new(name, mesh)
        item.color = source.color
        for collection in source.users_collection:
            collection.objects.link(item)
        bevel = item.modifiers.new('Worn edges', 'BEVEL')
        bevel.width = .0035
        bevel.segments = 2
        bevel.harden_normals = True


def _hit(obj, origin, ray):
    mat = obj.matrix_basis
    inv = mat.inverted()
    hit, p, _, _ = obj.ray_cast(inv @ Vector(origin), inv.to_3x3() @ Vector(ray))
    return mat @ p if hit else None


def check():
    objs = bpy.context.scene.objects
    for key, count in CHANGES.items():
        obj, old = objs[key], bpy.data.objects[OLD+key]
        assert obj.data != old.data and len(obj.data.vertices) == len(old.data.vertices)
        assert sum((a.co-b.co).length > .000001 for a,b in
                   zip(obj.data.vertices, old.data.vertices)) == count, key
    for finish in FINISHES:
        obj = objs[ROOF+finish]
        assert obj.data.polygons and all(p.area > 1e-8 for p in obj.data.polygons)
    # Test both slates at the same XY. Each folded valley must cover both.
    pitch = objs[ROOF+'roof']
    for sign in (-1, 1):
        for i in range(1, 10):
            x = -.015 + sign*.2*i
            z = 8.344 - 1.931*.2*i/1.999
            origin = (x, EAVE+(z-LOW)/PITCH, 11.)
            a,b,c = (_hit(obj, origin, (0,0,-1)) for obj in
                     (pitch, objs[PANEL+'roof'], objs[ROOF+'zinc']))
            assert a and b and c, origin
            assert abs(a.z-z) < .003 and abs(a.z-b.z) < .003, origin
            assert .024 < c.z-z < .042, origin
    # A plane carried over the front wall must clear the bedroom ceiling.
    for y in (7.212, 7.255):
        p = _hit(pitch, (-1., y, 6.), (0,0,1))
        assert p and p.z > 7.70
    # Check that all three lights face the street without slate or masonry
    # crossing their panes. Cast to either side of the central mullions.
    for x in (*BAYS, AXIS):
        for dx in (-.15, .15):
            origin = (x+dx, 0., 7.911)
            hits = [(p.y, key) for key in FINISHES
                    if (p := _hit(objs[ROOF+key], origin, (0,1,0))) is not None]
            assert hits and min(hits)[1] == 'light', origin
    print('Hotel roof: 18 valley sections, two clearances and six pane rays')


def build(reserve):
    _fit(reserve)
    _front()
    bpy.context.view_layer.update()
    check()
    return set(CHANGES)
