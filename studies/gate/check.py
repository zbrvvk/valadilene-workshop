"""Reopen the isolated layout. Check rigid motion and probe selected sightlines."""
from pathlib import Path
import runpy
import json

import bpy
from mathutils import Vector

lib = runpy.run_path(str(Path(__file__).with_name('trial.py')))
landmarks = {}
matrices = {}
for scene in bpy.data.scenes:
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    panel = scene.name[0]
    assert panel in ('A', 'B')
    objs = {o.name[4:]: o for o in scene.objects if o.name.startswith(panel + ' / ')}
    assert len(objs) > 100
    landmarks[panel] = objs
    matrices[panel] = {k: o.matrix_basis.copy() for k, o in objs.items()}
assert set(landmarks['A']) == set(landmarks['B'])
for key, a in landmarks['A'].items():
    b = landmarks['B'][key]
    assert a.data == b.data
    group = lib['classify'](key)
    transform = lib['transfer'](lib['GROUPS'][group][1])
    for local in a.bound_box:
        expected = transform @ (matrices['A'][key] @ Vector(local))
        assert (expected - matrices['B'][key] @ Vector(local)).length < 0.001, (key,expected,matrices['B'][key] @ Vector(local))

print('Matched meshes per panel', len(landmarks['B']))
scene = bpy.data.scenes['B - Crossing test']
bpy.context.window.scene = scene
# Exclude plan captions, paper and the hypothetical road from all probes.
layer = bpy.context.view_layer.layer_collection
layer.children['B / Diagram only'].exclude = True
dg = bpy.context.evaluated_depsgraph_get()


def first(origin, target):
    v = Vector(target) - Vector(origin)
    hit, _, _, _, obj, _ = scene.ray_cast(dg, origin, v.normalized(), distance=v.length + 1)
    return obj.name[4:] if hit else 'clear'


# Nine targets in a vertical plane through the rose-window bounding box.
# A hit on factory glazing is not proof of a clear view of the window.
rose = lib['centre'](landmarks['B'], lib['KEYS']['rose'])
for x in (-28, -23, -18, -12):
    outcomes = [first((x, -8, 2.1), rose + Vector((0, y, z)))
                for y in (-1, 0, 1) for z in (-1, 0, 1)]
    print('eye X', x, 'pier hits', sum(k.startswith('Pile ') for k in outcomes),
          'factory hits', sum(k.startswith(('Manufacture', '13 · Fabrique')) for k in outcomes))

# Use the actual 4:3 frame directions recorded in docs/cameras.json.
# Test one screen at the centre of the gate wall, not a solid building.
data = json.loads((Path(__file__).resolve().parents[2] / 'docs' / 'cameras.json').read_text())['058']
origin = Vector(data['location_m'])
centre = Vector(data['center_ray'])
tr, br, bl, tl = map(Vector, data['frame_rays'])
# The image centre ray differs from the optical axis on a shifted camera.
right = tl.cross(tr).cross(bl.cross(br)).normalized()
up = bl.cross(tl).cross(br.cross(tr)).normalized()
normal = right.cross(up).normalized()
if normal.dot(centre) < 0:
    normal.negate()
tr, br, bl, tl = [v / v.dot(normal) for v in (tr, br, bl, tl)]
assert ((tr + br + bl + tl).normalized() - centre).length < 0.0001
pier = landmarks['B']['Pile 1 | ashlar']
height = max((pier.matrix_world @ Vector(v)).z for v in pier.bound_box)
hits = 0
blocked = {y: [0, 0] for y in (-16.5, -16, -15.5)}
for row in range(90):
    for col in range(120):
        u, v = (col + 0.5) / 120, (row + 0.5) / 90
        ray = tl.lerp(tr, u).lerp(bl.lerp(br, u), v)
        if not first(origin, origin + 60 * ray).startswith('Grand-Rue • Boulangerie'):
            continue
        hits += 1
        for y, counts in blocked.items():
            depth = (y - origin.y) / ray.y
            cross = origin + ray * depth
            if cross.x < -21.1 and 0 < cross.z < height:
                counts[0] += 1
                counts[1] += depth >= data['clip_m'][0]
print('058 / bakery samples', hits, 'screen Y: [physical, past near clip]', blocked)
assert hits > blocked[-16][0] > 0
print('PASS / geometric checks only')
