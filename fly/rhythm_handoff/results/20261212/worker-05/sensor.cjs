'use strict'
const step=Math.PI/6
const angles=Array.from({length:12},(_,i)=>i*step)
const wrap=t=>Math.atan2(Math.sin(t),Math.cos(t))
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v))
const sum=v=>v.reduce((a,b)=>a+b,0)
function moment(values){
  let x=0,y=0
  for(let i=0;i<12;i++){
    x+=values[i]*Math.cos(angles[i])
    y+=values[i]*Math.sin(angles[i])
  }
  return Math.atan2(y,x)
}
// At acquisition, fit a parabola to log brightness around the peak.
function acquire(delta){
  const peak=Math.max(...delta), k=delta.indexOf(peak)
  const l=Math.log(Math.max(1e-8,delta[(k+11)%12])/peak)
  const r=Math.log(Math.max(1e-8,delta[(k+1)%12])/peak)
  const width=step/Math.sqrt(clamp(-l-r,1,4))
  const offset=clamp((r-l)*width*width/(2*step),-step/2,step/2)
  return {angle:angles[k]+offset,width,amp:peak*4/3*Math.exp(.5*(offset/width)**2)}
}
function profile(p,t){
  const z=wrap(t-p.angle)/p.width
  return p.amp*Math.exp(-.5*z*z)
}
// One damped least squares update of angle and width per tick.
function track(p,ring,other){
  let aa=.00002, ab=0, bb=.0001, ar=0, br=0
  for(let i=0;i<12;i++){
    const t=angles[i], z=wrap(t-p.angle)/p.width, v=profile(p,t)
    const residual=ring[i]-.05-v-(other?profile(other,t):0)
    const a=v*z/p.width, b=a*z
    aa+=a*a; ab+=a*b; bb+=b*b; ar+=a*residual; br+=b*residual
  }
  const det=aa*bb-ab*ab
  p.angle=wrap(p.angle+clamp((bb*ar-ab*br)/det,-.06,.06))
  p.width=clamp(p.width+clamp((aa*br-ab*ar)/det,-.02,.02),step/2,.55)
}
function makeReader({makeCadence}){
  const read=makeCadence()
  let last=null, age=1, target=null, bg=null, full=0
  return (ring,dt)=>{
    age+=dt
    const delta=ring.map((v,i)=>last?v-last[i]:0)
    last=ring.slice()
    const jump=sum(delta)
    const pulse=jump>.045 && age>.03
    if(pulse){
      age=0
      if(!target){target=acquire(delta); full=target.amp}
      else target.angle=moment(delta)
      target.amp=full
      const back=ring.map((v,i)=>v-.05-4*delta[i]/3)
      bg=sum(back)>.15?{angle:moment(back),amp:.6,width:bg?bg.width:.27}:null
    }else if(target && jump<-.045) target.amp=.25*full
    const g=read({pulse,dt})
    if(!target || age>.19) return [0,0]
    if(bg) track(bg,ring,target)
    track(target,ring,bg)
    return [g*Math.cos(target.angle),g*Math.sin(target.angle)]
  }
}
module.exports=makeReader

