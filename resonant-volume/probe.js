const {field,tau}=require('./field')
const f=field(), piston=field({d:0})
function split(n,sample,count,control){
  let left=0,right=0,error=0
  for(let i=0;i<n;i++) for(let j=0;j<n;j++){
    const x=(2*i+1)/n-1,y=(2*j+1)/n-1
    let a=0,b=0
    for(let s=0;s<count;s++){
      a+=sample(x,y,s/count)/count
      if(control)b+=control(x,y,s/count)/count
    }
    if(i<n/2)left+=a
    else right+=a
    error+=(a-b)**2
  }
  return {n,count,left:2*left/n/n,right:2*right/n/n,mean:(left+right)/n/n,
    rmsError:control?Math.sqrt(error)/n:undefined}
}
function signal(t,layers,mode){
  let a=0
  for(let i=0;i<layers;i++)a+=f(.13,-.09,t+i/layers,mode)/layers
  return a
}
function spectrum(mode){
  const trace=Array.from({length:128},(_,i)=>signal(i/128,8,mode))
  return [0,1,8,16].map(h=>{
    let x=0,y=0
    trace.forEach((v,i)=>{x+=v*Math.cos(tau*h*i/128);y+=v*Math.sin(tau*h*i/128)})
    return {h,magnitude:Math.hypot(x,y)/128}
  })
}
function loop(layers,hz,gain,variant='live'){
  const dc=-spectrum('RG')[0].magnitude // signed negative at this probe
  let phase=0,trace=[]
  for(let i=0;i<=30*hz;i++){
    const reading=variant==='constant'?dc:signal(phase,layers,'RG')-(variant==='centered'?dc:0)
    if(i%(hz/10)===0)trace.push([i/hz,phase,reading])
    phase+=(.2+gain*reading)/hz
  }
  return {layers,hz,gain,variant,end:trace.at(-1)[1],lastFive:trace.at(-1)[1]-trace.at(-51)[1],trace}
}
const results={controls:['constant','centered'].map(v=>loop(8,120,1,v)),
  temporal:[48,96].map(m=>split(256,field({fine:true,twist:5}),m)),
  split:[64,128].map(n=>split(n,f,32,piston)),RG:spectrum('RG'),GR:spectrum('GR'),
  loops:[loop(1,60,0),loop(1,60,1),loop(1,120,1),loop(8,60,1),loop(8,120,1)],
  fine:[256,512].map(n=>split(n,field({fine:true,twist:5}),24))}
require('fs').writeFileSync('probe.json',JSON.stringify(results))
console.log({...results,loops:results.loops.map(({trace,...r})=>r)})
