// Held-out physical forks. Only the gain to the eye terminals varies within a group.
import {sea,reset,records,boards,field,tau,angles} from './moire_tank.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {hatch,routeLight} from '../volumes/kraken_fringe.mjs'

const i=Number(process.argv[3])
const record=records.filter(r=>r.order===4&&r.mode==='normal')[i]
const pupil=hatch(boards[i],record.saved)
reset(i,[])
for(let t=0;t<124;t++)sea.step()
const born=sea.save()
let start
function reach(v){
  sea.restore(born)
  sea.brain.cut.readOnly=true
  const raw=sea.sense.bind(sea)
  sea.sense=()=>{const s=raw();s.eye=routeLight(s.eye,angles,v);return s}
  sea.foodCount=2
  const [x,z]=sea.center
  for(const k of [0,1]){
    const a=sea.d.qpos[2]+(2*k-1)*1.14
    sea.place(k,[x+1.53*Math.cos(a),z+1.53*Math.sin(a)])
  }
  sea.mj.mj_forward(sea.m,sea.d)
  const state=[...sea.d.qpos,...sea.d.qvel]
  start??=state
  assert.deepEqual(state,start)
  let first=0,held=0,at=-1,work=0,work80=0,done=false
  const trace=createHash('sha256')
  for(let t=0;t<104;t++){
    sea.step()
    work+=sea.effort
    if(t===79)work80=work
    trace.update(JSON.stringify([...sea.d.qpos,...sea.d.ctrl]))
    if(done || (at<0&&t>=80))continue
    const hits=[false,false]
    for(let n=0;n<sea.d.ncon;n++){
      const pair=sea.d.contact.get(n)
      for(const g of pair.geom)if(g===65||g===66)hits[g-65]=true
      pair.delete?.()
    }
    if(at<0&&hits.some(Boolean)){at=t;first=+hits[1]-hits[0]}
    if(at>=0)done=!first||!hits[(first+1)/2]||++held===25
  }
  delete sea.sense
  return {first,at,held,work80,work,trace:trace.digest('hex')}
}

const rows=[]
for(const shift of [-.43,.43])for(let k=0;k<8;k++){
  const p=tau*((k*5%16)+shift)/16
  const waves=field(p,.79*k)
  const wind=Math.floor((((record.order*p/tau+.125)%1)+1)%1*4)
  for(const target of [-1,1])for(const flip of [-1,1]){
    const noise=Array.from({length:4},(_,j)=>flip*(((k>>(j%3))&1)?1:-1))
    noise[wind]=target
    const mask=pupil.listen(waves)
    const xs=noise.filter((_,j)=>mask[j])
    const sum=xs.reduce((a,b)=>a+b,0)
    const {side,v}=pupil.hear(sum)
    pupil.finish(0)
    for(const gain of [1,.125,0,-1]){
      rows.push({shift,k,target,flip,wind,mask,arm:'live',pressure:sum,cost:xs.length,side,v,
                 ...reach(gain*v),gain})
    }
  }
}
assert.deepEqual(pupil.save(),record.saved)
sea.close()
const previous=readFileSync(process.argv[4]+'/challenge'+i+'.jsonl','utf8')
  .trim().split(/\r?\n/).map(x=>JSON.parse(x)).filter(r=>r.arm==='live')
const original=rows.filter(r=>r.gain===1).map(({gain,...r})=>r)
assert.equal(original.length,previous.length)
original.forEach((r,j)=>assert.deepEqual(r,previous[j]))
writeFileSync(process.argv[4]+'/gain'+i+'.jsonl',rows.map(r=>JSON.stringify(r)).join('\n')+'\n')
