import assert from 'node:assert/strict';
import { createPillbug, course, DT } from '../docs/pillbug/sim.mjs';
import { GAP_GOAL } from '../docs/pillbug/gap.mjs';
import { reference } from '../docs/pillbug/lamina-weights.mjs';
import { checkEye } from '../docs/pillbug/lamina.mjs';

assert(checkEye(reference));
const modes = ['off', 'eye', 'reverse', 'exact'];
function visit(kind, fixture, seed, scentMode) {
  const bug = createPillbug({ world: course(kind, fixture, .85),
    goal: kind === 'gap' ? GAP_GOAL : undefined, seed, scentMode });
  let state, cold = 0, warm = 0, open;
  for (let i = 0; i < Math.round(40 / DT); i++) {
    bug.step();
    state = bug.snapshot();
    if (state.posture === 'uncurl' && !open) open = state.time;
    cold = Math.min(cold, state.senses.rollShift);
    warm = Math.max(warm, state.senses.rollShift);
    if (state.arrivedAt !== null) break;
  }
  const paid = Object.values(state.energySpent).reduce((a,b)=>a+b,0);
  return { reached: state.arrivedAt !== null, time: state.time, paid, cold, warm, open,
    contacts: state.stoneContacts, switches: state.switches, rolled: state.distanceRolled };
}
const fresh = process.argv.includes('--fresh');
const kinds = fresh ? ['smooth','mixed','gap','spatial','stones','gravel'] : ['smooth','mixed','gap','spatial'];
for (const kind of kinds) {
  const rows = [];
  for (const fixture of fresh ? [37,83,149] : [12]) {
    for (const seed of fresh ? [1,2,3] : [1]) {
      const row = modes.map(mode => visit(kind, fixture, seed, mode));
      if (!fresh) assert.deepEqual(visit(kind, fixture, seed, 'silent'), row[0]);
      rows.push(row);
      if (process.argv.includes('--raw')) console.log(JSON.stringify({ kind, fixture, seed, modes, row }));
    }
  }
  for (const [i,mode] of modes.entries()) {
    const mean = key => (rows.reduce((s,r)=>s+(r[i][key]??0),0)/rows.length).toFixed(3);
    console.log(kind,mode,rows.filter(r=>r[i].reached).length,...['time','paid','contacts','open','rolled','cold','warm'].map(mean));
  }
}
