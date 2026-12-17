// Three decisions, one delayed scalar verdict. A held displacement on
// the middle sheet keeps the first reading alive until the report.
import {tissue} from './voice.mjs';

export function develop(board, saved) {
  const {gene:g, tissue:mesh, receptors, sites, motors} = board;
  const s = saved ? structuredClone(saved) : {seed:g.seed, rng:g.seed, trials:0, banks:[]};
  function draw() {
    s.rng = (Math.imul(s.rng,1664525)+1013904223) >>> 0;
    return s.rng/4294967296;
  }
  const widths = [3,3,4];
  if (!saved) s.banks = widths.map(n=>Array.from({length:n},()=>
    sites.map(()=>g.initial*(2*draw()-1))));
  if (s.seed!==g.seed || s.rng!==(s.rng>>>0) || !Number.isSafeInteger(s.trials) ||
      s.trials<0 || s.banks.length!==3 || !widths.every((n,i)=>s.banks[i].length===n &&
        s.banks[i].every(row=>row.length===sites.length && row.every(w=>Number.isFinite(w)&&Math.abs(w)<=6))))
    throw Error('invalid inquiry checkpoint');
  let held = sites.map(()=>0), history=[];
  function decide(reading, cut={}) {
    const phase=history.length;
    if (phase>2 || (phase===0 ? reading!==undefined : !Number.isFinite(reading)))
      throw Error('invalid inquiry phase');
    const packet=tissue(mesh).save();
    packet.v[receptors[0]]=g.drive;
    if (phase) {
      const touch=history[phase-1].choice;
      packet.v[receptors[1+3*(phase-1)+touch]]=cut.deaf ? 0 : 2*reading-1;
    }
    const wave=tissue({...mesh,substeps:g.clock}, packet);
    wave.step({}, {split:cut.split});
    const arrived=wave.save();
    const local=sites.map(i=>Math.tanh(g.receptor_gain*arrived.x[i]));
    if (phase===1) {
      held=local.slice(1,4);
      if (cut.blindChoice) local.fill(0,1,4);
    }
    if (phase===2 && !cut.erase) local.splice(1,3,...held);
    const outgoing=tissue(mesh).save();
    const bank=s.banks[phase];
    bank.forEach((row,k)=>{
      outgoing.v[100+motors[k]]=row.reduce((a,w,j)=>a+w*local[j],0);
    });
    const motor=tissue({...mesh,substeps:g.output_ticks},outgoing);
    motor.step({});
    const end=motor.save();
    const loads=bank.map((_,k)=>g.output_gain*end.x[150+motors[k]]);
    const mass=loads.map(v=>Math.exp(v-Math.max(...loads)));
    const probs=mass.map(v=>v/mass.reduce((a,b)=>a+b,0));
    let ticket=draw(), choice=0;
    while (choice+1<probs.length && (ticket-=probs[choice])>0) choice++;
    // External fixed probes are a comparison only. Copy the actual movement
    // back to the receptor so the decoder gets the same proprioception.
    if (phase<2 && cut.fixed) choice=cut.fixed[phase];
    history.push({choice, local, probs});
    return choice;
  }
  return {
    decide,
    finish(reward) {
      if (history.length!==3 || ![-1,0,1].includes(reward)) throw Error('invalid verdict');
      if (reward) history.forEach(({choice,local,probs},p)=>{
        const rate=p===2 ? g.report_rate : g.probe_rate;
        s.banks[p].forEach((row,k)=>row.forEach((w,j)=>{
          const change=rate*reward*local[j]*(Number(choice===k)-probs[k]);
          row[j]=Math.max(-6,Math.min(6,w+change));
        }));
      });
      const trace=history;
      history=[]; held=[]; s.trials++;
      return trace;
    },
    save() {
      if (history.length) throw Error('save between specimens');
      return structuredClone(s);
    }
  };
}
