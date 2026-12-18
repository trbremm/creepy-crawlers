// A stored coincidence is the displacement at the paired pressure impulse
// and the subsequent local light contrast. No clock or trial label.
import {advance,channel} from '../docs/kraken/routes.js'
import {tissue} from './voice.mjs'
import {develop} from './cajal_stop.mjs'

const multiply=([x,y],[a,b])=>[x*a-y*b,x*b+y*a]
const power=w=>w[0]*w[0]+w[1]*w[1]
function association(rows) {
  const w=[0,0]
  for(const {phase,sign} of rows)for(let i=0;i<2;i++)w[i]+=sign*phase[i]
  return w.map(x=>x/rows.length)
}

// Only the working chain survives. Each new site multiplies its predecessor
// by the same joint pressure displacement. No table of preferred orders.
export function extend(rows,depth,control='live'){
  let scratch=rows, best=null
  const bank=[]
  for(let n=1;n<=depth;n++){
    const weights=association(scratch)
    const candidate={n,weights}
    if(control==='bank')bank.push(candidate)
    else if(!best || (typeof control==='function'
      ? control(power(best.weights),power(weights))
      : power(weights)>power(best.weights)))best=candidate
    if(n<depth)scratch=scratch.map(({phase,sign},i)=>({
      phase:multiply(phase,rows[i].phase),sign
    }))
  }
  if(control==='bank')best=bank.reduce((a,b)=>power(a.weights)>=power(b.weights)?a:b)
  return {weights:best.weights,sites:Array.from({length:best.n-1},()=>[0,0])}
}

export function hear(g,samples){
  const r=channel(g)
  for(const value of samples)advance(r,g,value,0,{lock:true})
  return r.hold.slice(4,6)
}

export function remember(ears,phase,light){
  const mean=light.reduce((a,b)=>a+b)/light.length
  ears.forEach((rows,i)=>rows.push({phase,sign:Math.sign(light[i]-mean)}))
}

export function listener(board,saved){
  const tissue=develop(board,saved)
  return {
    choose(price,teach,signals=[0,0]){
      tissue.inspect([...signals,1,5*price])
      const {action,loads}=tissue.choose([4,5,6],teach)
      return {choice:action-4,loads:loads.slice(4,7)}
    },
    finish:(reward,teach)=>tissue.finish(reward,teach),
    save:()=>tissue.save()
  }
}

export function developEar(g,history,choice,control='live'){
  return history.map(rows=>extend(rows,choice===2?g.depth:1,control))
}

export function transmit(g,lobes,ear,phase,cut=false){
  lobes.forEach((l,i)=>{
    const contact=ear[i]
    let value=phase
    for(const site of contact.sites){
      const xy=multiply(value,phase)
      site[0]=xy[0]; site[1]=xy[1]
      value=site
    }
    const r=l.channel=channel(g)
    for(let k=0;k<2;k++){
      r.weights[4+k]=contact.weights[k]
      r.hold[4+k]=cut?0:value[k]
    }
  })
}

// Two matched columns arbitrate successive candidate contacts. Cut the
// input waves and the resident contact wins every tie.
export function compare(board,cut=false){
  const mesh=tissue({...board.tissue,substeps:board.gene.clock})
  return (a,b)=>{
    const [left,right]=mesh.pulse([0,24],cut?[0,0]:[a,b],[100,124])
    return right>left
  }
}

export function strengths(early,late){
  return [early,late].map(ear=>2*Math.hypot(...ear[1].weights))
}
