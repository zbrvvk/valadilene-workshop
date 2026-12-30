"""Try moving the tower to fit two windows, without editing the model.

Run with Blender 4.3.2 on the rebuilt file. The two cameras are estimates.
The ranges below are sensitivity tests, not statistical intervals.
"""
from itertools import product
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import intersect_line_line

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import GLASS, SAMPLES


def _ray(scene, number, x, y):
    cam, = [o for o in scene.objects if o.type == 'CAMERA'
            and o.name.startswith(number + ' ·')]
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    assert cam.data.type == 'PERSP' and not cam.parent
    origin = cam.matrix_basis.translation
    point = tl + (tr-tl)*(x/800) + (bl-tl)*(y/600)
    return origin, origin + 50*(cam.matrix_basis.to_3x3() @ point).normalized()


def _fit(scene, j, delta):
    rays = []
    for (number, time, *xy), dx, dy in zip(SAMPLES, delta[::2], delta[1::2]):
        x, y = xy[j]
        rays.extend(_ray(scene, number, x+dx, y+dy))
    a,b = intersect_line_line(*rays)
    centre = (a+b)/2
    for eye, front in zip(rays[::2], rays[1::2]):
        assert (centre-eye).dot(front-eye) > 0
    return np.asarray(centre), (a-b).length


def report():
    scene, = [s for s in bpy.data.scenes if s.name.startswith('01 ')]
    objects = scene.objects
    for j, (name, i) in enumerate(GLASS):
        obj = objects[name]
        glass = np.mean([obj.matrix_basis @ obj.data.vertices[k].co
                         for k in range(i,i+8)], axis=0)
        point, miss = _fit(scene, j, [0]*4)
        print(name, 'meshed', glass.round(2), 'trial', point.round(2),
              'ray miss (m)', round(miss,3))
        if j:
            continue
        # Keep the tower, shaft and wheel fixed relative to one another.
        # The two rings are symmetric around the shaft in plan to within
        # a few centimetres. Use the centre of the lowest paddle itself.
        paddle = objects['LXXXIII · Trente-deux aubes et frettes']
        pts = np.array([paddle.matrix_basis @ v.co for v in paddle.data.vertices])
        low = pts[pts[:,2] < pts[:,2].min()+.01].mean(0)
        canal = objects['Canal']
        xmax = max((canal.matrix_basis @ v.co).x for v in canal.data.vertices)
        pos = low+point-glass
        print('Lowest paddle (m)', low.round(3), 'trial', pos.round(3),
              'mill pond ends at x',round(xmax,2))
        trial = np.array([low+_fit(scene, j, d)[0]-glass
                          for d in product((-8,0,8),repeat=4)])
        print('81 trials, paddle beyond pond in X (m)',
              np.round([trial[:,0].min()-xmax,trial[:,0].max()-xmax],2),
              'Z range', np.round([trial[:,2].min(),trial[:,2].max()],2))


if __name__ == '__main__':
    report()
