"""Ground the trees along the relocated chapel, forest and eastern ridge.

Run after bank.build(). All distances are in metres. Use check() separately
on the reopened model. The terrain rays only test the named surfaces.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FIRS = (142, 159, 249, 363, 391, 426, 438, 443)
SHARED = 'Relief • lisières | branches'
SOIL = ['Sol'] + [f'Sol.{i:03}' for i in range(1, 17)] + [
    'Canal • assise de prairie', 'Canal • assise de prairie.001',
    'Relief • versants et gorge']
EMBED = .040


def _bed(names):
    vertices, faces = [], []
    for name in names:
        obj = bpy.context.scene.objects[name]
        assert not obj.modifiers and not obj.parent
        offset = len(vertices)
        world = obj.matrix_basis
        vertices.extend(world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(offset+i for i in f.vertices) for f in obj.data.polygons)
    tree = BVHTree.FromPolygons(vertices, faces)

    def height(point):
        x, y = point[:2]
        hit = tree.ray_cast((x, y, 50), (0, 0, -1), 70)[0]
        if hit is None:
            raise ValueError(f'No soil below ({x:.3f}, {y:.3f})')
        return hit.z
    return height


def _feet(obj):
    # The horizon mesh starts with four-sided stems and ends in a different
    # species with separate limbs. Reject changes to the source topology.
    mesh = obj.data
    world = obj.matrix_basis
    assert not obj.modifiers and not obj.parent
    assert len(mesh.vertices) == len(mesh.polygons) and len(mesh.vertices) in (6696, 6606)
    for start in range(0, 724*8, 8):
        ring = [world @ mesh.vertices[start+i].co for i in range(4)]
        centre = sum(ring, Vector()) / 4
        if not (centre.x > 63 and -60 < centre.y < 135):
            continue
        assert max(abs(p.z-centre.z) for p in ring) < 1e-4
        ids = {i for j in range(start, start+8) for i in mesh.polygons[j].vertices}
        assert ids == set(range(start, start+8))
        assert min((world @ mesh.vertices[j].co).z for j in range(start+4, start+8)) > centre.z + 5
        yield start, [*ring, centre, *(a.lerp(b, .5) for a, b in zip(ring, ring[1:]+ring[:1]))]


def _run(edit):
    objs = bpy.context.scene.objects
    soil = _bed(SOIL)
    changed = set()
    fir_gaps = []
    for n in FIRS:
        obj = objs[f'Sapins • vallée.{n:03}']
        world = obj.matrix_basis
        pts = [world @ v.co for v in obj.data.vertices]
        bottom = min(v.z for v in pts)
        ring = [v for v in pts if v.z-bottom < .001]
        gap = max(v.z - soil(v) for v in ring)
        fir_gaps.append(gap)
        if edit:
            # Keep the trunk and all foliage on their common transform.
            assert 0 < gap < .61 and not obj.parent
            obj.location.z -= gap + EMBED
            changed.add(obj.name)
        else:
            assert abs(gap+EMBED) < 1e-4, (obj.name, gap)
    obj = objs[SHARED]
    if edit and obj.data.users > 1:
        obj.data = obj.data.copy()
    local = obj.matrix_basis.inverted()
    count = 0
    gaps = []
    for start, pts in _feet(obj):
        count += 1
        gap = max(v.z - soil(v) for v in pts)
        gaps.append(gap)
        if edit and gap > .001:
            # The crowns are separate meshes. Lower just the exposed root
            # ring, keeping the top ring and all needles stationary.
            assert gap < 2.75
            for i, p in enumerate(pts[:4]):
                obj.data.vertices[start+i].co = local @ (p - Vector((0, 0, gap+EMBED)))
            changed.add(SHARED)
    assert count == 107
    if edit:
        assert sum(gap > .001 for gap in gaps) == 44
        obj.data.update()
    else:
        assert max(gaps) <= .001
    print('Tree contact:', len(fir_gaps), 'individual,', count, 'ridge. Maximum gaps (m):',
          round(max(fir_gaps), 5), round(max(gaps), 5))
    return changed


def check():
    _run(False)


def build():
    changed = _run(True)
    bpy.context.view_layer.update()
    check()
    return changed
