"""Build a checked copy of Grand-Rue from the downloaded v84.2 Blender file."""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RELEASE = '9ca6a63470ebd10ca4c5c17e9c79eb076c5aeb95123f84139102f3bf675ac9df'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='original Valadilene-v84.2.blend')
    parser.add_argument('output', type=Path, help='new .blend path, must not exist')
    parser.add_argument('--blender', default='blender', help='path to Blender 4.3.2')
    parser.add_argument('--variant', choices=['CII', 'CIII', 'CIV', 'CV', 'CVI', 'CVII', 'CVIII'], default='CII',
                        help='CII street, CIII lower arch, CIV bank cover, CV climb, CVI roadside finish, CVII estate walks or CVIII estate plan')
    parser.add_argument('--rebuilt', action='store_true',
                        help='accept a trusted local rebuild after geometry verification')
    args = parser.parse_args()
    blender = shutil.which(args.blender)
    if blender is None:
        parser.error('Cannot find Blender. Specify its path with --blender.')
    dest = args.output.absolute()
    if dest.suffix != '.blend' or not dest.parent.is_dir() or dest.exists() or dest.is_symlink():
        parser.error('Choose a new .blend in an existing directory.')
    if not args.source.is_file():
        parser.error('The input file is missing.')
    src = args.source.resolve()
    if not args.rebuilt:
        with src.open('rb') as handle:
            if file_digest(handle, 'sha256').hexdigest() != RELEASE:
                parser.error('The input does not match the v84.2 release checksum.')
    version = subprocess.check_output([blender, '--version'], text=True).splitlines()[0]
    if version.strip() != 'Blender 4.3.2':
        parser.error('Use Blender 4.3.2. Found ' + version)

    def run(file, scripts, *paths):
        command = [blender, '-b', '--disable-autoexec', str(file), '--python-exit-code', '1']
        for script in scripts:
            command.extend(['-P', str(HERE / (script+'.py'))])
        subprocess.run([*command, '--', *map(str, paths)], check=True)

    with TemporaryDirectory(dir=dest.parent, prefix='.town-') as work:
        staging = Path(work)
        model = staging / 'town.blend'
        before, after, manifest = [staging / s for s in ('before.json', 'after.json', 'groups.json')]
        run(src, ['probe'], before)
        run(src, ['assemble'], model, manifest)
        run(model, ['check_bank', 'check_layout', 'check_walk', 'probe'], after)
        subprocess.run([sys.executable, str(HERE / 'compare.py'), str(before),
                        str(after), str(manifest), '-17.4'], check=True)
        if args.variant != 'CII':
            arch = staging / 'CIII.blend'
            run(model, ['bridge_trial'], arch)
            model = arch
            if args.variant in ('CIV', 'CV', 'CVI', 'CVII', 'CVIII'):
                bank = staging / 'CIV.blend'
                run(arch, ['cover_trial'], bank)
                model = bank
            if args.variant in ('CV', 'CVI', 'CVII', 'CVIII'):
                climb = staging / 'CV.blend'
                run(model, ['climb_trial'], climb)
                model = climb
            if args.variant in ('CVI', 'CVII', 'CVIII'):
                finish = staging / 'CVI.blend'
                run(model, ['flanks'], finish)
                model = finish
            if args.variant in ('CVII', 'CVIII'):
                estate = staging / 'CVII.blend'
                run(model, ['estate'], estate)
                model = estate
            if args.variant == 'CVIII':
                finished = staging / 'CVIII.blend'
                run(model, ['estate_finish'], finished)
                model = finished
            run(model, ['check_bank', 'check_layout', 'check_walk', 'check_plan', 'check_street'])
        # Even if another process created the destination during the build,
        # exclusive creation prevents replacing it.
        with model.open('rb') as source, dest.open('xb') as copy:
            try:
                shutil.copyfileobj(source, copy, 8 * 1024 * 1024)
            except BaseException:
                copy.close()
                dest.unlink(missing_ok=True)
                raise
        print('Checked and saved', dest)


if __name__ == '__main__':
    main()

