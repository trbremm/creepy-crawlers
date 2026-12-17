// Two depth gauges, then two successive pass/fail impulses. No parser access.
import {tissue} from './voice.mjs';

export function develop(board, saved, cut={}) {
  const {gene:g,tissue:mesh,receptors,sites,drive,taps}=board;
  const sense=tissue({...mesh,substeps:g.sense_ticks});
  const move=tissue({...mesh,substeps:g.move_ticks});
  const size=g.codec==='count'?3:g.codec==='parity'?2:4;
  const m=saved ? structuredClone(saved) : {seed:g.seed,rng:g.seed,episodes:0};
  function random() {
    m.rng=(Math.imul(m.rng,1664525)+1013904223)>>>0;
    return m.rng/4294967296;
  }
  const init=()=>g.initial*(2*random()-1);
  if (!saved) {
    m.probe=[init(),init()];
    // Draw the same four rows to keep exploration RNG aligned across births.
    const rows=Array.from({length:4},()=>[init(),init(),init()]);
    m.report=size===4?rows:size===3?[rows[0],rows[1],rows[3]]:rows.slice(0,2);
  }
  const valid=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(x=>Number.isFinite(x)&&Math.abs(x)<=2);
  if (m.seed!==g.seed || !Number.isSafeInteger(m.episodes) || m.episodes<0 ||
      !Number.isInteger(m.rng) || m.rng<0 || m.rng>=2**32 || !valid(m.probe,2) ||
      m.report.length!==size || !m.report.every(r=>valid(r,3))) throw Error('bad Turing state');

  const read=values=>sense.pulse(receptors,values,sites,{split:cut.split})
    .map(x=>x/(mesh.damping*mesh.axial**4));
  function motor(values,teach) {
    const n=values.length;
    const loads=move.pulse(drive.slice(0,n),cut.motor?values.map(()=>0):values,taps.slice(0,n))
      .map(x=>x/(mesh.damping*mesh.axial**2));
    const action=teach && random()<g.explore ? Math.floor(random()*n) : loads.indexOf(Math.max(...loads));
    return {action,loads};
  }
  let contrast, first, probe, report, contacts;
  return {
    choose(depths,teach) {
      const field=read(depths);
      contrast=field[0]-field[1];
      probe=motor(m.probe.map(w=>cut.fixed?0:w*contrast),teach);
      return {...probe,field};
    },
    observe(pass) {
      first=read([Number(pass),0])[0];
      return first;
    },
    answer(pass,teach) {
      const x=cut.forget?0:first, y=read([0,Number(pass)])[1];
      const f=Array.from({length:4},(_,i)=>Math.exp(-((x-(i>>1))**2+(y-(i&1))**2)/(2*g.width**2)));
      // Pool the live place fields before both prediction and learning.
      contacts=size===4?f:size===3?[f[0],f[1]+f[2],f[3]]:[f[0]+f[3],f[1]+f[2]];
      report=motor([0,1,2].map(j=>contacts.reduce((v,f,i)=>v+f*m.report[i][j],0)),teach);
      return {...report,field:[x,y]};
    },
    reinforce(reward) {
      // Both selected contacts predict the same terminal reward.
      const a=probe.action, b=report.action;
      m.probe[a]+=g.probe_rate*contrast*(reward-probe.loads[a])/(1+contrast**2);
      contacts.forEach((f,i)=>m.report[i][b]+=g.report_rate*f*(reward-report.loads[b]));
      m.episodes++;
    },
    save:()=>structuredClone(m)
  };
}
