"""Build CIV from the CIII bridge trial in a fresh Blender session."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bank_cover


def main(path):
    if not bpy.app.background or path.suffix != '.blend' or path.exists() or path.is_symlink():
        raise ValueError('Use background mode and a new .blend output file')
    town = bpy.context.scene
    if not town.name.startswith('01 ') or not town.get('street_layout','').startswith('CIII ·'):
        raise ValueError('Open CIII in scene 01')
    reserve = bpy.data.collections['Reserve · Earlier street']
    assert reserve.hide_render and reserve.hide_viewport
    bank_cover.build(reserve)
    town['bank_cover'] = 'CIV · Upstream rock contact'
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CIV')


if __name__ == '__main__':
    target, = sys.argv[sys.argv.index('--')+1:]
    main(Path(target).absolute())
