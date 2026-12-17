import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/cajal_stop.mjs';

// One trunk splits into A, B and C. Parallel paths carry a pulse to
// each local electrode. A downstream junction adds their displacements.
export function measure(mesh,w,tap) {
  const edges=[[0,1,1]];
  for (let j=0;j<3;j++) {
    if (!(w.mask & (1<<j))) edges.push([1,2+j,1]);
    for (const q of w.paths[j]) {
      edges.push([2+j,q,1],[q,5+j,1]);
    }
    edges.push([5+j,8,1]);
  }
  const depth=tap===3 ? 5 : 4;
  const specimen=tissue({...mesh,shape:[5,5,1],ports:[],edges,substeps:depth+1});
  const [x]=specimen.pulse([0],[w.gain],[5+tap]);
  return x/(mesh.damping*mesh.axial**depth*w.width)+w.noise[tap];
}

export function run({board,specimenMesh,saved,trials,teach=false,price,cut={}}) {
  if (teach && Object.keys(cut).length) throw Error('test intervention during lessons');
  const pupil=develop(board,saved);
  const rows=[],examples=[];
  for (const w of trials) {
    const free=[0,1,2,3], reports=[4,5,6,7,8,9,10,11];
    const probes=[], trace=[];
    // Exam-only instrument interventions. The study bills the reference separately.
    const replay=cut.sequences?.[rows.length];
    const reference=cut.references?.[rows.length];
    const scale=reference ? measure(specimenMesh,reference,0) : 1;
    if (!(scale>0)) throw Error('bad reference');
    for (;;) {
      // Single-use electrodes. Fixed counts only restrict the control arms.
      const k=cut.count;
      const allowed=replay ? (probes.length<replay.length ? [replay[probes.length]] : reports) : k===undefined ? [...free,...reports] : probes.length<k ? free : reports;
      const step=pupil.choose(allowed,teach,cut);
      if (rows.length<8) trace.push(step);
      const a=step.action;
      if (!allowed.includes(a)) throw Error('illegal action');
      if (a>=4) {
        const reward=Number(a-4===w.mask);
        pupil.finish(reward,teach);
        rows.push([w.mask,probes,a-4,reward-price*probes.length]);
        break;
      }
      const value=measure(specimenMesh,w,a);
      probes.push([a,value]);
      free.splice(free.indexOf(a),1);
      pupil.sense(a===0 ? value/scale : value,price,cut);
    }
    if (rows.length<=8) examples.push(trace);
  }
  return {state:pupil.save(),rows,examples};
}
