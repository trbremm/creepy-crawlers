// Local coincidence fields couple four held displacements to twelve motor lanes.
// A report is an action in its own right. No confidence threshold or fault model.
import {tissue} from './voice.mjs';

export function develop(board,saved) {
  const {gene:g,tissue:mesh,centres,sites,receptors,motors}=board;
  const afferent=tissue({...mesh,substeps:g.clock});
  const efferent=tissue({...mesh,substeps:g.output_ticks});
  const drive=motors.map(i=>100+i), exits=motors.map(i=>150+i);
  const state=saved ? structuredClone(saved) : {seed:g.seed, rng:g.seed, rounds:0, weights:[]};
  function draw() {
    state.rng=(Math.imul(state.rng,1664525)+1013904223)>>>0;
    return state.rng/4294967296;
  }
  if (!saved) state.weights=centres.map(()=>motors.map((_,k)=>
    (k<(board.probes??4) ? g.initial_probe : g.initial_report)+g.initial*(2*draw()-1)));
  if (state.seed!==g.seed || state.rng!==(state.rng>>>0) ||
      !Number.isSafeInteger(state.rounds) || state.rounds<0 ||
      state.weights.length!==centres.length || !state.weights.every(row=>
        row.length===motors.length && row.every(v=>Number.isFinite(v)&&Math.abs(v)<=4)))
    throw Error('invalid branching checkpoint');
  const probes=board.probes??4;
  let held=receptors.map(()=>0), last=null;
  let pending=null;
  function update(target,choice=last) {
    const {pattern,action,loads}=choice;
    const rate=action<probes ? g.probe_rate : g.verdict_rate;
    const error=target-loads[action];
    pattern.forEach((f,i)=>{state.weights[i][action]+=rate*f*error;});
  }
  return {
    inspect(inputs,cut={}) {
      if (last || inputs.length!==receptors.length) throw Error('bad inspection');
      held=afferent.pulse(receptors,inputs,sites,{split:cut.split});
    },
    choose(allowed,teach,cut={}) {
      const field=held.map(x=>x/(mesh.damping*mesh.axial**4));
      const pattern=centres.map(c=>{
        let d=0;
        for (let j=0;j<field.length;j++) d+=(field[j]-c[j])**2;
        return Math.exp(-d/(2*g.width**2));
      });
      const total=pattern.reduce((a,b)=>a+b,0);
      const packet=motors.map(()=>0);
      pattern.forEach((v,i)=>{
        const local=pattern[i]=v/total;
        state.weights[i].forEach((w,k)=>{packet[k]+=w*local;});
      });
      const loads=efferent.pulse(drive,packet,exits).map(x=>x/(mesh.damping*mesh.axial**2));
      let action=allowed.reduce((a,b)=>loads[a]>=loads[b]?a:b);
      if (teach && last) {
        if (g.terminal_credit) {
          if (pending) throw Error('single probe credit only');
          pending=last;
        } else update(loads[action]-last.price);
      }
      if (teach && draw()<g.exploration) action=allowed[Math.floor(draw()*allowed.length)];
      last={action,pattern,loads};
      return {action,loads,field};
    },
    resample(inputs,price,cut={}) {
      if (!last || last.action>=probes || inputs.length!==receptors.length)
        throw Error('resample requires a probe');
      held=afferent.pulse(receptors,inputs,sites,{split:cut.split});
      last.price=price;
    },
    sense(value,price,cut={}) {
      const input=receptors.map(()=>0);
      input[last.action]=cut.deaf ? 0 : 1+value;
      const response=afferent.pulse(receptors,input,sites,{split:cut.split});
      if (cut.erase) held.fill(0);
      held[last.action]=response[last.action];
      last.price=price;
    },
    finish(reward,teach) {
      if (!last || last.action<probes) throw Error('no report');
      if (teach) update(reward);
      if (pending) {
        update(reward-pending.price,pending);
        pending=null;
      }
      state.rounds++;
      held.fill(0); last=null;
    },
    save() {
      if (last) throw Error('unfinished diagnosis');
      return structuredClone(state);
    }
  };
}
