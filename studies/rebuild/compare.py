"""Compare two probe.py snapshots against a rigid placement manifest.

Usage: python compare.py before.json after.json membership.json dx
Distances are in scene units (metres). X and T are explicitly exempt from
rigidity checks. Newly built objects are reported separately.
"""
from collections import Counter
import json
import math
from pathlib import Path
import sys


def moved(vector, motion, direction=False):
    x, y, z = vector
    sign, tx, ty = motion
    if sign == 'clockwise':
        return (y, -x, z) if direction else (y + tx, -x + ty, z)
    if direction:
        tx = ty = 0
    return sign * x + tx, sign * y + ty, z


def measure(a, b, motion):
    """Check origins, local bases, world bounds centers and shifted camera rays."""
    for key, val in a['props'].items():
        new = b['props'].get(key)
        if key == 'scenes':
            if not set(val).issubset(new):
                raise ValueError('lost source scene')
        elif key == 'frames':
            # Scene 08 links the same numbered views as 01. All original
            # view frames must match, and the additional copy must match 01.
            expected = dict(val)
            for extra in set(new) - set(val):
                if not extra.startswith('08 · Grand-Rue'):
                    raise ValueError('unexpected camera scene')
                expected[extra] = next(frame for title,frame in val.items() if title.startswith('01 '))
            if new != expected:
                raise ValueError('changed camera frames')
        elif val != new:
            raise ValueError(f'changed {key}')
    old, new = a['matrix'], b['matrix']
    worst = math.dist(moved(a['center'], motion), b['center'])
    for i in range(4):
        initial = [row[i] for row in old[:3]]
        measured = [row[i] for row in new[:3]]
        error = math.dist(moved(initial, motion, direction=i < 3), measured)
        if i < 3:
            if not error <= 2e-6 * max(1e-5, math.hypot(*initial)):
                raise ValueError(f'changed basis column {i} by {error:.8g}')
        else:
            worst = max(worst, error)
    if not worst <= 0.00025:
        raise ValueError(f'origin or center error {worst:.8g} m')
    ray_error = 0
    for scene, rays in a['rays'].items():
        actual = b['rays'][scene]
        if len(rays) != len(actual):
            raise ValueError('camera ray count')
        for p, q in zip(rays, actual):
            ray_error = max(ray_error, math.dist(moved(p, motion, direction=True), q))
    if not ray_error <= 2e-6:
        raise ValueError(f'camera direction error {ray_error:.8g}')
    return worst, ray_error


def compare(before, after, membership, dx):
    if not before or not math.isfinite(dx):
        raise ValueError('Expected a source snapshot and a finite displacement')
    unknown = set(membership) - set(before)
    if unknown:
        raise ValueError(f'Unknown source objects: {sorted(unknown)[:5]}')
    motions = {
        'E': (-1, -14, -16.4),
        'N': (-1, -56, -16.4),
        'H': (1, 56, 2.75),
        'P': (1, dx, 0),
        'C': ('clockwise', 87.24, 41.32-dx),
    }
    missing = set(before) - set(after)
    if missing:
        raise ValueError(f'Missing source objects, including reserve: {sorted(missing)[:5]}')
    invalid = set(membership.values()) - set(motions) - {'X', 'T', 'F'}
    if invalid:
        raise ValueError(f'Unexpected district: {sorted(invalid)}')
    errors = []
    counts = Counter()
    types = Counter()
    worst = ray_error = 0
    for name, a in before.items():
        group = membership.get(name, 'fixed')
        if group in ('X', 'T'):
            counts[group] += 1
            continue
        try:
            distance, angle = measure(a, after[name], motions.get(group, (1, 0, 0)))
        except (ValueError, KeyError) as exc:
            errors.append((name, group, str(exc)))
            continue
        worst = max(distance, worst)
        ray_error = max(angle, ray_error)
        counts[group if group in motions else 'fixed'] += 1
        types[a['props']['type']] += 1
    print('Placements', dict(counts), 'new', len(set(after) - set(before)))
    print('Verified', sum(types.values()), dict(types))
    print(f'Max center/origin residual {worst:.8g} m, camera ray residual {ray_error:.8g}')
    if errors:
        print('Failures', len(errors))
        for name, group, detail in errors[:40]:
            print(group, name, '-', detail)
    return not errors and bool(types)


if __name__ == '__main__':
    source, target, groups, shift = sys.argv[1:]
    snapshots = [json.loads(Path(path).read_text(encoding='utf8')) for path in (source, target, groups)]
    sys.exit(0 if compare(*snapshots, float(shift)) else 1)
