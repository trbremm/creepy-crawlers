import {trial} from './sync.mjs'
import assert from 'node:assert/strict'

// Each whole practice string is revealed only after the receiver finishes.
function edits(a,b){
  let row=Array.from({length:b.length+1},(_,i)=>i)
  for(const x of a){
    const next=[row[0]+1]
    for(let i=0;i<b.length;i++)
      next.push(Math.min(next[i]+1,row[i+1]+1,row[i]+(x!==b[i])))
    row=next
  }
  return row.at(-1)
}
function study({stream,fit,zeros,dot}){
  const clips=[...'0123'].map((x,i)=>Array.from(stream(x,[2+i%2*3],42)))
  const frame=(x,face)=>face==='x'?x.slice(0,27):face==='v'?x.slice(27):
    face==='mix'?x.slice(0,27).map((v,i)=>(v+x[27+i])/Math.SQRT2):x
  const spread=h=>[0,2,5,7].flatMap(j=>h.slice(j*54,j*54+54))
  const bases=[]
  for(const face of ['all','x','v'])for(const depth of [4,8]){
    const weights=fit(clips.map(fs=>fs.map(x=>frame(x,face))),depth)
    bases.push({name:depth+face,depth,face,weights})
  }
  bases.push({name:'8mix',depth:8,face:'mix',weights:fit(clips.map(fs=>fs.map(x=>frame(x,'mix'))),8)})
  bases.push({name:'8spread',depth:8,face:'spread',weights:fit(clips,8,spread)})
  const thresholds=[.5,.2,.1]
  function scores(base,frames,restart=false){
    let h=zeros(base.depth*frame(frames[0],base.face).length)
    return frames.map((f,i)=>{
      const x=frame(f,base.face)
      h=x.concat(h.slice(0,-x.length))
      if(restart&&i===Math.floor(frames.length/2))h=JSON.parse(JSON.stringify(h))
      const input=base.face==='spread'?spread(h):h
      return base.weights.map(w=>dot(w,input))
    })
  }
  function decode(values,threshold){
    let out='',high=false
    for(const v of values){
      const peak=Math.max(...v),now=peak>threshold
      if(now&&!high)out+=v.indexOf(peak)
      high=now
    }
    return out
  }
  function make(seed,hard,n,length){
    const rand=k=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%k
    return Array.from({length:n},()=>{
      const times=[],gains=[]
      let t=rand(11),text=''
      for(let i=0;i<length;i++){
        times.push(t)
        text+=rand(4)
        gains.push(hard&&i%2?.25:1)
        t+=hard?4+rand(5):14+rand(8)
      }
      return {text,frames:Array.from(stream(text,times,t+32,false,false,gains))}
    })
  }
  function evaluate(batch,options=bases){
    const result={}
    for(const b of options){
      const sums=thresholds.map(()=>({exact:0,loss:0,emitted:0}))
      for(const {text,frames} of batch){
        const values=scores(b,frames)
        thresholds.forEach((t,i)=>{
          const out=decode(values,t)
          sums[i].exact+=out===text
          sums[i].loss+=edits(out,text)
          sums[i].emitted+=out.length
        })
      }
      thresholds.forEach((t,i)=>result[b.name+'@'+t]=sums[i])
    }
    return result
  }
  // Developmental scaffold. All candidate fits and practice replays are billed
  // separately. Only the chosen filter and its own history are needed in use.
  function choose(results,depths){
    const candidates=Object.keys(results).filter(k=>depths.some(d=>k.startsWith(d+'all')))
    const cost=k=>results[k].loss+parseInt(k)*.1
    return candidates.sort((a,b)=>cost(a)-cost(b))[0]
  }
  function probe(b,t){
    let repeat=0,omit=0,extras=0,misses=0
    for(const x of '0123')for(const gap of [4,5,7,10,14,19]){
      for(const add of [false,true]){
        const text=add?x+x:x
        const frames=Array.from(stream(text,add?[3,3+gap]:[3],64,false,false,[1,.25]))
        const out=decode(scores(b,frames),t)
        if(add){repeat+=out===text;misses+=Math.max(0,2-out.length)}
        else{omit+=out===text;extras+=Math.max(0,out.length-1)}
      }
    }
    return {repeat,omit,extras,misses}
  }
  const checks={}
  for(const b of bases)for(const t of thresholds)checks[b.name+'@'+t]=probe(b,t)
  const stages=[]
  let active='4all@0.5'
  for(const [i,hard] of [false,true,false].entries()){
    const blocks=[0,1].map(j=>evaluate(make(1341+101*i+j,hard,6,24),bases.slice(0,2)))
    const votes=blocks.map(r=>choose(r,[4,8]))
    if(votes[0]===votes[1])active=votes[0]
    const short=blocks.map(r=>choose(r,[4]))
    const key=active.split('@')
    const selected=JSON.parse(JSON.stringify(bases.find(b=>b.name===key[0])))
    const unseen=make(79131+i,hard,8,64)
    const test=evaluate(unseen)
    for(const {frames} of unseen)
      assert.equal(decode(scores(selected,frames,true),+key[1]),decode(scores(selected,frames),+key[1]))
    stages.push({votes,active,short,slots:selected.weights[0].length,blocks,test})
  }
  // Blind to stage changes. Score the active filter before revealing this block.
  const online=[]
  const contestants=bases.filter(b=>['4all','8all','8mix','8spread'].includes(b.name))
  const previous={},current={adaptive:'4all@0.5'}
  for(const b of contestants)current[b.name]=b.name+'@0.5'
  for(let i=0;i<16;i++){
    const hard=i>=3&&i<8||i>=12
    const test=evaluate(make(33001+i,hard,4,48),contestants)
    const used={...current}
    for(const name in current){
      const choice=name==='adaptive'?choose(test,[4,8]):
        Object.keys(test).filter(k=>k.startsWith(name+'@')).sort((a,b)=>test[a].loss-test[b].loss)[0]
      if(previous[name]===choice)current[name]=choice
      previous[name]=choice
    }
    online.push({hard,used,test})
  }
  // New strings after observing transition cost. Same total feedback, different cadence.
  const fast=[]
  const clocks=[{span:4,need:2},{span:1,need:2},{span:1,need:1}]
    .map(c=>({...c,key:'4all@0.5',pending:{}}))
  for(let i=0;i<64;i++){
    const hard=i>=12&&i<32||i>=48
    const test=evaluate(make(91723+i,hard,1,48),bases.slice(0,2))
    fast.push({hard,used:clocks.map(c=>c.key),test})
    for(const c of clocks){
      for(const [key,r] of Object.entries(test)){
        c.pending[key]??={loss:0}
        c.pending[key].loss+=r.loss
      }
      if((i+1)%c.span===0){
        const vote=choose(c.pending,[4,8])
        if(c.need===1||vote===c.last)c.key=vote
        c.last=vote
        c.pending={}
      }
    }
  }
  return {checks,stages,online,fast}
}
console.log(JSON.stringify({fixed:trial(false,study),dynamic:trial(true,study)}))
