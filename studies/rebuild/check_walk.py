"""Check the paving to the factory and the branch to the loading gallery.

Each vertical probe starts at 2.25 m. It must hit the path or sill first.
This is a geometry check. It does not test collisions with vertical sheets.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

GATE = [(-14, -16.85), (-14, -38.10)]
EAST = [(-12.33, -38.72), (-11.76, -40.4), (-9, -40.4), (-5.5, -40.05),
        (-1, -39.48), (3, -38.31), (6.1, -37.78), (8, -37.88),
        (10, -38.46), (16, -40.95), (23.72, -44.08), (28.75, -46.14)]
WEST = [(-15.65, -38.75), (-16.25, -40.4), (-21, -40.4)]


# The loading platform in 063 is separate from the river bridge in 067.
# Leave the factory path at the east rim of the fountain. Bear right at
# the lamp, cross the five risers and turn onto the platform.
LOADING = [EAST[1], (-11.95, -41.55), (-12.32, -43.12), (-4.29, -55.35),
           (-3.20, -57.08), (-3.25, -57.90), (-4.45, -58.73)]


def strip(path):
    points = []
    for u, v in zip(path, path[1:]):
        delta = np.subtract(v, u)
        length = np.linalg.norm(delta)
        step = np.linspace(u, v, 1 + int(np.ceil(length / .05)))
        across = np.array([-delta[1], delta[0]]) / length
        points.append(step[:, None, :] + np.linspace(-.32, .32, 9)[None, :, None] * across)
    return np.concatenate(points)


def check():
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    branches = [strip(GATE + EAST), strip(GATE[-1:] + WEST)]
    if bpy.context.scene.get('estate_overviews'):
        branches.append(strip(LOADING))
    coords = np.concatenate(branches).reshape((-1, 2))
    z = np.full(len(coords), -10.)
    sources = np.empty(len(z), dtype=object)
    upper = 2.25
    low, high = coords.min(0), coords.max(0)
    for obj in bpy.context.scene.objects:
        if (obj.type != 'MESH' or obj.hide_render or not obj.visible_get()
                or not obj.visible_camera or obj.display_type in ('BOUNDS', 'WIRE')
                or 'Brume' in obj.name or 'Vapeur' in obj.name):
            continue
        item = obj.evaluated_get(deps)
        mat = item.matrix_world
        world = np.array([mat @ Vector(v) for v in item.bound_box])
        a, b = world.min(0), world.max(0)
        if b[2] < -.15 or a[2] > upper or np.any(a[:2] > high) or np.any(b[:2] < low):
            continue
        indices = np.flatnonzero(np.all((coords >= a[:2]) & (coords <= b[:2]), axis=1)
                                 & (z < b[2]))
        if not len(indices):
            continue
        inv = mat.inverted_safe()
        ray = inv.to_3x3() @ Vector((0, 0, -1))
        tree = BVHTree.FromObject(obj, deps)
        for i in indices:
            x, y = coords[i]
            point = tree.ray_cast(inv @ Vector((x, y, upper)), ray)[0]
            if point is not None:
                height = (mat @ point).z
                if height > z[i]:
                    z[i] = height
                    sources[i] = obj.name
        del tree
    start = 0
    for label, samples in zip(('Gate to factory', 'West fork', 'Loading gallery'), branches):
        end = start + samples.shape[0] * samples.shape[1]
        h = z[start:end].reshape(samples.shape[:2])
        change = np.abs(np.diff(h, axis=0)).max()
        k = start + h.argmax()
        if label=='Loading gallery':
            assert .70 < h[-1].min() <= h.max() < .725, (coords[k],z[k],sources[k])
            assert h.min() > -.01 and change < .17, (label, h.min(), change)
            assert (np.sum(np.diff(h,axis=0)>.095,axis=0)==5).all()
        else:
            assert -.11 <= h.min() and h.max() <= .16, (label,h.min(),coords[k],z[k],sources[k])
            assert change < .14, (label, change)
        print(label, len(h.ravel()), 'probes, height range and max step (m)',
              np.round([h.min(), h.max(), change], 4))
        start = end


if __name__ == '__main__':
    check()

