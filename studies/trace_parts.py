"""Sample visible surfaces in five documented views of v84.2.
Run against the downloaded model with --disable-autoexec. No files are modified.
"""
import bpy
import hashlib
from collections import Counter
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
with Path(bpy.data.filepath).open('rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == (ROOT/'v84.2.sha256').read_text().split()[0]
scene = bpy.context.scene
assert scene.name.startswith('01 ')
graph = bpy.context.evaluated_depsgraph_get()
cams = {o.name[:3]: o for o in scene.objects if o.type == 'CAMERA'}
train = ('XLIV · Ступени', 'LXIX · Ступени под аркой')
bridge = ('Pont • voûte | voiePont', 'Pont • escalier | schistePont', 'Pont • deuxième arche | fonte')


def sample(camera):
    corners = camera.data.view_frame(scene=scene)
    left, bottom, plane = [min(row) for row in zip(*corners)]
    right, top, _ = [max(row) for row in zip(*corners)]
    counts = Counter()
    for y in range(7, 600, 14):
        for x in range(7, 800, 14):
            target = Vector((left + (right-left)*x/800, top - (top-bottom)*y/600, plane))
            eye = camera.matrix_world.translation.copy()
            ray = (camera.matrix_world @ target - eye).normalized()
            for _ in range(8):
                ok, pos, _, _, obj, _ = scene.ray_cast(graph, eye, ray, distance=camera.data.clip_end)
                if not ok:
                    break
                if obj.display_type == 'WIRE' or not obj.visible_camera or obj.hide_render:
                    eye = pos + ray*0.003
                    continue
                counts[obj.name] += 1
                break
    return counts


for key, expected in [('101', (109,43,10)), ('102', (476,0,0)),
                      ('155', (30,0)), ('176', (11,0)), ('187', (0,93))]:
    counts = sample(cams[key])
    parts = train if len(expected)==2 else bridge
    result = tuple(counts[p] for p in parts)
    print('HITS', key, result, flush=True)
    if result != expected:
        raise ValueError('Check the model and camera before interpreting the samples')
