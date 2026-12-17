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

export function run({board, saved, worlds, teach=false, budget=2, cut={}, fixed=false, swap=false, layouts, stale=false}) {
  if (teach && (stale || swap || fixed || Object.keys(cut).length || budget!==2)) throw Error('control in school');
  const pupil=develop(board,saved), rows=[];
  for (const w of worlds) {
    const wiring=layouts?.[rows.length] ?? (swap ? [2,1,0] : [0,1,2]);
    if (board.gene.format==='gauss-v2') {
      // Known specimen, sample SD 2, paired change 1, repeat 0.
      const standard={starts:[-2,0,2], n:4, scale:16, power:1};
      const leads=stale ? [0,1,2] : wiring;
      pupil.inspect([0,0,0,...leads.map(i=>read(standard,i))],cut);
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
