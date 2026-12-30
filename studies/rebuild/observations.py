"""Additional inspection cameras. None are part of the numbered reference set."""
import bpy
from mathutils import Vector

LOOKS = (
    ('Along Grand-Rue', (-26.9,-8.3,1.72), (1,-8.3,3.15), 24),
    ('Bakery from opposite pavement', (-29.91,-12.78,1.7), (-30,-.25,4.65), 21),
    ('Approach to the bridge', (-17,-8,1.84), (13,-10.1,2.85), 30),
    ('From the lamp at the gate', (-14.6,-14.2,1.68), (-6.1,5.8,3.19), 31),
    ('From the hotel', (-6,-2.9,1.67), (-14,-16.4,1.76), 36),
    ('Hotel and gate', (-25.1,-7.4,1.81), (5,-9.2,3.66), 17.0),
    ('Between the bridge and the climb', (24.6,-8.19,1.8), (55,-9,3.8), 34),
    ('Back towards the gate', (-14,-37.68,1.72), (-14,-16.4,1.83), 32),
    ('Factory path from the fountain', (-11.84,-40.4,1.68), (7,-38.25,2.49), 26),
    ('The projecting gable', (-14.44,-15.12,1.64), (-3.8,3.96,3.42), 35),
    ('Sacristy steps', (111.51,-20.26,2.55), (107.44,-15.68,1.39), 18.5),
    ('Sacristy doors', (107.26,-10.07,2.43), (108.25,-13.33,2.05), 20.),
    ('Open gate', (-13.55,-11.74,1.62), (-14.,-16.4,1.32), 35.),
    ('From the threshold', (-13.67,-15.15,1.63), (-14.,-33.5,.85), 22.),
    ('Sacristy altar', (110.58,-13.03,2.53), (108.83,-9.36,1.99), 22.),
    ('Two crossings', (12.676,-6.726,2.559), (18.054,-41.,.773), 48.90625),
)


def build(town):
    scene=town.copy()
    scene.name='08 · Grand-Rue · street level'
    scene['purpose']='Inspect the geometry at eye level. These are new model views.'
    for i,(name,eye,target,lens) in enumerate(LOOKS):
        key='Street · '+name
        data=bpy.data.cameras.new(key)
        data.lens=lens
        data.clip_start=.025
        data.clip_end=440
        data.sensor_width=36
        data.passepartout_alpha=.93
        camera=bpy.data.objects.new(key,data)
        scene.collection.objects.link(camera)
        camera.location=eye
        camera.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        if name == 'Open gate':
            scene.camera=camera
    return scene
