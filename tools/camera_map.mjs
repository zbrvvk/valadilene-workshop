// node tools/camera_map.mjs > map.svg
// rsvg-convert map.svg -o map.png
import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'

const get = name => readFileSync(new URL('../docs/' + name, import.meta.url))
const cameras = JSON.parse(get('cameras.json'))
const plan = get('plates/town-plan.jpg').toString('base64')

// The overhead camera looks down -Z from (10, 36, 191) with no shift.
// Width 208 m, height 182 m. Offsets below place labels only, in drawing units.
const labels = {
  '053': [-46, 22], '058': [-48,-14], '059': [45,-18],
  '062': [46,25], '063': [36,-24], '065': [45,-15],
  '066': [-12,40], '067': [-15,42],
  '068': [46,12], '069': [-44,-18], '072': [-8,43],
  '074': [30,39], '075': [44,22], '079': [-44,-8],
  '101': [-35,-33], '103': [-45,-22], '109': [-51,8],
  '155': [-50,2], '179': [49,0]
}
const out = [`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="2496" height="2184" viewBox="0 0 1040 910">
<title>Valadilène | 19 camera positions in v84.1</title>
<desc>Camera centres in the town XY plane. The gold arrows follow the centre of each frame. Model +Y is up.</desc>
<image x="0" y="0" width="1040" height="910" xlink:href="data:image/jpeg;base64,${plan}"/>
<g fill="#fdf2d7" font-family="DejaVu Sans" text-anchor="middle">`]
const ink='#15282c', ivory='#fff4d8', gold='#ffc25e'
const boxes=[]
for (const [id,[dx,dy]] of Object.entries(labels)) {
  const {scene,location_m:[mx,my],center_ray:[rx,ry]} = cameras[id]
  assert(scene==='01' || (scene==='04' && id==='179'))
  const x = (mx+94)*5, y = (127-my)*5
  const length = id==='062' ? 0.63 : id==='068' ? 0.72 : 1
  const angle = Math.atan2(-ry,rx)*180/Math.PI
  assert(x>0 && x<1040 && y>0 && y<910 && Math.hypot(rx,ry)>0.1)
  const tx=x+dx, ty=y+dy
  assert(boxes.every(([a,b]) => Math.abs(tx-a)>49 || Math.abs(ty-b)>29))
  boxes.push([tx,ty])
  out.push(`<g transform="translate(${x.toFixed(3)},${y.toFixed(3)})">
    <path d="M0 0L${dx} ${dy}" stroke="${ivory}" stroke-width="4"/>
    <path d="M0 0L${dx} ${dy}" stroke="${ink}" stroke-width="2"/>
    <path transform="rotate(${angle.toFixed(3)}) scale(${length} 1)" d="M3 -4H14V-9L29 0L14 9V4H3Z"
          fill="${gold}" stroke="${ink}" stroke-width="2.2" stroke-linejoin="round"/>
    <circle r="6.5" fill="${ink}" stroke="${ivory}" stroke-width="2"/>
    <circle r="2" fill="${gold}"/>
    <g transform="translate(${dx},${dy})">
      <rect x="-23" y="-13" width="46" height="26" rx="3" fill="${ink}" stroke="${ivory}" stroke-width="1.5"/>
      <text y="6.4" font-size="18" font-weight="bold">${id}</text>
    </g>
  </g>`)
}
out.push(`<g transform="translate(22,22)">
  <rect width="302" height="74" fill="${ink}" opacity=".94"/>
  <path d="M16 50H284" stroke="${gold}" stroke-width="1"/>
  <text x="151" y="39" font-family="DejaVu Serif" font-size="30" letter-spacing="3">Valadilène</text>
  <text x="151" y="67" font-size="12" letter-spacing="2">CAMERA POSITIONS · v84.1</text>
</g>
<g transform="translate(22,828)">
  <rect width="193" height="60" fill="${ink}" opacity=".94"/>
  <path fill="${ivory}" d="M21 39h100v6H21z M20 34h2v13h-2z M70 34h2v13h-2z M120 34h2v13h-2z"/>
  <path fill="${gold}" d="M71 39h50v6H71z M162 8l10 23-10-6-10 6z"/>
  <g font-size="15"><text x="21" y="25">0</text><text x="71" y="25">10</text><text x="120" y="25">20 m</text>
  <text x="162" y="49">+Y</text></g>
</g></g></svg>`)
process.stdout.write(out.join('\n')+'\n')
