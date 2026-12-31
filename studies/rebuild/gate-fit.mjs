import {readFileSync,writeFileSync} from 'node:fs'

// Dimensioned drawing of the fixed ironwork. Units follow the Blender files.
// Facing along -X as in 070, positive Y runs to the right of the page.
const postX = -39.614, formerX = -37.927
const mid = -40.488, formerMid = -40.4
const half = 1.092, inner = half+.065, outer = 3.59
const heights = [.147,1.725,2.221]
const sides = [-1,1]
const n = Array.from({length:12},(_,i)=>i)
const scale = 140
const px = x => +(x*scale).toFixed(2)
const u = y => +(640+px(y)).toFixed(2)
const v = z => +(559-px(z)).toFixed(2)
const depth = x => +(713+px(x-postX)).toFixed(2)
const sep = (formerX-postX).toFixed(3)
const dark = '#173c40', red = '#ae5832'
const line = (x,y,x2,y2,w=1,col=dark) =>
  `<path d="M${x} ${y}L${x2} ${y2}" stroke="${col}" stroke-width="${w}"/>`
const circle = (x,y,r,col=dark) =>
  `<circle cx="${x}" cy="${y}" r="${r}" fill="${col}"/>`
const bar = (s,i) => u(s*(1.29+i*(3.55-1.29)/11))
const old = (s,i) => u(formerMid-mid+s*(1.027+.236*i))
const elevation = sides.map(s=>[
  ...heights.map(z=>line(u(s*inner),v(z),u(s*outer),v(z),px(.066))),
  ...n.map(i=>line(bar(s,i),v(0),bar(s,i),v(2.411),px(.038))),
  ...n.map(i=>circle(bar(s,i),v(2.437),px(.039),'#997340')),
  line(u(s*half),v(0),u(s*half),v(2.7),px(.24)),
  line(u(s*half),v(0),u(s*half),v(.10),px(.454)),
  line(u(s*half),v(.115),u(s*half),v(2.7),1.2,'#c4cfc4')
].join('\n')).join('\n')
const row = depth(formerX)
const plan = sides.map(s=>[
  line(u(s*inner),713,u(s*outer),713,px(.066)),
  ...n.map(i=>circle(bar(s,i),713,px(.039),'#997340')),
  circle(u(s*half),713,px(.227),'#cac4b2'),
  circle(u(s*half),713,px(.12)),
  circle(u(s*half),713,3,'#f7f3e9'),
  line(u(formerMid-mid+s*1.02),row,u(formerMid-mid+s*3.67),row,px(.066),red),
  ...n.map(i=>circle(old(s,i),row,px(.039),red))
].join('\n')).join('\n')

// Cross-check the drawing in model space. The mesh tests live in bower.py.
if (inner-half>=.12 || inner>=1.29 || outer<=3.55 ||
    2*(half-.227)<1.70 || heights.some(z=>z<=0 || z>=2.411))
  throw Error('Check the end of each rail and the clear strip')
if (Math.abs(+sep-1.687)>.000001 || (elevation.match(/<circle/g)||[]).length!==24)
  throw Error('Panel offset or finial count changed')

const plate = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 1100" width="1280" height="1100" role="img" aria-labelledby="title desc">
<title id="title">Fixed panels at the garden gate in 070</title>
<desc id="desc">The front elevation shows two panels with twelve bars each. The plan shows the old fence line in rust and the corrected line through the posts in dark green. Both views use the same scale.</desc>
<defs>
  <pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
    <rect width="10" height="10" fill="#e1ebe0"/>
    <path d="M0 0V10" stroke="#a7c4b6" stroke-width="1.5"/>
  </pattern>
</defs>
<rect width="1280" height="1100" fill="#f7f3e9"/>
<g font-family="DejaVu Sans,Arial,sans-serif" fill="#163539">
  <text x="68" y="49" font-size="16" letter-spacing="2.6">VALADILÈNE   /   GARDEN GATE   ·   070</text>
  <text x="68" y="110" font-size="46" font-family="Georgia,serif">The two panels in the hedge</text>
  <text x="1212" y="50" font-size="18" text-anchor="end">CXI   /   Ironwork</text>
  <path d="M68 137H1212" stroke="#b2ae9f"/>
  <text x="68" y="174" font-size="18" font-weight="bold">01   /   From the path</text>
  <text x="1212" y="174" font-size="17" text-anchor="end">24 finials   ·   6 rails</text>
  <path d="M105 559H1175" stroke="#687d75" stroke-width="3"/>
  <rect x="${u(-.85)}" y="${v(2.15)}" width="${px(1.7)}" height="${px(2.15-.025)}" fill="url(#hatch)" stroke="#406c62" stroke-width="2" stroke-dasharray="7 4"/>
  ${elevation}
  <g text-anchor="middle" font-size="19">
    <rect x="541" y="366" width="198" height="76" rx="4" fill="#f7f3e9"/>
    <text x="640" y="396" font-weight="bold">Clear of iron</text>
    <text x="640" y="424">to Z = 2.15 m</text>
    <path d="M521 563V604M759 563V604M521 593H583M697 593H759M515 599l12 -12M753 599l12 -12" stroke="#173c40" stroke-width="2" fill="none"/>
    <text x="640" y="600">1.70 m</text>
  </g>
  <path d="M68 620H1212" stroke="#b2ae9f"/>
  <text x="68" y="660" font-size="18" font-weight="bold">02   /   Plan</text>
  <text x="1212" y="660" font-size="17" text-anchor="end">Same scale as above</text>
  <rect x="521" y="688" width="238" height="291" fill="url(#hatch)"/>
  <path d="M640 952V725m-9 13 9 -13 9 13" fill="none" stroke="#406c62" stroke-width="2.5"/>
  ${plan}
  <text x="138" y="766" font-size="20" font-weight="bold">CXI   /   At the posts</text>
  <text x="138" y="923" font-size="20" fill="#96411c" font-weight="bold">CX   /   Earlier position</text>
  <path d="M1147 713H1200M1170 ${row}H1200M1188 713V${row}M1182 719l12 -12M1182 ${row+6}l12 -12" stroke="#173c40" stroke-width="2" fill="none"/>
  <text x="1164" y="837" text-anchor="end" font-size="24">${sep} m</text>
  <text x="640" y="1000" font-size="16" text-anchor="middle">Towards the niche ↑</text>
  <rect x="0" y="1020" width="1280" height="80" fill="#173c40"/>
  <text x="68" y="1053" font-size="18" fill="#f7f3e9">Model dimensions   ·   The hatched strip was tested above 25 mm from the ground.</text>
  <text x="68" y="1081" font-size="16" fill="#d5dfda">Posts cropped and feet simplified. The test includes the open gate leaves and fittings, omitted here for clarity.</text>
</g>
</svg>
`

const file = new URL('gate-fit.svg',import.meta.url)
if (process.argv.includes('--write')) writeFileSync(file,plate,'utf8')
else if (readFileSync(file,'utf8')!==plate) throw Error('Run node studies/rebuild/gate-fit.mjs --write')
console.log('Fixed garden panels, 24 finials, 6 rails, shift along X',sep,'m')
