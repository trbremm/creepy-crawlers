// Afferent and efferent pulses traverse the same Mendel-grown Voice geometry.
// No gap, world order, aperture label, direction or time enters a synapse.
import {tissue} from './voice.mjs'
const mul=([a,b],[x,y])=>[a*x-b*y,a*y+b*x]
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const zeros=n=>Array(n).fill(0)
export function hatch(board,saved,{stagedSlots=false,minimumReturns=800}={}){
  const {tissue:g,gene,receptors,sites,motors}=board
  const inlet=tissue({...g,substeps:gene.clock})
  const outlet=tissue({...g,substeps:gene.output_ticks})
  const pass=v=>inlet.pulse(receptors,v,sites).map(x=>x/(g.damping*g.axial**4))
  const send=v=>outlet.pulse(motors.map(i=>100+i),v,motors.map(i=>150+i))
    .map(x=>x/(g.damping*g.axial**2))
  const s=saved?structuredClone(saved):{seed:gene.seed,age:0,baseline:.5,
    cells:receptors.map(()=>({w:zeros(5),trials:[],births:[],order:0})),turn:0}
  const draw=()=>((s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0)/4294967296)
  let frame
  return {
    listen(waves,learn=false,cut={}){
      const [a,b,x,y]=pass(waves)
      const beat=mul([a,b],[x,-y])
      const patterns=s.cells.map(c=>{
        let z=beat
        for(let n=1;n<c.order;n++)z=mul(z,beat)
        return [1,...beat,...(c.order&&!cut.bud?z:[0,0])]
      })
      const volts=send([...s.cells.map((c,i)=>dot(c.w,patterns[i])),...zeros(8)])
      const prob=patterns.map((_,i)=>learn ? .12+.76/(1+Math.exp(-volts[i])):1/(1+Math.exp(-volts[i])))
      const mask=prob.map(p=>Number(p>(learn?draw():.5)))
      frame={patterns,prob,mask,beat}
      return mask
    },
    hear(returned,learn=false,echo){
      if(learn&&echo){
        const [u,v,w,q]=pass(echo)
        frame.back=mul([u,v],[w,-q])
      }
      const [strain]=pass([returned,0,0,0])
      const v=send([...zeros(4),s.turn*strain,...zeros(7)])[4]
      const side=v===0&&learn?(draw()>.5?1:-1):(v>0?1:-1)
      Object.assign(frame,{strain,side,v})
      return {side,v}
    },
    finish(payment,learn=false,cut={}){
      if(learn){
        const {patterns,prob,mask,beat,strain,side,v}=frame
        const delta=payment-s.baseline
        s.baseline+=.025*delta
        s.turn+=.15*(delta*side-.02*v)*strain
        s.age++
        for(const [i,c] of s.cells.entries()){
          const e=delta*(mask[i]-prob[i])
          c.w=c.w.map((w,k)=>w+(c.order ? .12 : .025)*e*patterns[i][k])
          // Only a returning carrier can extend a branch. Repeated local
          // mixing grows a chain of exploratory tips, one per maturation.
          if(mask[i]&&frame.back&&!cut.noReturn){
            if(c.trials.length<4 && (!c.trials.length||c.trials.at(-1).age>=32))
              c.trials.push({age:0,p:[0,0]})
            let z=beat
            // In the timing control, reserve the slots at birth but
            // begin updating each on the original recruitment tick.
            let previous
            for(const tip of c.trials){
              if(stagedSlots && previous && previous.age<=32)break
              previous=tip
              z=mul(z,frame.back)
              tip.age++
              tip.p=tip.p.map((p,k)=>p+e*z[k])
            }
          }
          if(s.age%256===0&&c.trials.length===4&&c.trials.at(-1).age>=minimumReturns){
            const power=c.trials.map(t=>dot(t.p,t.p)/t.age)
            const best=power.indexOf(Math.max(...power))
            if(power[best]>.35){
              if(c.order===best+2)continue
              c.order=best+2
              c.w[3]=c.w[4]=0
              c.births.push([s.age,c.order,power])
            }
          }
        }
      }
      frame=null
    },
    save:()=>structuredClone(s)
  }
}

// Fixed bilateral sensory terminals to the existing mantle.
export function routeLight(eyes,angles,voltage){
  return angles.map((theta,j)=>eyes[j]*(1+Math.tanh(voltage*8*Math.sin(theta))))
}
export function localCoupling(angles,gain,mask,voltage){
  return angles.map((theta,j)=>gain*mask[j%4]*(1+.8*Math.tanh(voltage*Math.sin(theta))))
}
