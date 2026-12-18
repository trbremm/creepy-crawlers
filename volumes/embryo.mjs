import {develop} from './chronos.mjs';

// Online normalized least-mean-square habituation of shared local contacts.
// Use only the previous Chronos reflex's local inputs and drive.
export function grow(g, inherited, rate, saved){
  const bank=structuredClone(saved?.bank??inherited);
  const organ=develop(g,bank,'both',structuredClone(saved?.organ));
  function step(x,plastic=true){
    if(x.length!==8||!x.every(Number.isFinite))throw Error('invalid frame');
    const {events}=organ.step(x.map(v=>v*g.scale));
    if(plastic&&rate){
      const {field,state}=organ.save();
      const delta=bank.w.map(()=>0);
      for(let k=0;k<8;k++){
        const row=field.recent[k].concat(field.pools[k]);
        const norm=row.reduce((s,u)=>s+u*u,g.ridge);
        row.forEach((v,j)=>delta[j]+=v*state.last[k]/norm);
      }
      bank.w=bank.w.map((v,j)=>v-rate*delta[j]/8);
    }
    return events;
  }
  return {step,save:()=>({bank:structuredClone(bank),organ:organ.save()})};
}

// Shared recursive least squares on local histories. Predict before updating.
// A neighbouring interior plane can account for waves moving outwards.
export function surface(g,mode,saved){
  const n=g.depth*(mode==='pair'?2:1);
  const zeros=()=>Array(n).fill(0);
  const s=structuredClone(saved??{
    history:Array.from({length:8},zeros),w:zeros(),peak:0,
    covariance:zeros().map((_,i)=>zeros().map((_,j)=>i===j?1/g.reg:0))
  });
  const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
  function step(x,plastic){
    if(x.length!==16||!x.every(Number.isFinite))throw Error('invalid surface');
    const events=[];
    const error=s.history.map((a,k)=>x[k]-dot(s.w,a));
    for(let k=0;k<8;k++){
      const a=s.history[k];
      if(plastic){
        s.peak=Math.max(s.peak,error[k]);
        if(plastic===true&&mode!=='raw'){
          const u=s.covariance.map(row=>dot(row,a)),d=1+dot(u,a);
          const e=x[k]-dot(s.w,a);
          for(let i=0;i<n;i++){
            s.w[i]+=u[i]*e/d;
            for(let j=0;j<n;j++)s.covariance[i][j]-=u[i]*u[j]/d;
          }
        }
      }else if(error[k]>g.fraction*s.peak)events.push(k);
      if(mode==='pair')a.unshift(x[k+8]);
      a.unshift(x[k]);
      a.length=n;
    }
    return events;
  }
  return {step,save:()=>structuredClone(s)};
}
