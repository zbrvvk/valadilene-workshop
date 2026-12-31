// Sight lines to the factory lamps from 065 and two temporary viewpoints.
// All poses are in the rebuilt town. Yaw starts at +X, pitch above horizontal.
import {readFileSync,writeFileSync} from 'node:fs'
const local = path => new URL(path,import.meta.url)
const views = JSON.parse(readFileSync(local('court-views.json'),'utf8'))
const camera = JSON.parse(readFileSync(local('../../docs/cameras.json'),'utf8'))['065']
const [sx,sy] = camera.shift
const lamps = [[-13.0345,-37.2738],[-10.69,-39.58],[-10.69,-41.22]]
const centre = [-14,-40.4]
const cup = [[.3168,.8798],[.6343,.9691],[.8892,1.1484],[.9662,1.2988],[.9648,1.4004]]
const sample = 1.20
const diff = (a,b) => a.map((x,i)=>x-b[i])
const dot = (a,b) => a.reduce((s,x,i)=>s+x*b[i],0)
const rad = a => a*Math.PI/180
const {cos,sin,hypot,round} = Math

function project({eye,yaw,pitch,lens},point) {
  const a=rad(yaw), b=rad(pitch)
  const [x,y,z]=diff(point,eye)
  const along=x*cos(a)+y*sin(a)
  const depth=along*cos(b)+z*sin(b)
  if (depth<=0) throw Error('Point behind camera')
  const scale=800*lens/(36*depth)
  return [400-800*sx+scale*(x*sin(a)-y*cos(a)),300+800*sy-scale*(z*cos(b)-along*sin(b))]
}

// Angular and translation conventions of the old fixed camera in town space.
// Validate the centre and all four corners, including the off-axis lens shift.
const rays=[camera.center_ray,...camera.frame_rays]
const pixels=[[400,300],[800,0],[800,600],[0,600],[0,0]]
const [x,y,z]=camera.location_m
if (hypot(...diff(views.saved.eye,[-14-x,-16.4-y,z]))>.00001) throw Error('065 eye changed')
rays.forEach(([x,y,z],i)=>{
  const p=views.saved.eye.map((x0,j)=>x0+[-x,-y,z][j])
  if (hypot(...diff(project(views.saved,p),pixels[i]))>.01) throw Error('Check ray '+i)
})

function clearance({eye},target) {
  const vector=diff(target,eye)
  const t=dot(diff(centre,eye),vector)/dot(vector,vector)
  if (t<=0 || t>=1) throw Error('Closest point is outside the segment')
  const distance=hypot(...centre.map((p,i)=>eye[i]+t*vector[i]-p))
  const height=eye[2]+t*(sample-eye[2])
  // Far view runs through the shell even at the inscribed radius of the
  // lower ring. The entire ray stays between the two specified heights.
  const misses=distance>Math.max(...cup.map(row=>row[0]))
  const crosses=Math.min(eye[2],sample)>cup[2][1] && Math.max(eye[2],sample)<cup[3][1] &&
                distance<cup[2][0]*cos(Math.PI/80)
  if (!(crosses || misses)) throw Error('An exact mesh test is needed for this segment')
  return {distance,height,crosses}
}

const results={}
for (const [key,view] of Object.entries(views)) {
  const {distance,height,crosses}=clearance(view,lamps[2])
  if (crosses!==(key==='far') || clearance(view,lamps[1]).crosses) throw Error('Check '+key)
  const xs=lamps.slice(1).map(p=>round(project(view,[...p,sample])[0]))
  results[key]={distance,height,crosses,xs}
  console.log(key,xs,distance.toFixed(3),height.toFixed(3),crosses?'crosses':'misses')
}

const ink='#173c40', rust='#ac4a29', green='#277b72', gold='#946428'
const fmt = n => +n.toFixed(2)
const pt = p => p.map(fmt).join(',')
const chain = p => 'M'+p.map(pt).join('L')
const line=(a,b,c,w=2) => `<path d="${chain([a,b])}" stroke="${c}" stroke-width="${w}"/>`
const disk=(p,r,color) => `<circle cx="${fmt(p[0])}" cy="${fmt(p[1])}" r="${r}" fill="${color}"/>`
const label=(x,y,title,size=22,col=ink,anchor='start') =>
  `<text x="${x}" y="${y}" font-size="${size}" fill="${col}" text-anchor="${anchor}">${title}</text>`
const ring=(view,[r,z]) => Array.from({length:80},(_,i)=>{
  const a=i*Math.PI/40
  return project(view,[centre[0]+r*cos(a),centre[1]+r*sin(a),z])
})
function hull(points) {
  const sorted=points.slice().sort(([a,b],[c,d])=>a-c||b-d)
  const half=ps=>{
    const h=[]
    for (const p of ps) {
      while (h.length>=2) {
        const [x,y]=diff(h.at(-1),h.at(-2)),[u,v]=diff(p,h.at(-1))
        if (x*v-y*u>0) break
        h.pop()
      }
      h.push(p)
    }
    return h.slice(0,-1)
  }
  return [...half(sorted),...half(sorted.reverse())]
}

