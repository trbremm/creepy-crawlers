import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {advance} from '../docs/kraken/routes.js'
import {modes} from '../docs/kraken/sprout.js'
import {listener} from '../volumes/kraken_listen.mjs'

// Physical school and evaluator only. Environment supplies pressure, light and reward.
export async function study({sea,trial,school,id,folder}){
  const config=JSON.parse(readFileSync(folder+'/pupil'+id+'.json'))
  const {rate,world,lessons,pilot}=config
  const gap=d=>3+((d-20)*rate+367)%35
  const teach=[-1,0,1].map(offset=>[14,19,21,26].map(d=>gap(d+offset)))
  if(config.cross){
    const grid=[]
    for(const m of [1,2,3]){
      const repeated=[-1,0,1].map(o=>[14,19,21,26].map(d=>3+((d+o-20)*m+367)%35))
      grid.push(school(1,repeated).lobes.map(l=>l.channel.births))
    }
    writeFileSync(folder+'/cross'+id+'.json',JSON.stringify(grid)+'\n')
    return
  }
  const born=school(world,teach)
  const routes=born.plasticity.routes
  const history=born.lobes.map(l=>l.channel.births)
  console.log('growth',id,rate,history[1])
  assert.ok(history.every(b=>b.length))
  const peak=history[1].at(-1)[1]
  sea.restore(born)
  for(let t=0;t<124;t++)sea.step()
  const dark=sea.save()
  const offer={angle:1.14,r:1.53,audit:true}
  function reach(organ,{bits,fee,sham,shift=0},teach=false,control='live'){
    const fork=structuredClone(dark)
    const signs=[0,1,2].map(j=>(bits>>j)&1?1:-1)
    const target=world*Math.sign(signs[0]+signs[1]+signs[2])
    if(sham)signs[2]=(bits&8)?1:-1
    const times=signs.map((s,j)=>40*j+gap((s===1?14:19)+(j===1?-shift:shift)))
    const onsets=[0,times[0],40,times[1],80]
    fork.lobes.forEach((l,k)=>{
      const r=l.channel=structuredClone(born.lobes[k].channel)
      if(control==='map'){
        const index=modes.indexOf(config.map[k])
        const old=r.evidence[r.branches[0].index], pair=r.evidence[index]
        const scale=Math.hypot(...old)/Math.hypot(...pair)
        assert.ok(Number.isFinite(scale))
        r.evidence[index]=pair.map(x=>x*scale)
        r.branches=[{index,hold:[0,0]}]
      }
      if(control==='cut')r.branches=[]
      if(control==='dormant'){
        // Identical selector using a completely preallocated trace bank.
        const norm=r.evidence.map(([a,b])=>a*a+b*b)
        const index=norm.indexOf(Math.max(...norm))
        r.branches=[{index,hold:r.traces[index]}]
        r.useBank=true
      }
      if(control==='fixed'||control==='swap'){
        const h=control==='fixed'?3:config.donor
        r.branches=[{index:modes.indexOf(h),hold:[0,0]}]
      }
    })
    function darkStep(start,end){
      for(let t=start;t<end;t++)for(const l of fork.lobes)
        advance(l.channel,routes,Number(onsets.includes(t)),0,{lock:true})
    }
    darkStep(0,82)
    const decision=organ.ask(fork.lobes,fee,teach)
    const paid=['always','fixed','swap','cut','dormant'].includes(control)||(control!=='never'&&decision.ask)
    if(paid && control!=='deaf')onsets.push(times[2],120)
    darkStep(82,124)
    const {first,held,at,before}=trial(null,0,{...offer,onsets:[],school:fork,lag:0,cut:{lock:true}})
    const correct=first===target&&held>=25
    const loss=Number(!correct)+(paid?fee:0)
    organ.finish(1-loss,teach)
    return {target,first,held,at,before,paid,loss,...decision,onsets}
  }
  if(config.map){
    const pupil=listener(config.board)
    const result=[]
    for(const shift of [0,2])for(let bits=0;bits<8;bits++){
      const c={bits,fee:.05,sham:false,shift}
      const {target,first,held,at}=reach(pupil,c,false,'map')
      result.push([target,first,held,at])
    }
    writeFileSync(folder+'/map'+id+'.json',JSON.stringify(result)+'\n')
    return
  }
  if(config.transfer){
    const slow=config.transfer==='slow'
    const trained=JSON.parse(readFileSync(folder+(slow?'/slow':'/practice')+'/exam'+id+'.json'))
    const rows=[]
    for(const [which,state] of trained.saved.entries()){
      const pupil=listener(config.board,state)
      for(const fee of [.05,.65])for(let bits=0;bits<16;bits++){
        const c={bits,fee,sham:!!which,shift:slow?1:-2}
        const main=reach(pupil,c)
        const other=reach(pupil,c,false,main.paid?'never':'always')
        assert.deepEqual(main.before,other.before)
        assert.deepEqual(main.loads,other.loads)
        const reduce=r=>[r.first,r.held,r.at,r.loss]
        rows.push({...c,target:main.target,signal:main.signal,loads:main.loads,ask:main.ask,
          paid:reduce(main.paid?main:other),skip:reduce(main.paid?other:main)})
      }
    }
    writeFileSync(folder+(slow?'/smooth':'/transfer')+id+'.json',JSON.stringify({rows})+'\n')
    return
  }
  const probe=listener(config.board)
  const checks=[]
  for(let bits=0;bits<8;bits++){
    const c={bits,fee:.05,sham:false}
    const a=reach(probe,c,false,'always'), b=reach(probe,c,false,'never')
    assert.deepEqual(a.before,b.before)
    assert.deepEqual(a.loads,b.loads)
    if(bits===0||bits===3){
      const ref=trial(null,120,{...offer,onsets:a.onsets,school:born,lag:4,cut:{lock:true}})
      for(const key of ['first','at','held','before'])assert.deepEqual(a[key],ref[key])
    }
    checks.push([bits,a.signal,a.target,a.first,b.first,a.held])
  }
  console.log('probe',id,JSON.stringify(checks))
  if(pilot)return
  const path=folder+'/school'+id+'.json'
  if(!config.exam){
    const schools=[]
    for(const sham of [false,true]){
      const pupil=listener(config.board)
      let rng=7751+id
      const trace=[]
      for(let j=0;j<lessons;j+=32){
        const deck=Array.from({length:32},(_,k)=>k)
        while(deck.length){
          rng=(Math.imul(rng,1664525)+1013904223)>>>0
          const code=deck.splice(Math.floor(deck.length*rng/4294967296),1)[0]
          const fee=code>=16?.65:.05,bits=code%16
          const r=reach(pupil,{bits,fee,sham},true)
          trace.push([code,+r.paid,r.target,r.first,r.held,r.loss])
        }
      }
      schools.push({saved:pupil.save(),trace})
      console.log('practice',id,sham,trace.filter(x=>x[1]).length)
    }
    assert.deepEqual(schools[0].trace[0].slice(0,2),schools[1].trace[0].slice(0,2))
    writeFileSync(path,JSON.stringify({peak,history,checks,schools})+'\n')
    return
  }
  const record=JSON.parse(readFileSync(path))
  assert.deepEqual(checks,record.checks)
  assert.deepEqual(history,record.history)
  const rows=[]
  let before
  for(const [which,schoolState] of record.schools.entries()){
    const pupil=listener(config.board,schoolState.saved)
    for(const shift of [0,2])for(const fee of [.05,.65])for(let bits=0;bits<16;bits++){
      const c={bits,fee,sham:!!which,shift}
      const main=reach(pupil,c)
      if(!before)before=main.before
      assert.deepEqual(main.before,before)
      const other=reach(pupil,c,false,main.paid?'never':'always')
      assert.deepEqual(main.loads,other.loads)
      assert.deepEqual(other.before,before)
      const paid=main.paid?main:other,skip=main.paid?other:main
      if(bits===0 && fee===.05){
        const reference=trial(null,120,{...offer,onsets:main.onsets,school:born,lag:4,cut:{lock:true}})
        for(const k of ['first','held','at','before'])assert.deepEqual(main[k],reference[k])
        assert.deepEqual(main,reach(listener(config.board,schoolState.saved),c))
      }
      const reduce=r=>[r.first,r.held,r.at,r.loss]
      rows.push({...c,target:main.target,signal:main.signal,loads:main.loads,ask:main.ask,
        paid:reduce(paid),skip:reduce(skip)})
    }
    assert.deepEqual(pupil.save().weights,schoolState.saved.weights)
  }
  // Opposite hidden target, same two early clues and price.
  for(let i=0;i<rows.length;i++){
    for(const j of [i^4,i^8])assert.deepEqual(rows[i].loads,rows[j].loads)
  }
  const arms={}
  for(const arm of ['fixed','swap','cut','dormant']){
    arms[arm]=[]
    for(const shift of [0,2])for(let bits=0;bits<8;bits++){
      const r=reach(probe,{bits,shift,sham:false,fee:.05},false,arm)
      assert.deepEqual(r.before,before)
      arms[arm].push([r.target,r.first,r.held,r.at])
    }
  }
  const common=[]
  if(id===0)for(const m of [1,2,3]){
    const lessons=[-1,0,1].map(o=>[14,19,21,26].map(d=>3+((d+o-20)*m+367)%35))
    common.push(school(1,lessons).lobes.map(l=>l.channel.births))
  }
  writeFileSync(folder+'/exam'+id+'.json',JSON.stringify({peak,history,rows,arms,common})+'\n')
}
