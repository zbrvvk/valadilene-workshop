"""Print an offline camera brief. No Blender, network access or packages required."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://github.com/zbrvvk/valadilene-workshop'
RECORDING = 'https://archive.org/details/PC_Longplay_382_Syberia?t='


def brief(task, views, poses):
    cameras = []
    for key in task['views']:
        camera = views[key]
        source = None
        if camera['time'] is not None:
            h, m, s = map(int, camera['time'].split(':'))
            source = RECORDING + str(3600*h + 60*m + s)
        pose = poses[key]
        scene = pose['scene']
        entry = dict(id=key, scene=scene, **camera, pose=pose, placed=scene in ('01', '04'), source=source)
        if entry['placed']:
            x, y, _ = pose['location_m']
            entry['plan_xy_px'] = [round(12 * (x + 94), 2), round(12 * (127 - y), 2)]
        for kind, prefix in [('viewport', 'viewport-'), ('render', '')]:
            path = f'docs/plates/{prefix}{key}.jpg'
            if (ROOT / path).is_file():
                entry[kind] = path
        if key in ('145', '146'):
            entry['viewport'] = f"docs/plates/viewport-{'bend' if key == '145' else 'street'}.jpg"
        group = {'101': 'forest', '102': 'forest', '155': 'rail', '176': 'rail', '187': 'rail'}.get(key)
        if group:
            entry['inspection'] = f'studies/{group}/{key}.jpg'
        cameras.append(entry)
    result = dict(task, views=cameras, issue_url=f"{BASE}/issues/{task['issue']}",
                  release='v84.2', edition='PC 2002',
                  plan=dict(path='docs/plates/town-plan.jpg', width=2496, height=2184,
                            pixels_per_metre=12, origin='top left', axes=['right', 'down']))
    study = {1: 'street/README.md', 2: 'canopy/README.md', 3: 'crane/README.md',
             4: 'rail/README.md', 5: 'forest/CROSSING.md'}.get(task['issue'])
    if study:
        result['study'] = f'studies/{study}'
    if task['issue'] == 5:
        result['gate'] = RECORDING + '4471'
    return result


def main():
    tasks = json.loads((ROOT/'docs/tasks.json').read_text(encoding='utf8'))
    views = json.loads((ROOT/'docs/views.json').read_text(encoding='utf8'))
    poses = json.loads((ROOT/'docs/cameras.json').read_text(encoding='utf8'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('issue', type=int, nargs='?', choices=[t['issue'] for t in tasks])
    parser.add_argument('--json', action='store_true', help='include camera times and source URLs')
    args = parser.parse_args()
    selected = [brief(t, views, poses) for t in tasks if args.issue is None or t['issue'] == args.issue]
    if args.json:
        print(json.dumps(selected, ensure_ascii=False, indent=2))
    elif args.issue is None:
        for t in selected:
            print(f"#{t['issue']}  {t['place']}  /  {t['question']}")
        print('Choose a number, e.g. python3 -I tools/start.py 2')
    else:
        t = selected[0]
        print(t['question'], t['deliverable'], 'PC 2002 / model v84.2', sep='\n')
        if 'study' in t:
            print('Study', t['study'])
        if 'gate' in t:
            print('Gate   01:14:31', t['gate'])
        for c in t['views']:
            link = f"{c['time']} {c['source']}" if c['source'] else 'No verified time'
            print('Scene', c['scene'], '·', c['id'], link, c['match'], c['name'])
        print('Check the latest discussion before contributing.', t['issue_url'])


if __name__ == '__main__':
    main()
