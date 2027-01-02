"""Validate proposal data without opening a model, evaluating code or fetching URLs."""
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIEWS = json.loads((ROOT / 'docs/views.json').read_text(encoding='utf8'))
BASE_SHA = 'cb5f4f1be7e0a92f3909eb23f6bc9bd0828d2733e7d0949e733443d7e34635d3'

RELEASES = {'v84': BASE_SHA, 'v84.1': 'e6a521d279bc2017828610104b661546eede67d4e36686b3f73e025181ddbca7',
            'v84.2': '9ca6a63470ebd10ca4c5c17e9c79eb076c5aeb95123f84139102f3bf675ac9df'}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate field')
    return dict(pairs)

def load_proposal(path):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= 8192, 'Invalid file')
    p = json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique)
    require(type(p) is dict and set(p) == {'view','object','release','delta_mm','reason','source'}, 'Wrong fields')
    require(type(p['release']) is str and p['release'] in RELEASES and type(p['view']) is str and p['view'] in VIEWS, 'Wrong release or view')
    for k,mini,limit in [('object',1,128), ('source',5,500), ('reason',12,1000)]:
        s=p[k]
        require(type(s) is str and mini<=len(s.strip())<=limit and s.isprintable(), 'Invalid '+k)
    v=p['delta_mm']
    require(type(v) is list and len(v)==3 and all(type(x) in (int,float) and abs(x)<=500 and math.isfinite(x) for x in v) and any(v), 'Use a nonzero XYZ displacement up to 500 mm per axis')
    return p

def check_front_pages():
    """Catch accidental changes to the images selected for the four introductions."""
    approved = json.loads((ROOT / 'docs/front-page.json').read_text(encoding='utf8'),
                          object_pairs_hook=unique)
    require(approved, 'The front page has no selected stills')
    for rel, expected in approved.items():
        path = (ROOT / 'docs' / rel).resolve()
        require(path.is_relative_to(ROOT / 'docs') and path.is_file()
                and path.stat().st_size < 8_000_000, f'Check gallery file {rel}')
        data = path.read_bytes()
        # Git blob identity, also available from git hash-object in a checkout.
        header = b'blob %d\0' % len(data)
        actual = hashlib.sha1(header+data, usedforsecurity=False).hexdigest()
        require(actual == expected, f'Review replacement still {rel} in both sizes')

    for page in ('README.md', 'docs/DE.md', 'docs/FR.md', 'docs/RU.md'):
        source = (ROOT / page).read_text(encoding='utf8')
        pairs = re.findall(r'\[!\[[^\]\n]+\]\(([^)\s]+)\)\]\(([^)\s]+)\)', source)
        require(len(pairs) == source.count('![') and not re.search(r'<(?:img|picture)\b', source, re.I),
                f'Use a linked preview with alt text on {page}')
        prefix = 'docs/' if page == 'README.md' else ''
        selected = [(prefix+rel, prefix+'plates/'+Path(rel).stem+'.jpg')
                    for rel in approved if rel.startswith('previews/')]
        require(pairs == selected and len(selected)*2 == len(approved)
                and all(b[len(prefix):] in approved for a,b in selected),
                f'Check the gallery order and review new stills for {page} against docs/front-page.json')


