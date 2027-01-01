"""Verify the rebuilt grade in a reopened Blender file.

Run with --python-exit-code 1. Cast against named surfaces in the town only.
This checks physical support and height continuity, not architectural evidence.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOIL = ['Sol'] + [f'Sol.{i:03}' for i in range(1, 17)] + [
    'Canal • assise de prairie', 'Canal • assise de prairie.001']
WATER = ['Canal', 'Channel · spill', 'Canal • eau courante']
RELIEF = 'Relief • versants et gorge'
ROAD = ['Grand-Rue', 'Chemin', 'Grand-Rue.001', 'Pont • canal | voiePont',
        'Pont • chaussée | pavéPont', 'Pont • voûte | voiePont', 'Pont • voûte | pavéPont']
KERBS = ['Trottoir', 'Trottoir.001', 'Trottoir.002', 'Trottoir.003']
APRON = ['Seuil | road', 'Seuil | way']


def surface(objects, names):
    vertices, polygons = [], []
    for name in names:
        obj = objects[name]
        assert not obj.hide_render and obj.visible_camera, name
        offset = len(vertices)
        m = obj.matrix_basis
        vertices.extend(m @ v.co for v in obj.data.vertices)
        polygons.extend(tuple(i+offset for i in p.vertices) for p in obj.data.polygons)
    bvh = BVHTree.FromPolygons(vertices, polygons)
    down = Vector((0, 0, -1))

    def height(x, y):
        p = bvh.ray_cast(Vector((x, y, 20)), down)[0]
        return p.z if p is not None else -math.inf
    return height


def check(objects):
    ground = surface(objects, SOIL + [RELIEF])
    water = surface(objects, WATER)
    lanes = ROAD
    if bpy.context.scene.get('street_scale'):
        import street_scale as street
        lanes = [street.LIVE if name==street.BLOCK else name for name in ROAD]
        lanes += [street.ROAD, street.WALK]
    road = surface(objects, lanes)
    kerb = surface(objects, KERBS)
    entrance = surface(objects, APRON)
    # The downstream channel curves beyond y=14. End the six straight
    # transects before the bend. Sample the short drop separately at 1 cm.
    sampled = 0
    biggest = 0.
    for x in (9.9, 11., 14., 16.5, 21., 23.2):
        for i in range(689):
            y = -55 + i / 10
            z = water(x, y)
            assert -3.42 < z < -2.95 and ground(x, y) < z-.1, (x, y, z)
            sampled += 1
        values = [water(x, -21.5 + i/100) for i in range(111)]
        assert -.45 < values[-1] - values[0] < -.38
        biggest = max(biggest, max(abs(a-b) for a, b in zip(values, values[1:])))
    assert biggest < .025, biggest
    print(f'Water: {sampled} cross-checks, max 1 cm spill step {1000*biggest:.2f} mm')
    from approach import FLAG, TURN
    crypt = [(42.2, 21), (42.2, 29), (44, 29)]
    if bpy.context.scene.get(FLAG):
        crypt = [(TURN @ Vector((x, y, 0))).xy for x, y in crypt]
    for x, y in crypt + [(88, 96), (12, 2)]:
        assert ground(x, y) < -5, (x, y)
    for x, y in [(-31, -102), (-70, -64), (-5, 10), (67, 80)]:
        assert abs(ground(x, y) + .0505) < .0001, (x, y)
    for y in (-1., -15.):
        for i in range(820):
            x = -72.4 + i/10
            z = kerb(x, y)
            if y < -10 and -17.65 < x < -10.65:
                assert z < -.15 and entrance(x, y) > -.05, (x, y, z)
            else:
                assert abs(z+.019) < .0001, (x, y, z)
    print('Sidewalks: 1640 checks including the relocated gate apron')
    trial = bpy.context.scene.get('street_layout','').startswith('CIII ·')
    low, high = (.89,.91) if trial else (1.3,1.5)
    for y in (-9., -8.19, -7.4):
        values = [road(-70 + i/20, y) for i in range(2521)]
        assert min(values) > -.08 and low < max(values) < high, (y, min(values), max(values))
    print('Road: 7563 checks along the full deck and both approaches')


if __name__ == '__main__':
    check(bpy.context.scene.objects)

