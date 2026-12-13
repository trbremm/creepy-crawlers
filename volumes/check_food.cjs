const T=require('../docs/volume/plankton.js')
const {data,fresh}=require('./results/food88.json')
const assert=require('node:assert/strict')
const g=data.find(d=>d.arm==='founder'&&d.seed===29).pop[3]
const live=T.birth(g,fresh[2]), off=T.birth(g,fresh[2],'learn',false)
let still
console.log('tick  active intake  motor-off intake  active net minus twin')
while(live.t<24){
  T.step(live);T.step(off)
  assert.deepEqual(live.u,off.u)
  assert.deepEqual(live.a,off.a)
  assert(Math.abs(live.health-off.health-live.taken)<1e-10)
  if(still)T.step(still)
  else if(live.first>=0){
    still=structuredClone(live)
    still.mode='passive'
  }
  if(still)console.log(live.t,live.taken.toFixed(2),still.taken.toFixed(2),(live.health-still.health).toFixed(4))
}
assert.equal(live.touchTicks,3); assert.equal(still.touchTicks,10)
for(const d of data.filter(d=>d.arm==='fed'))for(const t of d.trials){
  t.learn.forEach((v,i)=>{
    assert.equal(v.first,t.passive[i].first)
    assert.equal(v.cloneIntake,0)
    assert(v.ticks<=t.passive[i].ticks)
  })
}
