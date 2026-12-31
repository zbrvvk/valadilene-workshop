// Section model of the two fountain profiles. Node 20+, no dependencies.
// Run with no arguments to check the geometry, or give a new output PNG.
// This projects the measured rings, not the full town or its Blender shaders.
import {writeFileSync} from 'node:fs'
import {deflateSync} from 'node:zlib'

const {min,max,abs,PI,sin,cos,sqrt,exp,floor}=Math
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]]
const add=(a,b,s=1)=>[a[0]+s*b[0],a[1]+s*b[1],a[2]+s*b[2]]
const scale=(a,s)=>[s*a[0],s*a[1],s*a[2]]
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const norm=v=>scale(v,1/sqrt(dot(v,v)))
let seed=705
const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function geometry(late){
 const triangles=[]
 function tri(a,b,c,mat) {
 const u=sub(b,a),v=sub(c,a),n=norm(cross(u,v)),r=[0,1,2]
 triangles.push({a,u,v,n,mat,mid:r.map(i=>(a[i]+b[i]+c[i])/3),lo:r.map(i=>min(a[i],b[i],c[i])),hi:r.map(i=>max(a[i],b[i],c[i]))})
 }
 // Two triangular faces per polygonal strip. End cuts are for display.
 const quad=(a,b,c,d,m)=>{tri(a,b,c,m);tri(a,c,d,m)}
 const stone=[[.3168,.8798],[.6343,.9691],[.8892,1.1484],[.9662,1.2988],[.9648,1.4004],late ? [.661,1.273]:[.81,1.18364],[.486,1.0108]]
 const water=[[.28,1.27868],[late ? .68:.87624,1.27868],[late ? .73:.87624,1.29956],[.28,1.29956]]
 for(const [curve,count,m] of [[stone,80,'stone'],[water,96,'water']]){
 let prev=null
 for(let k=0;k<=count/4;k++){
 const a=2*PI*k/count, ring=curve.map(([r,z])=>[cos(a)*r,sin(a)*r,z])
 if(prev)for(let i=0;i<ring.length;i++){
 const j=(i+1)%ring.length
 if(!j&&m==='stone'&&!late)continue
 quad(prev[i],ring[i],ring[j],prev[j],m)
 }
 if(k===0||k===count/4) {
 if(m==='stone'){
 const [a,b,c,d,e,f,g]=ring
 tri(a,b,g,'cut');tri(b,c,g,'cut');tri(c,f,g,'cut');tri(c,d,f,'cut');tri(d,e,f,'cut')
 }else quad(...ring,'edge')
 }
 prev=ring
 }
 }
 return triangles
}
// Split on the longest axis of the triangle centres.
function bvh(triangles){
 const axes=[0,1,2],lo=axes.map(i=>min(...triangles.map(t=>t.lo[i]))-1e-8),hi=axes.map(i=>max(...triangles.map(t=>t.hi[i]))+1e-8)
 const node={lo,hi,items:null,left:null,right:null}
 if(triangles.length<6){node.items=triangles;return node}
 const spans=axes.map(i=>max(...triangles.map(t=>t.mid[i]))-min(...triangles.map(t=>t.mid[i])))
 const a=spans.indexOf(max(...spans));triangles.sort((a1,a2)=>a1.mid[a]-a2.mid[a])
 const k=floor(triangles.length/2)
 node.left=bvh(triangles.slice(0,k));node.right=bvh(triangles.slice(k));return node
}
function scene(late,only=null) {
 const root=bvh(geometry(late).filter(t=>!only || t.mat===only))
 let last,dist,ox,oy,oz,dx,dy,dz,ix,iy,iz
 function cast(o,d,limit){
  ox=o[0];oy=o[1];oz=o[2];dx=d[0];dy=d[1];dz=d[2]
  ix=1/(dx||1e-20);iy=1/(dy||1e-20);iz=1/(dz||1e-20)
  last=null;dist=limit
  visit(root)
  return last
 }
 // Slab test, then the nearest ray–triangle intersection.
 function visit(b){
 const a=(b.lo[0]-ox)*ix,f=(b.hi[0]-ox)*ix,
 c=(b.lo[1]-oy)*iy,g=(b.hi[1]-oy)*iy,e=(b.lo[2]-oz)*iz,h=(b.hi[2]-oz)*iz
 if(max(0,min(a,f),min(c,g),min(e,h))>min(dist,max(a,f),max(c,g),max(e,h)))return
 if(!b.items){visit(b.left);visit(b.right);return}
 for(let i=0;i<b.items.length;i++){
 const t=b.items[i],v=t.v,u=t.u
 const x=dy*v[2]-dz*v[1],y=dz*v[0]-dx*v[2],z=dx*v[1]-dy*v[0]
 const det=u[0]*x+u[1]*y+u[2]*z
 if(abs(det)<1e-12)continue
 const j=ox-t.a[0],k=oy-t.a[1],l=oz-t.a[2]
 const s=(j*x+k*y+l*z)/det
 if(s<0||s>1)continue
 const m=k*u[2]-l*u[1],n=l*u[0]-j*u[2],r=j*u[1]-k*u[0]
 const p=(dx*m+dy*n+dz*r)/det
 if(p<0||s+p>1)continue
 const at=(v[0]*m+v[1]*n+v[2]*r)/det
 if(at>1e-6&&at<dist){dist=at;last=t}
 }
 }
 return {cast,distance:()=>dist}
}


