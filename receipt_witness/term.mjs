import assert from 'node:assert/strict'
import {family} from '../ouroboros/lazy_energy.mjs'
import {sample, fitMenu, candidates} from '../ouroboros/energy_school.mjs'
import {reserve, receipts, score, extendFit} from '../moving_jobs/trials.mjs'
import {scan} from './scan.mjs'

const {gene,balance}=reserve(family(false))
const triples=candidates(gene.fn).filter(m=>m.cols.length===gene.cols.length)
const others=triples.filter(m=>m.cols.join()!==gene.cols.join())

// This is an exact integer check for this bounded game, not a floating-point tolerance.
function measure(log,arm=0){
  let audit
  const base=fitMenu(log,[gene],10,groups=>{
    const [n,sum,squares]=groups[0][arm]
    assert(Number.isSafeInteger(n*squares) && Number.isSafeInteger(sum*sum))
    audit={extend:n*squares!==sum*sum,cost:7}
  })
  return {base,audit}
}

for(const [start,end] of [[50,61],[62,85]]){
  const cases=[]
  for(let seed=start;seed<=end;seed++){
    const data=sample(seed,false)
    for(let swap=0;swap<4;swap++){
      const log=receipts(data.log,swap)
      assert.equal(measure(log,1).audit.extend,false)
      const reference=scan(log,gene)
      const {base,audit}=measure(log)
      assert.equal(audit.extend,reference.extend)
      const fitted=extendFit(log,base,audit,others)
      assert(fitted.cost<=balance)
      const always=fitMenu(log,triples,10)
      const result=m=>score(data.test,swap,m).held-m.cost
      const gain=result(fitted)-result(always)
      cases.push({seed,swap,extend:audit.extend,gain,saved:reference.cost-audit.cost})
      if(!swap && seed===start){
        assert(!audit.extend && reference.qualified>=2)
        const damaged=structuredClone(log)
        damaged[reference.first.at-1].net++
        assert(measure(damaged).audit.extend && scan(damaged,gene).extend)
      }
    }
  }
  const mean=k=>cases.reduce((a,x)=>a+x[k],0)/cases.length
  const wrong=cases.filter(x=>Boolean(x.swap)!==x.extend)
  assert.equal(wrong.length,0)
  assert.equal(mean('gain'),16925.75)
  console.log({start,end,n:cases.length,meanGain:mean('gain'),meanSaved:mean('saved'),wrong})
}
