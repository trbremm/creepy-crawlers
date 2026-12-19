import {questions} from './questions.mjs';
// One local prediction synapse per delay plus the two adjacent receptors.
// Forecast a change, keeping the slower adapting level in the original cell.
export function tissue(depth){
  return Array.from({length:32},()=>({last:null,delta:0,weights:Array(depth+2).fill(0),
    trace:Array(depth+2).fill(0),forecast:0}));
}
// Read prior concentrations only. Each site receives the same local law.
export function rates(lobes,g){
  return lobes.map(({fluid:{fast,slow}})=>g.rate*Math.exp(g.glands.gain*
    (fast-slow)/(.02+fast+slow)));
}
function secrete(lobes,raw,g){
  const next=lobes.map(({learn,fluid},i)=>{
    const release=learn.reduce((s,p,j)=>{
      const miss=Math.abs(raw[i][j]-p.forecast);
      return s+(p.last===null?0:miss/(.01+miss));
    },0)/learn.length;
    const field={};
    for(const k of ['fast','slow']){
      const adjacent=(lobes[(i+7)%8].fluid[k]+lobes[(i+1)%8].fluid[k])/2;
      const mixed=fluid[k]+g.spread*(adjacent-fluid[k]);
      field[k]=mixed+g[k]*(release-mixed);
    }
    return field;
  });
  lobes.forEach((l,i)=>l.fluid=next[i]);
}
export function update(lobes,raw,g,cut){
  // Read every prediction before writing new traces in any lobe.
  if(g.questions)questions(lobes,raw,g,cut);
  const speed=g.glands?(cut.rates??rates(lobes,g)):null;
  if(g.glands)secrete(lobes,raw,g.glands);
  const change=lobes.map((l,i)=>l.learn.map((p,j)=>p.last===null?0:raw[i][j]-p.last));
  return lobes.map((l,i)=>l.learn.map((p,j)=>{
    const x=p.trace,w=p.weights,innovation=raw[i][j]-p.forecast;
    const correction=p.last===null?0:p.forecast-p.last;
    if(!cut.freeze){
      const step=(speed?speed[i]:g.rate)*innovation/(.0001+x.reduce((s,v)=>s+v*v,0));
      for(let k=0;k<w.length;k++)w[k]=Math.max(-1.5,Math.min(1.5,w[k]+step*x[k]));
    }
    for(let k=g.depth-1;k>0;k--)x[k]=x[k-1];
    p.delta=x[0]=change[i][j];
    x[g.depth]=g.ring?0:change[(i+7)%8][j];
    x[g.depth+1]=g.ring?0:change[(i+1)%8][j];
    p.last=raw[i][j];
    p.forecast=p.last+x.reduce((s,v,k)=>s+v*w[k],0);
    if(g.questions)p.forecast+=l.questions.output[j];
    if(g.association&&j===26){
      // A local delay line shares the existing cell's signed prediction error.
      const {depth,rate}=g.association;
      const a=p.association??={level:0,line:Array(depth).fill(0),weights:Array(depth).fill(0)};
      if(!cut.freeze&&!cut.noAssociation){
        const scale=rate*innovation/(.01+a.line.reduce((s,v)=>s+v*v,0));
        a.weights=a.weights.map((v,k)=>Math.max(-1,Math.min(1,v+scale*a.line[k])));
      }
      const level=Math.tanh(8*Math.max(...l.odor.fast));
      a.line.pop();
      a.line.unshift(Math.max(0,level-a.level));
      a.level=level;
      if(!cut.noAssociation)p.forecast+=a.line.reduce((s,v,k)=>s+v*a.weights[k],0);
    }
    return cut.mute?0:g.expression*correction;
  }));
}
