// One local prediction synapse per delay plus the two adjacent receptors.
// Forecast a change, keeping the slower adapting level in the original cell.
export function tissue(depth){
  return Array.from({length:32},()=>({last:null,delta:0,weights:Array(depth+2).fill(0),
    trace:Array(depth+2).fill(0),forecast:0}));
}
export function update(lobes,raw,g,cut){
  // Read every prediction before writing new traces in any lobe.
  const change=lobes.map((l,i)=>l.learn.map((p,j)=>p.last===null?0:raw[i][j]-p.last));
  return lobes.map((l,i)=>l.learn.map((p,j)=>{
    const x=p.trace,w=p.weights,innovation=raw[i][j]-p.forecast;
    const correction=p.last===null?0:p.forecast-p.last;
    if(!cut.freeze){
      const step=g.rate*innovation/(.0001+x.reduce((s,v)=>s+v*v,0));
      for(let k=0;k<w.length;k++)w[k]=Math.max(-1.5,Math.min(1.5,w[k]+step*x[k]));
    }
    for(let k=g.depth-1;k>0;k--)x[k]=x[k-1];
    p.delta=x[0]=change[i][j];
    x[g.depth]=change[(i+7)%8][j];
    x[g.depth+1]=change[(i+1)%8][j];
    p.last=raw[i][j];
    p.forecast=p.last+x.reduce((s,v,k)=>s+v*w[k],0);
    return cut.mute?0:g.expression*correction;
  }));
}
