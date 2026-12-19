import {project} from '../docs/kraken/questions.mjs';

export const g={cortex:2,tree:0,head:0,depth:48,rate:.45,phase:true};
const T=3072;
export function stream(seed,offset,change=false){
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>31);
  const x=[0,0,0,0],history=[];
  return Array.from({length:T},(_,t)=>{
    const prev=x.slice();
    x[0]=rand();x[1]=1-x[1];x[3]=rand();
    const period=!change?64:t<512?(change==='sparse'?253:128):t<1024?53:t<1536?107:59;
    if((t+offset)%period===12)x[2]=1-x[2];
    history.push(x.map((v,k)=>v-prev[k]));
    return {x:x.slice(),target:[.35*(history[t-6]?.[0]??0),.35*(history[t-12]?.[2]??0)]};
  });
}
export function regulator(seed,spread,change=false){
  const signals=Array.from({length:T+1},()=>[.01,.01]);
  for(let i=1;i<=7;i++){
    const l={};
    stream(seed+i*997,spread?i*8:0,change).forEach(({x},t)=>{
      project(l,g,x,[0,0],{freeze:true});
      // One tick to head and one back. Each sector reports only two powers.
      if(t+2<=T)for(const f of l.questions.frames)for(let k=0;k<f.length;k+=2)
        signals[t+2][+(f[k]>=4)]+=f[k+1]**2/7;
    });
  }
  return signals;
}
