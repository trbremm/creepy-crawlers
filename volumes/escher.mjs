// Pressure on the first face -> displaced sheet -> plastic contacts -> five pen motors.
import {tissue} from './voice.mjs';

export function develop({gene:g,tissue:mesh,receptors,sites,motors}, saved, sensory=mesh) {
  const visual = tissue({...sensory,substeps:g.clock});
  const hand = tissue({...mesh,substeps:g.output_ticks});
  const drive = motors.map(i=>100+i), tips = motors.map(i=>150+i);
  let seed = g.seed;
  function initial() {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return g.initial*(2*seed/4294967296-1);
  }
  const memory = saved ? structuredClone(saved) : {
    version:1, seed:g.seed, lessons:0, weights:motors.map(()=>Array.from({length:26},initial))
  };
  if (memory.version!==1 || memory.seed!==g.seed || !Number.isSafeInteger(memory.lessons)
      || memory.lessons<0 || memory.weights.length!==motors.length ||
      !memory.weights.every(row=>row.length===26 && row.every(w=>Number.isFinite(w)&&Math.abs(w)<10)))
    throw Error('bad eye checkpoint');

  function look(pixels,cut={}) {
    if (pixels.length!==25 || !pixels.every(v=>Number.isFinite(v)&&v>=0&&v<=1))
      throw Error('bad retina');
    const field=visual.pulse(receptors,pixels,sites,cut);
    const x=field.map(q=>q/(mesh.damping*mesh.axial**4));
    x.push(1); // tonic contact
    const currents=memory.weights.map(row=>row.reduce((s,w,i)=>s+w*x[i],0));
    const loads=hand.pulse(drive,cut.muteMotor ? motors.map(()=>0) : currents,tips)
                    .map(q=>q/(mesh.damping*mesh.axial**2));
    const best=ids=>ids.reduce((a,b)=>loads[a]>=loads[b]?a:b);
    const action=best(motors);
    return {action,loads,x,field};
  }
  function practice(pixels,teacher,freeze) {
    const {action,loads,x}=look(pixels);
    if (!motors.includes(teacher)) throw Error('unknown pen');
    const other=motors.filter(i=>i!==teacher).reduce((a,b)=>loads[a]>=loads[b]?a:b);
    // Supervised margin update. No teacher or weight update during an exam.
    if (!freeze && loads[teacher]-loads[other]<g.margin) {
      const rate=g.rate/x.reduce((s,v)=>s+v*v,0);
      x.forEach((v,i)=>{
        if (g.window && (i<g.window[0] || i>=g.window[1])) return;
        memory.weights[teacher][i]+=rate*v;
        memory.weights[other][i]-=rate*v;
      });
    }
    memory.lessons++;
    return action;
  }
  return {look,practice,displacement:()=>visual.save().x,save:()=>structuredClone(memory)};
}
