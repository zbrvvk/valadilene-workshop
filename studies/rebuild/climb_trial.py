"""Apply the hillside study to CIV in a fresh background Blender session."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import climb_study


def main(path):
    if not bpy.app.background or path.suffix != '.blend' or path.exists() or path.is_symlink():
        raise ValueError('Use background mode and a new .blend output file')
    town = bpy.context.scene
    if not town.name.startswith('01 ') or not town.get('bank_cover','').startswith('CIV ·'):
        raise ValueError('Open CIV in scene 01')
    climb_study.apply()
    climb_study.check()
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CV')


if __name__ == '__main__':
    target, = sys.argv[sys.argv.index('--')+1:]
    main(Path(target).absolute())
