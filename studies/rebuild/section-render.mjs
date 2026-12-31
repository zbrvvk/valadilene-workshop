// Shared orthographic renderer for measured architectural details.
// Node 20 or newer. All lengths in model metres.
import {writeFileSync} from 'node:fs'
import {deflateSync} from 'node:zlib'

const {min, max, abs, PI, sin, cos, sqrt, exp, floor}=Math
const sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]]
const add = (a, b, s = 1) => [a[0]+s*b[0], a[1]+s*b[1], a[2]+s*b[2]]
const scale = (a, s) => [s*a[0], s*a[1], s*a[2]]
const dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const cross = ([a, b, c], [x, y, z]) => [b*z-c*y, c*x-a*z, a*y-b*x]
const norm = v => scale(v, 1/sqrt(dot(v, v)))
let seed = 705
const rand = () => {seed = (Math.imul(seed, 1664525)+1013904223)>>>0; return seed/4294967296}
export function mesh() {
  const triangles = []
  function tri(a, b, c, mat) {
    const u = sub(b, a), v = sub(c, a), n = norm(cross(u, v)), r = [0, 1, 2]
    triangles.push({a, u, v, n, mat, mid:r.map(i => (a[i]+b[i]+c[i])/3), lo:r.map(i => min(a[i], b[i], c[i])), hi:r.map(i => max(a[i], b[i], c[i]))})
  }
  // Two triangular faces per polygonal strip. End cuts are for display.
  const quad = (a, b, c, d, m) => {tri(a, b, c, m); tri(a, c, d, m)}
  return {triangles, tri, quad}
}

// Split on the longest axis of the triangle centres.
function bvh(triangles) {
  const axes = [0, 1, 2], lo = axes.map(i => min(...triangles.map(t => t.lo[i]))-1e-8), hi = axes.map(i => max(...triangles.map(t => t.hi[i]))+1e-8)
  const node={lo, hi, items:null, left:null, right:null}
  if (triangles.length<6) {node.items = triangles; return node}
  const spans = axes.map(i => max(...triangles.map(t => t.mid[i]))-min(...triangles.map(t => t.mid[i])))
  const a = spans.indexOf(max(...spans)); triangles.sort((a1, a2) => a1.mid[a]-a2.mid[a])
  const k = floor(triangles.length/2)
  node.left = bvh(triangles.slice(0, k)); node.right = bvh(triangles.slice(k)); return node
}
export function scene(faces) {
  const root = bvh(faces)
  let last, dist, ox, oy, oz, dx, dy, dz, ix, iy, iz
  function cast(o, d, limit) {
    ox = o[0]; oy = o[1]; oz = o[2]; dx = d[0]; dy = d[1]; dz = d[2]
    ix = 1/(dx||1e-20); iy = 1/(dy||1e-20); iz = 1/(dz||1e-20)
    last = null; dist = limit
    visit(root)
    return last
  }
  // Slab test, then the nearest ray–triangle intersection.
  function visit(b) {
    const a = (b.lo[0]-ox)*ix, f = (b.hi[0]-ox)*ix,
    c = (b.lo[1]-oy)*iy, g = (b.hi[1]-oy)*iy, e = (b.lo[2]-oz)*iz, h = (b.hi[2]-oz)*iz
    if (max(0, min(a, f), min(c, g), min(e, h))>min(dist, max(a, f), max(c, g), max(e, h))) return
    if (!b.items) {visit(b.left); visit(b.right); return}
    for (let i = 0; i<b.items.length; i++) {
      const t = b.items[i], v = t.v, u = t.u
      const x = dy*v[2]-dz*v[1], y = dz*v[0]-dx*v[2], z = dx*v[1]-dy*v[0]
      const det = u[0]*x+u[1]*y+u[2]*z
      if (abs(det)<1e-12) continue
      const j = ox-t.a[0], k = oy-t.a[1], l = oz-t.a[2]
      const s = (j*x+k*y+l*z)/det
      if (s<0||s>1) continue
      const m = k*u[2]-l*u[1], n = l*u[0]-j*u[2], r = j*u[1]-k*u[0]
      const p = (dx*m+dy*n+dz*r)/det
      if (p<0||s+p>1) continue
      const at = (v[0]*m+v[1]*n+v[2]*r)/det
      if (at>1e-6&&at<dist) {dist = at; last = t}
    }
  }
  return {cast, distance:() => dist}
}

