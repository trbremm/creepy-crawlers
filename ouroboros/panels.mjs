// External fixture and judge. Run node ouroboros/panels.mjs
import assert from 'node:assert/strict'
import {mirror,read,original} from '../docs/ouroboros/learner.js'
import {gate,teacher} from '../docs/ouroboros/metabolism.js'

const bits=[0,1], jobs=[1,2,3]
const family=mirror(original).layers[1]
const pairs=family.map(h=>[h,[...h].map(b=>1-b).join('')]).filter(([a,b])=>a<b && family.includes(b))
assert.equal(pairs.length,5)
for(const a of bits) for(const b of bits) assert.equal(read(gate.tree,{a,b}),teacher(a,b))

import {predict} from '../docs/ouroboros/panel.js'
function judge(pair,truth,credit,mode,law={}){
  const r=predict(pair,x=>+truth[x],credit,mode,law)
  const errors=r.outputs.filter((v,i)=>v!==+truth[jobs[i]]).length
  const income=r.outputs.length*(law.pay??500)
  const end=r.credit+income-errors*1000
  assert.equal(credit+income-1000*errors-Object.values(r.costs).reduce((a,b)=>a+b,0),end)
  return {...r,errors,end}
}
const all=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
function compare(name,worlds,law={}){
  for(const mode of ['active','value','passive','fixed','random','cache','direct','discard','shuffle','coin','zero','idle']){
    let n=0,net=0,wrong=0,bought=0
    for(const [pair,t] of worlds) for(let k=0;k<8;k++){
      const r=judge(pair,t,5000,mode,{...law,random:k%4,fake:k%2,coin:all[k]})
      const b=judge(pair,t,5000,'teacher',law)
      if(mode==='active') assert.deepEqual(r,b)
      n++;net+=r.end-5000;wrong+=r.errors;bought+=+(r.q!==null)
    }
    console.log(name,mode,'mean net',+(net/n).toFixed(3),'errors',+(wrong/n).toFixed(3),'asks',bought/n)
  }
}
const stable=pairs.flatMap(p=>p.map(t=>[p,t]))
const trained=mirror(teacher)
assert.deepEqual(trained.tree,gate.tree)
console.log('gate',gate.tree,'offers',trained.tries,'panels',pairs)
compare('batch',stable)
compare('instant',stable,{immediate:true})
compare('uncorrelated',pairs.flatMap(p=>all.map(t=>[p,t])))
compare('exception',stable.map(([p,t])=>[p,t.slice(0,3)+(1-t[3])]))
compare('high rent',stable,{rent:40})
compare('cheap',stable,{ask:200})
// Two ordinary independent draws from each habitat, including duplicate histories.
compare('uncurated',pairs.flatMap(p=>p.flatMap(a=>p.flatMap(b=>p.map(t=>[[a,b],t])))))
compare('all pairs',all.flatMap(a=>all.filter(b=>a<b).flatMap(b=>[a,b].map(t=>[[a,b],t]))))
compare('all immediate',all.flatMap(a=>all.filter(b=>a<b).flatMap(b=>[a,b].map(t=>[[a,b],t]))),{immediate:true})
console.log('sample',judge(pairs[1],pairs[1][1],1500,'active'))

// Two different environments. Replay identical second opportunities with changed reserves.
for(const start of [1300,1500,2500,5000]) {
  const sums={}
  let n=0,enabled=0,lost=0
  for(const [p,t] of stable) for(const [p2,t2] of stable){
    if(p===p2) continue
    n++
    const a=judge(p,t,start,'active'), b=judge(p,t,start,'passive')
    const saving=a.end-b.end
    const funds={active:a.end,removed:b.end,withdraw:a.end-Math.max(0,saving),
      subsidy:b.end+Math.max(0,saving),local:start/2,delayed:a.credit-1000*a.errors}
    const outcomes={}
    for(const [key,c] of Object.entries(funds)){
      const r=judge(p2,t2,c,'active')
      const row=sums[key]??={asks:0,errors:0,second:0}
      row.asks+=+(r.q!==null);row.errors+=r.errors;row.second+=r.end-c
      outcomes[key]=r.q!==null
    }
    enabled+=+(outcomes.active&&!outcomes.removed)
    lost+=+(!outcomes.active&&outcomes.removed)
  }
  console.log({start,n,enabled,lost,sums})
}
