// Pressure on the first face -> displaced sheet -> plastic contacts -> five pen motors.
import {tissue} from './voice.mjs';

export function develop({gene:g,tissue:mesh,receptors,sites,motors}, saved) {
  const visual = tissue({...mesh,substeps:g.clock});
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
        memory.weights[teacher][i]+=rate*v;
        memory.weights[other][i]-=rate*v;
      });
    }
    memory.lessons++;
    return action;
  }
  // Signed electrodes on the same two sheets. This port has no pen labels.
  function express(input,perturb,cut={}){
    const field=visual.pulse(receptors,input,sites);
    const x=field.map(q=>q/(mesh.damping*mesh.axial**4));
    const norm=Math.max(1,Math.hypot(...x));
    for(let i=0;i<x.length;i++)x[i]/=norm;
    const currents=memory.weights.map((row,i)=>perturb[i]+x.reduce((s,v,j)=>s+row[j]*v,0));
    const loads=hand.pulse(drive,cut.dark?currents.map(()=>0):currents,tips)
      .map(q=>q/(mesh.damping*mesh.axial**2));
    return {loads,x};
  }
  function reinforce({x,noise},gain){
    memory.weights.forEach((row,i)=>{
      if(noise[i])x.forEach((v,j)=>row[j]=Math.max(-1,Math.min(1,row[j]+gain*noise[i]*v)));
    });
    memory.lessons++;
  }
  const sites3d=Array.from({length:mesh.shape.reduce((a,b)=>a*b)},(_,i)=>i);
  return {look,practice,express,reinforce,inspect:()=>hand.displacement(sites3d),save:()=>structuredClone(memory)};
}
