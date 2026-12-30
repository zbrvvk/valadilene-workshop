"""Probe the camera facing the church in the open-gate scene.

Use a fresh Blender session. This view checks the handedness of the model
at street level. It has no matching numbered camera or recovered PC lens.
"""
from collections import Counter

import bpy
from mathutils import Vector


def sample(street):
    camera = street.objects['Street · Hotel and gate']
    assert camera.data.type == 'PERSP' and camera.parent is None
    top_right, _, bottom_left, top_left = camera.data.view_frame(scene=street)
    dx, dy = top_right - top_left, bottom_left - top_left
    assert abs(dx.length / dy.length - 4/3) < .0001
    deps = bpy.context.evaluated_depsgraph_get()
    pose = camera.evaluated_get(deps).matrix_world
    origin, rotation = pose.translation, pose.to_3x3().normalized()
    assert (-rotation.col[2]).x > .98
    # Coordinates are fractions of the whole frame. Sample the central
    # band only, omitting sky and foreground paving.
    hits = [Counter(), Counter()]
    for row in range(8, 21):
        for column in range(40):
            u, v = (column + .5)/40, (row + .5)/30
            direction = (rotation @ (top_left + u*dx + v*dy)).normalized()
            start = origin.copy()
            for _ in range(8):
                ok, p, _, _, obj, _ = street.ray_cast(
                    deps, start, direction, distance=65 - (start-origin).length)
                if not ok:
                    break
                # The enclosing mist is a volume, so pass through its mesh.
                if obj.name not in ('LXXIX · Brume de la vallée',
                                    'LXXX · Brume au fil de l’eau',
                                    'LXXX · Vapeur au fond de la cour'):
                    hits[int(u > .5)][obj.name] += 1
                    break
                start = p + direction*.001
            else:
                raise AssertionError('Could not leave the fog volume')
    return hits


def check(left, right):
    # Check visible parts on both sides. Widths vary across the two builds.
    for label, prefixes, expected, opposite in (
        ('Hotel', ('Hôtel • retour |', 'Hôtel • mur |'), left, right),
        ('Gate piers', ('Pile 1 | ashlar', 'Pile -1 | ashlar'), right, left),
        ('Open leaf', ('186 · Battant -1 |',), right, left),
    ):
        count = sum(n for key, n in expected.items() if key.startswith(prefixes))
        extra = sum(n for key, n in opposite.items() if key.startswith(prefixes))
        assert count and not extra, (label, count, extra)
        print(label, count, 'first hits on the expected side')


if __name__ == '__main__':
    street = bpy.data.scenes['08 · Grand-Rue · street level']
    bpy.context.window.scene = street
    bpy.context.view_layer.update()
    left, right = sample(street)
    check(left, right)
