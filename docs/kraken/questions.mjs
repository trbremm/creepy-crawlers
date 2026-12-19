import {regulate} from './episodes.mjs';
// Two equal paths rotated by +/- theta meet in a sum and a quadrature
// difference. The latter is demodulated by -i. Both outputs retain sign.
export function join(x,gap,depth){
  const theta=Math.PI/2*(1-(gap/depth)**2);
  return [x*Math.cos(theta),x*Math.sin(theta)];
}

// Sparse activity, dense potential connectivity within each anatomical sector.
// All changes at a given age share one address list. Credit uses the old list.
export function project(l,g,values,errors,cut,tuning=null){
  const n=g.cortex+g.tree+g.head, width=values.length;
  if(errors.length!==n||width!==n+2)throw Error('Incomplete question plane');
  const stride=g.phase?2*width:width;
  const state=l.questions??={last:values,frames:[],pending:0,
    rows:Array.from({length:n},()=>Array(stride*g.depth).fill(0))};
  const {rows,frames}=state;
  if(rows.length!==n||rows.some(w=>w.length!==stride*g.depth))throw Error('Missing projection');
  if(!cut.freeze&&!cut.noAssociation){
    const energies=[.01,.01];
    for(const f of frames)for(let k=0;k<f.length;k+=2)energies[+(f[k]>=width)]+=f[k+1]**2;
    if(g.phase&&cut.poolPhase)energies.fill(energies[0]+energies[1]-.01);
    // v4 supplies delayed head settings with a local floor. Replay can isolate tuning.
    if(g.phase&&tuning){
      if(tuning.length!==2||!tuning.every(x=>Number.isFinite(x)&&x>=.01))throw Error('Invalid tuning');
      for(let i=0;i<2;i++)energies[i]=g.episodes?Math.max(.5*energies[i],tuning[i]):tuning[i];
    }
    for(let j=0;j<n;j++){
      if(cut.freezeNest&&j>=g.cortex&&j<n-g.head)continue;
      const w=rows[j],error=g.rate*errors[j];
      if(!error)continue;
      const gain=error/energies[0],other=error/energies[1];
      for(let d=0;d<frames.length;d++){
        const f=frames[d];
        for(let k=0;k<f.length;k+=2){
          const at=d*stride+f[k];
          w[at]=Math.max(-1,Math.min(1,w[at]+(f[k]<width?gain:other)*f[k+1]));
        }
      }
    }
  }
  const fresh=[];
  const count=Array(width).fill(0);
  if(g.adapt)for(const f of frames)for(let k=0;k<f.length;k+=2)count[f[k]]++;
  const gaps=Array(width).fill(g.depth);
  if(g.phase)for(let d=frames.length-1;d>=0;d--){
    const f=frames[d];
    for(let k=0;k<f.length;k+=2)gaps[f[k]%width]=d+1;
  }
  values.forEach((v,k)=>{
    const event=Math.tanh(8*v)-Math.tanh(8*state.last[k]);
    if(Math.abs(event)<=.18)return;
    if(!g.phase){fresh.push(k,event/(1+4*count[k]));return}
    const gap=cut.lockPhase?g.depth:gaps[cut.swapPhase?(k+1)%width:k];
    const [sum,difference]=join(event,gap,g.depth);
    if(sum)fresh.push(k,sum);
    if(difference)fresh.push(k+width,difference);
  });
  state.last=values;
  frames.unshift(fresh);
  if(frames.length>g.depth)frames.pop();
  return rows.map(w=>{
    if(cut.noAssociation)return 0;
    let sum=0;
    for(let d=0;d<frames.length;d++){
      const f=frames[d];
      for(let k=0;k<f.length;k+=2){
        if(g.phase&&cut.mutePort===(f[k]<width?0:1))continue;
        sum+=w[d*stride+f[k]]*f[k+1];
      }
    }
    return Math.tanh(sum);
  });
}

export function questions(lobes,raw,p,cut){
  const g=p.questions,field=lobes[0].field;
  if(!field||cut.detached||lobes.length!==p.ring.sectors.length||g.head!==1)
    throw Error('Questions require joined anatomy');
  const tuning=g.episodes?regulate(lobes,g,cut):null;
  lobes.forEach((l,i)=>{
    const a=p.ring.sectors[i];
    if(l.learn.length!==g.cortex||l.tree.length!==g.tree)throw Error('Incomplete forecast anatomy');
    // The head compares current up and prediction on the next pressure step.
    // Only the correction computed BEFORE this sample may enter that pair.
    if(!cut.noAssociation)field[a.prediction]+=l.questions?.pending??0;
    const values=[...raw[i],...l.tree.map(v=>v.x[0]),field[a.up],field[a.eye],Math.max(...l.odor.fast)];
    const errors=[...l.learn.map((v,k)=>v.last===null?0:raw[i][k]-v.forecast),
      ...l.tree.map(v=>v.error),field[a.up]-field[a.prediction]];
    const y=project(l,g,values,errors,cut,tuning);
    l.questions.pending=y.at(-1);
    l.tree.forEach((v,k)=>v.forecast=Math.max(-1,Math.min(1,v.forecast+y[g.cortex+k])));
    l.questions.output=y;
  });
}
