import {weights} from './light-place-weights.js';

function read(x,model,offset){
  const matrix=model[offset],bias=model[offset+1],out=model[offset+2][0];
  let score=model[offset+3][0];
  for(let k=0;k<matrix.length;k++){
    let activation=bias[k];
    for(let j=0;j<x.length;j++)activation+=matrix[k][j]*x[j];
    score+=out[k]*Math.max(0,activation);
  }
  return score;
}

// A candidate column ends at each survey sample with a full history.
// Aligned pairs share one cell across all offsets and all candidates.
export function recognize(survey,query,model=weights[0]){
  const [cell,bias]=model;
  const n=query.length,mean=new Float64Array(bias.length);
  if(n!==12||survey.length<n)return -1;
  const context=new Float64Array(bias.length);
  let index=-1,best=-Infinity;
  for(let end=n-1;end<survey.length;end++){
    mean.fill(0);
    for(let j=0;j<n;j++){
      const i=end-n+1+j;
      const diff=(survey[i]-query[j])/10;
      const ds=j?(survey[i]-survey[i-1])/10:0;
      const dq=j?(query[j]-query[j-1])/10:0;
      const lag=2*j/(n-1)-1;
      for(let k=0;k<cell.length;k++){
        const w=cell[k];
        mean[k]+=Math.max(0,bias[k]+w[0]*diff+w[1]*ds+w[2]*dq+w[3]*lag);
      }
    }
    for(let k=0;k<mean.length;k++){
      mean[k]/=n;
      context[k]+=mean[k]/(survey.length-n+1);
    }
    const score=read(mean,model,2);
    if(score>best){best=score;index=end;}
  }
  const silence=model.length===6?0:read(context,model,6);
  return best>silence?index:-1;
}
