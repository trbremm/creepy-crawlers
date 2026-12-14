import {read} from '../docs/ouroboros/learner.js'
import {cells,pair,flags,retry,instrument} from '../docs/dreamwalker/eye.js'
import {examine,separate,histories,infer} from '../docs/dreamwalker/mind.js'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'

// Both stores are written. Only one feeds the existing tree.
function duplicate(source) {
  return (word,op)=>{
    let m=0,b=0
    return [...word].map((bit,i)=>{
      const x=+bit,y=read(cells.y,{x,'~s0':source==='m'?m:b})
      const row={word,t:i+1,x,y,m,b,op}
      m=op==='zero'?0:x
      b=x
      return row
    })
  }
}
const variants=['m','b'].map(s=>examine(duplicate(s)))
assert.deepEqual(variants[0].intact,variants[1].intact)
const packet=variants.map((v,i)=>'RS'[i]+' intact '+v.rules[0]+', m alone held zero '+v.injured[0]+', restored '+infer(v.restored)[0]).join('. ')
console.log(packet)
const rules=['0101','0110']
const copy=structuredClone(rules)
const injury=rs=>histories.find((_,i)=>rs.map(r=>r[i]).length>1)
const mirror={normal:separate(copy),injury:injury(copy),restored:separate(copy)}
assert.deepEqual(mirror,{normal:'10',injury:'00',restored:'10'})
const load=p=>JSON.parse(readFileSync(p,'utf8'))
const bolt=load('sphero/results/frankenbolt.json').trials.live
export function observeBolt({t,beat,pred,surprise,edit,plan,n,drive,x}){
  return {t,sense:{beat},internal:{pred,surprise,edit,plan,n},motor:{drive},simulatorOnly:{x}}
}
const first=bolt.find(r=>r.plan&&!r.surprise)
console.log(first.t)
const replay=bolt.filter(r=>Math.abs(r.t-first.t)<=2).map(observeBolt)
const graft=load('transplant/graft.json')
assert.equal(graft.self,graft.base)
assert.equal(graft.control,graft.base)
const changed=[...graft.base].flatMap((x,i)=>x===graft.opposite[i]?[]:[i+1])
const forecast=pair.map(b=>['watch','zero'].map(op=>{
  const events=instrument(b,'grey',true)('110100011',op)
  return [flags(events),retry(events)]
}))
console.log(forecast)
import '../docs/frankenbolt/parts.js'
import '../docs/frankenbolt/live.js'
import {challenge} from '../docs/ouroboros/alarm.js'
function trial(mode) {
  const w=new Franken.World()
  const b=w.brain, sense=b.sense.bind(b)
  let prior
  b.sense=beat=>{
    if(b.t===48){
      prior=b.error
      if(mode==='sham') b.error=prior
      if(mode==='zero') b.error=false
    }
    return sense(beat)
  }
  const events=bolt.slice(0,51).map(row=>observeBolt(w.tick(row.beat)))
  return {prior,events:events.slice(47)}
}
const runs=['sham','watch','zero','restore'].map(trial)
console.log(runs.map(r=>[r.prior,r.events[1].internal,r.events[2].internal.n]))
assert.deepEqual(runs[0],runs[1])
assert.deepEqual(runs[1],runs[3])
assert.deepEqual(runs[0].events,replay.slice(1))
assert.deepEqual(runs[0].events[1].motor,runs[2].events[1].motor)
assert.equal(runs[2].events[1].internal.plan,null)
assert.equal(runs[2].events[2].internal.n,4)
const challengeRows=['child','cutEcho','rescue'].map(mode=>{
  const {response,flags,tick}=challenge(w=>[...w].map((_,i)=>1-+(w[i-4]||0)).join(''),cells,mode)
  return {mode,response,flags,tick}
})
assert.deepEqual(challengeRows.map(r=>r.tick),[5,2,5])
const words=['110100011','1110100','1011010']
const checks=words.map(word=>({word,results:['watch','zero'].map(op=>{
  const events=instrument(cells,'grey',true)(word,op)
  return [flags(events),retry(events)]
})}))
writeFileSync('dreamwalker/controls.json',JSON.stringify({runs,challengeRows,checks},null,2)+'\n')
writeFileSync('docs/dreamwalker/replay.json',JSON.stringify({
  mirror,packet,forecast,replay,graft,changed,
  growth:runs.map((r,i)=>({condition:['sham','intact','clear earlier error','restore'][i],
    rememberedError:r.prior,plan:r.events[1].internal.plan,sites:r.events[2].internal.n}))
},null,2)+'\n')
