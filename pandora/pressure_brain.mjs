import {brain} from '../volumes/pressure_brain.mjs';

export function run({board,saved,worlds,teach=false,price,cut={},force=null}) {
  if(teach && (force!==null || Object.keys(cut).length)) throw Error('control in school');
  const pupil=brain(board,saved),rows=[];
  for(const w of worlds){
    const trace=[];
    function decide(allowed) {
      const {action,field,loads}=pupil.choose(allowed,teach);
      if(!allowed.includes(action) || !loads.every(Number.isFinite)) throw Error('bad motor');
      if(!teach) trace.push({allowed,requested:action,delivered:action,field,loads});
      return action;
    }
    pupil.observe(w.first,cut);
    let action=decide(force===null ? [0,1,2] : force ? [0] : [1,2]);
    const bought=action===0;
    if(bought){
      pupil.lookAgain(cut.replay ? w.first : w.second,price,cut);
      action=decide([1,2]);
    }
    const report=action-1;
    pupil.finish(teach ? Number(report===w.target) : 0,teach);
    rows.push({bought,report,trace});
  }
  return {state:pupil.save(),rows};
}
