// Only the specimen has the codebook. The volume sees one displacement per touch.
import {develop} from '../volumes/cajal_stop.mjs';

export function run(job){return bench(develop,job);}

export function bench(factory,{board, book, lessons=0, saved, repeat=false, schedules, noise=0, cut={}, opts={}}) {
  const pupil=factory(board,saved,opts), teach=lessons>0;
  if (teach && (saved || schedules || noise || Object.keys(cut).length))
    throw Error('interventions at exam only');
  let rng=board.gene.seed+71;
  const draw=()=>((rng=(Math.imul(rng,1664525)+1013904223)>>>0)/4294967296);
  const rows=[], reports=[4,5,6,7,8,9,10,11];
  for(let i=0;i<(lessons||8);i++){
    const id=teach ? Math.floor(draw()*8) : i;
    const free=[0,1,2,3], path=[], replay=schedules?.[i];
    for(;;){
      const allowed=replay ? (path.length<replay.length ? [replay[path.length]] : reports)
        : path.length===4 ? reports : [...free,...reports];
      const {action:a}=pupil.choose(allowed,teach,cut);
      if(!allowed.includes(a)) throw Error('motor');
      if(a>=4){
        pupil.finish(Number(a-4===id),teach);
        if(!teach) rows.push([path,a-4]);
        break;
      }
      path.push(a);
      if(!repeat) free.splice(free.indexOf(a),1);
      pupil.sense(Number(book[id][a])+noise*(2*draw()-1),.12,cut);
    }
  }
  return {state:pupil.save(),rows};
}
