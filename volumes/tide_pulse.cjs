// Force one motor cell's mechanical output for one tick, without changing its neural state.
const T=require('../docs/volume/tide.js'), data=require('./results/tide85.json')
const g=data.find(d=>d.arm==='learn').pop[0]
for(const seed of [871144,243271,669294,983316]){
  const b=T.birth(g,seed)
  const read=(x,c)=>x.u[c.p]*(1-c.f)+x.u[c.q]*c.f
  let c
  while(b.health>0){
    if(b.t>=48 && (c=b.cells.find(v=>v.motor && read(b,v)>.17))) break
    T.step(b,2.4)
  }
  if(!c){console.log(seed,'no encounter');continue}
  const a=structuredClone(b), start=b.t, before=read(b,c)
  T.step(b,2.4)
  const drive=b.muscle.slice(), amp=1-b.a[b.cells.indexOf(c)]
  drive[c.p]+=amp*(1-c.f)/Math.max(1,b.weight[c.p])
  drive[c.q]+=amp*c.f/Math.max(1,b.weight[c.q])
  T.step(a,2.4,-1,drive)
  const delta=[read(a,c)-read(b,c)]
  for(let k=1;k<16;k++){
    T.step(a,2.4);T.step(b,2.4);delta.push(read(a,c)-read(b,c))
  }
  console.log({seed,start,before,delta,net:a.health-b.health,damageSaved:b.damage-a.damage,cost:a.energy-b.energy})
}
