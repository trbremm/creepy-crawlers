import {develop} from '../volumes/turing.mjs';

// A specimen is a bounded counter. Teaching reinstates one missing close edge.
// Only the chosen word runs, once on each side of the intervention.
function accepts(word,capacity,missing) {
  let q=0;
  for (const c of word) {
    if (c==='(') {
      if (++q>capacity) return false;
    } else {
      if (q===0 || q===missing) return false;
      q--;
    }
  }
  return q===0;
}

export function run({board,saved,trials,teach=false,cut={}}) {
  const pupil=develop(board,saved,cut);
  const rows=trials.map(t=>{
    const probe=pupil.choose(t.depths,teach);
    const allowed=probe.action;
    if (![0,1].includes(allowed)) throw Error('illegal probe');
    const delivered=cut.swap?1-allowed:allowed;
    const word=t.words[delivered];
    const before=accepts(word,t.capacity,t.missing);
    const held=pupil.observe(before);
    const after=accepts(word,t.capacity,t.residual);
    const report=pupil.answer(after,teach);
    if (teach && !cut.freeze) pupil.reinforce(report.action===t.target?1:-1);
    return {probe,allowed,delivered,before,held,after,report};
  });
  return {state:pupil.save(),rows};
}