function measure(late) {
 const faces=geometry(late)
 const stone=scene(late,'stone'),water=scene(late,'water')
 const gaps=[]
 for(let i=0;i<80;i++){
   const a=(i+.5)*PI/160, d=[cos(a),sin(a),0]
   const start=[.52*d[0],.52*d[1],1.29946]
   if(!stone.cast(start,d,.45) || !water.cast(start,d,.45)) throw Error('Missing surface')
   gaps.push(1000*(stone.distance()-water.distance()))
 }
 const range=[min(...gaps),max(...gaps)]
 if(!(late ? range[0]>-6.2 && range[1]<-5.4 : range[0]>15.8 && range[1]<16.7))
   throw Error('Check the waterline')
 return [faces.length,...range]
}

function render(late,width,height,samples,config,lo,hi) {
 const {cast,distance}=scene(late)
 const {spin=45,elevation=28,span=1.62,target=[.385,.385,1.18]}=config
 const a=spin*PI/180,b=elevation*PI/180
 const dir=[cos(a)*cos(b),sin(a)*cos(b),-sin(b)]
 const side=[sin(a),-cos(a),0],up=cross(side,dir)
 const origin=add(target,dir,-2)
 const sun=norm([-.85,.35,1.15])
 const buf=new Uint8Array(width*(hi-lo)*3)
 // Per-pixel shifted Halton sequence for image position, sky and soft shadow.
 const halton=(k,base)=>{let value=0,weight=1/base;while(k>0){value+=weight*(k%base);k=floor(k/base);weight/=base}return value}
 const seq=Array.from({length:samples},(_,k)=>[2,3,5,7,11,13,17].map(base=>halton(k+1,base)))
 let j=0,dirs,offset=new Float64Array(7)
 const next=()=>{const x=dirs[j]+offset[j++];return x>=1?x-1:x}
 const background=[242,235,218]
 const stone=[196,182,151],cut=[195,171,128],water=[36,119,130],edge=[13,86,86]
 const plane=.878
 // The cut and the water are opaque to make the contact legible.
 function shade(o) {
 const t=cast(o,dir,10)
 const p=add(o,dir,t?distance():(plane-o[2])/dir[2])
 const [x,y,z]=p
 const n=t?(dot(dir,t.n)<0?t.n:scale(t.n,-1)):[0,0,1]
 const mat=t?t.mat:'ground'
 const base=add(p,n,.00001)
 const ang=2*PI*next(),zz=2*next()-1,ha=sqrt(1-zz*zz)
 const d=norm(add(n,[cos(ang)*ha,sin(ang)*ha,zz]))
 const shadow=cast(base,d,.52)?(1-distance()/.52)**2:0
 const s=norm(add(sun,[next()-.5,next()-.5,next()-.5],.82))
 const nd=max(0,dot(n,s))
 const key=nd&&cast(base,s,4)?0:nd
 if(!t){
 const shade=(.66+.34*key/sun[2])*(1-.51*shadow)-.029*(x+y)
 return scale(background,shade)
 }
 const ao=1-.79*shadow
 const nv=max(0,-dot(dir,n))
 if(mat==='edge')return scale(edge,ao*(.69+key*.62))
 if(mat==='water'){
 const tint=.85+.12*sin(13*x+2*cos(y*7))+.06*cos(21*y-4*x)
 const shine=.15+.17*max(0,cos(5*x-2*y))+.24*exp(-410*(x-y-.1)**2)
 const refl=[178,226,211]
 return scale(add(scale(water,1-shine),refl,shine),ao*(.64+key*.43)*tint)
 }
 let surface=(mat==='cut'?cut:stone)
 const vein=(x+y)*83+z*89+2.5*sin(y*36-x*17)+1.2*cos(z*43+3*sin(x*4-y*9))
 const fleck=1+.023*sin(vein)+.018*cos(vein*.44)-.07*exp(-120*sin(vein*.17)**2)
 const stripe=(mat==='cut'&&((x+y-z*.6+1)*116%1<.22)) ? .76:1
 const diffuse=ao*(.5+.19*n[2])+.52*key
 const rim=.105*(1-nv)**4
 return add(scale(surface,stripe*fleck*diffuse),background,rim+.12*max(0,dot(norm(sub(s,dir)),n))**24*key)
 }
 for(let y=lo;y<hi;y++)for(let x=0;x<width;x++){
 for(let i=0;i<7;i++)offset[i]=rand()
 let r=0,g=0,b=0
 for(let k=0;k<samples;k++){
 j=0;dirs=seq[k]
 const u=((x+next())-width*.5)*span/width,v=(height*.5-y-next())*span/width
 const c=shade(add(add(origin,side,u),up,v))
 r+=c[0];g+=c[1];b+=c[2]
 }
 const i=((y-lo)*width+x)*3
 buf[i]=min(255,max(0,Math.round(r/samples)))
 buf[i+1]=min(255,max(0,Math.round(g/samples)))
 buf[i+2]=min(255,max(0,Math.round(b/samples)))
 }
 return buf
}
function pair(width,height,samples,config,lo,hi) {
 const a=render(false,width,height,samples,config,lo,hi),b=render(true,width,height,samples,config,lo,hi)
 const out=new Uint8Array(width*(hi-lo)*6)
 for(let i=0;i<(hi-lo);i++) {
 const k=i*width*3
 out.set(a.subarray(k,k+3*width),k*2)
 out.set(b.subarray(k,k+3*width),k*2+3*width)
 }
 return out
}

