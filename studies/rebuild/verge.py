"""Register the bridge and church foliage, then furnish the left verge.

Run after approach.build. The bench, fir and post appear in the frontal
approach. Their dimensions, paving and earth bank are interpretations.
The bench and fir are linked copies of town assets.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

BASE = 'Church verge · '
POST = 'Réverbère • 61.006'
TWIGS = 'X 27 · Grand-Rue • ramilles de la crête'
WALLS = ('Enceinte • 61.020', 'Enceinte • 61.030', 'Enceinte • 61.040')
SEAT = ('htMetal', 'brun', 'rouilleN', 'htBronze')


def _twigs(obj):
    """Only the sixth crown follows the turn. The first five flank the bridge."""
    from approach import _points, _translate, TURN
    points = _points(obj)
    count = 178 * 92
    assert len(points) == 6 * count
    cut = 5 * count
    assert points[:cut, 1].min() > 1.5 and points[cut:, 1].max() < -28
    assert all(len({j < cut for j in f.vertices}) == 1 for f in obj.data.polygons)
    undo = np.asarray(TURN.inverted())
    delta = points[:cut] @ undo[:3, :3].T + undo[:3, 3] - points[:cut]
    _translate(obj, slice(0, cut), delta)


def _slope(objects):
    from approach import _mesh
    rock = objects['Pont • chemin des sources | roc']
    moss = objects['Pont • chemin des sources | mousse']
    # A low grassy bank curves around the fir. The outer ring dips below
    # the existing paving on all four sides, including behind the bench.
    verts, faces, slots = [], [], []
    for j, (h, r) in enumerate(((-.08, 1.), (.28, .94), (.67, .72), (.86, .46))):
        for k in range(16):
            a = k*math.tau/16 + .065*j
            radius = r*(.965 + .04*math.sin(3*a+j))
            verts.append((83.85 + 2.9*radius*math.cos(a)+.1*j,
                          -4.22 + 1.62*radius*math.sin(a),
                          h + .048*math.cos(4*a+j) + .067*j*math.sin(2*a)))
            if j:
                x = (j-1)*16+k
                y = (j-1)*16+(k+1) % 16
                faces.extend(((x, y, y+16), (x, y+16, x+16)))
                slots.extend((int(j > 1 or k%3 == 0), int(j > 1 or k%3 != 1)))
    top = len(verts)
    verts.append((84.65, -4.36, 1.12))
    for k in range(16):
        faces.append((48+k, 48+(k+1)%16, top))
        slots.append(1)
    faces.append(tuple(range(15, -1, -1)))
    slots.append(0)
    mound = _mesh(BASE+'earth', rock, verts, faces, rock.data.materials[0])
    mound.data.materials.append(moss.data.materials[0])
    for face, slot in zip(mound.data.polygons, slots, strict=True):
        face.material_index = slot
    mound.data.update()


def build(objects):
    from approach import _points, _duplicate, _translate, _mesh
    _twigs(objects[TWIGS])
    changed = {TWIGS}
    for n in WALLS:
        obj = objects[n]
        pts = _points(obj)
        bottom = pts[:, 2] < .0005
        assert bottom.sum() == 4 and pts[bottom, 2].min() > -.001
        _translate(obj, bottom, (0., 0., -.054))
        changed.add(n)

    z = .123
    verts, faces = [], []
    for i in range(10):
        a = 81.47 + .51*i
        b = a+.508
        k = len(verts)
        verts.extend((x, y, h) for h in (-.061, z)
                     for x, y in ((a,-7.05), (b,-7.05), (b,-5.84), (a,-5.84)))
        faces.extend(tuple(j+k for j in f) for f in
                     ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)))
    curb = objects['Beffroi • lacets | Dalle']
    pad = _mesh(BASE+'walk', curb, verts, faces, curb.data.materials[0])
    bevel = pad.modifiers.new('Worn edges', 'BEVEL')
    bevel.width, bevel.segments = .004, 2
    _slope(objects)

    # Keep all iron and glass together, including the source offset.
    post = _points(objects[POST])
    centre = post[post[:, 2] < post[:, 2].min()+.0001].mean(0)
    delta = Vector((83.57, -6.48, z-.002))-Vector(centre)
    for key in (POST, 'Réverbère • 61.007'):
        objects[key].location += delta
        changed.add(key)

    # The rear feet are 6 mm higher than the front pair on the source bench.
    source = 'Étude • banc 1 | '
    iron = _points(objects[source+'htMetal'])
    centre = (iron.min(0) + iron.max(0)) * .5
    delta = Vector((85.07-centre[0], -6.445-centre[1], z-.009-iron[:, 2].min()))
    for mat in SEAT:
        bench = _duplicate(objects[source+mat], BASE+mat)
        bench.location += delta

    tree = _duplicate(objects['Sapins • vallée.851'], BASE+'fir')
    height = np.ptp(_points(tree)[:, 2])
    tree.scale *= 8.1/height
    bpy.context.view_layer.update()
    points = _points(tree)
    root = points[points[:, 2] < points[:, 2].min()+.03].mean(0)
    tree.location += Vector((84.98, -4.21, .25))-Vector(root)
    bpy.context.view_layer.update()
    check()
    return changed


def check():
    from approach import _points, _sample_meshes
    from roots import _bed, SOIL
    objects = bpy.context.scene.objects
    soil = _bed(SOIL)
    for name in WALLS:
        v = _points(objects[name])
        feet = v[v[:, 2] < 0]
        assert len(feet) == 4
        for a in feet:
            for b in feet:
                for p in np.linspace(a, b, 7):
                    assert p[2] < soil(p), (name, p, soil(p))

    pavement = _sample_meshes([objects[BASE+'walk']])
    for name in (POST, BASE+'htMetal'):
        vertices = _points(objects[name])
        feet = vertices[vertices[:, 2] < vertices[:, 2].min()+.0001]
        if name != POST:
            centre = (vertices.min(0)+vertices.max(0))*.5
            feet = []
            for dx in (-1, 1):
                for dy in (-1, 1):
                    mask = ((vertices-centre)[:, :2] * (dx, dy) > 0).all(1)
                    leg = vertices[mask]
                    feet.append(leg[leg[:, 2].argmin()])
        depths = []
        for x, y, z in feet:
            hit = pavement.ray_cast((x, y, 1), (0, 0, -1), 2.)[0]
            assert hit is not None, (name, x, y)
            depths.append(hit.z-z)
        assert min(depths) > .001 and max(depths) < .01, (name, min(depths), max(depths))
        print('Church verge', name, len(feet), 'contacts')

    tree = _sample_meshes([objects[BASE+'fir']])
    furniture = _sample_meshes([objects[BASE+key] for key in SEAT] + [objects[POST]])
    mound = _sample_meshes([objects[BASE+'earth']])
    assert tree.overlap(mound) and not tree.overlap(furniture)
    assert not mound.overlap(furniture)
    twigs = _points(objects[TWIGS]).reshape(6, 178, 92, 3)
    sources = ('Pont • chemin des sources | écorce', 'Pont • versant | écorce',
               'Sapins • vallée.367')
    bark = [_sample_meshes([objects[key]]) for key in sources]
    for i, tree in enumerate((0, 1, 1, 1, 0, 2)):
        dist = [min(bark[tree].find_nearest(p)[3] for p in twig) for twig in twigs[i]]
        assert np.median(dist) < .02 and max(dist) < .1, (i, np.median(dist), max(dist))
        print('Crown', i, 'median and maximum bark distances (m)', round(np.median(dist), 4),
              round(max(dist), 4))
