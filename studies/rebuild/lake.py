"""Verify the lake floor and shoreline against the source retained in reserve."""
import bpy

BASE = 'Relief • pont et berges | '
BED = BASE + 'lit de rivière'
WATER = 'Bois • rive | lac'


def _shoreline(obj):
    assert obj.parent is None
    matrix = obj.matrix_basis
    points = []
    for v in obj.data.vertices:
        p = matrix @ v.co
        if 26 < p.x < 89 and 87 < p.y < 145:
            points.append(p)
    return points


def check():
    objects = bpy.context.scene.objects
    total = 0
    for obj in objects:
        if not obj.name.startswith(BASE):
            continue
        src = _shoreline(objects['Source · ' + obj.name])
        dst = _shoreline(obj)
        assert len(src) == len(dst), obj.name
        assert all((a-b).length < .00005 for a, b in zip(src, dst)), obj.name
        total += len(dst)
    assert total == 11873, total
    floor = _shoreline(objects[BED])
    water = _shoreline(objects[WATER])
    assert len(floor) == len(water) == 8
    assert max(v.z for v in floor) < min(v.z for v in water)
    for p in floor:
        assert min((p.xy-q.xy).length for q in water) < .018
    print('Lake floor below water, eight corners matched,', total, 'shoreline vertices in place')
