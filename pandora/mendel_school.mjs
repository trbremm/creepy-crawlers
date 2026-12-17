import {develop,experimenter} from '../volumes/mendel.mjs';
import {run as diagnose, measure} from './cajal_stop.mjs';

// This bounded interpreter is the only writer on the bench.
// The Python checker independently reconstructs inheritance and both forks.
function compile(bits, mirror, flip=null) {
  if (bits.length!==3 || bits.some(x=>x!==0 && x!==1) || typeof mirror!=='boolean' ||
      (flip!==null && ![0,1,2].includes(flip))) throw Error('invalid fork');
  const copy=bits.slice();
  if (flip!==null) copy[flip]^=1;
  const roots=[copy[2],copy[0],copy[1]];
  if (mirror) roots.reverse();
  return roots[0]+2*roots[1]+4*roots[2];
}

export function run({board,specimenMesh,advisor,saved,trials,teach=false,price,cut={},prior,fee}) {
  if (teach && Object.keys(cut).length) throw Error('exam only');
  const extra=board.extra ? experimenter(board,saved) : null;
  const pupil=develop(board,extra ? prior : saved), rows=[], examples=[];
  for (const w of trials) {
    const bits=[0,1,2].map(i=>((i<w.seam?w.left:w.right)>>i)&1);
    const original={...w,mask:compile(bits,w.mirror)};
    let reply=null, probes=[];
    function consult() {
      const session=diagnose({board:advisor.board,saved:advisor.state,specimenMesh,
                              trials:[original],price:.12});
      [,probes,reply]=session.rows[0];
      return cut.reverse ? ((reply&1)<<2)|(reply&2)|((reply&4)>>2) : reply;
    }
    const p=pupil.trial(bits,w.variable,w.target,consult,teach && !extra,price,cut);
    const initial=p.flip;
    let trial=null, observed=null, restored=original.mask, spareProbes=[];
    function experiment(j) {
      trial=j;
      const spare=bits.slice();
      const side=cut.opposite ? !w.mirror : w.mirror;
      const mask=compile(spare,side,j);
      spare[j]^=1;
      const session=diagnose({board:advisor.board,saved:advisor.state,specimenMesh,
                              trials:[{...w,mask}],price:.12});
      [,spareProbes,observed]=session.rows[0];
      // Undo the test on the copy, with no writes to the original recipe.
      restored=compile(spare,side,j);
      spare[j]^=1;
      if (restored!==compile(bits,side) || spare.some((v,i)=>v!==bits[i]) ||
          compile(bits,w.mirror)!==original.mask) throw Error('rollback failed');
      restored=compile(bits,w.mirror);
      return observed;
    }
    if (extra) extra.revise(p,bits,w.variable,w.target,experiment,teach,cut);
    const child={...w,mask:compile(bits,w.mirror,p.flip)};
    // Score actual conduction through the two separately grown specimens.
    function observe(specimen) {
      return [0,1,2].reduce((m,j)=>m | (Number(measure(specimenMesh,specimen,j)<.5)<<j),0);
    }
    const before=observe(original), after=observe(child);
    const rewards=[Number(p.prediction===before),Number((before^after)===(1<<w.target)),
                   Number(p.expected===after)];
    pupil.finish(rewards,teach && !extra);
    if (extra) extra.finish(rewards,teach,fee);
    rows.push([before,p.unaided,reply,p.prediction,p.flip,p.expected,after,...rewards,probes.length]);
    if (extra) rows.at(-1).push(trial,observed,restored,spareProbes.length,initial,
                               compile(bits,w.mirror,initial));
    if (examples.length<3) examples.push({bits,probes,trace:p.trace,...(extra ? {spareProbes} : {})});
  }
  return {state:extra ? extra.save() : pupil.save(),rows,examples};
}
