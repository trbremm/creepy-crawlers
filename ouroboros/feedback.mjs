import assert from 'node:assert/strict'
import {retry,test} from '../docs/ouroboros/cycle.js'
import {create,step} from '../docs/ouroboros/metabolism.js'
import {predict} from '../docs/ouroboros/panel.js'

const cfg={seed:1,energy:1000,ask:120,miss:100,rent:1,wire:1,regular:100,burst:4,primitives:4}
function trace(arm){
  const s=create(cfg)
  if(arm==='lookup') s.table=true
  while(s.visits<16){
    step(s)
    if(s.visits===4 && s.pending && arm==='interrupt') s.suspended=true
    if(s.visits===8 && arm==='interrupt') s.suspended=false
  }
  assert.equal(s.energy,cfg.energy+s.income-Object.values(s.costs).reduce((a,b)=>a+b,0))
  console.log(arm,s.energy,s.costs,s.history.filter(e=>e.kind==='Ask').map(e=>e.x))
  return s.history.map(e=>[e.x,e.guess,e.answer])
}
assert.deepEqual(trace('trees'),trace('lookup'))
trace('interrupt')

// Two histories with identical survivors and last observation need different next acts.
const pending=create(cfg)
while(pending.visits<4) step(pending)
for(const keep of [true,false]){
  const copy=structuredClone(pending)
  copy.history=[] // erase the complete trace
  if(!keep) copy.pending=false
  step(copy)
  assert.equal(copy.history.at(-1).kind,keep?'Ask':'Wait')
  console.log('keep pending',keep,copy.history.at(-1))
}

// Two inherited compiled relays. Access only the first output before committing three actions.
const names=['long','inverse']
for(const compact of [false,true]){
  const copies=names.map(name=>retry(name,'child','100000','child',compact).genome)
  const panels=copies.map((g,i)=>test(names[i],g,'0000').actual)
  for(const [i,g] of copies.entries()){
    for(const mode of ['active','passive']){
      const run=w=>{
        const {actual,expected}=test(names[i],g,w)
        assert.equal(actual,expected)
        return actual
      }
      const r=predict(panels,x=>+run('0'.repeat(x+1))[x],1500,mode)
      const word='0'+r.outputs.join('')+'0000'
      const sensed=run(word)
      console.log({compact,world:names[i],mode,word,sensed})
      assert.equal(sensed.slice(0,4),panels[i])
      if(i===1) assert.equal(sensed[5],mode==='active'?'0':'1')
    }
  }
}
