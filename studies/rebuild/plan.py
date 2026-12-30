"""Label a full-size PNG from camera 05. Use Python 3.11 or newer.

The points are in town metres and can be checked in Blender's top view.
They mark a part of a building or path, not necessarily the object origin.
No image library is required. The result is a self-contained SVG.
"""
from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from struct import unpack
from xml.sax.saxutils import escape

# Name, world X/Y, label centre X/Y, box width and optional elbow X.
LANDMARKS = (
    ('Notary', -61, 6.8, 199, 40, 96, None),
    ('Bakery', -34.2, 4.2, 333, 40, 94, None),
    ('Hotel', -5.8, 7.2, 449, 40, 76, None),
    ('Street bridge', 16.6, -8.2, 587, 40, 144, None),
    ('Climb', 58.4, -7.8, 796, 40, 86, None),
    ('Church', 96.2, -12.2, 945, 40, 92, None),
    ('Crypt', 118.4, -.6, 1094, 40, 80, None),
    ('Voralberg gate', -14, -16.4, 242, 257, 166, 372),
    ('Fountain', -14, -40.4, 434, 276, 107, None),
    ('Covered bridge', 16.2, -40.6, 663, 235, 158, 619),
    ('Factory', 29, -47.6, 798, 297, 98, 728),
    ('Sacristy', 110.6, -12, 1045, 268, 106, None),
    ('Manor', -76, -65, 124, 590, 86, None),
    ('Station', -36.4, -82, 220, 627, 94, 274),
)

HEADER = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2320" height="1710" viewBox="0 0 1160 855">
<title>Valadilène — town plan</title>
<desc>Grand-Rue passes between the hotel and the factory gate and crosses the water towards the church.</desc>
<image x="-116" y="-565" width="1300" height="1440" xlink:href="data:image/png;base64,"""
LABELS = '"/>' + """
<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#183239" stop-opacity=".41"/><stop offset="1" stop-color="#183239" stop-opacity="0"/></linearGradient>
</defs>
<rect width="1160" height="80" fill="url(#edge)"/>
<g fill="#1e3034" stroke="#1e3034" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" font-family="DejaVu Serif" font-size="16" text-anchor="middle">
"""
FOOTER = """</g>
<g transform="translate(807,681)">
 <rect width="321" height="143" rx="2" fill="#142b30" opacity=".95"/>
 <text x="22" y="44" font-family="DejaVu Serif" font-size="29" fill="#fff8ec">Valadilène</text>
 <text x="23" y="70" font-family="DejaVu Sans" font-size="12.5" fill="#e6d7bb" letter-spacing="1.9">BLENDER   /   TOWN PLAN</text>
 <path d="M23 84 H298" stroke="#698184" stroke-width=".8"/>
 <text x="23" y="106" font-family="DejaVu Sans" font-size="12.5" fill="#f6f0e7">Distances are estimates.</text>
 <text x="23" y="126" font-family="DejaVu Sans" font-size="12.5" fill="#f6f0e7">The second arch is still unplaced.</text>
</g></svg>
"""


def project(x, y):
    # Scene 05 centres on (6, -5) and spans 260 by 288 metres.
    # Each viewBox unit is two render pixels. Crop the unused margin.
    return 650 + (x-6)*5 - 116, 720 - (y+5)*5 - 565


def labels():
    for text, x, y, left, top, width, elbow in LANDMARKS:
        a,b = project(x,y)
        if not (0 <= a < 1160 and 0 <= b < 855):
            raise ValueError('Point outside the plan: '+text)
        across = f'H{elbow}' if elbow is not None else ''
        accent = text == 'Voralberg gate'
        style = 'stroke="#923f24" fill="#923f24"' if accent else ''
        yield f"""<g {style}>
<path d="M{left},{top}{across} L{a:g},{b:g}" fill="none"/>
<circle cx="{a:g}" cy="{b:g}" r="{5 if accent else 3.5}" stroke-width="2" fill="#fff5df"/>
<rect x="{left-width/2:g}" y="{top-14}" width="{width}" height="28" rx="2"/>
<text x="{left}" y="{top+5.4:g}" fill="#fff8ec" stroke="none">{escape(text)}</text></g>
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('render', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    raw = args.render.read_bytes()
    if (raw[:8] != bytes.fromhex('89504e470d0a1a0a') or raw[12:16] != b'IHDR'
            or len(raw) < 24 or unpack('>II',raw[16:24]) != (2600,2880)):
        parser.error('Expected the full scene 05 PNG, 2600 by 2880 pixels.')
    if args.output.suffix.lower() != '.svg' or args.output.exists():
        parser.error('Choose a new SVG path.')
    overlay = ''.join(labels())
    with args.output.open('x',encoding='utf-8') as stream:
        stream.write(HEADER)
        stream.write(b64encode(raw).decode('ascii'))
        stream.write(LABELS+overlay+FOOTER)


if __name__ == '__main__':
    main()