function png(rgb,w,h,deflate){
 const join=(...a)=>{let p=0,b=new Uint8Array(a.reduce((s,x)=>s+x.length,0));for(let x of a){b.set(x,p);p+=x.length}return b}
 const be=n=>[n>>>24,(n>>>16)&255,(n>>>8)&255,n&255]
 const crc=new Uint32Array(256)
 for(let i=0;i<256;i++){let t=i;for(let j=0;j<8;j++)t=t&1?(t>>>1)^0xedb88320:t>>>1;crc[i]=t}
 const chunk=(tag,data)=>{let z=join([...tag].map(c=>c.charCodeAt(0)),data),v=-1;for(let q of z)v=(v>>>8)^crc[(v^q)&255];return join(be(data.length),z,be(v^-1))}
 const raw=new Uint8Array(h*(w*3+1));let p=0
 for(let y=0;y<h;y++){raw[p++]=1;for(let x=0;x<3*w;x++){const i=y*3*w+x;raw[p++]=rgb[i]-(x>=3?rgb[i-3]:0)}}
 const z=deflate(raw)
 return join([137,80,78,71,13,10,26,10],chunk('IHDR',[...be(w),...be(h),8,2,0,0,0]),chunk('IDAT',z),chunk('IEND',[]))
}

for (const late of [false,true]) {
 const [count,low,high]=measure(late)
 console.log(late?'CXII':'CXI', count,'triangles, signed gap in mm',low.toFixed(3),high.toFixed(3))
}

const output=process.argv[2]
if(output){
 if (!output.endsWith('.png') || process.argv.length!==3) throw Error('Choose a new .png path')
 const w=640, h=432, samples=40
 const config={spin:42,elevation:30,span:1.615,target:[.39,.39,1.17]}
 const rgb=new Uint8Array(w*h*6)
 for(let lo=0;lo<h;lo+=18){
   seed=705+lo*83
   rgb.set(pair(w,h,samples,config,lo,lo+18),lo*w*6)
 }
 writeFileSync(output,png(rgb,w*2,h,deflateSync),{flag:'wx'})
}
