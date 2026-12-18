import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {hear,remember,listener,developEar,transmit,compare,strengths} from '../volumes/kraken_birth_choice.mjs'

// A first pair has 35 possible phases. Omit the nodes of the seventh
// harmonic for every world, so no correct answer depends on a zero.
const gaps=Array.from({length:34},(_,i)=>i+1).filter(d=>d%5)
const held=new Set([2,4,8,11,24,27,31,33])
const pulses=d=>Array.from({length:d+1},(_,i)=>Number(i===0||i===d))
const target=(h,d,s)=>h===0?s:Math.sign(Math.sin(2*Math.PI*h*d/35))
const late=s=>s===1?9:26
const panels=[0,1,3,7]
const empty=()=>Array.from({length:8},()=>[])

export function study({sea,trial,reset,offer,id,folder,school}){
  const cfg=JSON.parse(readFileSync(folder+'/policy'+id+'.json'))
  const {board,lessons,pilot,restart}=cfg
  const path=folder+'/result'+id+'.json'
  const previous=restart?JSON.parse(readFileSync(path)):null
  reset(null)
  const g=sea.plasticity.routes
  assert.ok(g.depth && !g.sprout)
  // Freeze pose before every fork. Measure light on the real retina.
  const light={}
  for(const s of [-1,1]){
    sea.foodCount=1
    offer(0,s,1.285,2.1)
    sea.mj.mj_forward(sea.m,sea.d)
    light[s]=sea.sense().eye.slice()
  }
  reset(null)
  if(cfg.warm)sea.restore(school(1,[-1,0,1].map(o=>[14,19,21,26].map(d=>d+o))))
  for(let t=0;t<124;t++)sea.step()
  const dark=sea.save()
  const exposure=(rows,d,s)=>remember(rows,hear(g,pulses(d)),light[s])
  const lateHistory=empty()
  for(const s of [-1,1])exposure(lateHistory,late(s),s)
  if(cfg.mixed)return mixed({board,historyFor,sea,trial,dark,g,folder,id,restart})
  function historyFor(h){
    const history=empty(),lateRows=empty()
    for(const d of gaps)if(!held.has(d))for(const s of [-1,1]){
      const answer=target(h,d,s)
      exposure(history,d,answer)
      exposure(lateRows,late(s),answer)
    }
    return {history,lateRows,calibrated:lateHistory}
  }
  const studies=[]
  let pose
  for(const h of panels){
    const history=empty()
    const deck=[]
    for(const d of gaps)if(!held.has(d))for(const s of [-1,1]){
      exposure(history,d,target(h,d,s))
      deck.push([d,s])
    }
    const saved=previous?.[studies.length]
    const pupil=listener(board,saved?.weights)
    function reach(choice,d,s,control='live',prior=null){
      // The first impulse pair always exists. Only payment opens a second pair.
      const first=hear(g,pulses(d))
      const cue=choice===1?hear(g,pulses(late(s))):first
      const contacts=prior??developEar(g,choice===1?lateHistory:history,choice,
                                     control)
      const fork=structuredClone(dark)
      transmit(g,fork.lobes,contacts,cue,control==='cut')
      const {first:side,held:duration,at,before,flow}=trial(null,0,{
        completeHold:!pilot,angle:1.14,r:1.53,audit:true,onsets:[],school:fork,lag:0,cut:{lock:true}})
      if(cfg.probe)console.log(h,d,s,choice,side,duration,at,flow.map(x=>+x.toFixed(2)))
      pose??=before
      assert.deepEqual(before,pose)
      const answer=target(h,d,s)
      return {out:[side,duration,at],ok:Number(side===answer&&duration>=25&&at>0&&at<80),contacts}
    }
    const practice=[]
    if(!restart&&!pilot){
      let rng=7751+id
      const draw=n=>{rng=(Math.imul(rng,1664525)+1013904223)>>>0;return Math.floor(n*rng/4294967296)}
      for(let j=0;j<lessons;j++){
        const [d,s]=deck[draw(deck.length)], price=draw(2)?.65:.08
        const {choice}=pupil.choose(price,true)
        const {ok}=reach(choice,d,s)
        pupil.finish(ok-(choice?price:0),true)
        practice.push([d,s,price,choice,ok])
      }
    }
    const weights=pupil.save()
    const decisions=[.08,.65].map(price=>{
      const organ=listener(board,weights)
      const vote=organ.choose(price,false)
      organ.finish(0,false)
      return {price,...vote}
    })
    if(cfg.audit){
      const base=developEar(g,history,0)
      const grown=developEar(g,history,2,compare(board))
      const varying=history.map(rows=>rows.some(r=>r.sign!==rows[0].sign))
      const arms=[true,false].map(flag=>grown.map((r,j)=>varying[j]===flag?r:base[j]))
      const rows=[]
      for(const d of held){
        const outcomes=arms.map(ear=>reach(0,d,1,'live',ear).out)
        rows.push({d,outcomes})
      }
      const result={h,varying,orders:grown.map(r=>1+r.sites.length),rows}
      console.log('varying vs constant only',h,varying,result.orders,rows.map(r=>r.outcomes.map(o=>o[0])))
      studies.push(result)
      continue
    }
    if(cfg.probe){
      if(h===0)for(const s of [-1,1])reach(1,1,s)
      if(h===3)for(const d of [4,31])reach(2,d,1)
      continue
    }
    const exam=[]
    const grown=developEar(g,history,2)
    const bank=developEar(g,history,2,'bank')
    assert.deepEqual(grown,bank)
    const wrong=developEar({...g,depth:2},history,2)
    for(const d of held)for(const s of [-1,1]){
      if(restart){
        for(const {choice} of decisions){
          const expected=saved.exam[exam.length].arms[choice]
          const replay=reach(choice,d+35,s)
          assert.deepEqual([replay.ok,...replay.out],expected)
        }
        exam.push(saved.exam[exam.length])
        continue
      }
      const forks=[0,1,2].map(a=>reach(a,d,s))
      const reused=reach(0,d,s,'live',grown)
      assert.deepEqual(reused.out,forks[2].out)
      const cut=reach(2,d,s,'cut')
      const fixed=reach(2,d,s,'live',wrong)
      if(pilot)for(const {choice} of decisions)assert.deepEqual(reach(choice,d,s).out,forks[choice].out)
      exam.push({d,s,target:target(h,d,s),arms:[...forks,cut,fixed].map(x=>[x.ok,...x.out])})
    }
    const scores=exam[0].arms.map((_,a)=>exam.reduce((n,r)=>n+r.arms[a][0],0))
    const result={h,orders:grown.map(c=>1+c.sites.length),decisions,exam,scores}
    console.log(id,h,result.orders[1],decisions.map(d=>d.choice),scores)
    if(restart){
      for(const key of Object.keys(result))assert.deepEqual(result[key],saved[key])
    }
    studies.push({...result,practice,weights})
  }
  if(!restart)writeFileSync(path,JSON.stringify(studies)+'\n')
}

