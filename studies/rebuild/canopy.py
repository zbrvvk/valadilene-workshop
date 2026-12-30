"""Subdivide the eleven registered alders into twigs and folded leaves.

Work from the fitted branches after the church turn. The earlier solid
crowns remain in reserve as colour and footprint references. The pattern
within a crown is an interpretation, in metres, identical on each build.
"""
from math import sin, cos, tau
from random import Random

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

from alders import BASE, STEMS, FIRST
from approach import _mesh

CROWNS = [BASE + f'aulne {i}' for i in range(6)]
KEY = 'Banks · alder '
UP = Vector((0, 0, 1))
SPRAYS, FORKS, LEAVES = 7, 3, 8


def _axes(obj):
    pts = [obj.matrix_basis @ v.co for v in obj.data.vertices][FIRST:]
    assert len(pts) == 11*74
    for j in range(0, len(pts), 74):
        p = pts[j:j+74]
        def centre(i, n):
            return sum(p[i:i+n], Vector()) / n
        foot, head = centre(0, 5), centre(5, 5)
        axes = [(centre(i, 4), centre(i+4, 4)) for i in range(10, 74, 8)]
        axes.append((foot.lerp(head, .77), head))
        yield (head-foot).length, axes


def _palette(objects):
    cloud = KDTree(sum(len(objects[k].data.vertices) for k in CROWNS))
    for slot, key in enumerate(CROWNS):
        obj = objects[key]
        for v in obj.data.vertices:
            cloud.insert(obj.matrix_basis @ v.co, slot)
    cloud.balance()
    return cloud


def _parts(index, height, axes, cloud):
    random = Random(1817+index)
    between = random.uniform
    wood, rods, leaves, folds, slots = [], [], [], [], []

    def stick(a, b, r):
        d = (b-a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        offset = len(wood)
        for p, size in ((a, r), (b, .32*r)):
            for k in range(4):
                wood.append(p + size*(u*cos(k*tau/4)+v*sin(k*tau/4)))
        for k in range(4):
            i = offset + k
            j = offset + (k+1)%4
            rods.append((i, j, j+4, i+4))

    def leaf(p, angle, slot):
        length = between(.078, .158)
        u = Vector((cos(angle), sin(angle), between(-.92, .55))).normalized()
        v = UP.cross(u).normalized()
        w = v.cross(u)
        v = (v + w*between(-1., 1.)).normalized()
        mid = p+u*(.55*length)
        edge = mid + w*(.13*length)
        i = len(leaves)
        leaves.extend((p, edge+v*(length*.31), mid, edge-v*(length*.31),
                       p+u*length-w*(.12*length)))
        folds.extend(((i,i+2,i+1), (i,i+3,i+2),
                      (i+2,i+4,i+1), (i+2,i+3,i+4)))
        slots.extend([slot]*4)

    for root, tip in axes:
        phase = between(0., tau)
        for k in range(SPRAYS):
            a = root.lerp(tip, .53+.46*k/(SPRAYS-1))
            angle = phase+k*2.39996
            direction = Vector((cos(angle), sin(angle), between(-.22, 1.12)))
            # Keep the smallest crowns close to the original branches.
            b = a + direction*height*between(.054, .098)
            stick(a, b, height*.0024)
            for j in range(FORKS):
                start = a.lerp(b, .39+.29*j)
                phi = angle + between(.5, 1.4)*(1 if j%2 else -1)
                end = start + Vector((cos(phi), sin(phi), between(-.38,1.3)))*height*.048
                stick(start, end, height*.001)
                tone = cloud.find(end)[1]
                for t in range(LEAVES):
                    p = start.lerp(end, .17+.82*t/(LEAVES-1))
                    slot = min(5, max(0, tone+random.choice((-1,0,0,0,1))))
                    leaf(p, phi+2.4*t+between(-.28,.28), slot)
    return wood, rods, leaves, folds, slots


def build(reserve):
    objects = bpy.context.scene.objects
    trunk = objects[STEMS]
    palette = _palette(objects)
    materials = [objects[k].data.materials[0] for k in CROWNS]
    for i, (height, axes) in enumerate(_axes(trunk)):
        wood, rods, leaves, folds, slots = _parts(i, height, axes, palette)
        _mesh(KEY+f'twigs {i}', trunk, wood, rods, trunk.data.materials[0])
        crown = _mesh(KEY+f'leaves {i}', trunk, leaves, folds, materials[0])
        for mat in materials[1:]:
            crown.data.materials.append(mat)
        crown.data.polygons.foreach_set('material_index', slots)
        crown.data.update()
    for key in CROWNS:
        obj = objects[key]
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        reserve.objects.link(obj)
    bpy.context.view_layer.update()
    check()
    return set(CROWNS)


def check():
    objects = bpy.context.scene.objects
    trunk = objects[STEMS]
    assert all(all(c.hide_render for c in objects[k].users_collection) for k in CROWNS)
    count = 0
    for i, (height, axes) in enumerate(_axes(trunk)):
        twig = objects[KEY+f'twigs {i}']
        crown = objects[KEY+f'leaves {i}']
        assert set(twig.users_collection) == set(crown.users_collection) == set(trunk.users_collection)
        sprouts = len(axes)*SPRAYS
        assert len(twig.data.vertices) == sprouts*(FORKS+1)*8
        assert len(crown.data.vertices) == sprouts*FORKS*LEAVES*5
        def centre(start):
            return sum((twig.matrix_basis @ twig.data.vertices[start+j].co
                        for j in range(4)), Vector())/4
        for k in range(sprouts):
            root, tip = axes[k//SPRAYS]
            first = k*(FORKS+1)*8
            a, b = centre(first), centre(first+4)
            target = root.lerp(tip, .53+.46*(k%SPRAYS)/(SPRAYS-1))
            assert (a-target).length < .00003
            for j in range(FORKS):
                n = first+(j+1)*8
                p, q = centre(n), centre(n+4)
                assert (p-a.lerp(b, .39+.29*j)).length < .00003
                for t in range(LEAVES):
                    ix = ((k*FORKS+j)*LEAVES+t)*5
                    point = crown.matrix_basis @ crown.data.vertices[ix].co
                    assert (point-p.lerp(q, .17+.82*t/(LEAVES-1))).length < .00003
                    count += 1
    print('Alders: verified', count, 'leaf attachments from folded blades to original wood')
