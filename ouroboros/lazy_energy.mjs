import {pathToFileURL} from 'node:url'
import {run} from './energy_school.mjs'
import {grow,read} from '../docs/ouroboros/learner.js'
import assert from 'node:assert/strict'

// Price and clock are constant within a block. Only the held-out pair changes.
function compile(m,shift,tally){
  const tables=new Map()
  return (pair,price)=>{
    if(!tables.has(price)){
      const decisions=m.values.map(([wait,buy])=>+(buy!==null && wait!==null && buy-wait>price))
      const table=Array.from({length:4},(_,q)=>[0,1].map(x=>[0,decisions[(q>>1)+(q&1)+x]]))
      tables.set(price,grow(table).y)
    }
    let visits=0
    function compare(i){
      visits++
      const x=shift && i===0?0:m.cols[i]
      return Number(m.fn[2*Number(pair[0][x])+Number(pair[1][x])])
    }
    const buy=read(tables.get(price),{
      get '~s0'(){return compare(0)},
      get '~s1'(){return compare(1)},
      get x(){return compare(2)}
    })
    tally[visits]++
    return {mode:buy?'active':'passive',cost:4+4*visits}
  }
}

export function* family(clock){
  const parent=run(1,clock)
  const {fn,cols,cost}=parent.m
  const gene={fn,cols}
  let balance=parent.vsPrice
  for(let seed=13;seed<=24;seed++){
    const tally=[0,0,0,0]
    const lazy=run(seed,clock,null,gene,m=>compile(m,false,tally))
    const eager=run(seed,clock,null,gene)
    assert.equal(tally.reduce((a,b)=>a+b),240)
    const saved=tally.reduce((a,n,k)=>a+n*(3-k)*4*100,0)
    assert.equal(lazy.vsPrice-eager.vsPrice,saved)
    balance+=lazy.vsPrice
    yield {seed,tally,saved,lazy,balance,gene,cost}
  }
}

export function verify(){
  for(const clock of [false,true]){
    const {fn,cols}=run(1,clock).m
    const gene={fn,cols}
    assert.throws(()=>run(13,clock,null,gene,m=>compile(m,true,[0,0,0,0])),
      e=>e.code==='ERR_ASSERTION' && [e.actual,e.expected].sort().join()==='active,passive')
    let balance,first=null
    for(const row of family(clock)){
      const {seed,tally,saved,lazy,cost}=row
      balance=row.balance
      console.log(clock,seed,tally,saved,lazy.vsPrice,balance)
      if(first===null && balance>=cost){
        const school=run(25,clock)
        assert.equal(school.m.cost,cost)
        first={seed,room:balance-cost,fn:school.m.fn,cols:school.m.cols,vsPrice:school.vsPrice}
      }
    }
    assert.equal(first?.seed,clock?undefined:21)
    assert.equal(balance,clock?-1623016:3228984)
    console.log({clock,first,balance})
  }
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) verify()
