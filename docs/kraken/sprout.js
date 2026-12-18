// A precursor measures local phase/light association. Only recruited
// contacts carry pressure into the valve. No duration or side label.
export const modes=Array.from({length:17},(_,i)=>i+1).filter(h=>h%5 && h%7)
export function bud(){
  return {evidence:modes.map(()=>[0,0]), traces:modes.map(()=>[0,0]),
    branches:[], births:[], exposures:0}
}
export function grow(r,g,pulse,light,mean,lit,x,y,cut){
  let u=1,v=0,i=0
  if(lit && !cut.lock){
    r.exposures++
    for(const [j,w] of r.evidence.entries()){
      for(let k=0;k<2;k++)w[k]+=Math.sign(light-mean)*g.rate*r.traces[j][k]
    }
    const strengths=r.evidence.map(([a,b])=>a*a+b*b)
    const best=strengths.indexOf(Math.max(...strengths))
    if(strengths[best]>g.sprout.floor && best!==r.branches[0]?.index){
      r.branches=[{index:best,hold:[0,0]}]
      r.births.push([r.exposures,modes[best]])
    }
  }
  r.drive=0
  for(const branch of r.branches){
    const j=branch.index
    const w=r.evidence[j], h=r.useBank?r.traces[j]:branch.hold
    if(!cut.silent)r.drive+=w[0]*h[0]+w[1]*h[1]
  }
  for(let h=1;h<=17;h++){
    ;[u,v]=[u*x-v*y,v*x+u*y]
    if(h!==modes[i])continue
    for(const trace of [r.traces[i],...r.branches.filter(b=>!r.useBank && b.index===i).map(b=>b.hold)]){
      trace[0]=lit?0:g.persist*trace[0]+pulse*u
      trace[1]=lit?0:g.persist*trace[1]+pulse*v
    }
    i++
  }
  r.flow=1/(1+Math.exp(-g.gain*r.drive))
  return r.flow
}