// A shared gate across changing local histories. Only this evaluator sees h.
function mixed({board,historyFor,trial,dark,g,folder,id,restart}){
  const path=folder+'/result'+id+'.json'
  const saved=restart?JSON.parse(readFileSync(path)):null
  const gate=listener(board,saved?.weights)
  const compete=compare(board)
  const lessons=panels.map(h=>{
    const {history,lateRows,calibrated}=historyFor(h)
    const first=developEar(g,history,0),second=developEar(g,lateRows,0)
    return {history,first,second,read:developEar(g,calibrated,0)}
  })
  let pose
  function swim(i,d,s,act,ear){
    const {history,read}=lessons[i]
    const first=hear(g,pulses(d))
    const sample=act===1?hear(g,pulses(late(s))):first
    const contacts=act===2?developEar(g,history,2,compete):act===1?read:ear
    const fork=structuredClone(dark)
    transmit(g,fork.lobes,contacts,sample)
    const {first:side,held:duration,at,before}=trial(null,0,{
      angle:1.14,r:1.53,audit:true,onsets:[],school:fork,lag:0,cut:{lock:true},completeHold:true})
    pose??=before
    assert.deepEqual(before,pose)
    const ok=Number(side===target(panels[i],d,s)&&at>0&&at<80&&duration>=25)
    return {out:[ok,side,duration,at],ear:act===2?contacts:ear}
  }
  const practice=[]
  const train=gaps.filter(d=>!held.has(d))
  let rng=42721+id
  const draw=n=>{rng=(Math.imul(rng,1664525)+1013904223)>>>0;return Math.floor(n*rng/4294967296)}
  if(!restart)for(let epoch=0;epoch<40;epoch++){
    const deck=[0,1,2,3,4,5]
    while(deck.length){
      const k=deck.splice(draw(deck.length),1)[0],i=k%3,price=k<3?.08:.65
      const {first,second}=lessons[i]
      const {choice}=gate.choose(price,true,strengths(first,second))
      const d=train[draw(train.length)],s=draw(2)?1:-1
      const {out}=swim(i,d,s,choice,first)
      gate.finish(out[0]-(choice?price:0),true)
      practice.push([i,d,s,price,choice,...out])
    }
  }
  const weights=gate.save()
  function test(price,signals){
    const frozen=listener(board,weights)
    const result=frozen.choose(price,false,signals)
    frozen.finish(0,false)
    return result
  }
  const exams=lessons.map(({history,first,second},i)=>{
    const signals=strengths(first,second)
    const candidate=developEar(g,history,2,compete)
    const orders=candidate.map(r=>1+r.sites.length)
    const cut=developEar(g,history,2,compare(board,true))
    assert.deepEqual(cut,first)
    const decisions=[.08,.65].map(price=>{
      const action=test(price,signals)
      const swapped=test(price,signals.slice().reverse()).choice
      const blind=test(price,[0,0]).choice
      const rows=[]
      for(const d of held)for(const s of [-1,1]){
        const {ear,out}=swim(i,d+(restart?35:0),s,action.choice,first)
        const next=test(price,strengths(ear,second)).choice
        rows.push({d,s,out,next})
      }
      return {price,...action,swapped,blind,rows}
    })
    console.log('shared',id,panels[i],orders[1],signals,decisions.map(x=>[x.choice,x.rows[0].next,x.rows.reduce((n,r)=>n+r.out[0],0)]))
    return {h:panels[i],orders,signals,decisions}
  })
  if(restart)assert.deepEqual(exams,saved.exams)
  else writeFileSync(path,JSON.stringify({weights,practice,exams})+'\n')
}
