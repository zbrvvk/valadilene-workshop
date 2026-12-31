// Fixed panels in the CX and CXI studies. Ornamental parts are omitted.
// Local coordinates are town Y relative to the opening, then -X relative
// to the line of the posts, then town Z. Gold identifies the 24 finials.
import {mesh, scene, save} from './section-render.mjs'
const {PI, cos, sin}=Math
const add = (a, b) => a.map((x, i) => x+b[i])

function geometry(fit) {
  const {triangles, tri, quad}=mesh()
  function turn(start, profile, n, mat, sideways = false) {
    let prev
    for (let i = 0; i<=n; i++) {
      const theta = 2*PI*i/n
      const ring = profile.map(([r, z]) => add(start, sideways?[z, r*sin(theta), r*cos(theta)]:[r*cos(theta), r*sin(theta), z]))
      if (i) for (let j = 1; j<profile.length; j++) {
        if (profile[j-1][0] === 0)tri(prev[j-1], ring[j], prev[j], mat)
        else if (profile[j][0] === 0)tri(prev[j-1], ring[j-1], prev[j], mat)
        else quad(prev[j-1], ring[j-1], ring[j], prev[j], mat)
      }
      prev = ring
    }
  }
  const ball = Array.from({length:9},(_, i) => [i === 0||i === 8?0:.039*sin(PI*i/8), -.039*cos(PI*i/8)])
  const cyl = (r, z, h) => [[0, z], [r, z], [r, h], [0, h]]
  const shift = fit?0:.088, front = fit?0:-1.687
  for (const s of [-1, 1]) {
    turn([s*1.092, 0, 0], cyl(.12, 0, 3.96), 28, 'post')
    for (let i = 0; i<12; i++) {
      const x = shift+s*(fit?1.29+2.26*i/11:1.027+.236*i)
      turn([x, front, 0], cyl(.019, 0, 2.411), 12, 'iron')
      turn([x, front, 2.437], ball, 14, 'gold')
    }
    for (const z of [.147, 1.725, 2.221]) {
      turn([shift, front, z], cyl(.033, s*(fit?1.157:1.02), s*(fit?3.59:3.67)), 7, 'iron', true)
    }
  }
  return triangles
}

for (const fit of [false, true]) {
  const triangles = geometry(fit)
  const points = triangles.filter(t => t.mat !== 'post').flatMap(t => [t.a, add(t.a, t.u), add(t.a, t.v)])
  const y = points.map(p => p[1])
  const mid = (Math.min(...y)+Math.max(...y))/2
  if (Math.abs(mid-(fit?0:-1.687))>1e-6) throw Error('Check the fence position')
  if (!triangles.every(t => t.n.every(Number.isFinite))) throw Error('Invalid face')
  // Trace through all six rails where they enter the nominal post cylinders.
  // The earlier panels cross the same test positions only at the old depth.
  const panel = scene(triangles.filter(t => t.mat === 'iron'))
  for (const side of [-1, 1]) {
    for (const z of [.147, 1.725, 2.221]) {
      for (const y of [-1.687, 0]) {
        const p = [side*1.19, y, z+.07]
        const hit = panel.cast(p, [0, 0, -1], .14)
        if (Boolean(hit) !== (fit === (y === 0))) throw Error('Check the rail ends')
      }
    }
  }
  console.log(fit?'CXI':'CX', triangles.length, 'triangles, panel depth', mid.toFixed(3))
}
save(geometry,{spin:55, elevation:20, span:8.96, target:[0, -.82, 1.76], gate:true}, 800, 540)
