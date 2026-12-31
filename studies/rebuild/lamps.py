"""Register both pairs of streetlights on the kerbs of the church climb.

Positions target the rebuilt town. The four lamps use nine source meshes.
The metal, glass and trim of each unit share a translation.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


RIGHT = ['Beffroi • lacets | ' + m for m in ('Fonte', 'Fers', 'VerreD')]
LEFT = '179 · Левый фонарь · '
KERB = 'Beffroi • lacets | Dalle'
TARGETS = ((-18.50, 49.770, 51.844), (-25.90, 49.096, 51.350))
MIN_DEPTH = .002


def _check_or_fit(edit):
    from approach import FLAG, TURN
    from mathutils import Matrix
    local = TURN.inverted() if bpy.context.scene.get(FLAG) else Matrix.Identity(4)
    objs = bpy.context.scene.objects
    deps = bpy.context.evaluated_depsgraph_get()
    kerb = objs[KERB].evaluated_get(deps)
    kerbs = BVHTree.FromPolygons([local @ kerb.matrix_world @ v.co for v in kerb.data.vertices],
                                  [tuple(f.vertices) for f in kerb.data.polygons])

    def top(p):
        hit = kerbs.ray_cast((p.x, p.y, 5), (0, 0, -1), 6)[0]
        if hit is None:
            raise ValueError(f'No kerb below {p!s}')
        return hit.z

    changed, depths = set(), []
    targets = TARGETS
    if bpy.context.scene.get('climb_study'):
        from climb_study import SEATS
        targets = SEATS
    for i, (y, left, right) in enumerate(targets):
        for x, names in ((left, [f'{LEFT}{j}_{i}' for j in range(944, 947)]),
                         (right, RIGHT)):
            iron = objs[names[0]]
            pts = [local @ iron.matrix_basis @ v.co for v in iron.data.vertices]
            z = min(p.z for p in pts if abs(p.y-y) < .15)
            rim = [p for p in pts if abs(p.y-y) < .15 and abs(p.z-z) < .0001]
            assert len(rim) == 24
            centre = sum(rim, Vector()) / len(rim)
            move = Vector((x-centre.x, 0, 0))
            if not edit:
                assert move.length < .0001
                move.zero()
            # Two concentric twelve-sided base rings and their edge midpoints.
            samples = [centre, *rim]
            for ring in (rim[:12], rim[12:]):
                samples.extend(a.lerp(b, .5) for a, b in zip(ring, ring[1:] + ring[:1]))
            dz = [top(p + move)-p.z for p in samples]
            if edit:
                move.z = min(dz) - MIN_DEPTH
                assert move.length < .31
                for j, name in enumerate(names):
                    obj = objs[name]
                    if obj.data.users > 1:
                        obj.data = obj.data.copy()
                    assert not obj.parent and not obj.modifiers
                    m = local @ obj.matrix_basis
                    delta = m.to_3x3().inverted() @ move
                    selected = [abs((m @ v.co).y-y) < .15 for v in obj.data.vertices]
                    assert sum(selected) == (208, 56, 20)[j]
                    assert all(len({selected[k] for k in face.vertices}) == 1
                               for face in obj.data.polygons)
                    for v, keep in zip(obj.data.vertices, selected):
                        if keep:
                            v.co += delta
                    obj.data.update()
                    changed.add(name)
            depths.extend(d-min(dz)+MIN_DEPTH if edit else d for d in dz)
    assert len(depths) == 196
    assert abs(min(depths)-MIN_DEPTH) < .0001 and max(depths) < .026
    if not edit:
        print('Climb: 4 lamp feet, 196 kerb contacts, embedment (mm):',
              round(min(depths)*1000, 2), round(max(depths)*1000, 2))
    return changed


def check():
    _check_or_fit(False)


def build():
    bpy.context.view_layer.update()
    changed = _check_or_fit(True)
    bpy.context.view_layer.update()
    check()
    return changed