function render(model, width, height, samples, config, lo, hi) {
  const {cast, distance}=model
  const {spin, elevation, span, target, gate}=config
  const a = spin*PI/180, b = elevation*PI/180
  const dir = [cos(a)*cos(b), sin(a)*cos(b), -sin(b)]
  const side = [sin(a), -cos(a), 0], up = cross(side, dir)
  const origin = add(target, dir, gate?-12:-2)
  const sun = norm(gate ? [-.78, .42, 1.51] : [-.85, .35, 1.15])
  const buf = new Uint8Array(width*(hi-lo)*3)
  // Per-pixel shifted Halton sequence for image position, sky and soft shadow.
  const halton = (k, base) => {let value = 0, weight = 1/base; while (k>0) {value+=weight*(k%base); k = floor(k/base); weight/=base}return value}
  const seq = Array.from({length:samples},(_, k) => [2, 3, 5, 7, 11, 13, 17].map(base => halton(k+1, base)))
  let j = 0, dirs, offset = new Float64Array(7)
  const next = () => {const x = dirs[j]+offset[j++]; return x>=1?x-1:x}
  const background = [242, 235, 218]
  const stone = [196, 182, 151], cut = [195, 171, 128], water = [36, 119, 130], edge = [13, 86, 86]
  const plane = gate ? -.0001 : .878
  // The cut and the water are opaque to make the contact legible.
  function shade(o) {
    const t = cast(o, dir, gate?25:10)
    const p = add(o, dir, t?distance():(plane-o[2])/dir[2])
    const [x, y, z] = p
    const n = t?(dot(dir, t.n)<0?t.n:scale(t.n, -1)):[0, 0, 1]
    const mat = t?t.mat:'ground'
    const base = add(p, n, .00001)
    const ang = 2*PI*next(), zz = 2*next()-1, ha = sqrt(1-zz*zz)
    const d = norm(add(n, [cos(ang)*ha, sin(ang)*ha, zz]))
    const shadow = cast(base, d, .52)?(1-distance()/.52)**2:0
    const s = norm(add(sun, [next()-.5, next()-.5, next()-.5], gate ? .21 : .82))
    const nd = max(0, dot(n, s))
    const key = nd&&cast(base, s, gate?9:4)?0:nd
    if (!t && gate) {
      const shade = (.66+.34*key/sun[2])*(1-.75*shadow)-.012*(x+y)
      const fade = min(1, max(0, 1-(abs(y+.81)/3.25)**4))
      const hatch = abs(x)<.85?(.55+.4*(sin((x+y)*46)>0))*fade:0
      const pass = abs(abs(x)-.85)<.014 ? fade : 0
      return scale(add(add(background, [-55, -25, -25], hatch), [-111, -78, -71], pass), shade)
    }
    if (!t) {
      const shade = (.66+.34*key/sun[2])*(1-.51*shadow)-.029*(x+y)
      return scale(background, shade)
    }
    const ao = 1-.79*shadow
    const nv = max(0, -dot(dir, n))
    if (gate) {
      const reflect = norm(sub(s, dir))
      const metal = mat === 'gold'?[191, 145, 68]:mat === 'post'?[66, 85, 79]:[47, 67, 65]
      const shiny = (mat === 'gold' ? .85 : .44)*max(0, dot(reflect, n))**22
      const env = .22*max(0, dot(n, norm([.7, -1, .22])))**12
      return add(scale(metal,(.70+.24*n[2])*ao+.76*key), background, shiny+env+.15*(1-nv)**5)
    }
    if (mat === 'edge') return scale(edge, ao*(.69+key*.62))
    if (mat === 'water') {
      const tint = .85+.12*sin(13*x+2*cos(y*7))+.06*cos(21*y-4*x)
      const shine = .15+.17*max(0, cos(5*x-2*y))+.24*exp(-410*(x-y-.1)**2)
      const refl = [178, 226, 211]
      return scale(add(scale(water, 1-shine), refl, shine), ao*(.64+key*.43)*tint)
    }
    let surface = (mat === 'cut'?cut:stone)
    const vein = (x+y)*83+z*89+2.5*sin(y*36-x*17)+1.2*cos(z*43+3*sin(x*4-y*9))
    const fleck = 1+.023*sin(vein)+.018*cos(vein*.44)-.07*exp(-120*sin(vein*.17)**2)
    const stripe = (mat === 'cut'&&((x+y-z*.6+1)*116%1<.22)) ? .76:1
    const diffuse = ao*(.5+.19*n[2])+.52*key
    const rim = .105*(1-nv)**4
    return add(scale(surface, stripe*fleck*diffuse), background, rim+.12*max(0, dot(norm(sub(s, dir)), n))**24*key)
  }
  for (let y = lo; y<hi; y++)for (let x = 0; x<width; x++) {
    for (let i = 0; i<7; i++)offset[i] = rand()
    let r = 0, g = 0, b = 0
    for (let k = 0; k<samples; k++) {
      j = 0; dirs = seq[k]
      const u = ((x+next())-width*.5)*span/width, v = (height*.5-y-next())*span/width
      const c = shade(add(add(origin, side, u), up, v))
      r+=c[0]; g+=c[1]; b+=c[2]
    }
    const i = ((y-lo)*width+x)*3
    buf[i] = min(255, max(0, Math.round(r/samples)))
    buf[i+1] = min(255, max(0, Math.round(g/samples)))
    buf[i+2] = min(255, max(0, Math.round(b/samples)))
  }
  return buf
}
function pair(width, height, samples, config, lo, hi, models) {
  const a = render(models[0], width, height, samples, config, lo, hi), b = render(models[1], width, height, samples, config, lo, hi)
  const out = new Uint8Array(width*(hi-lo)*6)
  for (let i = 0; i<(hi-lo); i++) {
    const k = i*width*3
    out.set(a.subarray(k, k+3*width), k*2)
    out.set(b.subarray(k, k+3*width), k*2+3*width)
  }
  return out
}

