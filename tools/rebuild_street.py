"""Build the street and town plan edition from a verified v84.1 download."""
from pathlib import Path
import hashlib
import runpy
import sys
import bpy

SOURCE = 'e6a521d279bc2017828610104b661546eede67d4e36686b3f73e025181ddbca7'
GEOMETRY = '2df589ea9a448a7c4c97fc1897be167e3ba6ad7b3ec2ab7d58a15c5669a1c73b'
OUT = Path('Valadilene-v84.2.blend')
CHECK = Path('v84.2-geometry.txt')


def load(name):
    return runpy.run_path(str(Path(__file__).with_name(name)))


def validate(town):
    assert town.name.startswith('01 ') and len(town.objects) == 5293
    assert len(bpy.data.meshes) == 3775 and len(bpy.data.cameras) == 62
    assert not any((bpy.data.texts, bpy.data.sounds, bpy.data.movieclips, bpy.data.libraries))
    assert not any(c.background_images for c in bpy.data.cameras)
    assert not any(bpy.utils.blend_paths(absolute=False))
    disabled, = (c for c in bpy.data.collections if c.name.startswith('99 '))
    assert disabled.hide_render and disabled.hide_viewport
    sky, = (s for s in bpy.data.scenes if s.name.startswith('04 '))
    backdrop = bpy.data.collections['11 · Хребет за колокольней · 179'].all_objects[0]
    assert sky.camera.name.startswith('179 ') and town.camera.name.startswith('067 ')
    assert backdrop.name not in town.view_layers[0].objects
    assert backdrop.name in sky.view_layers[0].objects
    check_plan['check'](town)
    digest = fingerprint()
    assert CHECK.read_text().strip() == digest
    print('VALIDATED', digest)


if __name__ == '__main__':
    town = bpy.context.scene
    assert town.name.startswith('01 ') and bpy.app.version == (4, 3, 2)
    mode, = sys.argv[sys.argv.index('--') + 1:]
    fingerprint = load('geometry_digest.py')['fingerprint']
    check_plan = load('city_views.py')
    if mode == 'build':
        with open(bpy.data.filepath, 'rb') as src:
            assert hashlib.file_digest(src, 'sha256').hexdigest() == SOURCE
        for path in (OUT, CHECK):
            assert not path.exists() and not path.is_symlink()
        assert fingerprint() == GEOMETRY
        studies = [next(s for s in bpy.data.scenes if s.name.startswith(k)) for k in ('02 ', '03 ')]
        changes = [next(o.data for o in s.objects if o.name.startswith(k)) for s,k in
                   zip(studies, ('145.06 ', '146.04 '))]
        changes.append(town.objects['Parvis • allées | roadS'].data)
        unchanged = fingerprint(exclude=changes)
        load('seat.py')['repair']()
        surfaces = load('streets.py')
        for s in studies:
            surfaces['finish_street'](s)
            s.render.filepath = '//renders/'
            s.render.resolution_x = 1440
            s.render.resolution_y = 1080
            s.render.resolution_percentage = 100
            s.cycles.samples = 48
            s.cycles.use_denoising = True
        bpy.context.window.scene = town
        bpy.context.view_layer.update()
        load('paving.py')['seat_paths']()
        canal = load('canal.py')
        canal['canal']()
        canal['station']()
        check_plan['create'](town)
        extra = [plate[1] for plate in check_plan['PLATES']]
        after = fingerprint(exclude=changes, skip_objects=extra)
        print('CONTROL', unchanged, after)
        assert unchanged == after
        CHECK.write_text(fingerprint() + '\n')
        validate(town)
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()), compress=True, copy=True)
    elif mode == 'check':
        validate(town)
    else:
        raise ValueError('Choose build or check')
