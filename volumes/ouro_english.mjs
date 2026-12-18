// Isolated experiment. Genome and pulse dynamics from Genesis. No English,
// selected noun, question class or target position enters this receiver.
import {tissue} from './voice.mjs'
const face=Array.from({length:25},(_,i)=>100+i)
const zeros=planes=>Array(625*planes).fill(0)
export function organ({ordinary,lexical},planes,saved=zeros(planes)){
  const names=tissue({...lexical,substeps:4})
  const words=tissue({...ordinary,substeps:5})
  const motor=tissue(ordinary)
  const w=saved.slice()
  let trace=zeros(planes)
  function hear({inlets,channels},cut=false){
    const a=names.pulse(inlets,inlets.map(()=>1),face,{split:cut})
    for(let p=0;p<planes;p++){
      const sites=channels.filter(x=>Math.floor(x/25)===p).map(x=>x%25)
      if(!sites.length)continue
      const b=words.pulse(sites,sites.map(()=>1),face)
      for(let i=0;i<25;i++)for(let j=0;j<25;j++)trace[625*p+25*i+j]+=a[i]*b[j]
    }
  }
  function sum(){
    let drive=0
    for(let i=0;i<w.length;i++)drive+=trace[i]*w[i]
    return drive
  }
  function finish(){
    const drive=sum()
    const [a,b]=motor.pulse([100,124],[drive,-drive],[150,174])
    return a===b?null:Number(a>b)
  }
  function end(outcome=null,rule='add'){
    if(outcome!==null && (rule!=='mistake' || finish()!==outcome)){
      const [a,b]=words.pulse([0,24],[outcome,1-outcome],[100,124])
      // Normalized delta rule uses the same outcome, no change marker or clock.
      let update=a-b
      if(rule==='delta'){
        const energy=trace.reduce((s,x)=>s+x*x,0)
        update=energy?(update-sum())/energy:0
      }
      for(let i=0;i<w.length;i++)w[i]+=trace[i]*update
    }
    trace=zeros(planes)
  }
  return {hear,finish,end,save:()=>w.slice()}
}
