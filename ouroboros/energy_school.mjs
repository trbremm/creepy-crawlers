import {predict} from '../docs/ouroboros/panel.js'
import {mirror,original} from '../docs/ouroboros/learner.js'
import assert from 'node:assert/strict'

// Judge alone chooses truth. A training receipt contains only the chosen return.
const rows=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
const pairs=rows.flatMap(a=>rows.filter(b=>a<b).map(b=>[a,b]))
const family=mirror(original).layers.at(-1).filter(t=>t[0]==='0')
assert.equal(family.length,8) // complement just reverses the count
function encounter(p,t,immediate,ask,mode){
  const r=predict(p,x=>Number(t[x]),5000,mode,{immediate,ask})
  const errors=r.outputs.filter((v,j)=>v!==Number(t[j+1])).length
  assert.equal(r.outputs.length,3)
  return {net:r.credit-5000+1500-1000*errors,errors}
}
export function settle(...args){
  return encounter(...args).net
}
function random(seed){
  let x=seed
  return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}
}
function bin(p,model,bill){
  let k=0
  for(const x of model.cols){
    bill(4) // two input reads, one table lookup and an addition
    k+=Number(model.fn[2*Number(p[0][x])+Number(p[1][x])])
  }
  return k
}
export const flat={fn:'0000',cols:[]}
export function candidates(fn){
  return Array.from({length:15},(_,i)=>({fn,cols:[0,1,2,3].filter(j=>(i+1)>>j&1)}))
}
export const complete=[flat,...family.flatMap(candidates)]

export function fitMenu(log,menu,copy=0,inspect=null){
  let cost=log.length*11 // eight bits, arm, balance, random choice
  const bill=n=>cost+=n
  let best
  function fit(fn,cols){
    const m={fn,cols,loss:0}
    const groups=Array.from({length:cols.length+1},()=>[[0,0,0],[0,0,0]])
    for(const {p,arm,net} of log){
      const g=groups[bin(p,m,bill)][arm]
      const y=net+arm*1200
      g[0]++;g[1]+=y;g[2]+=y*y
      bill(10) // row access, price adjustment, count and moments
    }
    if(inspect) inspect(groups)
    m.values=groups.map(group=>group.map(([n,sum,sq])=>{
      bill(6)
      if(!n) return null
      m.loss+=sq-sum*sum/n
      return sum/n
    }))
    bill(1)
    if(!best || m.loss<best.loss) best=m
  }
  for(const {fn,cols} of menu) fit(fn,cols)
  best.cost=cost+copy
  return best
}
export function decide(p,m,price){
  let cost=4 // two estimates, subtraction, comparison
  const k=bin(p,m,n=>cost+=n)
  const [wait,buy]=m.values[k]
  return {mode:buy!==null && wait!==null && buy-wait>price?'active':'passive',cost}
}
const arms=['passive','fixed','active','clockPrice','frozen','repriced']
export function sample(seed,immediate){
  const rng=random(seed*7919), shuffle=[...pairs]
  for(let i=119;i>0;i--){
    const j=Math.floor(rng()*(i+1))
    ;[shuffle[i],shuffle[j]]=[shuffle[j],shuffle[i]]
  }
  const trainSet=shuffle.slice(0,60), test=shuffle.slice(60)
  const log=[], totals=Object.fromEntries(arms.map(a=>[a,0]))
  for(let i=0;i<1024;i++){
    const p=trainSet[Math.floor(rng()*60)],t=p[+(rng()<.5)],arm=+(rng()<.5)
    const {net,errors}=encounter(p,t,immediate,1200,arm?'active':'passive')
    log.push({p,arm,net,errors})
    for(const a of arms) totals[a]+=arms.indexOf(a)<3?settle(p,t,immediate,1200,a):net
  }
  return {log,test,totals}
}

export function run(seed,immediate,checkpoint=null,inherited=null,deploy=null){
  const {log,test,totals}=sample(seed,immediate)
  const m=inherited?fitMenu(log,[inherited],inherited.fn.length+2*inherited.cols.length):fitMenu(log,complete)
  const blind=fitMenu(log,[flat])
  for(const a of arms.slice(3)) totals[a]-=a==='clockPrice'?blind.cost:m.cost
  // The evaluator supplies error counts for retrospective repricing only.
  if(checkpoint){
    const receipts=m.values.map(()=>[[0,0,0],[0,0,0]])
    for(const {p,arm,net,errors} of log){
      const row=receipts[bin(p,m,()=>{})][arm]
      row[0]++
      row[1]+=net+1200*arm+1000*errors
      row[2]+=errors
    }
    checkpoint.push({fn:m.fn,cols:m.cols,receipts})
  }
  const policy=deploy?.(m)
  const opening={...totals}, blocks=[]
  for(const price of [200,1200]){
    const scores=Object.fromEntries(arms.map(a=>[a,0]))
    const buys={}
    for(const p of test) for(const t of p) for(const a of arms){
      let d=arms.indexOf(a)<3?{mode:a,cost:0}:decide(p,a==='clockPrice'?blind:m,a==='frozen'?1200:price)
      if(policy && a==='repriced'){
        const actual=policy(p,price)
        assert.equal(actual.mode,d.mode)
        d=actual
      }
      scores[a]+=settle(p,t,immediate,price,d.mode)-d.cost
      buys[a]=(buys[a]??0)+Number(d.mode!=='passive')
    }
    blocks.push({price,scores,buys})
    for(const a of arms) totals[a]+=100*scores[a]
  }
  const fixed=Math.max(totals.passive,totals.active,totals.fixed)
  return {seed,immediate,m,blind,opening,blocks,totals,gain:totals.repriced-fixed,
    vsPrice:totals.repriced-totals.clockPrice}
}
