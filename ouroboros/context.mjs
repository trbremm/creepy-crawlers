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
const trials=[]
for(let n=0;n<4096;n++){
  const word=n.toString(2).padStart(12,'0')
  trials.push([word,teacher(word)])
}
for(const [arm,depth] of [['child',1],['child',2],['child',3],['child',4],['raw',4],['cut',4]]){
  const r=discover(teacher,arm,depth)
  const cells=r.genome.cells
  const maxProbe=Math.max(...r.probes.map(([w])=>w.length))
  assert(maxProbe<12)
  let correct=0,all=0,swapped=0,truncated=0
  const boundary=new Set()
  for(const [word,expected] of trials){
    const target=expected.at(-1)
    const state=resume(cells,word.slice(0,9)).state
    boundary.add(JSON.stringify(state))
    const after=resume(cells,word.slice(9),JSON.parse(JSON.stringify(state))).answer
    const reply=execute(cells,word)
    assert.equal(String(after),reply.at(-1))
    correct+=String(after)===target
    all+=reply===expected
    swapped+=execute(cells,word.slice(0,11)+(1-word[11])).at(-1)===target
    truncated+=trials[parseInt(word.slice(9),2)][1].at(-1)===target
  }
  console.log({arm,depth,states:r.reps.length,probes:r.probes.length,maxProbe,
    boundary:boundary.size,correct,all,swapped,truncated})
  if(arm==='child' && depth===4){
    console.log('cells bytes',JSON.stringify(cells).length)
    for(const pair of [['000101','010101'],['000000','010000']]){
      console.log(pair.map(w=>[w,teacher(w),resume(cells,w).state]))
    }
    assert.equal(correct,4096)
    assert.equal(all,4096)
    assert.equal(boundary.size,4)
    assert.equal(swapped,2048)
    assert.equal(truncated,3200)
    // A four-bit tail of a three-turn history keeps the last edit and one query address.
    // Upper bound even with an oracle majority decoder for each tail + final turn.
    const groups=new Map()
    for(const [w,y] of trials){
      const key=w.slice(-7)
      if(!groups.has(key))groups.set(key,[0,0])
      groups.get(key)[+y.at(-1)]++
    }
    const ceiling=[...groups.values()].reduce((s,c)=>s+Math.max(...c),0)
    console.log('four-bit tail ceiling',ceiling)
    assert.equal(ceiling,3712)
    assert.deepEqual(resume(cells,'000000').state,resume(cells,'010000').state)
    assert.notEqual(teacher('000000')[2],teacher('010000')[2])
  }
}
assert.throws(()=>discover(teacher,'child',5),/probe budget/)
