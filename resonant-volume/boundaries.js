'use strict'
const {field,tau}=require('./field')
const assert=require('node:assert/strict')
const f=field(), piston=field({d:0})
// Uniform phase at each point permits a common oscillator for the DC map.
// For the strip estimate, recover the unshifted grid with R=1.
function aperture(h,n,global=false){
  const x=global?0:.13,y=global?0:-.09
  let area=0,edge=0
  for(let k=0;k<32;k++){
    const t=k/32,r=Math.cos(tau*t),s=.18*r
    for(let j=0;j<n;j++){
      const b=y+h*((2*j+1)/n-1)
      for(let i=0;i<n;i++){
        const u=(i+.5)/n
        area+=piston(x+h*(2*u-1),b,t)
        edge+=r*s/(2*h)*(piston(x+h+s*u,b,0,'overlay')-piston(x-h+s*u,b,0,'overlay'))
      }
    }
  }
  area/=32*n*n
  edge/=32*n*n
  return {x,y,h,n,area,edge,drive:.2+area}
}
// Symplectic Euler, unit masses. A single impulse sets initial velocity.
function pulse(link,wrap,hz,source=8){
  const q=new Float64Array(33),v=q.slice(),trace=[]
  v[source]=f(.13,-.09,0)
  for(let step=0;step<=40*hz;step++){
    if(step%(hz/8)===0)trace.push([step/hz,q[source],q[16],q[32],q.reduce((a,b)=>a+b)/33])
    for(let i=0;i<32+Number(wrap);i++){
      const j=(i+1)%33,force=(q[j]-q[i])*(i===12?link:1)
      v[i]+=force/hz
      v[j]-=force/hz
    }
    for(let i=0;i<33;i++)q[i]+=v[i]/hz
  }
  return {link,wrap,hz,trace}
}
if(require.main!==module)module.exports=pulse
else {
const windows=[],waves=[]
for(const n of [128,256]){
  for(const h of [.025,.05,.1,.15,.2,.3,.4,.5,.6,.7,.8])windows.push(aperture(h,n))
  windows.push(aperture(1,n,true))
}
for(const hz of [32,64])for(const link of [1,.1])for(const wrap of [false,true])waves.push(pulse(link,wrap,hz))
require('fs').writeFileSync('boundaries.json',JSON.stringify({windows,waves}))
console.table(windows.slice(-12).map(({h,drive,area,edge})=>({h,drive,error:area-edge})))
for(let i=0;i<8;i+=4){
  const [a,b,c,d]=waves.slice(i,i+4).map(w=>w.trace)
  for(const t of [14,24,40]){
    const j=t*8
    console.log(t,'link',a[j][1]-c[j][1],'ends',a[j][1]-b[j][1],'ends weak',c[j][1]-d[j][1],
      'max early ends',Math.max(...a.slice(0,j+1).map((p,k)=>Math.abs(p[1]-b[k][1]))))
  }
}
for(const w of waves)for(const p of w.trace)assert.ok(Math.abs(p[4]-p[0]*f(.13,-.09,0)/33)<1e-10)
for(const w of windows.slice(-12))assert.ok(Math.abs(w.area-w.edge)<.0001)
}
