// Replay distinct pressures through the frozen fringe and the live mantle.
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
const starts=new Map()
function reach(v,angle){
  sea.restore(born)
  sea.brain.cut.readOnly=true
  const raw=sea.sense.bind(sea)
  sea.sense=()=>{const s=raw();s.eye=routeLight(s.eye,angles,v);return s}
  sea.foodCount=2
  const [x,z]=sea.center
  for(const k of [0,1]){
    const a=sea.d.qpos[2]+(2*k-1)*1.14+angle
    sea.place(k,[x+1.53*Math.cos(a),z+1.53*Math.sin(a)])
  }
  sea.mj.mj_forward(sea.m,sea.d)
  const state=[...sea.d.qpos,...sea.d.qvel]
  if(!starts.has(angle))starts.set(angle,state)
  assert.deepEqual(state,starts.get(angle))
  const effort=[]
  let first=0,held=0,at=-1,work=0,work80=0,done=false
  const trace=createHash('sha256')
  for(let t=0;t<104;t++){
    sea.step()
    effort.push(sea.effort)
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
  return {first,at,held,work80,work,effort,trace:trace.digest('hex')}
}

const archived=readFileSync(process.argv[4]+'/gain'+i+'.jsonl','utf8')
  .trim().split(/\r?\n/).map(x=>JSON.parse(x))
const rows=[]
for(const pressure of [-2,-1,0,1,2]){
  const source=archived.find(r=>r.pressure===pressure)
  const p=tau*((source.k*5%16)+source.shift)/16
  assert.deepEqual(pupil.listen(field(p,.79*source.k)),source.mask)
  const {v,side}=pupil.hear(pressure)
  pupil.finish(0)
  assert.equal(v,source.v)
  for(const angle of [0,-.08,.08])for(const gain of [1,.125]){
    const r={angle,gain,pressure,v,side,...reach(gain*v,angle)}
    if(!angle){
      for(const old of archived.filter(x=>x.gain===gain&&x.pressure===pressure))
        for(const key of ['v','side','first','at','held','work80','work','trace'])
          assert.equal(r[key],old[key])
    }
    rows.push(r)
  }
}
assert.deepEqual(pupil.save(),record.saved)
sea.close()
writeFileSync(process.argv[4]+'/window'+i+'.jsonl',rows.map(r=>JSON.stringify(r)).join('\n')+'\n')
