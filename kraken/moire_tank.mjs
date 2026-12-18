// Physics and environment only. The fringe and the mantle own actions.
import {readFileSync,writeFileSync} from 'node:fs'
import {Socket} from 'node:net'
import {Sea,angles} from '../docs/kraken/free.js'
import load from '../docs/tentacle/mujoco.js'
import mendel from '../mendel/kraken_routes.cjs'
import {hatch,routeLight,localCoupling} from '../volumes/kraken_fringe.mjs'
import assert from 'node:assert/strict'
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')}
const dir=process.argv[2],read=p=>JSON.parse(readFileSync(p))
const boards=read(dir+'/boards.json'),records=read(dir+'/learning.json')
const {nodes,plasticity}=mendel.read(read('kraken/results/routes-v1/genome.json'))
const sea=new Sea(await load(),read('docs/tentacle/tent.json').xml[8],nodes,plasticity)
const tau=2*Math.PI
function reset(i,food){
  sea.reset()
  sea.drive='arms'
  sea.foodCount=food.length
  sea.brain.cut.readOnly=true
  const w=read('kraken/results/rhythm-v1/live'+i+'.json').weights
  sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=w[j].slice())
  for(let k=0;k<8;k++)sea.place(k,food[k]??[20+k,20])
  sea.mj.mj_forward(sea.m,sea.d)
}
function field(p,c){
  return [Math.cos(c+p),Math.sin(c+p),Math.cos(c),Math.sin(c)]
}
let tape
function run(i,record,cut,frames,ticks,gain,scale){
  const pupil=hatch(boards[i],record.saved)
  const origin=sea.massCenter
  const commands=[]
  let last=origin,path=0,work=0,turned=0,seen=0
  const raw=sea.sense.bind(sea)
  let mask,side,p,wind,voltage
  sea.sense=()=>{
    const s=raw()
    const [x,z]=sea.center,a=sea.d.qpos[2]
    p=scale*(2.3*x+3.1*z+a)
    const common=12*x-13*z
    wind=Math.floor((((record.order*p/tau+.125)%1)+1)%1*4)
    mask=pupil.listen(field(p,common),false,cut)
    const pressure=s.angle.reduce((sum,v,j)=>sum+Math.sin(angles[j])*v[0],0)
    const sound=mask.reduce((sum,v,j)=>sum+v*(j===wind?pressure:Math.sin(3*x+5*z+2.7*j)*.14),0)
    const r=pupil.hear(sound*6)
    voltage=r.v
    side=r.side
    pupil.finish(0)
    commands.push([mask,voltage])
    if(cut.shift)[mask,voltage]=tape[(commands.length-1+cut.shift)%ticks]
    seen+=mask[wind]
    // Fixed bilateral sensory terminals. No jet or hand.
    s.eye=localCoupling(angles,gain,mask,voltage)
    return s
  }
  for(let t=0;t<ticks;t++){
    sea.step()
    const now=sea.massCenter
    path+=Math.hypot(now[0]-last[0],now[1]-last[1])
    work+=sea.effort
    turned+=Math.abs(sea.d.qvel[2])*.02
    last=now
    if(frames&&t%2===0)frames.push({t,center:sea.center,arms:sea.arms,food:sea.food,angle:sea.d.qpos[2],mask,p,side,voltage,wind})
  }
  delete sea.sense
  if(!cut.shift)tape=commands
  return {path,work,turned,seen,net:Math.hypot(last[0]-origin[0],last[1]-origin[1]),meals:sea.meals}
}



export {sea,run,reset,records,dir,boards,read,field,tau,angles}
