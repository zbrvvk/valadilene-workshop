"""Check the town plan's marker positions against selected surfaces.

blender -b --disable-autoexec rebuilt.blend --python-exit-code 1 -P check_plan.py

A marker may refer to a threshold beneath a roof or to a buried room.
Cast against the named structures individually, including both the covered
bridge roof and deck. The check does not establish historical distances.
"""
from math import dist
from pathlib import Path
import sys

import bpy
from mathutils import Vector


TARGETS = {
    'Notary': ('Étude • maçonnerie | chamois',),
    'Bakery': ('Retour • Boulangerie | 0',),
    'Hotel': ('Hôtel • seuil',),
    'Street bridge': ('Pont • voûte | voiePont',),
    'Climb': ('Beffroi • lacets | Paves',),
    'Church': ('Clair-voie | TerreCuite',),
    'Crypt': ('Couverture de la crypte', 'Crypte • rotonde | solH'),
    'Voralberg gate': ('Петли и нижняя направляющая',),
    'Fountain': ('Cour • Vigie | statue',),
    'Covered bridge': ('Passerelle • rive ouest | fonteV', 'Passerelle • rive ouest | joint'),
    'Factory': ('Manufacture • façade de la rivière | fonteV',),
    'Sacristy': ('Sacristy · slate 1', 'Sacristie • tapis | fil'),
    'Manor': ('Manoir • horloge | tole',),
    'Station': ('Parvis • porches | slateS',),
}


def check(town, plan):
    from plan import LANDMARKS, project

    assert len(LANDMARKS) == len(TARGETS) == 14
    assert {row[0] for row in LANDMARKS} == TARGETS.keys()
    assert (plan.render.resolution_x, plan.render.resolution_y) == (2600, 2880)
    camera = plan.camera
    assert not camera.parent and camera.data.type == 'ORTHO'
    view = camera.matrix_basis.inverted()
    corners = camera.data.view_frame(scene=plan)
    left, right = min(p.x for p in corners), max(p.x for p in corners)
    bottom, top = min(p.y for p in corners), max(p.y for p in corners)
    deps = bpy.context.evaluated_depsgraph_get()
    count = 0
    for label, x, y, *_ in LANDMARKS:
        marker = project(x, y)
        assert 0 <= marker[0] < 1160 and 0 <= marker[1] < 855, (label, marker)
        previous = camera.matrix_basis.translation.z
        origin = Vector((x, y, previous))
        for name in TARGETS[label]:
            obj = town.objects[name]
            assert plan.objects.get(name) == obj and not obj.hide_render, name
            active = obj.evaluated_get(deps)
            inverse = active.matrix_world.inverted()
            ray = inverse.to_3x3() @ Vector((0, 0, -1))
            hit, point, _, _ = active.ray_cast(inverse @ origin, ray.normalized())
            assert hit, (label, name, x, y)
            world = active.matrix_world @ point
            assert world.z < previous, (label, name, world.z)
            previous = world.z
            # Compare the diagram with the actual frame of camera 05.
            # One SVG unit spans two pixels of the uncropped render.
            px, py, pz = view @ world
            assert camera.data.clip_start < -pz < camera.data.clip_end, label
            uv = (1300*(px-left)/(right-left)-116, 1440*(top-py)/(top-bottom)-565)
            assert dist(marker, uv) < .01, (label, marker, uv)
            count += 1
    print('Town plan:', len(TARGETS), 'markers,', count, 'surface and projection checks')


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    scenes = {s.name[:2]: s for s in bpy.data.scenes}
    bpy.context.window.scene = scenes['01']
    check(scenes['01'], scenes['05'])
