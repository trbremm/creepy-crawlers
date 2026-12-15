'use strict'
const tau=2*Math.PI
function field({twist=9,cx=.13,cy=-.09,k=12,d=1.8,fine=false}={}){
  const a=twist*tau/360, u=k*(Math.cos(a)-1), v=k*Math.sin(a)
  // Two times each matched carrier product has unit difference amplitude.
  function pair(p,q){
    return fine ? 2*Math.cos(tau*p)*Math.cos(tau*(p+q)) : Math.cos(tau*q)
  }
  function ring(x,y,t){
    const r=Math.hypot(x-cx,y-cy)
    return pair(k*r,d*r+t)
  }
  function grid(x,y){
    return .5*(pair(k*x,u*x+v*y)+pair(k*y,u*y-v*x))
  }
  return function sample(x,y,t,mode='RG',stroke=.18){
    const r=ring(x,y,t),g=grid(x,y)
    if(mode==='RG') return r*grid(x+stroke*r,y)
    if(mode==='GR') return g*ring(x+stroke*g,y,t)
    if(mode==='reverse') return g*r
    return r*g
  }
}
function read(sample,t,n=64,layers=8,mode='RG',stroke=.18){
  let sum=0
  for(let i=0;i<n;i++) for(let j=0;j<n;j++)
    for(let z=0;z<layers;z++)
      sum+=sample((2*i+1)/n-1,(2*j+1)/n-1,t+z/layers,mode,stroke)
  return sum/(n*n*layers)
}
if(typeof module!=='undefined') module.exports={field,read,tau}
