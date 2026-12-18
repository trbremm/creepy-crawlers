import {sea,reset,records,dir,boards,read,field,tau,angles} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
import {hatch,routeLight} from '../volumes/kraken_fringe.mjs'
function run(i,record,cut,frames,ticks){
  const pupil=hatch(boards[i],record.saved)
  const origin=sea.massCenter
  let last=origin,path=0,work=0,turned=0,seen=0
  const raw=sea.sense.bind(sea)
  let mask,side,p,wind,voltage
  sea.sense=()=>{
    const s=raw()
    const [x,z]=sea.center,a=sea.d.qpos[2]
    p=2.3*x+3.1*z+a
    const common=12*x-13*z
    wind=Math.floor((((record.order*p/tau+.125)%1)+1)%1*4)
    mask=pupil.listen(field(p,common),false,cut)
    const pressure=s.eye.reduce((sum,v,j)=>sum+Math.sin(angles[j])*v,0)
    const sound=mask.reduce((sum,v,j)=>sum+v*(j===wind?pressure:Math.sin(3*x+5*z+2.7*j)*.14),0)
    const r=pupil.hear(sound*6)
    voltage=r.v
    side=r.side
    pupil.finish(0)
    seen+=mask[wind]
    // Fixed bilateral sensory terminals. No jet or hand.
    s.eye=routeLight(s.eye,angles,voltage)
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
  return {path,work,turned,seen,net:Math.hypot(last[0]-origin[0],last[1]-origin[1]),meals:sea.meals}
}
const food=angles.map((a,i)=>[(2+i*.18)*Math.cos(a+.24),(2+i*.18)*Math.sin(a+.24)])
const ticks=Number(process.argv[3]??800)
const rows=[]
for(const cut of [{},{bud:true}]){
  reset(0,food)
  const frames=[]
  const score=run(0,records[0],cut,frames,ticks)
  console.log(cut,score)
  rows.push({cut,score,frames})
  writeFileSync(dir+'/swim.json',JSON.stringify(rows))
}
sea.close()
