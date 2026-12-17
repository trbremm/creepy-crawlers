import {develop} from '../volumes/cajal_stop.mjs';

// Left Euler integration, one unit of physical time, identical initial
// draw on both grids. No randomness is consumed inside the step loop.
export function endpoint(w, x, n) {
  for (let i=0; i<n; i++) x += w.scale*(i/n)**w.power/n;
  return x;
}

function read(w, port) {
  const fine=w.pairs ? w.pairs.map(row=>row[1]-w.pairs[0][1]) : w.starts.map(x=>endpoint(w,x,2*w.n));
  if (port===0) {
    const mean=fine.reduce((a,b)=>a+b)/fine.length;
    return Math.sqrt(fine.reduce((s,x)=>s+(x-mean)**2,0)/(fine.length-1));
  }
  if (w.pairs) {
    return Math.abs(fine.reduce((s,x,i)=>s+(w.pairs[i][1]-w.pairs[i][port===1 ? 0 : 1]),0)/fine.length);
  }
  const other=port===1 ? w.n : 2*w.n;
  return Math.abs(fine.reduce((s,x,i)=>s+x-endpoint(w,w.starts[i],other),0)/fine.length);
}

const standard={starts:[-2,0,2], n:4, scale:16, power:1};

export function run(job) {
  if (job.board.gene.format==='gauss-v3') return refresh(job);
  const {board, saved, worlds, teach=false, budget=2, cut={}, fixed=false,
         swap=false, layouts, stale=false, calibration}=job;
  if (teach && (stale || swap || fixed || Object.keys(cut).length || budget!==2)) throw Error('control in school');
  const pupil=develop(board,saved), rows=[];
  for (const w of worlds) {
    const wiring=layouts?.[rows.length] ?? (swap ? [2,1,0] : [0,1,2]);
    if (board.gene.format==='gauss-v2') {
      // Known specimen, sample SD 2, paired change 1, repeat 0.

      const leads=stale ? [0,1,2] : wiring;
      pupil.inspect([0,0,0,...(calibration?.[rows.length] ?? leads.map(i=>read(standard,i)))],cut);
    }
    const path=[], readings=[], reports=[3,4,5,6];
    for (;;) {
      const free=[0,1,2].filter(i=>!path.includes(i));
      const allowed=path.length===budget ? reports : fixed ? [path.length] : [...free,...reports];
      const {action,loads,field}=pupil.choose(allowed,teach,cut);
      if (!allowed.includes(action) || !loads.every(Number.isFinite)) throw Error('invalid motor');
      if (!teach) readings.push({allowed,requested:action,delivered:action,loads,field});
      if (action>=3) {
        pupil.finish(teach ? Number(action-3===w.target) : 0,teach);
        rows.push({path,report:action-3,readings});
        break;
      }
      const value=read(w,wiring[action]);
      if (!teach) readings.at(-1).value=value;
      path.push(action);
      pupil.sense(value,.04,cut);
    }
  }
  return {state:pupil.save(),rows};
}

// The stored strip is a supplied physical record from the preceding setup.
// Only its first reading and one fresh reading reach the two decision sites.
function refresh({board, reader, saved, worlds, layouts, previous,
                  teach=false, split=false, force=null, price}) {
  if (teach && (split || force!==null)) throw Error('control during practice');
  const gate=develop(board,saved), rows=[];
  for (const [i,w] of worlds.entries()) {
    const old=previous[i].map(p=>read(standard,p));
    const wiring=layouts[i];
    const current=read(standard,wiring[0]);
    gate.inspect([old[0],current],{split});
    const allowed=force===null ? [0,1] : [force];
    const step=gate.choose(allowed,teach);
    const buy=step.action;
    const strip=buy ? [current,...wiring.slice(1).map(p=>read(standard,p))] : old;
    const [report]=run({board:board.reader, saved:reader, worlds:[w],
                        layouts:[wiring], calibration:[strip]}).rows;
    const cost=price*(1+2*buy+report.path.length);
    gate.finish(teach ? Number(report.report===w.target)-cost : 0,teach);
    rows.push({buy, report:report.report, path:report.path,
               ...(teach ? {} : {allowed, requested:buy, delivered:buy,
                 field:step.field, loads:step.loads, readings:report.readings})});
  }
  return {state:gate.save(),rows};
}
