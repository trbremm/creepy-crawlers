// The only teacher operation here is the last output after reset and replay.
// Histories and probes contain integer event indices. No teacher state or names.
function inferMemory(width, replay, horizon=Infinity, extra=[]) {
  const events=Array.from({length:width},(_,i)=>i)
  const histories=[[],...events.map(i=>[i])]
  for(let n=2;n<=extra.length;n++) histories.push(extra.slice(0,n))
  const tests=[], cache=new Map(), splits=[]
  let ticks=0
  function ask(word) {
    const key=word.join(',')
    if(!cache.has(key)) {
      ticks+=word.length
      if(ticks>150000) throw Error('Replay budget reached')
      cache.set(key,replay(word))
    }
    return cache.get(key)
  }
  const signature=h=>JSON.stringify(tests.map(t=>ask(h.concat(t))))
  // If two candidate equivalents disagree after x then probe, prepend x.
  // Empty probe means comparing the answer produced by x itself.
  for(;;) {
    const groups=new Map()
    for(const h of histories) {
      const key=signature(h)
      if(!groups.has(key)) groups.set(key,{number:groups.size,rep:h})
    }
    if(groups.size>128) throw Error('Too many memory classes')
    let witness=null
    for(const h of histories) {
      const a=groups.get(signature(h)).rep
      if(a===h) continue
      for(const x of events) {
        for(const tail of [[],...tests]) {
          const probe=[x,...tail]
          if(probe.length>horizon) continue
          const left=ask(a.concat(probe)), right=ask(h.concat(probe))
          if(left!==right && (!witness || probe.length<witness.probe.length))
            witness={a,b:h,probe,left,right}
        }
      }
    }
    if(witness) {
      splits.push(witness)
      tests.push(witness.probe)
      continue
    }
    const table=[]
    let closed=true
    for(const {rep} of groups.values()) for(const x of events) {
      const next=rep.concat(x), dest=groups.get(signature(next))
      if(!dest) {
        histories.push(next)
        closed=false
        break
      }
      table.push([ask(next),dest.number])
    }
    if(closed) return {states:groups.size,table,splits,representatives:[...groups.values()].map(g=>g.rep),
      queries:cache.size,ticks}
  }
}

// Independent check after inference. Trace memory is visible only to this verifier.
// A complete pair key includes every private register in both compiled trees.
function checkMemory(original, candidate, frames) {
  function run(machine,word) {
    machine.reset()
    let last
    for(const i of word) last=machine.step(frames[i])
    return last
  }
  const zero=m=>m.nodes.map(()=>0)
  const seen=new Set([JSON.stringify([zero(original),zero(candidate)])])
  const queue=[[]]
  let transitions=0,ticks=0
  for(const path of queue) for(let i=0;i<frames.length;i++) {
    const word=path.concat(i)
    ticks+=2*word.length
    if(ticks>250000) throw Error('Verification budget reached. No fold saved.')
    const a=run(original,word), b=run(candidate,word)
    transitions++
    if(a.value!==b.value) return {counterexample:word,expected:a.value,got:b.value}
    const key=JSON.stringify([a,b].map(r=>r.trace.map(t=>t.after)))
    if(!seen.has(key)) { seen.add(key);queue.push(word) }
  }
  return {pairs:seen.size,transitions}
}

function discoverFold(shelf,tree,id,make,horizon=Infinity,extra=[]) {
  const source=make(shelf).compile(tree)
  const names=[...new Set(source.nodes.map(n=>n.id).filter(k=>Object.hasOwn(shelf.inputs,k)))]
  const args=names.map(k=>shelf.inputs[k])
  const base=Object.fromEntries(Object.entries(shelf.inputs).map(([k,t])=>[k,shelf.types[t][0]]))
  let frames=[base]
  for(const k of names) {
    const domain=shelf.types[shelf.inputs[k]]
    if(frames.length*domain.length>64) throw Error('Memory experiments allow up to 64 input combinations')
    frames=frames.flatMap(f=>domain.map(v=>({...f,[k]:v})))
  }
  const replay=word=>{
    source.reset()
    let value
    for(const i of word) value=source.step(frames[i]).value
    return value
  }
  const {states,table,...evidence}=inferMemory(frames.length,replay,horizon,extra)
  const used=shelf.parts.filter(p=>source.nodes.some(n=>n.id===p.id))
  const gene={id,args,out:shelf.goal,states,table,origin:{names,tree,parts:used},
    note:'Future responses of '+JSON.stringify(tree)}
  const next={...shelf,parts:[...shelf.parts,gene]}, call=[id,...names]
  const candidate=make(next).compile(call)
  const proof=checkMemory(source,candidate,frames)
  const audit={...evidence,proof,frames,states}
  if(proof.counterexample) {
    audit.rejectedTable=table
    if(!extra.length && horizon===Infinity) {
      const revised=discoverFold(shelf,tree,id,make,horizon,proof.counterexample)
      revised.audit.firstAttempt=audit
      return revised
    }
    return {audit}
  }
  return {shelf:next,tree:call,audit}
}
if(typeof module!=='undefined') module.exports={inferMemory,discoverFold}
