"""Check which v84 bridge meshes the proposed forest corridor cannot reach."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
source = Path(bpy.data.filepath)
with source.open('rb') as f:
    digest = hashlib.file_digest(f, 'sha256').hexdigest()
expected = {(ROOT / name).read_text(encoding='ascii').split()[0]
            for name in ('SHA256SUMS', 'v84.1.sha256', 'v84.2.sha256')}
if digest not in expected:
    raise ValueError('This test is calibrated against the public v84, v84.1 and v84.2 files')

route = json.loads((ROOT / 'routes/forest.json').read_text(encoding='utf8'))
points = route['centreline_xy_m']
r = route['width_m'] / 2
minimum = [min(axis) - r for axis in zip(*points)]
print('CORRIDOR lower XY bounds', minimum)
for name in ['Pont • voûte | voiePont', 'Pont • escalier | schistePont',
             'Pont • deuxième arche | fonte']:
    ob = bpy.data.objects[name]
    box = [ob.matrix_world @ Vector(p) for p in ob.bound_box]
    bounds = [(min(axis), max(axis)) for axis in zip(*box)]
    print('BOUNDS', name, [(round(a, 4), round(b, 4)) for a, b in bounds])
    # Separation along one axis rules out intersection in plan. The converse
    # would require testing the actual surfaces, not just their bounding boxes.
    if not any(bounds[i][1] < minimum[i] for i in [0, 1]):
        raise ValueError('Bounds no longer prove separation. Review ' + name)
print('All three bounds lie outside the v84 path test.')
