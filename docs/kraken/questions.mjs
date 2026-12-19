// Sparse activity, dense potential connectivity within each anatomical sector.
// All changes at a given age share one address list. Credit uses the old list.
export function project(l,g,values,errors,cut){
  const n=g.cortex+g.tree+g.head, width=values.length;
  if(errors.length!==n||width!==n+2)throw Error('Incomplete question plane');
  const state=l.questions??={last:values,frames:[],pending:0,
    rows:Array.from({length:n},()=>Array(width*g.depth).fill(0))};
  const {rows,frames}=state;
  if(rows.length!==n||rows.some(w=>w.length!==width*g.depth))throw Error('Missing projection');
  if(!cut.freeze&&!cut.noAssociation){
    let energy=.01;
    for(const frame of frames)for(let k=1;k<frame.length;k+=2)energy+=frame[k]**2;
    for(let j=0;j<n;j++){
      if(cut.freezeNest&&j>=g.cortex&&j<n-g.head)continue;
      const w=rows[j],gain=g.rate*errors[j]/energy;
      if(!gain)continue;
      for(let d=0;d<frames.length;d++){
        const f=frames[d];
        for(let k=0;k<f.length;k+=2){
          const at=d*width+f[k];
          w[at]=Math.max(-1,Math.min(1,w[at]+gain*f[k+1]));
        }
      }
    }
  }
  const fresh=[];
  const count=Array(width).fill(0);
  if(g.adapt)for(const f of frames)for(let k=0;k<f.length;k+=2)count[f[k]]++;
  values.forEach((v,k)=>{
    const event=Math.tanh(8*v)-Math.tanh(8*state.last[k]);
    if(Math.abs(event)>.18)fresh.push(k,event/(1+4*count[k]));
  });
  state.last=values;
  frames.unshift(fresh);
  if(frames.length>g.depth)frames.pop();
  return rows.map(w=>{
    if(cut.noAssociation)return 0;
    let sum=0;
    for(let d=0;d<frames.length;d++){
      const f=frames[d];
      for(let k=0;k<f.length;k+=2)sum+=w[d*width+f[k]]*f[k+1];
    }
    return Math.tanh(sum);
  });
}

export function questions(lobes,raw,p,cut){
  const g=p.questions,field=lobes[0].field;
  if(!field||cut.detached||lobes.length!==p.ring.sectors.length||g.head!==1)
    throw Error('Questions require joined anatomy');
  lobes.forEach((l,i)=>{
    const a=p.ring.sectors[i];
    if(l.learn.length!==g.cortex||l.tree.length!==g.tree)throw Error('Incomplete forecast anatomy');
    // The head compares current up and prediction on the next pressure step.
    // Only the correction computed BEFORE this sample may enter that pair.
    if(!cut.noAssociation)field[a.prediction]+=l.questions?.pending??0;
    const values=[...raw[i],...l.tree.map(v=>v.x[0]),field[a.up],field[a.eye],Math.max(...l.odor.fast)];
    const errors=[...l.learn.map((v,k)=>v.last===null?0:raw[i][k]-v.forecast),
      ...l.tree.map(v=>v.error),field[a.up]-field[a.prediction]];
    const y=project(l,g,values,errors,cut);
    l.questions.pending=y.at(-1);
    l.tree.forEach((v,k)=>v.forecast=Math.max(-1,Math.min(1,v.forecast+y[g.cortex+k])));
    l.questions.output=y;
  });
}
