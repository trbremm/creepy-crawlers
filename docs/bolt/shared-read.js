import {difference,partitions} from './shared-light.js';
import {school} from './shared-weights.js';

const grids=Object.fromEntries(['flat','tree','overlap'].map(name=>[name,partitions(name)]));
export const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
export function encode(rooms,name){
  if(rooms.length!==8)throw Error('Exactly eight visible rooms required');
  const x=rooms.flatMap(difference).map(v=>v/200);
  return grids[name].map(groups=>groups.map(group=>{
    const a=group.map(i=>x[i]),m=mean(a);
    return [m,mean(a.map(v=>Math.abs(v-m)))];
  }));
}

// Every node averages its two neighbours. Collapse the paths once for inference.
export function pascal(n){
  let w=[1];
  while(w.length<n)w=Array.from({length:w.length+1},(_,i)=>((w[i-1]??0)+(w[i]??0))/2);
  return w;
}
const middle=pascal(4);
export function read(levels,arm=school.arms[school.pick],start=0){
  const [W,b,E,h,D,c]=arm.models[start].weights;
  const z=new Float64Array(8);
  let total=0;
  levels.forEach((groups,i)=>{
    const mass=arm.alpha==='pascal'?middle[i]:(2**i)**(1-arm.alpha);
    total+=mass;
    for(const [m,d] of groups)for(let k=0;k<8;k++)
      z[k]+=mass/groups.length*Math.tanh(b[k]+W[k][0]*m+W[k][1]*d);
  });
  const latent=E[0].reduce((a,v,i)=>a+v*z[i]/total,h[0]);
  return {latent,shift:D.map(([v],i)=>200*(c[i]+latent*v))};
}

export function predict(visible,first,arm=school.arms[school.pick],start=0){
  const {latent,shift}=read(encode(visible,arm.name),arm,start);
  return {latent,shift,forecast:first.map((v,i)=>v+shift[i])};
}
