// A proof is a candidate impression, never the evaluator's component map.
// Four incident paper corners give a signed local turn. Paired diagonals
// join dark ink across the corner (white paper uses four neighbours).
export function turns(mask,w){
  const n=Math.floor(w/3),m=Math.floor(mask.length/w/3);
  const dark=new Uint8Array(n*m),charge=new Int8Array(n*m);
  for(let y=0;y<m;y++)for(let x=0;x<n;x++){
    let count=0;
    for(let i=3*(y*w+x),b=0;b<3;b++,i+=w)count+=mask[i]+mask[i+1]+mask[i+2];
    dark[y*n+x]=Number(count>=3);
  }
  for(let y=1;y<m;y++)for(let x=1;x<n;x++){
    const i=y*n+x,a=dark[i],b=dark[i-1],c=dark[i-n],d=dark[i-n-1];
    const s=a+b+c+d;
    charge[i]=s===1?-1:s===3?1:s===2&&a===d?2:0;
  }
  return {charge,n,m};
}

// The same question recurs from wing to patch to print junction.
// Downward message is the pair of impressions and a bounded address.
// Upward message carries the change and any loss a larger area can hide.
export function ask(before,after,trace=false){
  const {charge,n,m}=before;
  let visits=0;
  function region(x,y,w,h){
    visits++;
    if(w<=8&&h<=8){
      let delta=0;
      for(let b=y;b<y+h;b++)for(let a=x;a<x+w;a++){
        const i=b*n+a;
        delta+=after.charge[i]-charge[i];
      }
      return {delta,loss:Math.max(0,-delta)};
    }
    const u=w>>1,v=h>>1;
    const children=[region(x,y,u,v),region(x+u,y,w-u,v),
                    region(x,y+v,u,h-v),region(x+u,y+v,w-u,h-v)];
    const delta=children.reduce((s,c)=>s+c.delta,0);
    const loss=Math.max(0,-delta)+children.reduce((s,c)=>s+c.loss,0)/2;
    return trace?{delta,loss,box:[x,y,w,h],children}:{delta,loss};
  }
  const answer=region(0,0,n,m);
  let flat=0;
  for(let i=0;i<charge.length;i++)flat+=after.charge[i]-charge[i];
  if(flat!==answer.delta)throw Error("broken return path");
  return {...answer,flat,visits};
}

export function select(options,answers,mode){
  let pick=0,best=-Infinity;
  const scores=options.map((op,j)=>{
    const a=answers[mode==="scramble"?(j+4)%8:j];
    const feedback=mode==="cut"||mode==="clock"?0:mode==="flat"?a.flat:a.delta-a.loss;
    const score=feedback-op.cost*.002;
    if(score>best){best=score;pick=j;}
    return score;
  });
  return {pick,scores};
}
