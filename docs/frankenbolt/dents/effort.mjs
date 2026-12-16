// Copied from volumes/effort.mjs by frankenbolt-dents/export_toy.py. Do not edit.
import {develop as original} from './critical_stream.mjs';

// Unreturned effort leaves a trace in the same tissue as velocity habituation.
export function develop(board,saved){
  const xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>xyz[b].map((v,i)=>(v-xyz[a][i])/l));
  let core=original(board,saved),time=saved?.time??null;
  return {save:()=>core.save(), sense(sample,cut={}){
    const dt=time===null ? .1:sample.t-time;
    time=sample.t;
    const intent=core.sense(sample,cut);
    const roll=sample.ports?.applied_roll;
    const effort=roll && sample.ports?.velocity ? Math.hypot(...roll):0;
    const deficit=Math.max(0,effort-Math.hypot(...sample.velocity))/board.body.drive;
    let dose=0;
    if(deficit>0 && board.effort && !cut.disconnected && !cut.freeze && !cut.memory){
      const s=core.save();
      axes.forEach(([u,v],k)=>{
        const aligned=s.seams.sign[k]*(u*roll[0]+v*roll[1])/effort;
        const local=Math.max(0,aligned*s.bend[k]);
        const change=(1-s.familiar[k])*(-Math.expm1(-dt*board.effort*deficit*local));
        s.familiar[k]+=change;
        dose+=change;
      });
      core=original(board,s);
    }
    return {...intent,deficit,dose};
  }};
}

