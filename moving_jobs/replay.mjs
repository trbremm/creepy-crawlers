import assert from 'node:assert/strict'
import {run} from '../ouroboros/energy_school.mjs'
import {predict} from '../docs/ouroboros/panel.js'
import {mirror,original} from '../docs/ouroboros/learner.js'

// Preserve the physical pair, orientation, predictor and feedback. Swap two
// feature wires at both ports. Do not re-sort either row after the swap.
function view(pair,swap) {
  return pair.map(row=>{
    const bits=[...row]
    ;[bits[0],bits[swap]]=[bits[swap],bits[0]]
    return bits.join('')
  })
}
function settle(p,t,arm,ask) {
  const r=predict(p,x=>+t[x],5000,arm?'active':'passive',{immediate:false,ask})
  return r.credit-5000+1500-1000*r.outputs.filter((v,j)=>v!==+t[j+1]).length
}

// The original school keeps its sampler and fitter private. Mirror just the
// batch experiment and check models, costs, purchases and scores against run.
function sample(seed) {
  let x=seed*7919
  function random() {
    x^=x<<13
    x^=x>>>17
    x^=x<<5
    return (x>>>0)/4294967296
  }
  const rows=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
  const pairs=rows.flatMap(a=>rows.filter(b=>a<b).map(b=>[a,b]))
  for(let i=pairs.length-1;i>0;i--){
    const j=Math.floor(random()*(i+1))
    ;[pairs[i],pairs[j]]=[pairs[j],pairs[i]]
  }
  const log=Array.from({length:1024},()=>{
    const p=pairs[Math.floor(random()*60)],t=p[+(random()<.5)],arm=+(random()<.5)
    return {p,arm,net:settle(p,t,arm,1200)}
  })
  return {log,test:pairs.slice(60)}
}

function count(p,{fn,cols}) {
  return cols.reduce((n,i)=>n+Number(fn[2*Number(p[0][i])+Number(p[1][i])]),0)
}
const flat={fn:'0000',cols:[]}
const subsets=Array.from({length:15},(_,i)=>[0,1,2,3].filter(j=>(i+1)>>j&1))
const candidates=fn=>subsets.map(cols=>({fn,cols}))
const family=mirror(original).layers.at(-1).filter(t=>t[0]==='0')
const parent=run(1,false).m
const gene={fn:parent.fn,cols:parent.cols}
const menus={
  price:[[flat],0],
  inherited:[[gene],10],
  full:[[flat,...family.flatMap(candidates)],0],
  subsets:[[flat,...candidates(gene.fn)],4],
  triples:[candidates(gene.fn).filter(m=>m.cols.length===gene.cols.length),10]
}
function train(log,[menu,copy]) {
  let best,cost=copy+11*log.length
  for(const m of menu){
    const groups=Array.from({length:m.cols.length+1},()=>[[0,0,0],[0,0,0]])
    for(const {p,arm,net} of log){
      const g=groups[count(p,m)][arm],y=net+arm*1200
      g[0]++
      g[1]+=y
      g[2]+=y*y
    }
    cost+=log.length*(10+4*m.cols.length)+12*groups.length+1
    let loss=0
    const values=groups.map(group=>group.map(([n,sum,sq])=>{
      if(!n) return null
      loss+=sq-sum*sum/n
      return sum/n
    }))
    if(!best || loss<best.loss) best={...m,loss,values}
  }
  return {...best,cost}
}

function evaluate({log,test},swap,menu) {
  const m=train(log.map(r=>({...r,p:view(r.p,swap)})),menu)
  const blocks=[200,1200].map(ask=>{
    let score=0,buys=0
    for(const p of test) for(const t of p) {
      const [wait,buy]=m.values[count(view(p,swap),m)]
      const arm=+(buy!==null && wait!==null && buy-wait>ask)
      buys+=arm
      score+=settle(p,t,arm,ask)-4-4*m.cols.length
    }
    return {score,buys}
  })
  return {m,blocks,held:100*(blocks[0].score+blocks[1].score)}
}

