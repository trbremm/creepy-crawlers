// Copied from volumes/resistance.mjs by frankenbolt-dents/export_toy.py. Do not edit.
// Polarity changes the directed axis used by the original core, never the length or incidence.
import {develop as original} from './curious.mjs';

import {orient} from './seams.mjs';

export function develop(board,saved){
  const {bonds,polarity:{tau_s,threshold}}=board;
  const {seams,...rest}=saved??{};
  const sign=seams?.sign.slice()??bonds.map(()=>1);
  const load=seams?.load.slice()??bonds.map(()=>0);
  const {low,high,fatigue_s,recovery_s,stiffen}=board.resistance;
  const resistance=seams?.resistance?.slice()??bonds.map(()=>threshold);
  if(resistance.length!==bonds.length||resistance.some(r=>!Number.isFinite(r)||r<low||r>high))
    throw Error('invalid resistance');
  let count=seams?.count??0;
  if(sign.length!==bonds.length||load.length!==bonds.length||
     sign.some(x=>x!==1&&x!==-1)||!load.every(Number.isFinite))throw Error('invalid seams');
  const degree=board.geometry.xyz.map(()=>0),sum=degree.slice();
  for(const [a,b] of bonds){degree[a]++;degree[b]++;}
  const rebuild=state=>original({...board,bonds:orient(bonds,sign)},state);
  let core=rebuild(saved?rest:undefined),time=saved?.time??null;
  return {
    save:()=>({...core.save(),seams:{resistance:resistance.slice(),sign:sign.slice(),load:load.slice(),count}}),
    sense(sample,cut={}){
      const intent=core.sense(sample,cut);
      const dt=time===null ? .1 : sample.t-time;
      const alpha=1-Math.exp(-dt/tau_s),recover=1-Math.exp(-dt/recovery_s);
      time=sample.t;
      if(!cut.freeze){
        const state=core.save(),bend=state.bend;
        sum.fill(0);
        bonds.forEach(([a,b],k)=>{sum[a]+=bend[k];sum[b]+=bend[k];});
        let changed=false;
        bonds.forEach(([a,b],k)=>{
          const local=.5*(sum[a]/degree[a]+sum[b]/degree[b])-bend[k];
          load[k]+=alpha*(local-load[k]);
          if(!cut.rigid){
            // Magnitude, never the sign, of the experienced load drives fatigue.
            const fatigue=1-Math.exp(-dt*Math.abs(load[k])/(threshold*fatigue_s));
            resistance[k]+=(threshold-resistance[k])*recover;
            resistance[k]+=(low-resistance[k])*fatigue;
          }
          if(sign[k]*load[k]>=resistance[k]){
            if(!cut.rigid)resistance[k]+=(high-resistance[k])*stiffen;
            sign[k]*=-1;
            count++;
            changed=true;
          }
        });
        if(changed)core=rebuild(state);
      }
      return intent;
    }
  };
}

