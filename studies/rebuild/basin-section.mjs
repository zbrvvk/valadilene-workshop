import {readFileSync, writeFileSync} from 'node:fs'

// Model-space section of the continuous upper bowl. No Blender runtime needed.
// Run with Node 20 or later. To regenerate, pass --write in the checkout.
const previous = [.81, 1.18364]
const shoulder = [.661, 1.273]
const rim = [.9648, 1.4004]
const surface = 1.29956
const height = surface - .0001
const radius = ([r,z], [s,h], level) => r + (s-r)*(level-z)/(h-z)
const extent = (r, count, angle) => {
  const half = Math.PI/count
  return r*Math.cos(half)/Math.cos((angle%(2*half))-half)
}
const gaps = []
const joints = []
for (let i=0; i<320; i++) {
  const theta = 2*Math.PI*(i+.5)/320
  const before = extent(radius(previous,rim,height),80,theta)
  const after = extent(radius(shoulder,rim,height),80,theta)
  const level = extent(radius([.680,1.27868],[.730,surface],height),96,theta)
  gaps.push(1000*(before-extent(.87624,96,theta)))
  joints.push(1000*(level-after))
}
if (!(Math.min(...gaps)>0 && Math.min(...joints)>0 && Math.max(...joints)<8))
  throw Error('Water does not meet the inner wall as expected')
const span = values => [Math.min(...values),Math.max(...values)].map(n=>n.toFixed(1)).join('–')
const nominal = r => (1000*r).toFixed(0)
const oldWidth = nominal(radius(previous,rim,surface))
const newWidth = nominal(radius(shoulder,rim,surface))
const X = r=>+(92+(r-.27)*1520).toFixed(2)
const Y = z=>+(660-(z-.85)*810).toFixed(2)
const points = pairs=>pairs.map(([r,h])=>X(r)+','+Y(h)).join(' ')
const outside = [[.3168,.8798],[.6343,.9691],[.8892,1.1484],[.9662,1.2988],rim]
const foot = [.486,1.0108]
const outline = [...outside,shoulder,foot]
const water = [[.28,1.27868],[.68,1.27868],[.730,surface],[.28,surface]]
const plate = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 824" width="1280" height="824" role="img" aria-labelledby="title desc">
<title id="title">Cross-section of the upper fountain bowl in 062</title>
<desc id="desc">From the central stem on the left to the rim on the right. A raised stone shoulder meets the water. The dotted line shows the earlier profile. Dimensions use the model scale.</desc>
<defs>
  <pattern id="cut" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(36)">
    <rect width="9" height="9" fill="#e5ddc7"/>
    <path d="M0 0V9" stroke="#a29773" stroke-width="1.6"/>
  </pattern>
  <linearGradient id="blue"><stop stop-color="#8cd2cb"/><stop offset="1" stop-color="#4aafa9"/></linearGradient>
</defs>
<rect width="1280" height="824" fill="#f7f3e9"/>
<g font-family="DejaVu Sans,Arial,sans-serif" fill="#163539">
  <text x="68" y="49" font-size="16" letter-spacing="3">VALADILÈNE     /     THE FOUNTAIN     ·     062</text>
  <text x="68" y="110" font-size="46" font-family="Georgia,serif">Where the water meets the stone</text>
  <text x="1210" y="50" font-size="18" text-anchor="end">CXII   /   Section A</text>
  <path d="M68 137H1212" stroke="#b2ae9f"/>
  <g stroke="#d9d4c8" stroke-width="1">${[.9,1,1.1,1.2,1.3,1.4].map(z=>'<path d="M96 '+Y(z)+'H1190"/>').join('')}</g>
  <g font-size="15" text-anchor="end" fill="#68695f">${[.9,1,1.1,1.2,1.3,1.4].map(z=>'<text x="80" y="'+(Y(z)+5)+'">'+z.toFixed(1)+'</text>').join('')}</g>
  <polygon points="${points(outline)}" fill="url(#cut)" stroke="#344744" stroke-width="3" stroke-linejoin="round"/>
  <polyline points="${points([foot,previous,rim])}" stroke="#ad522f" stroke-width="4" stroke-dasharray="10 7" fill="none"/>
  <polygon points="${points(water)}" fill="url(#blue)" stroke="#206c72" stroke-width="2"/>
  <path d="M${X(.73)} ${Y(surface)}H${X(.87624)}" stroke="#ad522f" stroke-width="3" stroke-dasharray="9 6"/>
  <g font-size="19">
    <text x="128" y="221" font-weight="bold">Water surface</text>
    <text x="128" y="246">Z = 1.300 m</text>
    <path d="M280 236H365L400 290" fill="none" stroke="#206c72" stroke-width="2"/>
    <text x="558" y="201" font-weight="bold">New contact</text>
    <text x="558" y="226">R ≈ ${newWidth} mm</text>
    <path d="M712 212L${X(.724)} ${Y(surface)}" fill="none" stroke="#206c72" stroke-width="2"/>
    <circle cx="${X(.724)}" cy="${Y(surface)}" r="6" fill="#206c72"/>
    <text x="120" y="464" font-weight="bold">Inner shoulder</text>
    <text x="120" y="490">Raised 89 mm</text>
    <path d="M310 459L${X(.661)} ${Y(1.273)}" fill="none" stroke="#344744" stroke-width="2"/>
    <circle cx="${X(.661)}" cy="${Y(1.273)}" r="5" fill="#344744"/>
    <text x="1118" y="488" text-anchor="end" fill="#93401e" font-weight="bold">Earlier profile</text>
    <text x="1118" y="513" text-anchor="end" fill="#93401e">Wall at R ≈ ${oldWidth} mm</text>
    <path d="M1010 464L${X(.81)} ${Y(1.18364)}" stroke="#ad522f" fill="none" stroke-width="2"/>
    <circle cx="${X(.81)}" cy="${Y(1.18364)}" r="5" fill="#ad522f"/>
  </g>
  <g font-size="16" fill="#68695f" text-anchor="middle">${[.3,.4,.5,.6,.7,.8,.9,1].map(r=>'<path d="M'+X(r)+' 650v8" stroke="#68695f"/><text x="'+X(r)+'" y="681">'+r.toFixed(1)+'</text>').join('')}</g>
  <text x="645" y="711" text-anchor="middle" font-size="16">Radius in model metres   ·   Height at left   ·   Scales differ by axis</text>
  <rect x="0" y="735" width="1280" height="89" fill="#173c40"/>
  <text x="68" y="771" fill="#f7f3e9" font-size="20">Earlier gap  ${span(gaps)} mm</text>
  <text x="623" y="771" fill="#bde5d8" font-size="20">New overlap  ${span(joints)} mm</text>
  <text x="68" y="801" fill="#d5dfda" font-size="16">320 radial samples, 0.1 mm below the surface. The section omits the stem, rim mouldings and ripples.</text>
</g>
</svg>
`

const output = new URL('basin-section.svg', import.meta.url)
if (process.argv.includes('--write')) {
  writeFileSync(output,plate,'utf8')
} else if (readFileSync(output,'utf8')!==plate) {
  throw Error('Section is stale. Run node studies/rebuild/basin-section.mjs --write')
}
console.log('Previous gap',span(gaps),'mm. Current overlap',span(joints),'mm.')