const first=sample(25)
const intact=evaluate(first,0,menus.inherited)
const moved=evaluate(first,1,menus.inherited)
const detail=process.argv.includes('--rows')
if(!detail) console.log('Seed 25 inherited, identity then swap 01',intact.blocks,moved.blocks)
assert.ok(moved.held<intact.held)

function parity(trial,model,reference,arm) {
  assert.deepEqual(trial.m,model)
  assert.deepEqual(trial.blocks,reference.blocks.map(b=>({score:b.scores[arm],buys:b.buys[arm]})))
}
const startingBalance=2474986 // child nine, lazy_energy.mjs
const transfer=new Map()
const rows=[]
for(let seed=25;seed<=37;seed++){
  const data=sample(seed),full=run(seed,false),old=run(seed,false,null,gene)
  if(seed===25) assert.equal(full.vsPrice,-1956008)
  for(const swap of [0,1,2,3]){
    const arms={...menus}
    if(seed>25 && swap){
      arms.same=[[transfer.get(swap)],10]
      arms.again=[[transfer.get(swap%3+1)],10]
    }
    const price=evaluate(data,swap,menus.price)
    parity(price,full.blind,full,'clockPrice')
    const row={seed,swap,price:price.m.cost,priceBuys:price.blocks.map(b=>b.buys)}
    for(const [name,menu] of Object.entries(arms)){
      if(name==='price') continue
      const trial=evaluate(data,swap,menu)
      const {m,held,blocks}=trial
      assert.ok(m.cost<=startingBalance)
      if(!swap && name==='full') parity(trial,full.m,full,'repriced')
      if(!swap && name==='inherited') parity(trial,old.m,old,'repriced')
      if(name==='triples' && seed===25) transfer.set(swap,{fn:m.fn,cols:m.cols})
      const gross=held-price.held,net=gross-m.cost+price.m.cost
      if(!swap && name==='full') assert.equal(net,full.vsPrice)
      row[name]={fn:m.fn,cols:m.cols.join(''),cost:m.cost,gross,net,buys:blocks.map(b=>b.buys)}
    }
    rows.push(row)
  }
}
// Regression checks on the frozen runs. Neither shift nor label enters train.
for(const row of rows){
  const target=[0,1,2,3].filter(i=>i!==row.swap).join('')
  for(const name of ['full','subsets','triples',...(row.same?['same']:[])]){
    assert.equal(row[name].cols,target)
    assert.equal(row[name].fn,gene.fn)
    assert.equal(row[name].gross,row.full.gross)
    assert.deepEqual(row[name].buys,row.full.buys)
  }
  if(row.again) assert.notEqual(row.again.cols,target)
}
assert.equal(rows[1].triples.net,245935)
assert.equal(rows.find(r=>r.seed===32 && r.swap===1).triples.net,-167065)
if(detail) for(const row of rows) console.log(JSON.stringify(row))
if(!detail) console.table(rows.filter(r=>r.seed===25).flatMap(r=>Object.keys(menus).slice(1).map(arm=>({
  swap:r.swap,arm,...r[arm],buys:r[arm].buys.join('/')
}))))
const sum=xs=>xs.reduce((a,b)=>a+b,0)
const fresh=rows.filter(r=>r.seed>25 && r.swap!==0)
if(!detail) console.table(['inherited','full','subsets','triples','same','again'].map(arm=>{
  const xs=fresh.map(r=>r[arm])
  return {arm,cost:xs[0].cost,
    recovered:fresh.filter(r=>r[arm].fn===gene.fn && !r[arm].cols.includes(r.swap) && r[arm].cols.length===3).length,
    grossWins:xs.filter(x=>x.gross>0).length,wins:xs.filter(x=>x.net>0).length,
    mean:sum(xs.map(x=>x.net))/xs.length,min:Math.min(...xs.map(x=>x.net)),max:Math.max(...xs.map(x=>x.net))}
}))
