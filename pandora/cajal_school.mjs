// The specimen is a separate living lattice. Only the voltage on its
// third differential tap crosses into the learner, never the mask or label.
import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/cajal.mjs';

function stimulate(mesh, channel, intact, specimen) {
  // Symmetric lateral lesions on one sheet preserve the axial paths.
  const edges = specimen.layer === null ? mesh.edges : mesh.edges.filter(
    ([a,b,axial]) => axial || Math.floor(a/25)!==specimen.layer || b-a!==specimen.axis);
  const target = tissue({...mesh, edges});
  let response;
  for (let t=0;t<4;t++)
    response = target.step(t ? {} : {message:[channel]}, {split:!intact})[2];
  return response;
}

export function run({board, specimenMesh, saved, trials, cut={}, teach=false, invert=false}) {
  const pupil = develop(board, saved);
  let correct=0, right=0;
  const samples=[], rows=[];
  for (const [i,trial] of trials.entries()) {
    const requested = pupil.probe(cut);
    const delivered = cut.unplug ? null : trial.sockets[requested];
    const raw = delivered===null ? 0 : stimulate(specimenMesh, delivered, trial.intact, trial);
    const voltage = raw*trial.gain + trial.noise;
    const report = pupil.report(voltage,cut);
    const success = report === (Number(trial.intact) ^ Number(invert));
    const feedback = teach && !trial.blind ? (success ? 1 : -1) : 0;
    const trace = pupil.finish(feedback,cut);
    correct+=Number(success);
    right+=requested;
    rows.push([Number(trial.intact),requested,delivered,voltage,report,feedback]);
    if (i<2 || i===trials.length-1)
      samples.push({i,raw,voltage,requested,delivered,report,feedback,trace});
  }
  return {state:pupil.save(), correct, right, samples, rows};
}
