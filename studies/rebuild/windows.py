"""Compare the wing and hall windows in the street and courtyard views.

Blender 4.3.2, scene 01, 800 x 600 pixels. Source coordinates are manual
estimates of the centres of the upper glazing, measured from top left.
A projected point can lie behind masonry. This reports the image-plane
error even if the glass is occluded. It is not an acceptance threshold.
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

GLASS = (('Manufacture • tour des eaux | verreV', 0),
         ('Manufacture • façade de la rivière | verreV', 32))
SAMPLES = (('067', '00:32:15', (129, 195), (416, 201)),
           ('173', '01:26:45', (607, 188), (727, 208)))


def report():
    scene, = [s for s in bpy.data.scenes if s.name.startswith('01 ')]
    assert scene.render.resolution_x*3 == scene.render.resolution_y*4
    points = []
    for name, index in GLASS:
        obj = scene.objects[name]
        assert not obj.parent
        centre = sum((obj.data.vertices[j].co for j in range(index,index+8)), Vector())/8
        points.append(obj.matrix_basis @ centre)
    for number, time, wing, hall in SAMPLES:
        camera, = [obj for obj in scene.objects
                   if obj.type == 'CAMERA' and obj.name.startswith(number+' ')]
        projected = []
        for pt in points:
            u,v,depth = world_to_camera_view(scene,camera,pt)
            assert depth>0
            projected.append((round(800*u,1), round(600*(1-v),1)))
        span = projected[1][0]-projected[0][0]
        print(number, time, projected, 'gap in pixels', round(span,1),
              'PC estimate', hall[0]-wing[0])


if __name__ == '__main__':
    report()
