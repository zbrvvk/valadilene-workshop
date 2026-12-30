"""Test the full descent beyond the closed gate into the crypt.

The two ground openings must touch under the existing gallery cover.
A downward ray alone can start inside a buried solid, so also check
horizontal segments along the gallery between successive floor samples.
"""
import bpy
import numpy as np


def check():
    from approach import _sample_meshes
    objects = bpy.context.scene.objects
    names = ('Sol.004', 'Relief • versants et gorge',
             'Caveau • portail | Schiste', 'Couverture galerie', 'Couverture de la crypte')
    surface = _sample_meshes(o for o in objects if o.name in names or o.name.startswith('Crypte • '))
    assert all(n in objects for n in names)

    # The closed doors are at x = 107.0. Test the interior from the
    # first tread, below the threshold, into the middle of the rotunda.
    grid = np.linspace(107.224, 120., 641)
    levels = np.clip(.35+(107.2-grid)*.645, -3.79, .37)
    rise = 0.
    clearance = 5.
    count = 0
    for y in np.linspace(-1.13, -.578, 7):
        prev = None
        for x, z in zip(grid, levels, strict=True):
            point = surface.ray_cast((x, y, z+.35), (0, 0, -1), .7)[0]
            assert point is not None and abs(point.z-z) < .25, (x, y, point)
            top = surface.ray_cast((x, y, point.z+.025), (0, 0, 1), 4.)[0]
            if top is not None:
                clearance = min(clearance, top.z-point.z)
            if prev is not None:
                rise = max(rise, abs(prev.z-point.z))
                for h in (.18, .94, 1.86):
                    a = max(point.z, prev.z)+h
                    hit = surface.ray_cast((prev.x, y, a), (1, 0, 0), x-prev.x+.0001)[0]
                    assert hit is None, (x, y, hit)
            prev = point
            count += 1
    assert .18 < rise < .2 and 2.02 < clearance < 2.2, (rise, clearance)
    print('Crypt stairs and gallery:', count, 'samples, max rise and min clearance (m)',
          round(rise, 4), round(clearance, 4))
