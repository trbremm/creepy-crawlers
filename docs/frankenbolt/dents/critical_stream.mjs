// Copied from volumes/critical_stream.mjs by frankenbolt-dents/export_toy.py. Do not edit.
// Slow compliance follows local stress. No desired heading, global clock, or score.
import {develop as fatigue} from './resistance.mjs';
export function develop(board,saved){
  const {low,high}=board.resistance;
  let core=fatigue(board,saved),time=saved?.time??null;
  return {save:()=>core.save(),sense(sample,cut={}){
    const dt=time===null ? .1 : sample.t-time;
    time=sample.t;
    const before=core.save().seams;
    const result=core.sense(sample,cut);
    const state=core.save(),s=state.seams;
    if(!cut.follow&&!cut.freeze&&!cut.rigid){
      const gain=1-Math.exp(-dt/board.follow_s);
      s.resistance.forEach((r,k)=>{
        if(before.sign[k]!==s.sign[k])return; // preserve the full post-switch stiffening
        const local=Math.min(high,Math.max(low,Math.abs(s.load[k])));
        s.resistance[k]+=gain*(local-r);
      });
      core=fatigue(board,state);
    }
    const near=s.sign.filter((v,k)=>Math.abs(v*s.load[k]-s.resistance[k])<=.05*s.resistance[k]).length;
    return {...result,near,flips:s.count,negative:s.sign.filter(v=>v<0).length};
  }};
}

