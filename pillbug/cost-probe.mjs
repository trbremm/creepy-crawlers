// Measure the pillbug's cost table on its own body, so that nobody types it into the body card.
//   node pillbug/cost-probe.mjs [flat|motor]   -> JSON on stdout
// Each row forces one gait over one ground (smooth, all gravel) and divides what was spent by the metres made.
// Fresh courses 2003, 2111, 2221 (not used anywhere else), board seeds 1-3, density 16: 9 trips per number.
import { course, createPillbug } from '../docs/pillbug/sim.mjs';
const cost = process.argv[2] ?? 'flat';
const forced = roll => ({ step: s => ({ seek: 1 - s.cover, roll, steer: Math.atan2(s.gradient[1], s.gradient[0]) }), reset() {} });
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
function rate(kind, roll) {
  const per = [], curls = [], arrived = [];
  for (const ws of [2003, 2111, 2221]) for (const seed of [1, 2, 3]) {
    const bug = createPillbug({ world: course(kind, ws), seed, brain: forced(roll), energy: 1,
      ...(cost === 'motor' ? { rollCost: 'motor', legClimb: true } : {}) });
    let s = bug.snapshot();
    while (s.arrivedAt === null && s.time < 60 && s.energy > 0.02) { bug.step(); s = bug.snapshot(); }
    const metres = s.distanceWalked + s.distanceRolled;
    per.push((s.energySpent.walk + s.energySpent.roll) / metres);
    curls.push(s.energySpent.curl);
    arrived.push(s.senses.cover === 1);
  }
  return { per_m: +mean(per).toFixed(4), curl: +mean(curls).toFixed(4), reached: arrived.filter(Boolean).length, trips: per.length };
}
const out = { cost_model: cost, walk_smooth: rate('smooth', 0), walk_rough: rate('gravel', 0), roll_smooth: rate('smooth', 1), roll_rough: rate('gravel', 1) };
console.log(JSON.stringify(out, null, 1));
