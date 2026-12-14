import {family} from '../ouroboros/lazy_energy.mjs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {run,sample,fitMenu,decide,settle,flat,candidates,complete} from '../ouroboros/energy_school.mjs'

// Preserve the physical pair, orientation, predictor and feedback. Swap two
// feature wires at both ports. Do not re-sort either row after the swap.
function view(pair,swap) {
  return pair.map(row=>{
    const bits=[...row]
    ;[bits[0],bits[swap]]=[bits[swap],bits[0]]
    return bits.join('')
  })
}
// Stop the family as soon as its surplus can back any of the search arms.
function reserve(rows){
  for(const row of rows) if(row.balance>=row.cost) return row
  throw Error('insufficient surplus')
}
assert.throws(()=>reserve([{balance:9,cost:10}]),/insufficient/)
const funded=reserve(family(false))
const {balance:startingBalance,gene}=funded
assert.equal(funded.seed,21)
const menus={
  price:[[flat],0],
  inherited:[[gene],10],
  full:[complete,0],
  subsets:[[flat,...candidates(gene.fn)],4],
  triples:[candidates(gene.fn).filter(m=>m.cols.length===gene.cols.length),10]
}
function evaluate({log,test},swap,menu) {
  const m=fitMenu(log.map(({p,arm,net})=>({p:view(p,swap),arm,net})),...menu)
  const blocks=[200,1200].map(ask=>{
    let score=0,buys=0
    for(const p of test) for(const t of p) {
      const {mode,cost}=decide(view(p,swap),m,ask)
      buys+=Number(mode==='active')
      score+=settle(p,t,false,ask,mode)-cost
    }
    return {score,buys}
  })
  return {m,blocks,held:100*(blocks[0].score+blocks[1].score)}
}

const first=sample(25,false)
const intact=evaluate(first,0,menus.inherited)
const moved=evaluate(first,1,menus.inherited)
const detail=process.argv.includes('--rows')
if(!detail) console.log('Seed 25 inherited, identity then swap 01',intact.blocks,moved.blocks)
assert.ok(moved.held<intact.held)

function parity(trial,model,reference,arm) {
  assert.deepEqual(trial.m,model)
  assert.deepEqual(trial.blocks,reference.blocks.map(b=>({score:b.scores[arm],buys:b.buys[arm]})))
}

const transfer=new Map()
const rows=[]
for(let seed=25;seed<=37;seed++){
  const data=sample(seed,false),full=run(seed,false),old=run(seed,false,null,gene)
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
const record=rows.map(row=>JSON.stringify(row)+'\n').join('')
assert.equal(createHash('sha256').update(record).digest('hex'),
  '4bbdaa53da497c6c1ddfdf06db203f594e3ba8624897caf45ae384087705bd7f')
if(detail) process.stdout.write(record)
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
