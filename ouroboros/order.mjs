import {trial,receiver} from './sync.mjs'
import {events} from './local/event_sheet.mjs'
import assert from 'node:assert/strict'

function run({stream,fit,sheet}){
  const clips=[...'0123'].map((x,i)=>Array.from(stream(x,[2+i%2*3],42)))
  const w=fit(clips,8)
  const modes=['events','ticks','blank']
  function detect(text,times,n,cut=false){
    const reader=receiver(w)
    return Array.from(stream(text,times,n,cut),f=>reader.step(f))
  }
  let seed=341
  const rand=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%n
  const lessons=[]
  for(let i=0;i<64;i++){
    const block=[[0,2],[0,3],[1,2],[1,3]]
    while(block.length)lessons.push(block.splice(rand(block.length),1)[0])
  }
  function school(invert,mode){
    const sequence=lessons.flatMap(([cue,filler])=>[cue,filler,cue^invert])
    const observed=detect(sequence,sequence.map((_,i)=>4*i),sequence.length*4+32)
    const b=events(sheet,mode)
    for(const s of observed)b.arrival(s)
    const state=b.save()
    return {state,heard:observed.filter(x=>x!==null).join('')===sequence.join(''),
            count:state.cells.reduce((s,c)=>s+c.active.length,0)}
  }
  const banks=Object.fromEntries(modes.map(m=>[m,[0,1].map(i=>school(i,m))]))
  const reset=events(sheet,'events').save()
  function predict(trace,mode,i,lesion=false){
    // Exam starts from rest. Carry learned contacts only. No timing data.
    const state={...reset,cells:banks[mode][i].state.cells}
    const b=events(sheet,lesion?'cut':mode,state)
    for(const s of trace)b.arrival(s,true)
    return b.guess()
  }
  const result={training:Object.fromEntries(modes.map(m=>[m,banks[m].map(({heard,count})=>[heard,count])]))}
  function test(gaps,extra=false){
    const names=['events','ticks','blank','clamp','swap','cut','sever']
    const out=Object.fromEntries(names.map(k=>[k,{right:0,silent:0,quartets:0}]))
    let heard=0,total=0
    for(const [a,b] of gaps)for(const filler of [2,3])for(const lead of [1,9]){
      const group=Object.fromEntries(names.map(k=>[k,0]))
      for(const cue of [0,1]){
        const symbols=extra?[cue,filler,5-filler]:[cue,filler]
        const times=extra?[lead,lead+a,lead+a+7]:[lead,lead+a]
        const n=times.at(-1)+b
        const seen=detect(symbols,times,n)
        const streamCut=detect(symbols,times,n,true)
        const decoded=seen.filter(x=>x!==null)
        heard+=decoded.join('')===symbols.join('')
        total++
        const clamp=Array(n).fill(null)
        decoded.forEach((s,i)=>{if(times[i]!==undefined)clamp[times[i]+3]=s})
        const swap=seen.slice(),first=seen.findIndex(s=>s!==null)
        if(first>=0)swap[first]^=1
        for(const name of names)for(const twin of [0,1]){
          const trace=({clamp,swap,sever:streamCut})[name]??seen
          const pick=predict(trace,modes.includes(name)?name:'events',twin,name==='cut')
          out[name].silent+=pick===null
          out[name].right+=pick===(cue^twin)
          group[name]+=pick===(cue^twin)
        }
      }
      for(const name of names)out[name].quartets+=group[name]===4
    }
    return {heard,total,out}
  }
  result.regular=test([[4,4]])
  const gaps=[5,8,13].flatMap(a=>[6,11,17].map(b=>[a,b]))
  result.fresh=test(gaps)
  result.longer=test(gaps,true)
  result.fast=test([[2,2],[3,3],[2,4],[4,2]])
  for(const name of ['regular','fresh','longer','fast']){
    assert.equal(result[name].out.cut.silent,result[name].total*2)
    assert.equal(result[name].out.sever.silent,result[name].total*2)
  }
  // Follow-up: no resets, variable spans, common cue strings and gap permutations.
  function series(key,lengths){
    let x=key
    const draw=n=>((x=(Math.imul(x,1664525)+1013904223)>>>0)>>>8)%n
    const rows=[]
    for(let i=0;i<32;i++){
      const bag=lengths.flatMap(k=>[0,1].map(c=>[c,k]))
      while(bag.length){
        const [c,k]=bag.splice(draw(bag.length),1)[0]
        rows.push([c,...Array.from({length:k},()=>2+draw(2))])
      }
    }
    return rows
  }
  function tape(rows,twin,clock){
    const text=[],times=[],probes=[],indices=[]
    let t=7
    for(const prefix of rows){
      for(const token of [...prefix,prefix[0]^twin]){
        text.push(token);times.push(t)
        t+=clock===0?4:5+((text.length*13+clock*17)%11)
      }
      probes.push(times.at(-1));indices.push(text.length-1)
    }
    return {text,probes,indices,trace:detect(text,times,t+32)}
  }
  function practice(rows,twin,mode="events"){
    const s=tape(rows,twin,0),b=events(sheet,mode)
    for(const event of s.trace)b.arrival(event)
    return {state:b.save(),exact:s.trace.filter(e=>e!==null).join('')===s.text.join('')}
  }
  function challenge(source,twin,s,mode="events"){
    let b=events(sheet,mode,source)
    const groups={}
    let i=0,last=[],correct='',forecast='',aligned=0
    for(const [t,e] of s.trace.entries()){
      if(t===s.probes[i]){
        const idx=s.indices[i],k=idx-(i?s.indices[i-1]+1:0)-1
        const score=groups[k]??={right:0,total:0,lag2:0}
        const target=s.text[idx],pick=b.guess()
        score.right+=pick===target;score.total++
        score.lag2+=(last.length>=2&&last.at(-2)<2&&(last.at(-2)^twin)===target)
        forecast+=pick??'-'
        correct+=+(pick===target)
        aligned+=last.length===idx
        i++
      }
      b.arrival(e,true)
      if(t===Math.floor(s.trace.length/2))b=events(sheet,mode,JSON.parse(JSON.stringify(b.save())))
      if(e!==null)last.push(e)
    }
    return {groups,forecast,correct,aligned,exact:last.join('')===s.text.join('')}
  }
  result.continuous=[]
  for(const twin of [0,1]){
    const rows=series(815,[1,2,3])
    const mixed=practice(series(381,[1,2,3]),twin)
    const skip=practice(series(381,[1,3]),twin)
    const exams=[1,2].map(j=>tape(rows,twin,j))
    const entry={mixedHeard:mixed.exact,skipHeard:skip.exact}
    for(const [name,state] of Object.entries({single:banks.events[twin].state,mixed:mixed.state,skip:skip.state})){
      const [a,b]=exams.map(e=>challenge(state,twin,e))
      entry[name]={groups:a.groups,exact:a.exact&&b.exact,aligned:[a.aligned,b.aligned],
                   same:[...a.forecast].filter((x,i)=>x===b.forecast[i]).length,other:b.groups}
    }
    result.continuous.push(entry)
  }
  // Supply an observable fourth symbol as a request. No readout knows its role.
  // C repeats 1-3 times in practice and 4-6 times in extrapolation.
  const marked=(key,counts)=>series(key,counts).map(([cue,...fill])=>[cue,...fill.map(()=>2),3])
  result.request=[]
  for(const twin of [0,1]){
    const train=marked(1005,[1,2,3])
    const readers=['events','change','blank'].map(mode=>[mode,practice(train,twin,mode)])
    if(sheet.inhibition)readers.push(['selected',practice(train,twin,'selected')])
    const entry={}
    for(const [kind,counts] of Object.entries({familiar:[1,2,3],novel:[4,5,6]})){
      const rows=marked(930,counts)
      const exams=[3,4].map(j=>tape(rows,twin,j))
      entry[kind]={}
      for(const [mode,trained] of readers){
        const [a,b]=exams.map(e=>challenge(trained.state,twin,e,mode))
        entry[kind][mode]={heard:trained.exact&&a.exact&&b.exact,
          right:[a,b].map(x=>[...x.correct].map(Number).reduce((u,v)=>u+v,0)),
          same:[...a.forecast].filter((x,i)=>x===b.forecast[i]).length}
      }
    }
    result.request.push(entry)
  }
  return result
}
console.log(JSON.stringify({fixed:trial(false,run),dynamic:trial(true,run)}))
