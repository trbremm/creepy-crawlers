// Physics, one-step actuator and scoring. No scoring information in the brain.
import net from 'node:net'
import {createRequire} from 'node:module'
import {readFileSync} from 'node:fs'
import {grow} from '../volumes/seebug_look.mjs'
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error('offline')}
const require=createRequire(import.meta.url)
require('../walk/web/sim.js')
const V=require('../walk/web/vbug.js')
V.load(require('../walk/web/vbug_parts.json'))
const B=require('../walk/web/seebug.js')
B.load(require('../walk/web/seebug_parts.json'))
const {board,checkpoint,jobs}=JSON.parse(readFileSync(0,'utf8'))
function run({cases,saved,teach=false,forced,cut}){
  if(teach && (forced||cut)) throw Error('exam only')
  const brain=grow(B,board,checkpoint,saved)
  const rows=[]
  for(const [i,w] of cases.entries()){
    const e=new V.VMilli(board.body.gene.insect.segments)
    e.reset(w.start)
    const p=e.head()
    const scene=w.markers.map(([d,t])=>[p[0]+d*Math.cos(e.th+t),p[1]+d*Math.sin(e.th+t)])
    brain.reset()
    const eye=brain.see(p,e.th,scene)
    const start=brain.open(w.stream,eye,w.fee,teach,forced?.[i],cut)
    let action=start.action, step=null
    if(action===0){
      const requested=brain.step(eye,e.a,e.h)
      const delivered=requested.map(v=>v.map(x=>Math.max(-1,Math.min(1,x))))
      e.step(delivered)
      const second=brain.see(e.head(),e.th,scene)
      const reply=brain.returnView(cut==='stale'?eye:second,w.fee,teach,cut)
      action=reply.action
      step={requested,delivered,head:e.head(),second,reply}
    }
    const report=action-4
    const loss=report===2?.4:Number(report!==w.truth)
    brain.finish(1-loss,teach)
    rows.push({prior:start.memory[0],report,loss:loss+(step?w.fee:0),look:!!step,
      ...(teach?{}:{p,eye,start,step})})
  }
  return {rows,state:brain.save()}
}
console.log(JSON.stringify(jobs.map(run)))
