"""Give the fitted sacristy the light of its sconces and pendant.

The coloured fanlights and the emissive lamp meshes came with the room.
Use warm sources just outside the glass to avoid trapping their light
inside the brass. Add a soft bounce under the plaster ceiling. Wattages
are estimates for inspection, not a measurement of the PC backgrounds.
"""
import bpy
from mathutils import Vector

KEY = 'Vestry light · '
# Each source refers to a point on an existing lamp in the moved room.
SOURCES = (
    ('entry', 'portes', (108.571,-13.447,2.982), (0,.15,-.08), 30, .17),
    ('dresser', 'portes', (107.604,-8.955,2.783), (0,-.17,-.07), 24, .16),
    ('niche', 'portes', (108.446,-13.482,2.354), (0,.11,.02), 4, .055),
    ('altar L', 'mobilier', (109.461,-9.165,2.187), (0,-.023,.025), 2, .042),
    ('altar R', 'mobilier', (109.968,-9.165,2.187), (0,-.023,.025), 2, .042),
    ('pendant', 'mobilier', (109.278,-11.194,2.952), (0,0,-.17), 70, .26),
)


def build(town):
    lights = bpy.data.collections.new(KEY+'fixtures')
    town.collection.children.link(lights)

    def lamp(name, mode, position, power, colour):
        data = bpy.data.lights.new(KEY+name,mode)
        data.energy = power
        data.color = colour
        obj = bpy.data.objects.new(KEY+name,data)
        obj.location = position
        lights.objects.link(obj)
        return data

    for title, _, centre, delta, power, radius in SOURCES:
        data = lamp(title, 'POINT', Vector(centre)+Vector(delta), power,
                    (1.,.72,.46) if power>5 else (1.,.47,.21))
        data.shadow_soft_size = radius
    ceiling = lamp('ceiling','AREA',(108.88,-11.11,3.86),155,(1.,.93,.84))
    ceiling.shape = 'DISK'
    ceiling.size = 3.35
    bpy.context.view_layer.update()
    check()


def check():
    scene = bpy.context.scene
    for title, part, centre, delta, power, radius in SOURCES:
        light = scene.objects[KEY+title]
        assert light.visible_get() and not light.hide_render
        assert light.data.energy == power
        expected = Vector(centre)+Vector(delta)
        assert (light.matrix_basis.translation-expected).length < .00002
        bulb = scene.objects['Sacristie • '+part+' | lueur']
        p = [bulb.matrix_basis @ v.co for v in bulb.data.vertices]
        assert min((v-Vector(centre)).length for v in p)<.20
    ceiling = scene.objects[KEY+'ceiling']
    assert ceiling.location.z < 4.032 and ceiling.data.type == 'AREA'
    print('Sacristy: six sources registered to the lamps and one ceiling bounce')
