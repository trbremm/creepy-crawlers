// Fork a free swimmer. The replay replaces only the fringe-to-eye input.
import {sea, reset, records, dir, read, run} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const i=Number(process.argv[3]), ticks=240, warm=180
const record=records.filter(r=>r.order===2)[i]
const original={frames:[]}
reset(i,[])
const restored=run(i,record,{},original.frames,900,.18,7)
assert.deepEqual(restored,read(dir+'/live'+i+'.json')[0].score)
if(i===0)assert.deepEqual(original.frames,read(dir+'/movie0.json').frames)
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex')
reset(i,[])
const prefix=[]
run(i,record,{},prefix,warm,.18,7)
assert.deepEqual(prefix,original.frames.slice(0,warm/2))
const born=sea.save()

function fork(axis,delta,replay=false){
  sea.restore(born)
  sea.brain.cut.readOnly=true
  sea.d.qvel[axis]+=delta
  sea.mj.mj_forward(sea.m,sea.d)
  const step=sea.step, trace=[], eyes=[], frames=[]
  sea.step=function(){
    step.call(this)
    eyes.push([...this.last.eye])
    trace.push([...this.massCenter,this.d.qpos[2],this.effort])
    assert.equal(this.cmd.jet,0)
  }
  // moire_tank retains the last live tape. One full turn is zero offset.
  const score=run(i,record,replay?{shift:ticks}:{},frames,ticks,.18,7)
  if(!delta)frames.forEach(f=>assert.deepEqual({...f,t:warm+f.t},original.frames[(warm+f.t)/2]))
  delete sea.step
  assert.equal(eyes.length,ticks)
  assert.equal(score.meals,0)
  return {trace,score,hash:digest(eyes),starts:frames[0].center}
}

const base=fork(0,0)
assert.deepEqual(fork(0,0,true),base)
const panels=[]
for(const [axis,impulse] of [[0,.30],[2,.65]]){
  assert.deepEqual(fork(0,0),base)
  const neutral=[-1,1].map(sign=>fork(axis,sign*impulse,true))
  for(const n of neutral)assert.equal(n.hash,base.hash)
  const live=[],cross=[]
  for(const sign of [-1,1]){
    const own=fork(axis,sign*impulse)
    assert.deepEqual(fork(axis,sign*impulse,true),own)
    const other=fork(axis,-sign*impulse,true)
    assert.equal(other.hash,own.hash)
    live.push(own)
    cross.unshift(other)
  }
  panels.push({axis,impulse,live,cross,neutral})
}
sea.close()
writeFileSync(process.argv[4]+'/motion'+i+'.json',JSON.stringify({i,warm,ticks,base,panels})+'\n')
