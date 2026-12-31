// Section model of the two fountain profiles. Node 20+, no dependencies.
// Run with no arguments to check the geometry, or give a new output PNG.
// This projects the measured rings, not the full town or its Blender shaders.
import {mesh, scene, save} from './section-render.mjs'
const {min, max, sin, cos, PI}=Math

function geometry(late) {
  const {triangles, tri, quad}=mesh()
  const stone = [[.3168, .8798], [.6343, .9691], [.8892, 1.1484], [.9662, 1.2988], [.9648, 1.4004], late ? [.661, 1.273]:[.81, 1.18364], [.486, 1.0108]]
  const water = [[.28, 1.27868], [late ? .68:.87624, 1.27868], [late ? .73:.87624, 1.29956], [.28, 1.29956]]
  for (const [curve, count, m] of [[stone, 80, 'stone'], [water, 96, 'water']]) {
    let prev = null
    for (let k = 0; k<=count/4; k++) {
      const a = 2*PI*k/count, ring = curve.map(([r, z]) => [cos(a)*r, sin(a)*r, z])
      if (prev)for (let i = 0; i<ring.length; i++) {
        const j = (i+1)%ring.length
        if (!j&&m === 'stone'&&!late) continue
        quad(prev[i], ring[i], ring[j], prev[j], m)
      }
      if (k === 0||k === count/4) {
        if (m === 'stone') {
          const [a, b, c, d, e, f, g] = ring
          tri(a, b, g, 'cut'); tri(b, c, g, 'cut'); tri(c, f, g, 'cut'); tri(c, d, f, 'cut'); tri(d, e, f, 'cut')
        }else quad(...ring, 'edge')
      }
      prev = ring
    }
  }
  return triangles
}
function measure(late) {
  const faces = geometry(late)
  const stone = scene(faces.filter(t => t.mat === 'stone'))
  const water = scene(faces.filter(t => t.mat === 'water'))
  const gaps = []
  for (let i = 0; i<80; i++) {
    const a = (i+.5)*PI/160, d = [cos(a), sin(a), 0]
    const start = [.52*d[0], .52*d[1], 1.29946]
    if (!stone.cast(start, d, .45) || !water.cast(start, d, .45)) throw Error('Missing surface')
    gaps.push(1000*(stone.distance()-water.distance()))
  }
  const range = [min(...gaps), max(...gaps)]
  if (!(late ? range[0]>-6.2 && range[1]<-5.4 : range[0]>15.8 && range[1]<16.7))
    throw Error('Check the waterline')
  return [faces.length, ...range]
}

for (const late of [false, true]) {
  const [count, low, high] = measure(late)
  console.log(late?'CXII':'CXI', count, 'triangles, signed gap in mm', low.toFixed(3), high.toFixed(3))
}

save(geometry,{spin:42, elevation:30, span:1.615, target:[.39, .39, 1.17]}, 640, 432)
