// Run the designed sheet's clashes (autobrain/out/pillbug_motor.sheet.json, head lines) on three brains:
// the designed rules, the schooled cells (3 seeds x 4 densities) and the hand pillbug's own parts read at the
// same ports. Then count how many wrong builds of the designed head the clashes catch.
//   node pillbug/designed-clash.mjs      -> pillbug/results/designed-clash-20261213.json
import { readFileSync, writeFileSync } from 'node:fs';
import { frozenBoard } from '../docs/pillbug/board.mjs';
import { designedHead } from '../docs/pillbug/designed.mjs';
import { designedBoard } from '../docs/pillbug/designed-cells.mjs';
import { DESIGNS } from '../docs/pillbug/designed-numbers.mjs';

const sheet = JSON.parse(readFileSync(new URL('../autobrain/out/pillbug_motor.sheet.json', import.meta.url)));
const head = sheet.scope.scopes.find(s => s.id === 'head');
const D = DESIGNS.motor;

// A brain here is a map: line id -> function(situation) -> value at the line's act port.
function fromLines(lines) {
  return {
    turn: s => lines.turn(s.gradient),
    keep_off: s => lines.keep_off(s.whiskers),
    steer_sum: s => lines.steer_sum(s.s, s.s_off),
    gait: s => lines.gait(s.scent, s.tips ?? [0, 0], s.contact ?? 0, s.committed ?? 0),
    commit: s => { let c = lines.commit(s.roll_want, 0); for (let k = 0; k < 5; k++) c = lines.commit(s.then.roll_want, c); return c; },
    arrive: s => lines.arrive(s.cover),
  };
}
function handBrain(seed, density) {
  const b = frozenBoard(seed, density);
  return {
    turn: s => Math.atan2(s.gradient[1], s.gradient[0]) / Math.PI,                // the hand steer, same op
    keep_off(s) {                                                                 // the learned leaky turn, 2.05 rad per unit
      const [fl, fr, sl, sr] = s.whiskers, left = Math.max(fl, sl), right = Math.max(fr, sr);
      let t = 0;
      for (let k = 0; k < 100; k++) {
        t = Math.min(1, Math.max(-1, 0.972 * t + (b.avoid(left, right, t, 0)[0] - b.avoid(0, 0, t, 0)[0]
          - b.avoid(right, left, -t, 0)[0] + b.avoid(0, 0, -t, 0)[0]) / 12));
      }
      return 2.05 * t / Math.PI;
    },
    steer_sum: s => Math.max(-1, Math.min(1, s.s + s.s_off)),                     // the hand sum wraps an angle; same at these values
    gait: s => b.roll(s.scent, 0.8, 0.16, ((s.tips ?? [0, 0])[0] + (s.tips ?? [0, 0])[1]) / 2, s.contact ?? 0)[0],
    commit: s => b.shell(s.then.roll_want, s.roll_want, 0)[0] > 0 ? 1 : 0,        // the shell cell's own hysteresis
    arrive: s => b.seek(0.7, 0.8, s.cover)[0],
  };
}
function run(brain) {
  const rows = [];
  for (const want of head.wants) for (const e of want.clash.expect) {
    const value = brain[want.id](want.clash.situations[e.case]);
    const ok = value >= e.interval[0] - 1e-9 && value <= e.interval[1] + 1e-9;
    rows.push({ want: want.id, case: e.case, reads: e.reads, interval: e.interval, value: +value.toFixed(3), ok });
  }
  return rows;
}
const summary = rows => `${rows.filter(r => r.ok).length}/${rows.length}`;
const failed = rows => [...new Set(rows.filter(r => !r.ok).map(r => r.want))];
const out = { sheet: 'autobrain/out/pillbug_motor.sheet.json' };
out.designed = run(fromLines(designedHead(D).lines));
console.log('designed rules', summary(out.designed), failed(out.designed));
out.cells = []; out.hand = [];
for (const seed of [1, 2, 3]) for (const density of [8, 16, 32, 48]) {
  const c = run(fromLines(designedHead(D, designedBoard(seed, density)).lines));
  const h = run(handBrain(seed, density));
  out.cells.push({ seed, density, rows: c }); out.hand.push({ seed, density, rows: h });
  console.log(`seed ${seed} d${density}  cells ${summary(c)} ${failed(c)}   hand ${summary(h)} ${failed(h)}`);
}
// Wrong builds of the designed head: one line changed each. A build is caught if any clash row fails.
const L = () => designedHead(D).lines;
const mutants = {
  'turn: sign flipped': l => { const f = l.turn; l.turn = g => -f(g); },
  'turn: reads only left-right': l => { l.turn = g => Math.max(-1, Math.min(1, g[1] * 20)); },
  'keep_off: sides swapped': l => { const f = l.keep_off; l.keep_off = w => f([w[1], w[0], w[3], w[2]]); },
  'keep_off: half gain': l => { const f = l.keep_off; l.keep_off = w => f(w) / 2; },
  'keep_off: front whiskers only': l => { l.keep_off = w => D.keep_off.gain * (w[1] - w[0]) / 2; },
  'steer_sum: ignores keep_off': l => { l.steer_sum = s => s; },
  'gait: ignores the distance left': l => { const f = l.gait; l.gait = (s, t, c, k) => f(0.2, t, c, k); },
  'gait: ignores the ground': l => { const f = l.gait; l.gait = (s, t, c, k) => f(s, [0, 0], 0, k); },
  'gait: reads contact, not the feelers': l => { const f = l.gait; l.gait = (s, t, c, k) => f(s, [0, 0], c, k); },
  'gait: inverted': l => { const f = l.gait; l.gait = (...a) => 1 - f(...a); },
  'gait: curl cost forgotten': l => { const f = l.gait; l.gait = (s, t, c) => f(s, t, c, 1); },
  'commit: no latch': l => { l.commit = w => (w > 0.5 ? 1 : 0); },
  'commit: stuck open': l => { l.commit = () => 0; },
  'arrive: inverted': l => { l.arrive = c => c; },
  'arrive: never stops': l => { l.arrive = () => 1; },
};
out.mutants = Object.entries(mutants).map(([name, change]) => {
  const lines = L(); change(lines);
  const rows = run(fromLines(lines));
  return { name, caught: rows.some(r => !r.ok), by: failed(rows) };
});
for (const m of out.mutants) console.log(m.caught ? 'caught ' : 'MISSED ', m.name, m.by.join(','));
console.log(`wrong builds caught: ${out.mutants.filter(m => m.caught).length}/${out.mutants.length}`);
writeFileSync(new URL('./results/designed-clash-20261213.json', import.meta.url), JSON.stringify(out, null, 1));
