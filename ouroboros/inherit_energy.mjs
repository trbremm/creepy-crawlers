import {run} from './energy_school.mjs'
import assert from 'node:assert/strict'

for(const clock of [false,true]){
  const parent=run(1,clock)
  const {fn,cols,cost}=parent.m
  const gene={fn,cols}
  assert.deepEqual(cols,[1,2,3])
  const displaced={fn,cols:[0,2,3]}
  let balance=parent.vsPrice
  let next=null
  console.log({clock,gene,cost,balance})
  for(let seed=13;seed<=24;seed++){
    const child=g=>run(seed,clock,null,g)
    const wrong=child(displaced)
    const intact=child(gene)
    const search=child(null)
    for(const trial of [wrong,search]){
      assert.deepEqual(trial.blind,intact.blind)
      assert.equal(trial.totals.clockPrice,intact.totals.clockPrice)
    }
    assert.equal(wrong.m.cost,intact.m.cost)
    balance+=intact.vsPrice
    if(seed>=23) console.log('purchases',intact.blocks.map(b=>[b.price,b.buys.repriced,b.buys.clockPrice]))
    console.log(seed,wrong.vsPrice,intact.vsPrice,search.vsPrice,intact.m.cost,balance)
    if(!next && balance>=cost){
      const pupil=run(25,clock)
      assert.equal(pupil.m.cost,cost)
      next={seed,remaining:balance-cost,fn:pupil.m.fn,cols:pupil.m.cols,gain:pupil.vsPrice}
    }
  }
  assert.equal(next,null)
  assert.equal(balance,clock?-4123816:1776184)
  console.log({next,balance})
}
