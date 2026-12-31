"""Apply the lower street bridge to a disposable session opened on CII.

blender -b --disable-autoexec CII.blend --python-exit-code 1 -P studies/rebuild/bridge_trial.py -- CIII.blend
Use a fresh output path. Check the saved file separately as documented.
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bridge_grade
import bridge_stone
import observations


def main(dest):
    if not bpy.app.background or dest.suffix != '.blend' or dest.exists() or dest.is_symlink():
        raise ValueError('Use background mode with a new .blend output path')
    town = bpy.context.scene
    if not town.name.startswith('01 ') or not town.get('street_layout','').startswith('CII ·'):
        raise ValueError('Open the CII town in scene 01')
    reserve = bpy.data.collections['Reserve · Earlier street']
    assert reserve.hide_render and reserve.hide_viewport
    bridge_grade.build(reserve)
    bridge_stone.build(reserve)
    name,eye,target,lens = bridge_grade.LOOK
    assert name == observations.LOOKS[-1][0]
    camera = bpy.data.objects['Street · '+name]
    camera.location = eye
    camera.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    camera.data.lens = lens
    bpy.context.view_layer.update()
    town['street_layout'] = 'CIII · Street bridge with 0.88 m rise. Trial layout.'
    bridge_grade.check()
    bridge_grade.silhouettes()
    import crossings,quayside,wheel,through
    crossings.check()
    quayside.check()
    wheel.check()
    through.check()
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True):
        raise RuntimeError('Could not save trial')


if __name__ == '__main__':
    path, = sys.argv[sys.argv.index('--')+1:]
    main(Path(path).absolute())
