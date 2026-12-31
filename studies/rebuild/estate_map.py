"""Plot thirteen positions and five model paths on the CVIII plan.

Use Blender in a fresh factory session. The PNG is the full, unlabelled
2600 by 2880 frame of scene 05. The CSV comes from cameras.py on the same
build. None of the background or camera positions comes from a game image.
"""
from base64 import b64encode
import csv
from math import atan2,degrees,dist,hypot
from pathlib import Path
from struct import unpack
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from walk_plan import paths,join
from check_walk import GATE,EAST,LOADING

INK = '#132f34'
PAPER = '#fff4da'
X0,Y0 = 210,1280
W,H = 1460,1100
# Label centres in the cropped frame. The exact position is the small
# circular mark at the end of each leader. Arrows show direction only.
VIEWS = {
    '186': (790,280), '062': (973,396), '064': (774,591),
    '063': (786,767), '067': (1086,429),
    '068': (180,563), '069': (380,661), '183': (93,1038),
    '070': (667,403), '184': (290,965), '065': (790,422),
    '072': (486,453), '074': (465,803),
}
ROUTES = (
    ('Loading gallery','#a02f58'),
    ('Station via park','#6d4773'),
    ('Manor court','#9f4726'),
    ('Factory','#245884'),
    ('Station','#00635e'),
)


def xy(x,y):
    return 1240+10*x-X0,1390-10*y-Y0


def plate(routes,rows,png):
    assert png[:8]==bytes.fromhex('89504e470d0a1a0a') and unpack('>II',png[16:24])==(2600,2880)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           '<title>Valadilène · The Voralberg estate</title>',
           '<desc>Five walks from the hotel past the fountain. Numbers are Blender camera positions.</desc>',
           f'<image x="{-X0}" y="{-Y0}" width="2600" height="2880" xlink:href="data:image/png;base64,{b64encode(png).decode()}"/>',
           f'<g font-family="DejaVu Sans" fill="{PAPER}" stroke-linejoin="round" stroke-linecap="round">']
    add = out.append
    lengths = {}
    for wide in (True,False):
        for label,ink in ROUTES:
            points = [xy(*p) for p in routes[label]]
            assert all(0<x<W and 0<y<H for x,y in points)
            lengths[label] = sum(dist(p,q)/10 for p,q in zip(points,points[1:]))
            coords = ' '.join('%.2f,%.2f'%p for p in points)
            add(f'<polyline fill="none" points="{coords}" stroke="{PAPER if wide else ink}" stroke-width="{10 if wide else 5}"/>')
    # Mark all the numbered eyes with the same orientation convention.
    for label,(u,v) in VIEWS.items():
        row = rows[label]
        x,y = float(row['full_x_px'])-X0,float(row['full_y_px'])-Y0
        assert dist((x,y),xy(float(row['x_m']),float(row['y_m'])))<.02
        dx,dy = float(row['ray_x']),-float(row['ray_y'])
        assert hypot(dx,dy)>.5
        angle = degrees(atan2(dy,dx))
        add(f'<path d="M{u} {v}L{x} {y}" stroke="{INK}" stroke-width="2.5"/>')
        add(f'<g transform="translate({x},{y}) rotate({angle})" stroke="{PAPER}" fill="{INK}" stroke-width="2.5"><path d="M6 -9L27 0L6 9Z"/><circle r="7"/></g>')
        add(f'<rect x="{u-32}" y="{v-17}" width="64" height="34" rx="7" fill="{INK}"/>')
        add(f'<text x="{u}" y="{v+7}" font-size="21" text-anchor="middle">{label}</text>')
    add(f'<g transform="translate(34,32)"><rect width="416" height="157" rx="7" fill="{INK}"/>')
    add('<text x="22" y="36" font-size="15" letter-spacing="3" fill="#abd0c2">VALADILÈNE   /   CVIII</text>')
    add('<text x="21" y="82" font-family="DejaVu Serif" font-size="34">The Voralberg estate</text>')
    add('<text x="22" y="114" font-size="17">Numbers mark camera positions.</text><text x="22" y="138" font-size="17">Arrows follow the centre of each frame.</text></g>')
    for label,x,y in [('Hotel',1023,82),('Gate',970,288),('Fountain',1027,552),('Gallery',1091,670),
                      ('Manor',134,851),('Station',617,1017),('Factory',1370,670)]:
        w=22+len(label)*12
        add(f'<rect x="{x-w/2}" y="{y-19}" width="{w}" height="38" rx="5" fill="{PAPER}"/>')
        add(f'<text x="{x}" y="{y+7}" fill="{INK}" font-family="DejaVu Serif" font-size="22" text-anchor="middle">{label}</text>')
    add(f'<g transform="translate(1035,774)"><rect width="394" height="289" rx="7" fill="{INK}"/>')
    add('<text x="24" y="42" font-family="DejaVu Serif" font-size="28">From the hotel</text>')
    for j,(name,col) in enumerate(ROUTES[::-1]):
        y=80+j*32
        add(f'<path d="M25 {y-6}h33" stroke="{PAPER}" stroke-width="10"/><path d="M25 {y-6}h33" stroke="{col}" stroke-width="6"/>')
        add(f'<text x="78" y="{y}" font-size="19">{name}</text><text x="371" y="{y}" text-anchor="end" font-size="19">{lengths[name]:.1f} m</text>')
    add(f'<path d="M25 240v9h100v-9 M75 243v6" stroke="{PAPER}" stroke-width="2" fill="none"/>')
    add('<text x="140" y="253" font-size="16">10 m</text><text x="24" y="276" font-size="15" fill="#abd0c2">Plan distances in the workshop model</text></g>')
    add('</g></svg>')
    return '\n'.join(out)


if __name__=='__main__':
    model,photo,table,output = map(Path,sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or output.suffix!='.svg':
        raise ValueError('Run in Blender background mode with a new SVG destination')
    with table.open(encoding='utf8') as source:
        data = {r['view']:r for r in csv.DictReader(source)}
    routes = paths(model.resolve())
    # Use the same approach as the factory as far as the east rim.
    factory = list(routes['Factory'])
    i, = [i for i,p in enumerate(factory) if dist(p,GATE[-1])<.0001]
    routes['Loading gallery'] = join(factory[:i+1],[GATE[-1],*EAST[:2]],LOADING)
    svg = plate(routes,data,photo.read_bytes())
    with output.open('x',encoding='utf8') as stream:
        stream.write(svg)
