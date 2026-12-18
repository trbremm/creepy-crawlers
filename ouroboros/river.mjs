import {develop} from './return_seams.mjs'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {board,examples}=JSON.parse(readFileSync(0,'utf8'))
const {contact:g}=board.gene
const practice=examples.filter(x=>!x.exam),exam=examples.filter(x=>x.exam)
const result={upstream:examples.map(x=>x.signals),folded:examples.filter(x=>x.folded===null).length}
const patterns=Array.from({length:8},(_,n)=>[n>>2,(n>>1)&1,n&1])
// Eight message triples x twelve practice timings. No timing signal at readout.
const train=[0,1,2].flatMap(gap=>[0,1,2,3].map(delay=>[gap,gap,delay]))
const irregular=[[0,2,0],[2,0,1],[1,2,2],[2,1,3],[0,1,2],[1,0,3]]
const outside=[[3,0,1],[0,3,2],[4,2,0],[2,4,3],[1,0,6],[0,1,6]]
// The first two receptors on the far side carry the same binary alphabet.
const ports=board.brain.inputs.flatMap((site,i)=>site>=27?[i]:[]).slice(0,2)
assert.equal(ports.length,2)
assert(exam.every(e=>e.signals.join('')==='01'))
// Exchange two regular gaps for unseen-in-exam unequal gaps, preserving the
// aggregate waits in each slot by taking both orientations across two delays.
const mixed=train.map(([g,h,d])=>g===1 && d===0?[2,0,d]:
  g===1 && d===1?[0,2,d]:[g,h,d])
assert(!mixed.some(x=>irregular.some(y=>String(x)===String(y))))
function trial(mode,distal=null,practiceTimes=train){
  const scales=board.brain.edges.map(()=>g.initial_scale)
  let learn=true
  // Local scale rule from Turing pupil, same spring plane for all trials.
  function contact(d,old,request,k){
    if(mode==='fixed')return 1
    if(mode==='cut')return 0
    if(learn)scales[k]+=g.rate*(Math.abs(d)-scales[k])
    const z=g.persistence*old+g.gain*Math.abs(d)/Math.max(scales[k],1e-6)
    return z<.25?0:z>.75?1:.5
  }
  const mesh={...board,distal,brain:{...board.brain,contact}}
  function send(b,messages,gaps){
    b.reset()
    messages.forEach((s,i)=>{
      if(s===null)b.wait()
      else b.observe(distal?ports[s]:s)
      for(let j=0;j<gaps[i];j++)b.wait()
    })
    if(mode==='interrupt')b.interrupt()
  }
  function fit(){
    const b=develop(mesh)
    for(const gaps of practiceTimes)for(const [id,bits] of patterns.entries()){
      send(b,bits.map(c=>practice[id].signals[c]),gaps)
      b.recall()
      if(!learn)b.feedback(bits,{mode:'dense'})
    }
    return b.save()
  }
  fit()
  learn=false
  const checkpoint=fit()
  assert(!checkpoint.practice)
  function score(timings){
    let correct=0,total=0,both=0,pairs=0,different=0,loads=0
    const hits=[0,0,0]
    // Every held-out noun emitted identical symbols. Score distinct downstream inputs once.
    for(const gaps of timings)for(const noun of exam.slice(0,1)){
      const rows=patterns.map(bits=>{
        const b=develop(mesh,checkpoint)
        send(b,bits.map(c=>noun.signals[c]),gaps)
        const state=b.save()
        const response=develop(mesh,JSON.parse(JSON.stringify(state))).recall()
        assert.deepEqual(response,b.recall())
        const ok=response.every((v,k)=>v===bits[k])
        response.forEach((v,k)=>hits[k]+=v===bits[k])
        total++;correct+=ok
        return {ok,response,load:state.field.load}
      })
      // 010 vs 100 and 011 vs 101 share the last message and all gaps.
      for(const i of [2,3]){
        const a=rows[i],b=rows[i+2]
        pairs++
        both+=a.ok&&b.ok
        different+=a.response.some((v,k)=>v!==b.response[k])
        loads+=a.load.some((v,k)=>v!==b.load[k])
      }
    }
    return {correct,total,hits,both,pairs,different,loads}
  }
  if(practiceTimes===mixed)return {irregular:score(irregular),outside:score(outside)}
  return {regular:score(train),irregular:score(irregular),outside:score(outside)}
}
for(const mode of ['dynamic','fixed','cut','interrupt']){
  result[mode]=trial(mode)
  result['through_'+mode]=trial(mode,'both')
}
for(const face of ['x','v'])result['through_'+face]=trial('dynamic',face)
for(const mode of ['dynamic','fixed'])result['mixed_'+mode]=trial(mode,'both',mixed)
console.log(JSON.stringify(result))
