"""Inspect 065 and two temporary views in a rebuilt town, without saving it.

Run in Blender background mode. By default print the projection and the
first visible mesh. An optional new directory receives three 4:3 stills.
"""
from argparse import ArgumentParser
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from court import AFTER
from gallery_rays import first_hit

SAMPLES = {'saved': (517, 793), 'far': (403, 632), 'near': (421, 641)}
BOWL = 'Cour • Vasque | marbre'


def pose(camera, params):
    a, b = map(radians, (params['yaw'], params['pitch']))
    front = Vector((cos(a)*cos(b), sin(a)*cos(b), sin(b)))
    camera.location = params['eye']
    camera.rotation_euler = front.to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = params['lens']


def inspect(scene, camera, key):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    cup = scene.objects[BOWL]
    tree = BVHTree.FromObject(cup, deps)
    inverse = cup.evaluated_get(deps).matrix_world.inverted()
    start = camera.matrix_world.translation.copy()
    for side, (xy, predicted) in enumerate(zip(AFTER[2:4], SAMPLES[key])):
        point = Vector((*xy, 1.20))
        u, v, d = world_to_camera_view(scene, camera, point)
        pixel = (round(800*u), round(600*(1-v)))
        assert d>0 and 0<u<1 and 0<v<1 and abs(pixel[0]-predicted)<=1, (key, pixel)
        a, b = inverse @ start, inverse @ point
        hit = tree.ray_cast(a, (b-a).normalized(), (b-a).length)[0]
        crosses = hit is not None
        assert crosses == (key=='far' and side==1), (key, side, hit)
        ray = (point-start).normalized()
        name = first_hit(scene, deps, start+ray*camera.data.clip_start, ray)
        print(key, ('left','right')[side], pixel, 'cup mesh hit', crosses,
              'first scene surface', name or 'none', flush=True)


def render(scene, camera, path, samples, width):
    scene.camera = camera
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = width
    scene.render.resolution_y = width*3//4
    scene.render.resolution_percentage = 100
    scene.render.use_border = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.cycles.samples = samples
    scene.cycles.device = 'CPU'
    # Keep the proofs comparable on Blender builds without OpenImageDenoise.
    scene.cycles.use_denoising = False
    scene.cycles.adaptive_min_samples = min(samples, 32)
    scene.cycles.sample_clamp_direct = 3.5
    scene.cycles.sample_clamp_indirect = 1.45
    if 'FINISHED' not in bpy.ops.render.render(scene=scene.name):
        raise RuntimeError('Render interrupted')
    bpy.data.images['Render Result'].save_render(str(path), scene=scene)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='render to a new directory')
    parser.add_argument('--samples', type=int, default=24)
    parser.add_argument('--width', type=int, default=800)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scene = bpy.context.scene
    if not bpy.app.background or not scene.name.startswith('01 ') or not scene.get('garden_grille'):
        parser.error('Open the CXI or CXII town in scene 01 in background mode')
    if not 1<=args.samples<=512:
        parser.error('Use 1 to 512 samples')
    if not 320<=args.width<=4096 or args.width%4:
        parser.error('Use a width divisible by four in 320 to 4096')
    if args.output and (args.output.exists() or args.output.is_symlink()):
        parser.error('Choose an unused output directory')
    data = json.loads((HERE/'court-views.json').read_text(encoding='utf8'))
    fixed, = (o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('065 ·'))
    assert abs(fixed.data.shift_x-.230125)<.00001 and abs(fixed.data.shift_y-.059647)<.00001
    assert (fixed.location-Vector(data['saved']['eye'])).length<.001
    assert not fixed.parent and not fixed.constraints and not fixed.animation_data
    previous = scene.camera
    trial = fixed.copy()
    trial.data = fixed.data.copy()
    trial.name = 'Temporary factory view'
    trial.rotation_mode = 'XYZ'
    scene.collection.objects.link(trial)
    try:
        for key in SAMPLES:
            if key!='saved':
                pose(trial, data[key])
            inspect(scene, fixed if key=='saved' else trial, key)
        if args.output:
            args.output.mkdir()
            for key in SAMPLES:
                camera = fixed if key=='saved' else trial
                if camera==trial:
                    pose(trial, data[key])
                render(scene, camera, args.output/(key+'.png'), args.samples, args.width)
    finally:
        scene.camera = previous
        lens = trial.data
        bpy.data.objects.remove(trial, do_unlink=True)
        bpy.data.cameras.remove(lens)


if __name__=='__main__':
    main()
