"""Reproject factory canopy points between Blender cameras in v84.1 and v84.2."""
from pathlib import Path
import hashlib

import bpy
from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parents[2]
with Path(bpy.data.filepath).open('rb') as f:
    if hashlib.file_digest(f, 'sha256').hexdigest() not in {
            (root / name).read_text().split()[0] for name in ('v84.1.sha256', 'v84.2.sha256')}:
        raise ValueError('Use the published v84.1 or v84.2 asset')

scene = bpy.context.scene
assert scene.name.startswith('01 ')
cams = {o.name[:3]: o for o in scene.objects if o.type == 'CAMERA'}
graph = bpy.context.evaluated_depsgraph_get()
canopy = 'Manufacture • auvent | fonteV'
points = {
    'left base': (141 / 720, 437 / 540),
    'arch': (350 / 720, 75 / 540),
    'right joint': (503 / 720, 146 / 540),
    'right base': (497 / 720, 447 / 540),
}


def trace(key, x, y):
    """x and y are fractions of the unscaled frame from the top left."""
    c = cams[key]
    tr, br, bl, tl = c.data.view_frame(scene=scene)
    target = tl.lerp(tr, x).lerp(bl.lerp(br, x), y)
    eye = c.matrix_world.translation.copy()
    d = (c.matrix_world @ target - eye).normalized()
    for _ in range(24):
        ok, hit, normal, face, obj, matrix = scene.ray_cast(graph, eye, d, distance=c.data.clip_end)
        if not ok:
            break
        if obj.display_type != 'WIRE' and not obj.hide_render and obj.visible_camera:
            return obj.name, hit
        eye = hit + d * 0.004
    raise RuntimeError(f'No surface in {key} at {x}, {y}')


for label, (u, v) in points.items():
    material_group, target = trace('066', u, v)
    assert material_group == canopy
    for key in ('065', '066', '067'):
        x, y, depth = world_to_camera_view(scene, cams[key], target)
        assert 0 < x < 1 and 0 < y < 1 and depth > 0
        name, first = trace(key, x, 1-y)
        gap = (target - first).length
        print(f'{label:12} {key} {x*800:6.1f} {(1-y)*600:6.1f} {gap:.4f} m {name}')
        if label == 'left base' and key == '067':
            assert name == 'Passerelle • rive ouest | fonteV' and 12.20 < gap < 12.23
        else:
            assert name == canopy and gap < 0.002
