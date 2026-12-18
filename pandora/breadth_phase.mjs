import {develop} from '../volumes/curved_inquiry.mjs';

// The environment reveals the reaction to an opening touch, then permits
// one further measurement and a binary report. No hint enters the pupil.
export function run({active=-1,stream=0,board,saved,lessons=0,reverse=false,constant=false,offset=0,slip=0,opts={},forced=-1}){
  const teach=lessons>0;
  if(teach && ((saved && !board.growth.gland)||offset||slip||forced>=0)) throw Error('exam during school');
  const pupil=develop(board,saved,opts),rows=[];
  let rng=board.gene.seed+737+stream;
  const draw=()=>((rng=(Math.imul(rng,1664525)+1013904223)>>>0)/4294967296);
  for(let i=0;i<(lessons||128);i++){
    const code=teach?Math.floor(draw()*16):i%16;
    const start=(code&1)*2, cue=(code>>1)&1, truth=(code>>2)&1, foil=(code>>3)&1;
    const phase=teach?Math.floor(draw()*8):Math.floor(i/16);
    const a=phase*Math.PI/4+offset;
    pupil.observe(start,a,a+cue*Math.PI+slip);
    const moves=[start+1,2-start]; // local follow-up or other entrance
    const legal=forced<0?moves.slice().sort((x,y)=>x-y):[moves[forced]];
    const {action}=pupil.choose(legal,teach);
    const switched=Number(action!==moves[0]);
    const useful=switched===((constant||(active>=0 && start!==active))?0:cue^Number(reverse));
    pupil.sense(useful?truth:foil,.12,{});
    const report=pupil.choose([4,5],teach).action-4;
    pupil.finish(Number(report===truth),teach);
    if(!teach) rows.push([switched,report]);
  }
  return {state:pupil.save(),rows};
}
