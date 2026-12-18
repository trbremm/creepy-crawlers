import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {temporal} from '../volumes/ouro_temporal.mjs'
const pilot=process.argv.includes('--pilot')
const paths={11:[0,1,2,4],29:[0,1,3,6],47:[0,3,4,5]}
const board=JSON.parse(readFileSync(0,'utf8'))
const power=x=>x.reduce((s,v)=>s+v*v,0)
const round=x=>+x.toFixed(6)
const keys=state=>new Set(state.sheet.cells.flatMap((c,i)=>c.active.map(e=>i+':'+e.id)))
function source(seed){
  let x=seed
  return n=>((x=(Math.imul(x,1664525)+1013904223)>>>0)>>>8)%n
}
function drive(seed,reverse,count,irregular=false){
  const rand=source(seed),stim=[]
  for(let i=0;i<count;i++){
    const route=paths[seed]??paths[seed-8]
    const port=pilot?(seed+2*i*(reverse?-1:1)+8*count)%8:route[(reverse?3*i:i)%4]
    stim.push({message:[port]})
    for(let j=1,span=irregular?3+rand(5):5;j<span;j++)stim.push({})
  }
  return stim
}
function measure(body,sequence,cut={}){
  let energy=0,error=0,motion=0,born=0,lost=0
  for(const p of sequence){
    const row=body.step(p,cut)
    energy+=power(row.input);error+=power(row.residual);motion+=power(row.motion)
    born+=row.born.length;lost+=row.lost.length
  }
  assert(Number.isFinite(error+motion)&&energy>0)
  return {nmse:round(error/energy),motion:round(motion/energy),born,lost}
}
function study(seed,arm){
  let b=temporal(board,undefined,arm)
  const phases=[],states=[]
  for(const rev of [false,true,false]){
    const flow=drive(seed,rev,160)
    const start=b.save()
    const first=measure(b,flow.slice(0,200))
    const middle=measure(b,flow.slice(200,600))
    const mark=b.save()
    const last=measure(b,flow.slice(600))
    const end=b.save()
    if(arm==='local'){
      const copy=temporal(board,JSON.parse(JSON.stringify(mark)),arm)
      assert.deepEqual(measure(copy,flow.slice(600)),last)
      assert.deepEqual(copy.save(),end)
    }
    const test=drive(seed+8,rev,48,true)
    const frozen=(state,extra={})=>measure(temporal(board,state,arm),test,{freeze:true,...extra})
    // Same physical state for both forecasts. Replace only the learned contact sheet.
    const before=structuredClone(end)
    before.sheet.cells=start.sheet.cells
    const row={count:keys(end).size,first,middle,last,exam:frozen(end),before:frozen(before)}
    if(arm==='local'){
      row.cut=frozen(end,{disconnect:true})
      if(!pilot){
        const regular=drive(seed,rev,48)
        const score=s=>measure(temporal(board,s),regular,{freeze:true})
        row.steady=score(end)
        row.old=score(before)
      }
    }
    phases.push(row)
    states.push(end)
  }
  const [a,bset,c]=states.map(keys)
  const gone=[...a].filter(k=>!bset.has(k))
  const out={phases,gone:gone.length,returned:gone.filter(k=>c.has(k)).length}
  if(!pilot&&arm==='local'){
    // Identical vacancy ages and sites. Only the subsequent stimulus differs.
    const hold=temporal(board,states[1])
    measure(hold,drive(seed,true,160))
    const continued=keys(hold.save())
    out.withoutReturn=gone.filter(k=>continued.has(k)).length
    const steady=temporal(board,states[0])
    measure(steady,drive(seed,false,160))
    const same=keys(steady.save())
    out.stableGone=[...a].filter(k=>!same.has(k)).length
    // Retain every original connection, but allow ordinary weight adaptation.
    const locked=temporal(board,states[0])
    out.locked=[]
    for(const rev of [true,false]){
      const flow=drive(seed,rev,160)
      const first=measure(locked,flow.slice(0,200),{lock:true})
      measure(locked,flow.slice(200),{lock:true})
      const snapshot=locked.save()
      assert.deepEqual(keys(snapshot),a)
      const score=jitter=>measure(temporal(board,snapshot),drive(seed+8,rev,48,jitter),{freeze:true}).nmse
      out.locked.push({first:first.nmse,regular:score(false),irregular:score(true)})
    }
    // Lesion pre-reversal copies only. Never feed an intervention to the learner.
    const actual=structuredClone(states[0]), matched=structuredClone(states[0])
    const controls=Array.from({length:8},()=>structuredClone(states[0]))
    const rand=source(seed+1000)
    let paired=0,ageDelta=0,weightDelta=0
    for(const [i,cell] of states[0].sheet.cells.entries()){
      const obsolete=cell.active.filter(e=>!bset.has(i+':'+e.id))
      const spare=cell.active.filter(e=>bset.has(i+':'+e.id))
      for(const ctrl of controls){
        const row=ctrl.sheet.cells[i].active
        for(let j=0;j<obsolete.length;j++)row.splice(rand(row.length),1)
      }
      const distance=(x,y)=>Math.abs(x.age-y.age)/800+Math.abs(Math.abs(x.w)-Math.abs(y.w))
      for(const e of obsolete){
        if(!spare.length)break
        spare.sort((x,y)=>distance(e,x)-distance(e,y))
        const f=spare.shift()
        paired++
        ageDelta+=Math.abs(e.age-f.age)
        weightDelta+=Math.abs(Math.abs(e.w)-Math.abs(f.w))
        for(const [copy,id] of [[actual,e.id],[matched,f.id]]){
          const c=copy.sheet.cells[i]
          c.active=c.active.filter(v=>v.id!==id)
        }
      }
    }
    out.lesion={paired,ageDelta:round(ageDelta/paired),weightDelta:round(weightDelta/paired)}
    out.lesion.random=controls.map(state=>[false,true].map(rev=>
      measure(temporal(board,state),drive(seed,rev,48),{freeze:true}).nmse))
    for(const [name,state] of Object.entries({original:states[0],actual,matched})){
      out.lesion[name]=[false,true].map(rev=>[false,true].map(jitter=>
        measure(temporal(board,state),drive(seed+8,rev,48,jitter),{freeze:true}).nmse))
    }
  }
  return out
}
for(const seed of [11,29,47]){
  const results={}
  for(const arm of ['local','self','retain','dense','zero',...(pilot?['stale']:[])])results[arm]=study(seed,arm)
  console.log(JSON.stringify({seed,results}))
}
