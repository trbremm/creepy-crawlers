// Copied from volumes/seams.mjs by frankenbolt-dents/export_toy.py. Do not edit.
// Polarity changes the directed axis used by the original core, never the length or incidence.
import {develop as original} from './curious.mjs';

export function orient(bonds,sign){
  return bonds.map(([a,b,l],i)=>sign[i]<0?[b,a,l]:[a,b,l]);
}

export function develop(board,saved){
  const {bonds,polarity:{tau_s,threshold}}=board;
  const {seams,...rest}=saved??{};
  const sign=seams?.sign.slice()??bonds.map(()=>1);
  const load=seams?.load.slice()??bonds.map(()=>0);
  let count=seams?.count??0;
  if(sign.length!==bonds.length||load.length!==bonds.length||
     sign.some(x=>x!==1&&x!==-1)||!load.every(Number.isFinite))throw Error('invalid seams');
  const degree=board.geometry.xyz.map(()=>0),sum=degree.slice();
  for(const [a,b] of bonds){degree[a]++;degree[b]++;}
  const rebuild=state=>original({...board,bonds:orient(bonds,sign)},state);
  let core=rebuild(saved?rest:undefined),time=saved?.time??null;
  return {
    save:()=>({...core.save(),seams:{sign:sign.slice(),load:load.slice(),count}}),
    sense(sample,cut={}){
      const intent=core.sense(sample,cut);
      const alpha=1-Math.exp(-(time===null?.1:sample.t-time)/tau_s);
      time=sample.t;
      if(!cut.freeze){
        const state=core.save(),bend=state.bend;
        sum.fill(0);
        bonds.forEach(([a,b],k)=>{sum[a]+=bend[k];sum[b]+=bend[k];});
        let changed=false;
        bonds.forEach(([a,b],k)=>{
          const local=.5*(sum[a]/degree[a]+sum[b]/degree[b])-bend[k];
          load[k]+=alpha*(local-load[k]);
          if(sign[k]*load[k]>=threshold){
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