function png(rgb, w, h, deflate) {
  const join = (...a) => {let p = 0, b = new Uint8Array(a.reduce((s, x) => s+x.length, 0)); for (let x of a) {b.set(x, p); p+=x.length}return b}
  const be = n => [n>>>24,(n>>>16)&255,(n>>>8)&255, n&255]
  const crc = new Uint32Array(256)
  for (let i = 0; i<256; i++) {let t = i; for (let j = 0; j<8; j++)t = t&1?(t>>>1)^0xedb88320:t>>>1; crc[i] = t}
  const chunk = (tag, data) => {let z = join([...tag].map(c => c.charCodeAt(0)), data), v = -1; for (let q of z)v = (v>>>8)^crc[(v^q)&255]; return join(be(data.length), z, be(v^-1))}
  const raw = new Uint8Array(h*(w*3+1)); let p = 0
  for (let y = 0; y<h; y++) {raw[p++] = 1; for (let x = 0; x<3*w; x++) {const i = y*3*w+x; raw[p++] = rgb[i]-(x>=3?rgb[i-3]:0)}}
  const z = deflate(raw)
  return join([137, 80, 78, 71, 13, 10, 26, 10], chunk('IHDR', [...be(w), ...be(h), 8, 2, 0, 0, 0]), chunk('IDAT', z), chunk('IEND', []))
}

export function draw(geometry, config, w, h, samples = 40) {
  const models = [false, true].map(v => scene(geometry(v)))
  const rgb = new Uint8Array(w*h*6)
  for (let lo = 0; lo<h; lo+=18) {
    seed = 705+lo*83
    rgb.set(pair(w, h, samples, config, lo, min(lo+18, h), models), lo*w*6)
  }
  return rgb
}

export function save(geometry, config, w, h) {
  const output = process.argv[2]
  if (!output) return
  if (!output.endsWith('.png') || process.argv.length !== 3) throw Error('Choose a new .png path')
  const rgb = draw(geometry, config, w, h)
  writeFileSync(output, png(rgb, w*2, h, deflateSync),{flag:'wx'})
}
