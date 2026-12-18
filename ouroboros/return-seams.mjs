// Teacher and resume copied from context.mjs at 6e6e1473 to leave the baseline untouched.
import hive from '../docs/recursive-hive/core.js'
import {discover,execute,read} from '../docs/ouroboros/learner.js'
const eyes=['shield/east/eye','shield/west/eye']
function fresh(){
  return eyes.reduce((d,path)=>hive.edit(d,'use',path,hive.fixed(0)),hive.example())
}
// Turn = write address, new position, question address. Only the third tick replies.
function teacher(word){
  let d=fresh(),out=''
  for(let i=0;i<word.length;i++){
    if(i%3===1)d=hive.edit(d,'use',eyes[word[i-1]],hive.fixed(+word[i]))
    out+=i%3===2?hive.expand(d,0).find(r=>r.path===eyes[word[i]]).position:0
  }
  return out
}
import assert from 'node:assert/strict'
// Save only the circuit registers at a turn boundary. No transcript or hive in the reader.
function resume(cells,word,saved={}){
  let state=saved,answer
  for(const x of word){
    const env={...state,x:+x}
    state={}
    for(const [name,tree] of Object.entries(cells)){
      const value=read(tree,env)
      if(name==='y')answer=value
      else state['~'+name]=value
    }
  }
  return {state,answer}
}

// Separate the teacher from the frozen test. Readers never see a transcript.
const learned=discover(teacher,'child',4)
const cells=JSON.parse(JSON.stringify(learned.genome.cells))
const bits=(x,n)=>x.toString(2).padStart(n,'0')
const key=JSON.stringify
const names=['00','01','10','11']
const states=names.map(([a,b])=>resume(cells,'0'+a+'0'+'1'+b+'0').state)
// Probe the opposite eye on independent copies. A probe writes to its own clone.
function inspect(state){
  return ['100','001'].map(q=>resume(cells,q,structuredClone(state)).answer).join('')
}
assert.deepEqual(states.map(inspect),names)
const write=states.map(state=>names.map(edit=>{
  const choices=[0,1].map(q=>resume(cells,edit+q,state).state)
  assert.deepEqual(...choices)
  const target=states.findIndex(s=>key(s)===key(choices[0]))
  assert(target>=0)
  return target
}))
// Build inverse dictionaries from one-step transitions only. The index is
// local to the arrival code. No previous side or other history enters pop.
function inverse(events){
  return states.map((_,to)=>{
    const entries=new Set()
    write.forEach((edges,from)=>edges.forEach((end,e)=>{
      if(end===to)entries.add(events ? 2*from+(e>>1) : from)
    }))
    return [...entries].sort((a,b)=>a-b)
  })
}
const prev=inverse(false), full=inverse(true)
for(const row of prev)assert.equal(row.length,3)
for(const row of full)assert.equal(row.length,4)
function pop(current,packed,table){
  const row=table[current], base=row.length
  return [row[packed%base],Math.floor(packed/base)]
}
function tally(map,id,truth){
  if(!map.has(id))map.set(id,new Map())
  const group=map.get(id)
  group.set(truth,(group.get(truth)||0)+1)
}
const ceiling=groups=>[...groups.values()].reduce((s,g)=>s+Math.max(...g.values()),0)
function audit(depth){
  const current=new Map(), old=new Map(), events=new Map(), classes=new Set()
  let restored=0,exact=0,swapped=0,fifo=0
  for(let n=0;n<4**(depth+1);n++){
    const word=bits(n,2*(depth+1))
    let state=parseInt(word.slice(0,2),2), a=0,b=0,oldBits=0,trace='',targets='',wrong=0
    const queue=[]
    for(let i=2;i<word.length;i+=2){
      const side=+word[i], value=+word[i+1], next=write[state][2*side+value]
      const before=names[state], after=before.split('')
      after[side]=String(value)
      assert.equal(names[next],after.join(''))
      trace=before+trace
      targets=side+targets
      oldBits=oldBits*2+Number(before[side])
      const digit=prev[next].indexOf(state)
      a=3*a+digit
      b=4*b+full[next].indexOf(2*state+side)
      queue.push(digit)
      // Intervene on the side of actual changes only, preserving no-ops.
      const other=state===next ? state : next^(1<<side)
      wrong=3*wrong+prev[next].indexOf(other)
      state=next
    }
    tally(current,state,trace)
    tally(old,2**depth*state+oldBits,trace)
    tally(events,3**depth*state+a,targets)
    classes.add(state+':'+trace)
    let u=state,v=state,w=state,z=state,history='',withTarget='',edited='',swap='',order=''
    for(let i=0;i<depth;i++){
      ;[u,a]=pop(u,a,prev)
      let entry
      ;[entry,b]=pop(v,b,full)
      v=entry>>1
      edited+=entry&1
      ;[w,wrong]=pop(w,wrong,prev)
      z=prev[z][queue[i]]
      history+=names[u]
      withTarget+=names[v]
      swap+=names[w]
      order+=names[z]
    }
    restored+=history===trace
    exact+=withTarget===trace && edited===targets
    swapped+=swap===trace
    fifo+=order===trace
  }
  const total=4**(depth+1)
  assert.equal(restored,total)
  assert.equal(exact,total)
  assert.equal(classes.size,4*3**depth)
  assert.equal(ceiling(events),classes.size)
  return {depth,total,restored,exact,swapped,fifo,currentOracle:ceiling(current),
          oldBitsOracle:ceiling(old),targetOracleGivenStateTrace:ceiling(events),
          tracesPerEndpoint:classes.size/4,packedBits:Math.ceil(depth*Math.log2(3))}
}
// Challenge the exact same memory with a state question and an event
// question. Even perfect recall of the sequence of states loses a no-op.
const witnesses=['000','100'].map(word=>({
  word, before:inspect(states[0]), after:inspect(resume(cells,word,states[0]).state),
  target:word[0]
}))
assert.equal(witnesses[0].after,witnesses[1].after)
assert.notEqual(witnesses[0].target,witnesses[1].target)
const crossed=['010110','110010'].map(word=>({
  word, firstReturn:inspect(resume(cells,word.slice(0,3),states[0]).state),
  end:inspect(resume(cells,word,states[0]).state)
}))
assert.equal(crossed[0].end,crossed[1].end)
assert.notEqual(crossed[0].firstReturn,crossed[1].firstReturn)
const report={witnesses,crossed,probes:learned.probes.length,cellsBytes:key(cells).length,
  states,write,prev,full,rows:Array.from({length:6},(_,i)=>audit(i+1))}
console.log(JSON.stringify(report,null,2))
