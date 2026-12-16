import {decide,settle,fitMenu} from '../ouroboros/energy_school.mjs'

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
export function reserve(rows){
  for(const row of rows) if(row.balance>=row.cost) return row
  throw Error('insufficient surplus')
}
export function receipts(log,swap){
  return log.map(({p,arm,net})=>({p:view(p,swap),arm,net}))
}

export function score(test,swap,m){
  const blocks=[200,1200].map(ask=>{
    let score=0,buys=0
    for(const p of test) for(const t of p) {
      const {mode,cost}=decide(view(p,swap),m,ask)
      buys+=Number(mode==='active')
      score+=settle(p,t,false,ask,mode)-cost
    }
    return {score,buys}
  })
  return {blocks,buys:blocks.map(b=>b.buys),held:100*(blocks[0].score+blocks[1].score)}
}

// The first fit paid the 11-unit receipt collection charge.
export function extendFit(log, base, audit, others) {
  let best = base, cost = base.cost + audit.cost
  if (audit.extend) {
    const other = fitMenu(log, others)
    cost += other.cost - 11 * log.length // share collection, pay three fits
    if (other.loss < best.loss) best = other
  }
  return {...best, cost}
}
