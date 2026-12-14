import {discover,execute,mirror,original,port} from '../docs/ouroboros/learner.mjs'
import {changes,compose,challenge} from '../docs/ouroboros/alarm.mjs'
import assert from 'node:assert/strict'

// Fixture host. Pass only reset -> output callbacks into the search.
function oracle(id) {
  return word=>{
    let q=0
    return [...word].map(Number).map(x=>{
      if(typeof id==='number') {
        const pair=id>>(4*q+2*x)
        q=(pair>>1)&1
        return pair&1
      }
      if(id==='parity') return q^=x
      const lag={wire:0,echo:1,deep:2,long:4,inverse:4}[id]
      q=(q*2+x)&31
      return (q>>lag&1)^Number(id==='inverse')
    }).join('')
  }
}
const part=mirror(original)
const lesion=port('lesion',part.tree)
assert.deepEqual([[0,1],[1,0]].map(([a,b])=>lesion(a,b)),[0,1])
assert.ok([... '01'].some((x,i)=>lesion(+x,+'10'[i])))
function freeze(r) {
  const {events,...data}=r
  const word='101100101'
  return {...data,play:execute(r.genome.cells,word),damaged:execute(r.genome.cells,word,true)}
}
const cases=[]
for(const id of ['wire','echo','deep','parity','long',...Array(256).keys()]) {
  const arms={}
  for(const arm of ['raw','child','cut','lesion']) {
    try {arms[arm]=freeze(discover(oracle(id),arm,2,part))}
    catch(e) {
      if(arm!=='lesion'||!e.message.includes('budget')) throw e
      arms[arm]={failure:e.message}
    }
  }
  assert.deepEqual(arms.child,arms.raw)
  cases.push({id,arms})
}
const alarm=compose(part.tree,cases[1].arms.child.genome.cells,changes)
const tests=[]
for(const id of ['long','inverse']) for(const mode of ['raw','child','cutSplit','cutEcho','rescue','error']) {
  const {after,...record}=challenge(oracle(id),alarm.fits[0].cells,mode)
  tests.push({id,mode,...record,after:freeze(after)})
}
console.log(JSON.stringify({part,cases,alarm,tests}))
