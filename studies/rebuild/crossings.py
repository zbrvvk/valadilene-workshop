"""Check the sightline along the channel using the saved observation camera.

Run after observations.build, in the main town. Compare the full 800 x 600
PC frame at 00:01:49. The picture occupies rows 84..515. Retain both bars
in the coordinate system; the new Blender camera renders 4:3 without bars.
"""
from collections import Counter

import bpy
from mathutils import Vector


def check():
    town = bpy.context.scene
    study = bpy.data.scenes['08 · Grand-Rue · street level']
    camera = study.objects['Street · Two crossings']
    assert camera.data.type == 'PERSP' and camera.parent is None
    frame = camera.data.view_frame(scene=study)
    origin = camera.matrix_basis.translation
    rot = camera.matrix_basis.to_3x3().normalized()
    tl = frame[3]
    width, height = frame[0].x-tl.x, tl.y-frame[2].y
    assert abs(width / height - 4/3) < .0001

    def project(p):
        local = rot.transposed() @ (p-origin)
        assert local.z < 0
        ray = local * (tl.z / local.z)
        return (800*(ray.x-tl.x)/width, 600*(tl.y-ray.y)/height)

    # The near pair of lanterns gives repeatable horizontal references at
    # the canopy. Their upper rims sit just below the roof edge.
    lamps = town.objects['Passerelle • rive ouest | vitreV']
    assert len(lamps.data.vertices) == 32
    errors = []
    for start, expected_x, roof_y in [(12, 250, 235), (4, 680, 230)]:
        p = lamps.matrix_basis @ (sum((lamps.data.vertices[i].co
            for i in range(start, start+4)), Vector()) / 4)
        x, y = project(p)
        errors.append(max(abs(x-expected_x), abs(y-roof_y)))
        print('067 lamp rim, PC roof end (px):', round(x, 1), round(y, 1), expected_x, roof_y)

    rail = town.objects['Pont • voûte | fonte']
    line = sorted(project(p) for v in rail.data.vertices
                  if -10.74 < (p := rail.matrix_basis @ v.co).y < -10.70
                  and 9 < p.x < 24 and p.z > .05)
    samples = []
    for x, ref in ((10, 312), (200, 330), (400, 363), (600, 404), (790, 459)):
        y = min(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
                for a, b in zip(line, line[1:]) if a[0] <= x < b[0])
        samples.append(round(y, 1))
        errors.append(abs(y-ref))
    print('102 foreground rail y (px):', samples, 'max landmark residual', round(max(errors), 2))
    assert max(errors) < 22

    # Use town geometry for occlusion; scene 08 shares the same town layers.
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hits = Counter()
    for y in range(347, 516, 12):
        for x in range(286, 701, 24):
            direction = rot @ (tl + Vector((width*x/800, -height*y/600, 0)))
            direction.normalize()
            # The mesh enclosing the mist is a volume boundary. Keep
            # casting through it until we reach a physical surface.
            start = origin
            for _ in range(8):
                hit, pt, _, _, obj, _ = town.ray_cast(
                    depsgraph, start, direction, distance=60-(start-origin).length)
                if not hit:
                    break
                if obj.name not in ('LXXX · Brume au fil de l’eau',
                                    'LXXX · Vapeur au fond de la cour'):
                    hits[obj.name] += 1
                    break
                start = pt + .001*direction
            else:
                raise AssertionError('Could not exit the river mist')
    print('Channel probes, 270 primary rays:', hits.most_common(6))
    assert hits['Canal'] >= 90, 'The mill water is hidden from the open bridge'


if __name__ == '__main__':
    check()