if __name__=='__main__':
    check_front_pages()
    for tag, name in [('v84', 'SHA256SUMS'), ('v84.1', 'v84.1.sha256'), ('v84.2', 'v84.2.sha256')]:
        require((ROOT / name).read_text(encoding='ascii').split()[0] == RELEASES[tag],
                'Model checksum mismatch for ' + tag)
    require(len(VIEWS)==60, 'View count changed')
    for key, v in VIEWS.items():
        if v['time'] is None:
            require(key == '187' and v['match'] == 'unverified' and v['context_view'] == '155',
                    'Unexpected camera without a time')
            continue
        require(re.fullmatch(r'\d\d:[0-5]\d:[0-5]\d',v['time']), 'Invalid time')
    cameras = json.loads((ROOT/'docs/cameras.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    require(cameras.keys() == VIEWS.keys(), 'Camera and reference lists differ')

    def vector(v, length):
        return isinstance(v, list) and len(v) == length and all(
            type(x) in (float, int) and math.isfinite(x) for x in v)

    for key, cam in cameras.items():
        scene = {'145': '02', '146': '03', '179': '04'}.get(key, '01')
        require(cam['scene'] == scene and cam['object'].startswith(key+' '), 'Check scene ' + key)
        require(cam['object'].split('·', 1)[1].strip() == VIEWS[key]['blender_label'],
                'Camera label differs from the Blender object ' + key)
        require(cam['type'] == 'PERSP' and 0 < cam['lens_mm'] < 5000 and
                vector(cam['shift'], 2) and vector(cam['location_m'], 3) and
                vector(cam['clip_m'], 2) and 0 < cam['clip_m'][0] < cam['clip_m'][1],
                'Invalid camera settings ' + key)
        require(len(cam['frame_rays']) == 4, 'Expected four corner rays ' + key)
        for ray in [cam['center_ray'], *cam['frame_rays']]:
            require(vector(ray, 3) and abs(math.hypot(*ray)-1) < 0.00001, 'Invalid ray ' + key)

    # Catch identity matrices from cameras in inactive background scenes.
    for view, z in [('145', 3.35), ('146', 2.60)]:
        camera = cameras[view]
        require(camera['location_m'] == [0, 0, z] and camera['center_ray'][1] > 0.99,
                'Street camera was not evaluated in its own coordinate system: ' + view)
    load_proposal(ROOT/'docs/example.json')
    paths=list((ROOT/'proposals').iterdir())
    for path in paths:
        if path.name=='.gitkeep':
            require(not path.is_symlink() and path.stat().st_size==0,'Expected an empty placeholder')
            continue
        require(re.fullmatch('[a-z0-9_-]+[.]json',path.name), 'Use a simple JSON filename')
        load_proposal(path)

    test=json.loads((ROOT/'routes/forest.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    require(test['basis']=='v84' and test['status']=='hypothesis','Review route baseline')
    require(set(test['views']) <= set(VIEWS), 'Unknown view in forest route')
    line=test['centreline_xy_m']
    require(2 <= len(line) <= 200, 'Route needs two to 200 points')
    require(all(len(pt)==2 and all(type(v) in (int,float) and abs(v)<=300 for v in pt) for pt in line), 'Invalid route coordinates')
    require(all(math.dist(a,b)>.01 for a,b in zip(line,line[1:])), 'Repeated route point')
    require(0 < test['width_m'] <= 4 and len(test['z_m'])==2 and -2 <= test['z_m'][0] < test['z_m'][1] <= 10, 'Invalid cross section')
    print('Forest test line:',round(sum(math.dist(a,b) for a,b in zip(line,line[1:])),2),'m')
    detour=json.loads((ROOT/'studies/forest/detour.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    candidate=detour['centreline_xy_m']
    require(detour['basis']=='v85-study' and detour['status']=='hypothesis', 'Review trial baseline')
    require(all(detour[k]==test[k] for k in ('views','width_m','z_m')), 'Route test conditions differ')
    require(candidate[:6]==line[:6] and candidate[-3:]==line[-3:] and len(candidate)==11, 'Trial changes an unrelated segment')
    require(all(len(pt)==2 and all(type(v) in (int,float) and abs(v)<=300 for v in pt) for pt in candidate), 'Invalid detour')
    require(round(sum(math.dist(a,b) for a,b in zip(candidate,candidate[1:])),2)==91.08, 'Review detour length and notes')
    print('Route checks passed. Visual review is separate.')

    # Local links only. Never request a remote resource from a contribution.
    for page in ('README.md', 'AGENTS.md', 'CONTRIBUTING.md', 'docs/DE.md', 'docs/RU.md', 'docs/FR.md', 'docs/GALLERY.md',
                 'docs/TOWN.md', 'docs/VIEWS.md', 'docs/STUDIES.md',
                 'studies/forest/README.md', 'studies/forest/CROSSING.md', 'studies/crane/README.md',
                 'studies/fountain/README.md', 'studies/rail/README.md',
                 'docs/BUILD.md', 'docs/ANGLES.md', 'docs/RELEASE.md', 'RIGHTS.md',
                 'studies/canopy/README.md', 'studies/street/README.md'):
        doc = ROOT / page
        require(doc.is_file() and doc.resolve().is_relative_to(ROOT)
                and doc.stat().st_size < 256000, f'Check page {page}')
        source = doc.read_text(encoding='utf8')
        links = re.findall(r'\]\(([^\s)]+)\)', source)
        links.extend(re.findall(r'(?:href|src)="([^"]+)"', source))
        for ref in links:
            path = ref.split('#', 1)[0]
            if not path or path.startswith(('https://', 'http://')):
                continue
            asset = (doc.parent / path).resolve()
            require(asset.is_relative_to(ROOT) and asset.is_file() and asset.stat().st_size,
                    f'Missing local link in {page}: {ref}')
    # Check every camera row. A missing time must not silently inherit another camera’s link.
    index = (ROOT / 'docs/VIEWS.md').read_text(encoding='utf8')
    for view, data in VIEWS.items():
        anchor = f'<a name="cam-{view}"></a>'
        require(index.count(anchor) == 1, f'Check camera anchor {view}')
        row = index.split(anchor, 1)[1].split('\n', 1)[0]
        stamp = data['time']
        if stamp is None:
            require('unverified' in row and '?t=' not in row, 'Check unverified camera ' + view)
            continue
        h, m, s = map(int, stamp.split(':'))
        seconds = h * 3600 + m * 60 + s
        require(f'[{stamp}](https://archive.org/details/PC_Longplay_382_Syberia?t={seconds})' in row,
                f'Check recording time for camera {view}')
    tasks = json.loads((ROOT/'docs/tasks.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    require(tasks and len({t['issue'] for t in tasks}) == len(tasks), 'Missing or duplicate task')
    for task in tasks:
        require(type(task['issue']) is int and task['issue'] > 0, 'Invalid issue number')
        ids = task['views']
        require(type(ids) is list and len(set(ids)) == len(ids) >= 2 and set(ids) <= set(VIEWS),
                'Check views for issue ' + str(task['issue']))
        for key in ('place', 'question', 'deliverable'):
            require(isinstance(task[key], str) and task[key].strip(), 'Missing task text')
    gallery = (ROOT / 'docs/GALLERY.md').read_text(encoding='utf8')
    for view in re.findall(r'\(plates/(\d{3})\.jpg\)', gallery):
        require(view in VIEWS, f'Unknown gallery view {view}')
    print('Workshop links and camera references passed.')
