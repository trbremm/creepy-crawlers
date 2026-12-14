const H=require('../docs/volume/habitats.js'),assert=require('node:assert/strict')
const rows=require('./results/habitats90.json').filter(d=>!d.g.uniform)
const rest=(b,t=100)=>{for(let i=0;i<t;i++)b.step(null)}
const ray=a=>[Math.cos(a),Math.sin(a),0]
const error=(b,target)=>Math.acos(Math.min(1,Math.max(-1,H.dot(b.h,target))))*180/Math.PI
function expose(b,cue,level){
  let peak=0
  for(let i=0;i<(b.kind==='polyp'?30:72);i++){
    b.step(b.kind==='polyp'&&i>=8?null:cue,level)
    peak=Math.max(peak,1-Math.max(...b.length))
  }
  return b.kind==='polyp'?peak:error(b,cue)
}
function twin(b,g){
  const copy=H.create(g,b.kind)
  for(const k of Object.keys(b))if(k!=='net'&&k!=='step')copy[k]=structuredClone(b[k])
  for(const c of b.net.cells)for(const k of ['signal','next','fatigue','peak','sensitivity'])
    copy.net.cells[c.id][k]=c[k]
  return copy
}
function run({kind,seed,g}){
  const before=JSON.stringify(g), polyp=kind==='polyp', weak=polyp?.02:.03
  const b=H.create(g,kind,'live',.46),control=H.create(g,kind,'live',.46)
  b.net.plastic.enabled=true
  const training=[],exposed=new Set(),fixed=H.create(g,kind,"motor",.46)
  fixed.net.plastic.enabled=true
  const step=b.step
  b.step=(...args)=>{step(...args);b.input.forEach((v,i)=>{if(v>0)exposed.add(i)})}
  for(let j=0;j<5;j++){
    const cue=polyp?1.4:ray(j%2?-1:1)
    training.push([expose(b,cue,weak),expose(control,cue,weak)])
    expose(fixed,cue,weak);rest(fixed);rest(b);rest(control)
  }
  const gains=b.net.cells.filter(c=>c.read).map(c=>c.sensitivity)
  assert(b.net.cells.filter(c=>c.read&&!exposed.has(c.patch)).every(c=>c.sensitivity===1))
  if(polyp)assert(fixed.net.cells.filter(c=>c.read&&c.patch!==1).every(c=>c.sensitivity===1))
  const tests={}
  for(const [name,level] of Object.entries({weak,strong:.85,tiny:.004})){
    // Freeze the readout for one probe so updates within that probe cannot help.
    const cue=polyp?1.4:ray(Math.atan2(b.h[1],b.h[0])+1.2)
    const learned=twin(b,g),erased=twin(b,g),high=twin(b,g)
    erased.net.forget()
    for(const c of high.net.cells)if(c.read)c.sensitivity=16
    tests[name]=[learned,erased,high].map(x=>expose(x,cue,level))
  }
  const switchBack=[]
  for(let i=0;i<4;i++){
    const cue=polyp?1.4:ray(Math.atan2(b.h[1],b.h[0])+1.2)
    const locked=twin(b,g)
    const active=expose(b,cue,.85), frozen=expose(locked,cue,.85)
    rest(b)
    switchBack.push([active,frozen,b.net.cells.find(c=>c.read&&c.patch===1).sensitivity])
  }
  assert.equal(JSON.stringify(g),before)
  assert(H.create(g,kind).net.cells.every(c=>c.sensitivity===1))
  return {kind,seed,training,gains,exposed:[...exposed],tests,switchBack}
}
for(const row of rows)console.log(JSON.stringify(run(row),(k,v)=>typeof v==='number'?+v.toFixed(5):v))
