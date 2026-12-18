import {tissue} from './voice.mjs'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {board,examples,sheet}=JSON.parse(readFileSync(0,'utf8'))
const {contact:g}=board.gene
const ports=board.brain.inputs.flatMap((site,i)=>site>=27?[i]:[]).slice(0,4)
const alphabet=[...examples.find(e=>e.exam).signals,2,3]
assert.equal(ports.length,4)
assert(examples.every(e=>e.signals.join('')==='01'))
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const zeros=n=>Array(n).fill(0)
const words=Array.from({length:8},(_,i)=>i.toString(2).padStart(3,'0'))
const practice=[0,1,2].flatMap(h=>[0,1,2,3].map(d=>[h,h,d]))
const irregular=[[0,2,0],[2,0,1],[1,2,2],[2,1,3],[0,1,2],[1,0,3]]
const outside=[[3,0,1],[0,3,2],[4,2,0],[2,4,3],[1,0,6],[0,1,6]]

// Signed read contacts. Learn a pulse at the field's own energy maximum.
// The dual ridge solve sees only distant samples and one final label per clip.
function fit(clips,depth,project=x=>x){
  const width=clips[0][0].length,rows=[],targets=[],classes=clips.map((_,i)=>i)
  for(const [label,frames] of clips.entries()){
    const energy=frames.map(x=>dot(x,x))
    const peak=energy.indexOf(Math.max(...energy))
    let delay=zeros(width*depth)
    frames.forEach((frame,i)=>{
      delay=frame.concat(delay.slice(0,-width))
      if(dot(delay,delay)>0){
        rows.push(project(delay))
        targets.push(classes.map(k=>+(i===peak&&k===label)))
      }
    })
  }
  const n=rows.length
  const gram=rows.map((x,i)=>rows.map((y,j)=>dot(x,y)+(i===j?1e-7:0)).concat(targets[i]))
  for(let i=0;i<n;i++){
    const p=gram[i][i]
    for(let k=i;k<n+classes.length;k++)gram[i][k]/=p
    for(let j=0;j<n;j++)if(j!==i){
      const a=gram[j][i]
      for(let k=i;k<n+classes.length;k++)gram[j][k]-=a*gram[i][k]
    }
  }
  return classes.map(k=>zeros(rows[0].length).map((_,i)=>rows.reduce((s,x,j)=>s+x[i]*gram[j][n+k],0)))
}
export function receiver(weights,saved){
  let history=saved?.history??zeros(weights[0].length),high=saved?.high??false
  function step(frame){
    history=frame.concat(history.slice(0,-54))
    const scores=weights.map(w=>dot(w,history))
    const peak=Math.max(...scores)
    const next=peak>.5
    const event=next&&!high?scores.indexOf(peak):null
    high=next
    return event
  }
  return {step,save:()=>({history,high})}
}

