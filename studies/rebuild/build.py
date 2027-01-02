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


# Each of these scripts consumes one completed predecessor, never the source.
STAGES = (
    ('CIII', 'bridge_trial'),
    ('CIV', 'cover_trial'),
    ('CV', 'climb_trial'),
    ('CVI', 'flanks'),
    ('CVII', 'estate'),
    ('CVIII', 'estate_finish'),
    ('CIX', 'orchard'),
    ('CX', 'station_name'),
    ('CXI', 'bower'),
    ('CXII', 'basin_profile'),
    ('CXIII', 'mill_perspective'),
    ('CXIV', 'dormer'),
    ('CXV', 'copper'),
    ('CXVI', 'hood'),
    ('CXVII', 'portico'),
    ('CXVIII', 'threshold'),
    ('CXIX', 'footboard'),
    ('CXX', 'platform_edge'),
    ('CXXI', 'landing_rail'),
    ('CXXIV', 'street_scale'),
    ('CXXV', 'far_bank'),
    ('CXXVI', 'roof_profile'),
    ('CXXVII', 'hotel_bend'),
    ('CXXVIII', 'scree'),
)
VARIANTS = ('CII', *(name for name, _ in STAGES))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='original Valadilene-v84.2.blend')
    parser.add_argument('output', type=Path, help='new .blend path, must not exist')
    parser.add_argument('--blender', default='blender', help='path to Blender 4.3.2')
    parser.add_argument('--variant', choices=VARIANTS, default='CII',
                        help='CII street, CIII lower arch, CIV bank cover, CV climb, CVI roadside finish, CVII estate walks, CVIII estate plan, CIX rear garden, CX station entrance, CXI hedge gate, CXII bowl study, CXIII mill approach, CXIV dormer ladder, CXV copper dormer, CXVI mill hood, CXVII factory entrance posts, CXVIII factory threshold, CXIX cab footboard, CXX platform edge, CXXI workshop stair, CXXIV street scale, CXXV East bank, CXXVI Street roofs, CXXVII Hotel bend or CXXVIII Canal and church climb')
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
        for version, script in STAGES[:VARIANTS.index(args.variant)]:
            target = staging / (version + '.blend')
            run(model, [script], target)
            if not target.is_file() or not target.stat().st_size:
                raise RuntimeError('Missing output from ' + script)
            # Only discard files created in this run's temporary directory.
            # Keep at most two Blender files here even for a long chain.
            model.unlink()
            model = target
        if args.variant != 'CII':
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
