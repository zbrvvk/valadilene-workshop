"""Render matching inspection views of the mill without saving a Blender file."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view
from landing_rail import VIEWS as STAIRS
from cage_seats import VIEWS as CAGE
from gallery_crossing import VIEWS as RAILS


def key(label):
    return label.lower().replace(' ', '-')


DETAILS = {key(view[0]): view for view in STAIRS + CAGE + RAILS}
NUMBERED = ('079', '169')


def camera(scene, name):
    if name in NUMBERED:
        cam, = (o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(name+' ·'))
    else:
        view = DETAILS[name]
        label = 'Street · '+view[0]
        if label not in scene.objects:
            street_view(view)
        cam = scene.objects[label]
    return cam


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new directory for PNG files')
    parser.add_argument('views', nargs='+', choices=NUMBERED+tuple(DETAILS))
    parser.add_argument('--samples', type=int, default=32)
    parser.add_argument('--width', type=int, default=640)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background:
        parser.error('Use Blender in background mode')
    if len(set(args.views))!=len(args.views):
        parser.error('Choose each view only once')
    slots = {'01' if v in NUMBERED else '08' for v in args.views}
    if len(slots)>1:
        parser.error('Render the numbered views separately from the detail cameras')
    if args.width<64 or args.width%4 or args.samples<1:
        parser.error('Use a width divisible by 4 (at least 64) and at least one sample')
    slot = slots.pop()
    scene, = (s for s in bpy.data.scenes if s.name.startswith(slot+' '))
    cameras = [(v,camera(scene,v)) for v in args.views]
    out = args.output.absolute()
    out.mkdir()
    # Conserve memory in a disposable background session. The source file
    # stays untouched, including any borrowed cameras in older versions.
    bpy.context.window.scene = scene
    for other in list(bpy.data.scenes):
        if other!=scene:
            bpy.data.scenes.remove(other)
    bpy.data.orphans_purge(do_recursive=True)
    scene.render.engine = 'CYCLES'
    scene.view_settings.exposure += 1.5
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.width*3//4
    scene.render.use_border = False
    scene.cycles.use_denoising = False
    scene.cycles.sample_clamp_direct = 3.5
    scene.cycles.sample_clamp_indirect = 1.45
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .017
    scene.cycles.adaptive_min_samples = min(args.samples,32)
    scene.cycles.samples = args.samples
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    with tempfile.TemporaryDirectory(dir=out) as temp:
        for name,cam in cameras:
            scene.camera = cam
            path = Path(temp)/(name+'.png')
            scene.render.filepath = str(path)
            print('Rendering',cam.name,flush=True)
            if 'FINISHED' not in bpy.ops.render.render(write_still=True):
                raise RuntimeError('Render failed for '+name)
            with path.open('rb') as src, (out/path.name).open('xb') as dst:
                shutil.copyfileobj(src,dst)


if __name__=='__main__':
    main()
