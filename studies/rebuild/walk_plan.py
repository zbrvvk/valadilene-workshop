"""Export sampled paths from the town, with horizontal lengths in model metres.

Run inside Blender. Only the existing east road mesh is needed from the
blend file. All remaining paths come from the geometry checks. The overlay
uses the coordinate system of plan.py and the existing labelled CII plate.
"""
from pathlib import Path
from base64 import b64encode
from xml.sax.saxutils import escape
import sys
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import approach, check_station, check_walk, crossing, garden_walk, through
from plan import project, LANDMARKS


def join(*pieces):
    chain = list(pieces[0])
    for piece in pieces[1:]:
        error = np.linalg.norm(np.subtract(chain[-1],piece[0]))
        if error > .041:
            raise ValueError(('Gap between probes',chain[-1],piece[0],error))
        if error > .00001:
            chain.append(piece[0])
        chain.extend(piece[1:])
    return np.asarray(chain)


def paths(source):
    key = 'Beffroi • lacets | Paves'
    with bpy.data.libraries.load(str(source)) as (available,selected):
        assert key in available.objects
        selected.objects = [key]
    scene = bpy.context.scene
    scene.collection.objects.link(selected.objects[0])
    traces = [strip[:,2,:] for _,strip in approach._traces(scene)]
    east,stairs,crypt = traces
    notary,bakery,hotel,road,gate,yard = [points for _,points in crossing.WALKS]
    start = join(hotel,road,gate,yard)
    assert np.allclose(start[-1],check_walk.GATE[-1])
    assert np.allclose(start[-1],check_station.START[0])
    # The straight band in through.check overlaps the church trace by 22.75 m.
    assert np.allclose(east[0],[23.7,through.Y])
    church = join(hotel,[hotel[-1],(-6.,through.Y),east[0]],east)
    approach_path = join(start,check_station.START)
    platform = join(check_station.FOOT,check_station.STEPS,
                    check_station.TERRACE,check_station.ENTRY)
    park = check_station.PARK
    manor = garden_walk._track()[0]
    assert park[1][0] > manor[0,0] > park[2][0]
    assert park[1][1] == park[2][1] == manor[0,1]
    return {
        'Church steps':join(church,stairs),
        'Crypt approach':join(church,crypt),
        'Notary':join(hotel,bakery[::-1],notary[::-1]),
        'Factory':join(start,[start[-1],*check_walk.EAST]),
        'Station':join(approach_path,check_station.DIRECT,platform),
        'Station via park':join(approach_path,park,platform),
        'Manor court':join(approach_path,park[:2],[park[1],manor[0]],manor),
    }


def plate(routes,image):
    # The background already includes landmark labels. Keep every path
    # on the survey grid, including small bends near the garden turn.
    bg = b64encode(image.read_bytes()).decode('ascii')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2320" height="1710" viewBox="0 0 1160 855">',
             '<title>Valadilène • Walks from the hotel</title>',
             f'<image width="1160" height="855" xlink:href="data:image/png;base64,{bg}"/>']
    lines.append('<defs><clipPath id="streets"><path clip-rule="evenodd" d="M0 0H1160V855H0Z M380 261H488V291H380Z"/></clipPath></defs><g clip-path="url(#streets)">')
    palette = ['#96351c','#96351c','#96351c','#0a5459','#0a5459','#0a5459','#0a5459']
    for wide in (True,False):
        for (label,path),colour in zip(routes.items(),palette,strict=True):
            pts = ' '.join('%.2f,%.2f'%project(*p) for p in path)
            ink = '#fff2d4' if wide else colour
            width = 6 if wide else 3
            lines.append(f'<polyline points="{pts}" fill="none" stroke="{ink}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')
    lines.append('</g>')
    for path in routes.values():
        if min(np.linalg.norm(path[-1]-[a,b]) for _,a,b,*_ in LANDMARKS)<1.8:
            continue
        x,y = project(*path[-1])
        lines.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#fff2d4" stroke="#152f34" stroke-width="2"/>')
    lines += ['<g transform="translate(46 798)" fill="#fff6de" font-family="DejaVu Sans" font-size="14">',
              '<rect x="-12" y="-23" width="178" height="39" fill="#142b30" rx="3"/>',
              '<path d="M0 -9V1H100V-9 M50 -5V1" stroke="#fff6de" fill="none" stroke-width="2"/>',
              '<text x="114" y="2">20 m</text></g>']
    lines += ['<g transform="translate(704 493)" font-family="DejaVu Sans" fill="#fff6de">',
              '<rect width="426" height="337" rx="4" fill="#142b30"/>',
              '<text x="22" y="43" font-family="DejaVu Serif" font-size="28">Walks from the hotel</text>',
              '<text x="23" y="70" font-size="13" fill="#c2dcd2">PLAN DISTANCE   /   BLENDER MODEL</text>']
    for i,(name,chain) in enumerate(routes.items()):
        distance = np.linalg.norm(np.diff(chain,axis=0),axis=1).sum()
        print(name,round(distance,2))
        y=102+i*27
        color = '#f29a72' if i<3 else '#76cbbf'
        lines.extend([f'<circle cx="28" cy="{y-5}" r="4" fill="{color}"/>',
                      f'<text x="44" y="{y}" font-size="17">{escape(name)}</text>',
                      f'<text x="398" y="{y}" font-size="17" text-anchor="end">{distance:.0f} m</text>'])
    lines.extend(['<path d="M22 280H404" stroke="#547479"/>',
                  '<text x="22" y="302" font-size="13" fill="#c2dcd2">Sampled paths on the CII plan. Gate open in 08.</text>',
                  '<text x="22" y="322" font-size="13" fill="#c2dcd2">The location of the second arch remains uncertain.</text>',
                  '</g></svg>'])
    return '\n'.join(lines)


if __name__ == '__main__':
    src,photo,dest = [Path(i).resolve() for i in sys.argv[sys.argv.index('--')+1:]]
    if not bpy.app.background or dest.suffix!='.svg' or dest.exists():
        raise ValueError('Use a fresh .svg destination and Blender background mode')
    result = plate(paths(src),photo)
    with dest.open('x',encoding='utf8') as stream:
        stream.write(result)
