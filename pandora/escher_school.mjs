import {develop} from '../volumes/chomsky.mjs';

export function run({board, saved, lessons=[], freeze=false, exam=[], probe, scenes, cut, plates}) {
  const pupil=develop(board,saved);
  const choices=lessons.map(([x,y,target])=>
    pupil.practice(x,y,a=>a===target ? 1 : -1,freeze));
  const actions=exam.map(([x,y])=>pupil.respond(x,y));
  const fields=probe && probe.inputs.map(([x,y])=>pupil.probe(x,y,probe.cut));
  const plans=scenes?.map(cells=>pupil.illustrate(cells,cut));
  const layers=plates?.map(plate=>paint(pupil,plate,cut));
  return {state:pupil.save(), choices, actions, fields, plans, layers};
}

// A growing frontier, with all new states committed together after each tick.
// An empty site with no coloured neighbour must stay empty for sparse stepping.
function paint(pupil,{w,h,seed,walls},cut) {
  const fire=(a,b)=>pupil.probe(a,b,cut).action;
  if(fire(0,0)!==0) throw Error('unbounded spontaneous pigment');
  const inside=i=>Number.isInteger(i)&&i>=0&&i<w*h;
  if(!inside(seed)||walls.includes(seed)||w*h>7200||!walls.every(inside)) throw Error('bad layer');
  const blocked=new Set(walls);
  const wet=new Set([seed]);
  const history=[[[seed,1]]];
  for(let t=0;t<w*h;t++) {
    const near=new Set();
    for(const [i] of history.at(-1)) {
      if(i%w===0||i%w===w-1||i<w||i>=w*(h-1)) return {history,leak:true};
      for(const j of [i-w,i+1,i+w,i-1]) if(!wet.has(j)&&!blocked.has(j)) near.add(j);
    }
    const next=[];
    for(const i of near) {
      const a=+wet.has(i-w)+2*wet.has(i+1);
      const b=+wet.has(i+w)+2*wet.has(i-1);
      const shade=fire(a,b);
      if(shade) next.push([i,shade]);
    }
    if(!next.length) break;
    history.push(next);
    for(const [i] of next) wet.add(i);
  }
  return {history,leak:false};
}
