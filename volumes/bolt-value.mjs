import {develop,school} from './value.mjs';

// A narrow trial of the same memory and inquiry port. A speed observation
// cannot substitute for motor current or prove where the ball went.
export function create(board,experience,saved){
  const g=board.body;
  if(board.value.body==='bolt-live'){
    // The final ordinary bin pools all longer delays. Beyond the longest
    // practiced interval there is no evidence for that extrapolation.
    const spans=experience.map(rows=>rows.length?rows.at(-1)[0]-rows[0][0]:0);
    const unseen=Math.max(0,...spans)+1;
    const bins=[...board.value.bins.filter(n=>n<unseen),unseen];
    board={...board,value:{...board.value,bins}};
  }
  const organ=develop(board,school(board.value,experience),saved?.organ);
  const local=structuredClone(saved?.local??{last:null,quiet:0,onset:null,peak:0});
  function step(sample){
    const t=sample.t,speed=Math.hypot(...sample.velocity);
    if(!Number.isFinite(t+speed)||t<0||local.last!==null&&
       (t<=local.last||(g.gap!==null&&t-local.last>g.gap)))throw Error('Missing or stale BOLT telemetry');
    local.last=t;
    organ.tick();
    local.quiet=speed<g.rest?local.quiet+1:0;
    let action='settle',answer=null;
    if(local.onset!==null){
      local.peak=Math.max(local.peak,speed);
      if(t-local.onset>=g.listen){
        answer=local.peak>=g.response;
        organ.hear(answer);
        local.onset=null;
        action='observed';
      }else action='listen';
    }else if(t>=g.start&&local.quiet>=g.quiet){
      const choice=organ.choose();
      action=choice.action;
      if(action==='ask'&&g.last!==null&&t>g.last)action='wait';
      if(action==='ask'){
        organ.spend();
        local.onset=t;
        local.peak=0;
        local.quiet=0;
      }
    }
    const memory=organ.save();
    const moving=local.onset!==null&&t-local.onset<g.width;
    return {speed:moving?g.speed:0,heading:0,
      mind:{action,answer,peak:local.peak,left:memory.left,last:memory.last,age:memory.age}};
  }
  return {step,save:()=>({local:structuredClone(local),organ:organ.save()})};
}
