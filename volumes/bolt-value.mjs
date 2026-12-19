import {develop,school} from './value.mjs';
import {integrator} from './chronos-integrator.mjs';
import {motion} from './chorus-motion.mjs';
import {ink} from './compass-ink.mjs';

// A narrow trial of the same memory and inquiry port. A speed observation
// cannot substitute for motor current or prove where the ball went.
export function create(board,experience,saved,cut={}){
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
  if(board.integration&&saved&&!saved.impulse)throw Error('Missing integrator state');
  const impulse=board.integration&&integrator(board.integration,saved?.impulse,cut);
  if(board.ears&&saved&&!saved.ears)throw Error('Missing Chorus state');
  const ears=board.ears&&motion(board.ears,board.leaf,saved?.ears,cut);
  const paint=board.ink&&ink(board.ink,cut,saved?.ink);
  const local=structuredClone(saved?.local??{last:null,quiet:0,onset:null,peak:0});
  function* cycle(sample,returnWave,alternatives){
    if(sample.reconnected){
      // The locator restarts at zero. Never reward a cross-link displacement.
      local.onset=null;
      local.quiet=0;
      local.peak=0;
      ears?.discard();
      organ.discard();
      paint?.gap();
    }
    const t=sample.t,speed=Math.hypot(...sample.velocity);
    if(!Number.isFinite(t+speed)||t<0||local.last!==null&&
       (t<=local.last||(g.gap!==null&&t-local.last>g.gap)))throw Error('Missing or stale BOLT telemetry');
    const dt=local.last===null?0:t-local.last;
    local.quiet=speed<g.rest?local.quiet+1:0;
    const query=local.onset===null&&t>=g.start&&local.quiet>=g.quiet;
    const heard=ears?.step(sample,dt,board.integration.gap,query);
    const feedback=impulse?.step(heard?.input??sample,dt,heard?.turn);
    local.last=t;
    organ.tick();
    let action='settle',answer=null;
    if(local.onset!==null){
      local.peak=Math.max(local.peak,speed);
      if(t-local.onset>=g.listen){
        answer=local.peak>=g.response;
        organ.hear(answer);
        const evidence=ears?.hear(answer,sample.position);
        if(evidence)heard.trace.outcome=evidence;
        local.onset=null;
        action='observed';
      }else action='listen';
    }else if(query){
      const back=paint?.feedback();
      const choice=organ.choose((feedback?.doubt??0)+(heard?.trace.doubt??0),
        returnWave?returnWave.map((q,i)=>q+(back?.[i]??0)):back);
      if(alternatives)choice.probes=alternatives.map(w=>organ.choose(
        (feedback?.doubt??0)+(heard?.trace.doubt??0),
        w?w.map((q,i)=>q+(back?.[i]??0)):back));
      if(paint)paint.listen(choice.drive);
      // A paired body can present both proposals before committing either.
      // The ordinary driver resumes immediately with the original choice.
      action=(yield choice)??choice.action;
      if(action==='ask'&&g.last!==null&&t>g.last)action='wait';
      if(action==='ask'){
        organ.spend();
        ears?.ask(heard.trace.leaf,sample.position);
        local.onset=t;
        local.peak=0;
        local.quiet=0;
      }
    }
    const memory=organ.save();
    const moving=local.onset!==null&&t-local.onset<g.width;
    return {speed:moving?g.speed:0,heading:ears?.heading()??0,
      mind:{action,answer,peak:local.peak,left:memory.left,last:memory.last,age:memory.age,
            ...(paint?{ink:paint.mark(ears.taps(board.ink.taps),impulse.save().v,ears.heading(),sample.light)}:{}),
            ...(feedback?{impulse:feedback}:{}),...(heard?{chorus:heard.trace}:{})}};
  }
  function step(sample){
    const turn=cycle(sample),first=turn.next();
    return first.done?first.value:turn.next().value;
  }
  return {step,cycle,inspect:paint?.inspect,save:()=>({local:structuredClone(local),organ:organ.save(),
                          ...(impulse?{impulse:impulse.save()}:{}),...(ears?{ears:ears.save()}:{}),
                          ...(paint?{ink:paint.save()}:{} )})};
}