function panel(key,left,top,heading) {
  const v=views[key], {xs,crosses}=results[key]
  const drawing=[]
  for (const x of [398,630]) drawing.push(`<path d="M${x} 38V562" stroke="#aaac95" stroke-width="2.5" stroke-dasharray="9 8"/>`)
  for (const [i,xy] of lamps.entries()) {
    const dotAt = z => project(v,[...xy,z])
    const tone = i===0?'#a9aca0':ink
    drawing.push(line(dotAt(0),dotAt(2.35),tone,5),disk(dotAt(0),6,tone),disk(dotAt(2.35),6,tone))
    if (i) drawing.push(disk(dotAt(sample),10,gold))
  }
  const rings=cup.map(row=>ring(v,row))
  for (let i=0;i<rings.length-1;i++) {
    const outline=hull([...rings[i],...rings[i+1]])
    drawing.push(`<path d="${chain(outline)}Z" fill="url(#stone)" stroke="#786f59" stroke-width="1.5"/>`)
  }
  drawing.push(`<path d="${chain(rings.at(-1))}Z" fill="#ded7c5" stroke="#786f59" stroke-width="2"/>`)
  if (crosses) {
    const [x,y]=project(v,[...lamps[2],sample])
    drawing.push(line([x-10,y-10],[x+10,y+10],rust,5),line([x-10,y+10],[x+10,y-10],rust,5))
  }
  return `<g transform="translate(${left} ${top})">
    ${label(0,-20,heading,24)}
    ${label(680,-20,v.lens.toFixed(1)+' mm',20,green,'end')}
    <g transform="scale(.85)" clip-path="url(#frame)">
      <rect width="800" height="600" fill="#eeeadd"/>
      ${drawing.join('\n')}
    </g>
    <rect width="680" height="510" fill="none" stroke="#969783" stroke-width="1.5"/>
    ${label(0,544,'Axis X     '+xs.join('   /   ')+' px',20)}
    ${label(680,544,crosses?'Right ray crosses stone':'Both rays miss the cup',20,crosses?rust:green,'end')}
  </g>`
}

function plan() {
  const at=([x,y])=>[50+72*(x+18.66),112-72*(y+37.92)]
  const p=at(centre), right=at(lamps[2])
  return `<g transform="translate(780 826)">
    ${label(0,-20,'04    /    Looking down',24)}
    <rect width="680" height="510" fill="#eeeadd" stroke="#969783" stroke-width="1.5"/>
    ${disk(p,fmt(.9662*72),'#bdb39a')}${disk(p,fmt(.661*72),'#ddd5c1')}
    ${line(at(views.far.eye),right,rust,3.6)}
    ${line(at(views.saved.eye),right,'#777d74',2.5)}
    ${line(at(views.near.eye),right,green,3.6)}
    ${disk(at(views.saved.eye),5,'#777d74')}
    ${disk(at(views.far.eye),8,rust)}${disk(at(views.near.eye),8,green)}
    ${disk(at(lamps[1]),8,ink)}${disk(right,8,gold)}
    ${label(34,84,'Far',22,rust)}${label(216,84,'065 + near',22,green)}
    ${label(599,209,'Left',20,ink,'end')}${label(626,389,'Right',20,gold,'end')}
    ${label(385,400,'Cup',20,ink,'middle')}
    ${line([42,452],[114,452],ink,4)}${label(78,434,'1 m',18,ink,'middle')}
    ${label(644,477,'Only the three rays to the right lamp are shown.',18,ink,'end')}
    ${label(0,544,'Cup radius ≤ 0.967 m',20)}
    ${label(680,544,'Near ray passes at '+results.near.distance.toFixed(3)+' m',20,green,'end')}
  </g>`
}

const plate = `<svg xmlns="http://www.w3.org/2000/svg" width="1520" height="1510" viewBox="0 0 1520 1510" role="img" aria-labelledby="title desc">
<title id="title">Do both lamps clear the upper cup in 065?</title>
<desc id="desc">Three projected views and a plan. The far trial brings the axes close to the guide lines, but the upper cup blocks the line to the right lamp. The near trial keeps both samples clear of the cup.</desc>
<defs>
  <clipPath id="frame"><rect width="800" height="600"/></clipPath>
  <linearGradient id="stone"><stop stop-color="#e2dccb"/><stop offset=".45" stop-color="#b1a88f"/><stop offset="1" stop-color="#8a8370"/></linearGradient>
</defs>
<rect width="1520" height="1510" fill="#f7f3e9"/>
<g font-family="DejaVu Sans,Arial,sans-serif">
  ${label(60,49,'VALADILÈNE    /    FACTORY WALK    ·    065',18)}
  <text x="60" y="110" font-size="48" fill="#173c40" font-family="Georgia,serif">The lamp behind the fountain</text>
  ${label(1460,49,'Projection study    /    CXI',18,green,'end')}
  ${panel('saved',60,191,'01    /    Saved camera')}
  ${panel('far',780,191,'02    /    Far trial')}
  ${panel('near',60,826,'03    /    Near trial')}
  ${plan()}
  <rect y="1400" width="1520" height="110" fill="#173c40"/>
  ${label(60,1442,'Gold dots mark the two lamp axes at 1.20 m. The rust cross marks the hidden point. Dashed lines are rough guides.',21,'#fff6e6')}
  ${label(60,1481,'Image coordinates refer to an 800 × 600 frame. Only the upper cup is tested. The remaining fountain and lamp details are omitted.',19,'#c2ded5')}
</g>
</svg>
`
const file=local('court-sightlines.svg')
if (process.argv.includes('--write')) writeFileSync(file,plate,'utf8')
else if (readFileSync(file,'utf8')!==plate) throw Error('Refresh court-sightlines.svg with --write')
