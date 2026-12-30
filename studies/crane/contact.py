"""Sample floor heights under the four black crane shoes in the v84 workshop."""
from pathlib import Path
import bpy
import hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parents[2]
with Path(bpy.data.filepath).open('rb') as f:
    if hashlib.file_digest(f, 'sha256').hexdigest() not in {
            (root / name).read_text().split()[0] for name in ('SHA256SUMS', 'v84.1.sha256', 'v84.2.sha256')}:
        raise ValueError('Use a verified v84, v84.1 or v84.2 asset')
scene = bpy.context.scene
crane = scene.objects['Halle • pont roulant | noirH']
floor = scene.objects['Halle • relief | ardoise']
cams = [next(o for o in scene.objects if o.type == 'CAMERA' and o.name.startswith(k)) for k in ('079 ', '169 ')]
def world(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]
coords = world(crane)
slabs = BVHTree.FromPolygons(world(floor), [p.vertices[:] for p in floor.data.polygons])
z_min = min(p.z for p in coords)
corners = {i for i, p in enumerate(coords) if abs(p.z - z_min) < 1e-5}
groups = []
while corners:
    foot = {corners.pop()}
    while True:
        more = {i for i in corners if any((coords[i]-coords[j]).length < 1.5 for j in foot)}
        if not more:
            break
        foot.update(more)
        corners.difference_update(more)
    groups.append([coords[i] for i in sorted(foot)])
if len(groups) != 4 or any(len(g) != 4 for g in groups):
    raise ValueError('Unexpected base topology')
for g in sorted(groups, key=lambda group: sum(p.x for p in group), reverse=True):
    centre = sum(g, Vector()) / len(g)
    samples = [centre] + [centre.lerp(p, .95) for p in g]
    gaps = []
    for p in samples:
        hit = slabs.ray_cast(p + Vector((0,0,.1)), Vector((0,0,-1)), .25)[0]
        if hit is None:
            raise ValueError('No floor found below sample')
        gaps.append(round(1000 * (p.z - hit.z), 3))
    print('SHOE', [round(v,5) for v in centre], 'gap (mm)', gaps)
    for cam in cams:
        uv = world_to_camera_view(scene, cam, centre)
        print('CENTRE',cam.name[:3],round(uv.x*800,1),round((1-uv.y)*600,1),'depth',round(uv.z,3),
              'in frame',0 <= uv.x <= 1 and 0 <= uv.y <= 1 and cam.data.clip_start < uv.z < cam.data.clip_end)
