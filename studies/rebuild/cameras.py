"""Convert probe.py output to a table for the current town and plan.

python3 cameras.py after.json > cameras.csv
The plan is the labelled 2320 x 1710 crop of camera 05. Keep the full
2600 x 2880 coordinates for cameras outside that crop.
"""
import csv
import json
from pathlib import Path
import sys

from plan import project

STUDY = '179 study · Church climb'


def rows(objects):
    for name, obj in sorted(objects.items()):
        if obj['props']['type'] != 'CAMERA':
            continue
        if name == STUDY:
            label, scene = 'Church climb study', '04'
        elif name.startswith('Street · '):
            label, scene = name.removeprefix('Street · '), '08'
        elif name[:3].isdigit() and any(s.startswith('01 ') for s in obj['rays']):
            # Keep the original CII table reproducible. In the later builds
            # both versions of the climb are inspected against the 04 skyline.
            scene = '04' if STUDY in objects and name.startswith('179 ') else '01'
            if STUDY in objects and name.startswith('186 '):
                # The same camera is linked to both gate states.
                scene = '08'
            label = name[:3]
        else:
            continue
        x, y, z = obj['center']
        # The first ray in the pose record goes through the centre of
        # the shifted frame. The remaining four point at its corners.
        ray, = [r[0] for s, r in obj['rays'].items() if s.startswith(scene+' ')]
        cam = obj['props']['camera']
        u, v = (round(2*t, 2) for t in project(x, y))
        full = round(u+232, 2), round(v+1130, 2)
        if not (0 <= full[0] < 2600 and 0 <= full[1] < 2880):
            raise ValueError('Outside scene 05: ' + name)
        crop = (u, v) if 0 <= u < 2320 and 0 <= v < 1710 else ('', '')
        yield (label, scene, *(round(t, 4) for t in (x, y, z)),
               *(round(t, 6) for t in ray), round(cam['clip_start'], 4),
               *full, *crop)


if __name__ == '__main__':
    source, = sys.argv[1:]
    data = list(rows(json.loads(Path(source).read_text(encoding='utf-8'))))
    labels = {row[0] for row in data}
    numbered = {s for s in labels if s.isdigit()}
    if len(labels)!=len(data) or len(numbered)!=57 or numbered & {'101','145','146'}:
        raise ValueError('Expected the 57 distinct numbered town cameras')
    if 'Church climb study' in labels:
        if {r[0] for r in data if r[1]=='04'} != {'179','Church climb study'}:
            raise ValueError('Check the church skyline views')
    if sum(r[1]=='08' and not r[0].isdigit() for r in data)<16:
        raise ValueError('Incomplete street camera set')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('view', 'scene', 'x_m', 'y_m', 'z_m', 'ray_x', 'ray_y',
                     'ray_z', 'near_m', 'full_x_px', 'full_y_px', 'plan_x_px', 'plan_y_px'))
    writer.writerows(data)
