// Signed deviations about ambient. The pressure vector is the entire state.
// Every edge reads the prior plane, so no change crosses two edges in a tick.
export function step(sheet,p,ports,constant=false){
  const next=sheet.sites.map(({leak,edges},i)=>{
    let x=leak*p[i];
    for(const {from,gain,gate,sensitivity} of edges){
      const aperture=gate<0?1:constant ? .5 : Math.tanh(p[gate]*sensitivity);
      x+=gain*p[from]*aperture;
    }
    return Math.max(-2,Math.min(2,x));
  });
  for(const [at,value] of ports)next[at]=Math.max(-2,Math.min(2,next[at]+value));
  return next;
}
