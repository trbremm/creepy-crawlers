// The volume sees only the requested end and the measured pair.
// Motors 0..2 request a reversible flip, 3 stops and 4..6 propose flips.
import {hatch} from '../mendel/darwin.mjs';
import {develop} from '../volumes/cajal_stop.mjs';
import {measure} from './cajal_stop.mjs';

export function run({board,specimenMesh,trials,saved,teach=false,cut={},fee}) {
  if (teach && Object.keys(cut).length) throw Error('exam intervention');
  const brain=develop(cut.motor ? {...board,motors:board.motors.map(()=>0)} : board,saved), rows=[], examples=[];
  for (const w of trials) {
    const read=mask=>[0,2].reduce((v,j)=>v+((measure(specimenMesh,{...w,mask},j)>.5)<<(j/2)),0);
    const original=hatch(w.parents,w.mirror);
    const before=read(original.develop()), goal=before|(1<<w.target);
    const reports=[3,4,5,6];
    brain.inspect([0,0,0,w.target,before],cut);
    const allowed=cut.skip ? reports : [0,1,2,...reports];
    const first=brain.choose(allowed,teach);
    let last=first, observed=null, restored=null;
    if (first.action<3) {
      // Ports address Mendel-validated developments of the same copy.
      const copy=hatch(w.parents,cut.reverse ? !w.mirror : w.mirror);
      copy.flip(first.action);
      observed=read(copy.develop());
      copy.flip(first.action);
      restored=read(copy.develop());
      if (copy.recipe()!==original.recipe() || original.develop()!==w.body[0])
        throw Error('rollback failed');
      brain.sense(observed,fee,cut);
      last=brain.choose(reports,teach);
    }
    const edit=last.action-3, child=hatch(w.parents,w.mirror);
    if (edit) child.flip(edit-1);
    const after=read(child.develop());
    // Outside the pupil. Abstain if already satisfied or impossible.
    const possible=w.body.slice(1).some(mask=>read(mask)===goal);
    const ok=edit===0 ? before===goal || !possible : before!==goal && after===goal;
    brain.finish(Number(ok),teach);
    rows.push([before,first.action,observed,restored,edit,after,Number(ok)]);
    if (examples.length<4) examples.push({allowed,first,last,delivered:edit});
  }
  return {state:brain.save(),rows,examples};
}
