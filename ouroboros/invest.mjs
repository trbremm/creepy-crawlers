import assert from 'node:assert/strict'
import {mirror} from '../docs/ouroboros/learner.js'
import {choose,observe,vote} from '../docs/ouroboros/metabolism.js'
import {predict} from '../docs/ouroboros/panel.js'

const all=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
const totals=new Map()
function settle(p,t,mode,law){
  const r=predict(p,x=>+t[x],5000,mode,law)
  const errors=r.outputs.filter((v,j)=>v!==+t[j+1]).length
  return {net:r.credit-5000+1500-1000*errors,spent:5000-r.credit,errors,ask:r.q!==null}
}
let investment=0
for(const b of all.slice(1)) for(const immediate of [false,true]) for(const t of ['0000',b]){
  const key=Number(b.endsWith('111'))+String(+!immediate)
  const p=['0000',b]
  const a=settle(p,t,'active',{immediate}),w=settle(p,t,'passive',{immediate})
  investment+=a.spent+w.spent+1000*(a.errors+w.errors)
  totals.set(key,(totals.get(key)||0)+a.net-w.net)
}
const m=mirror((a,b)=>+(totals.get(String(a)+b)>0))
const tree=Object.freeze(m.tree)
console.log('120 teacher episodes, gross outlay',investment,'receipts',120*1500,totals,tree,m.tries)
for(const ask of [1200,200]) for(const immediate of [false,true]){
  const report={n:0,asks:0,falseBuy:0,missed:0,errors:0,learned:0,active:0,passive:0}
  for(const a of all.slice(1)) for(const b of all) if(a<b){
    const p=[a,b],law={tree,ask,immediate}
    let gain=0,bought=false
    for(const t of p){
      const r=settle(p,t,'learned',law)
      report.errors+=r.errors
      report.asks+=+r.ask
      bought=r.ask
      report.n++
      report.learned+=r.net
      const x=settle(p,t,'active',law),y=settle(p,t,'passive',law)
      gain+=x.net-y.net
      report.active+=x.net
      report.passive+=y.net
    }
    report.falseBuy+=+(bought && gain<=0)
    report.missed+=+(!bought && gain>0)
  }
  assert.equal(report.n,210)
  console.log(ask,immediate?'instant':'batch',report)
}

let noise=0,wait=0
for(const a of all.slice(1)) for(const b of all) if(a<b) for(const t of all){
  noise+=settle([a,b],t,'learned',{tree}).net
  wait+=settle([a,b],t,'passive',{}).net
}
console.log('unrelated 1680',noise,wait)

// Isolated investigation. The 16 inherited tables can be filtered recursively.
function episode(t,credit,limit,restore){
  const s={live:[...all],table:true,trees:{}},start=credit
  const bill=(_,v)=>{credit-=v}
  let depth=0
  function investigate(){
    if(depth===limit || s.live.length<=1 || credit<10*s.live.length+4+1200) return
    const q=choose(s,bill)
    bill('buy',1200)
    observe(s,q,+t[q],bill)
    depth++
    investigate()
  }
  investigate()
  const suspended=depth
  if(restore){
    credit+=2500
    if(restore==='erase') s.live=[...all]
    investigate()
  }
  let errors=0
  for(const x of [1,2,3]) errors+=+(+(vote(s,x,bill)>s.live.length/2)!==+t[x])
  return {suspended,depth,errors,net:credit-start-(restore?2500:0)+1500-1000*errors}
}
for(const [credit,limit,restore] of [[0,8],[1400,8],[2700,8],[4000,8],[6000,8],[6000,2],[2700,8,'keep'],[2700,8,'erase']]){
  const runs=all.map(t=>episode(t,credit,limit,restore))
  console.log({credit,limit,restore,depth:[runs[0].suspended,runs[0].depth],
    errors:runs.reduce((v,r)=>v+r.errors,0)/16,net:runs.reduce((v,r)=>v+r.net,0)/16})
}