export function trial(dynamic,study){
  const scales=board.brain.edges.map(()=>g.initial_scale)
  let learn=true
  function contact(d,old,request,k){
    if(!dynamic)return 1
    if(learn)scales[k]+=g.rate*(Math.abs(d)-scales[k])
    const z=g.persistence*old+g.gain*Math.abs(d)/Math.max(scales[k],1e-6)
    return z<.25?0:z>.75?1:.5
  }
  const mesh={...board.brain,contact}
  // A generator yields every tick including silent ones. No sender data in frame.
  function* stream(text,times,length,cut=false,restart=false,gains=[]){
    let field=tissue(mesh),index=0
    for(let i=0;i<length;i++){
      const active=times[index]===i
      field.step(active?{gain:gains[index],message:[ports[alphabet[text[index++]]]]}:{},{split:cut})
      if(learn)continue
      if(restart&&i===Math.floor(length/2))field=tissue(mesh,JSON.parse(JSON.stringify(field.save())))
      yield field.face()
    }
  }
  for(const [a,b,d] of practice)for(const text of words)
    Array.from(stream(text,[0,4+a,8+a+b],12+a+b+d))
  learn=false
  if(study)return study({stream,fit,zeros,dot,sheet})
  const clips=[... '01'].map((x,i)=>Array.from(stream(x,[2+3*i],42)))
  const w=fit(clips,4),single=fit(clips,1)
  function read(frames,weights=w,restart=false){
    let r=receiver(weights)
    const bits=[],times=[]
    for(const [i,frame] of frames.entries()){
      const event=r.step(frame)
      if(event!==null){bits.push(event);times.push(i)}
      if(restart&&i===Math.floor(frames.length/2))r=receiver(weights,JSON.parse(JSON.stringify(r.save())))
    }
    return {text:bits.join(''),times}
  }
  const report={}
  for(const [name,list] of Object.entries({practice,irregular,outside})){
    let exact=0,both=0,oneFrame=0,scheduled=0
    for(const [a,b,d] of list){
      const hits=words.map(text=>{
        const frames=Array.from(stream(text,[0,4+a,8+a+b],12+a+b+d+32))
        const observed=read(frames)
        exact+=observed.text===text
        scheduled+=observed.times.filter(t=>t<12+a+b+d).map((_,i)=>observed.text[i]).join('')===text
        oneFrame+=read(frames,single).text===text
        return observed.text===text
      })
      both+=+(hits[2]&&hits[4]) + +(hits[3]&&hits[5])
    }
    report[name]={exact,oneFrame,scheduled,both,total:list.length*8}
  }
  const lag=clips.map((frames,i)=>read(frames).times[0]-(2+3*i))
  let omit=0,insert=0,locked=0,decrease=0,lockedDecrease=0
  for(const x of '01')for(const y of '01')for(let gap=2;gap<=17;gap++){
    const t=gap%7
    const blank=Array.from(stream(x,[t],64))
    const pulse=Array.from(stream(x+y,[t,t+gap],64))
    const first=read(blank),second=read(pulse)
    omit+=first.text===x
    insert+=second.text===x+y
    const ok=first.text===x&&second.text===x+y&&second.times[0]===first.times[0]&&second.times[1]===t+gap+lag[+y]
    locked+=ok
    const j=t+gap+lag[+y]
    if(dot(pulse[j],pulse[j])<dot(blank[j],blank[j])){decrease++;lockedDecrease+=ok}
  }
  report.pulse={lag,omit,insert,locked,decrease,lockedDecrease}
  const pressure={}
  for(const gain of [1,.75,.5,.25]){
    const rows=[]
    for(const x of '01')for(const y of '01')for(const gap of [1,2,3,4,6,9,15]){
      const response=read(Array.from(stream(x+y,[5,5+gap],64,false,false,[1,gain])))
      rows.push([x+y,gap,response.text,response.times])
    }
    pressure[gain]=rows
  }
  report.pressure=pressure
  let seed=812
  const random=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%n
  for(const length of [8,32,128,1024]){
    let exact=0,sent=0,emitted=0,aligned=0
    for(let k=0;k<(length===1024?1:8);k++){
      let t=random(13),text=''
      const times=[]
      for(let i=0;i<length;i++){
        text+=random(2);times.push(t);t+=4+random(10)
      }
      const frames=Array.from(stream(text,times,t+32))
      const ans=read(frames)
      if(length===1024){
        report.sustained={oneFrame:read(frames,single).text===text,
          maxError:Math.max(...times.map((v,i)=>Math.abs((ans.times[i]??-100)-v-lag[+text[i]])))}
      }
      if(k===0){
        assert.deepEqual(ans,read(Array.from(stream(text,times,t+32,false,true)),w,true))
        assert.equal(read(Array.from(stream(text,times,t+32,true))).text,'')
      }
      exact+=ans.text===text
      sent+=length;emitted+=ans.text.length
      times.forEach((v,i)=>{const j=ans.times.indexOf(v+lag[+text[i]]);aligned+=ans.text[j]===text[i]})
    }
    report[length]={exact,sent,emitted,aligned}
  }
  // Physical channel stress only. Inlets 2 and 3 have no English meanings.
  const clips4=[...'0123'].map((x,i)=>Array.from(stream(x,[2+i%2*3],42)))
  const four=fit(clips4,4)
  const lags=clips4.map((f,i)=>read(f,four).times[0]-(2+i%2*3))
  const wide={}
  for(const size of [2,4]){
    let exact=0,aligned=0,emitted=0
    seed=7219
    for(let k=0;k<4;k++){
      const times=[]
      let t=random(13),text=''
      for(let i=0;i<256;i++){
        text+=random(size);times.push(t);t+=4+random(10)
      }
      const frames=Array.from(stream(text,times,t+32))
      const ans=read(frames,size===4?four:w)
      exact+=ans.text===text
      emitted+=ans.text.length
      times.forEach((v,i)=>{
        const j=ans.times.indexOf(v+(size===4?lags:lag)[+text[i]])
        aligned+=ans.text[j]===text[i]
      })
    }
    wide[size]={exact,aligned,emitted}
  }
  report.wide={lags,...wide}
  // New streams after the four-input echo failure. Keep the lessons fixed.
  const eight=fit(clips4,8)
  const fresh={short:[0,0,0],long:[0,0,0]}
  seed=271828
  for(let k=0;k<4;k++){
    const times=[]
    let t=random(13),text=''
    for(let i=0;i<256;i++){
      text+=random(4);times.push(t);t+=4+random(10)
    }
    const frames=Array.from(stream(text,times,t+32))
    for(const [name,weights] of [['short',four],['long',eight]]){
      const ans=read(frames,weights)
      fresh[name][0]+=ans.text===text
      fresh[name][1]+=ans.text.length
      times.forEach((v,i)=>{
        const j=ans.times.indexOf(v+lags[+text[i]])
        fresh[name][2]+=ans.text[j]===text[i]
      })
    }
  }
  report.fresh=fresh
  return report
}
if(process.argv[1].endsWith('sync.mjs'))
  console.log(JSON.stringify({fixed:trial(false),dynamic:trial(true)}))
