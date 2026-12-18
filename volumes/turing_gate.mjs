// Shared local contact response. Only the intervention arm reads a tape.
import {develop} from './return_seams.mjs'

export function pupil(board, weights, saved, options={}){
  if(weights.length!==4 || !weights.every(Number.isFinite))throw Error('gate')
  const [bias,strain,prior,pulse]=weights
  const {record,donor}=options
  let index=0, cost=0, count=0
  const rule=board.gene.contact
  const scales=options.scales
  function contact(d,old,request,k){
    const z=bias+strain*Math.min(1,4*Math.abs(d))+prior*old+pulse*Number(request)
    let value=z<-.5?0:z>.5?1:.5
    if(scales){
      if(options.learn)scales[k]+=rule.rate*(Math.abs(d)-scales[k])
      const drive=rule.persistence*old+rule.gain*Math.abs(d)/Math.max(scales[k],1e-6)
      value=drive<.25?0:drive>.75?1:.5
    }
    if(options.block && old!==value){
      const action=old===0?'create':value===0?'prune':'change'
      if(action===options.block && (!options.onlyRecall || request))value=old
    }
    if(donor)value=donor[index++]
    if(![0,.5,1].includes(value))throw Error('contact replay')
    if(record)record.push(value)
    cost+=value
    count++
    return value
  }
  const brain=develop({...board,brain:{...board.brain,contact}},saved)
  function run(e,teach=false,hold=false){
    if(e.reset)brain.reset()
    for(const s of e.observations)brain.observe(s)
    for(let i=0;i<e.delay;i++)brain.wait()
    if(e.reset && rule.probe)brain.interrupt()
    return Array.from({length:e.count},(_,i)=>{
      const result=brain.recall(false,hold)
      if(teach)brain.feedback(e.labels[i],{mode:'dense'})
      return result
    })
  }
  return {run,save:brain.save,rent:()=>cost/count}
}

// Inherited bounded variation and selection. Score only practice feedback.
// Each challenge begins with fresh tissue and refitted motor contacts.
export function school(board,lessons,scramble=false){
  if(lessons.length!==48)throw Error('lesson count')
  const {contact,seed}=board.gene
  let rng=seed
  function draw(){
    rng=(Math.imul(1664525,rng)+1013904223)>>>0
    return rng/4294967296
  }
  const probes=lessons.slice(32)
  const trials=[]
  let best
  for(let i=0;i<=contact.trials;i++){
    const weights=i===0?contact.initial:contact.initial.map(()=>Math.floor(draw()*9-4))
    const b=pupil({...board,gene:{...board.gene,interval:contact.fit_interval}},weights)
    for(const e of lessons.slice(0,32))b.run(e,true)
    let hits=0, whole=0
    probes.forEach((e,j)=>{
      const labels=probes[scramble?(j+8)%16:j].labels
      const answers=b.run(e)
      let correct=0
      answers.forEach((r,t)=>r.forEach((v,k)=>correct+=+(v===labels[t][k])))
      hits+=correct
      whole+=+(correct===6)
    })
    const score=whole+hits/100-contact.rent*b.rent()
    const candidate={weights,hits,whole,score}
    trials.push(candidate)
    if(!best || score>best.score)best=candidate
  }
  const b=pupil(board,best.weights)
  for(const e of lessons)b.run(e,true)
  return {weights:best.weights,saved:b.save(),trials}
}
