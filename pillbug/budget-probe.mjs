// Local energy budgets cascading to the roll want (energy line, log 2026-12-13 "local budgets").
// Does the frozen pillbug change from rolling to crawling uphill without new training?
// node pillbug/budget-probe.mjs [worlds...]   -> pillbug/results/budget-<stamp>.json
import { writeFileSync } from 'node:fs';
import { implant } from '../docs/pillbug/implant.mjs';
import { createPillbug, course, LOCAL_BUDGET as BUDGET } from '../docs/pillbug/sim.mjs';
// BUDGET: capacity (reserve units held locally), refill (reserve/s, ~1.5x each part's flat
// cruise draw), floor (a store below this fraction loses power), loadTau (s, load trace).
const env = (k, d) => process.env[k] ?? d;
const scaleCap = +env('CAP', 1), scaleRefill = +env('REFILL', 1), density = +env('DENSITY', 16);
const budget = cascade => ({ ...BUDGET, cascade,
  capacity: { legs: BUDGET.capacity.legs * scaleCap, drive: BUDGET.capacity.drive * scaleCap },
  refill: { legs: BUDGET.refill.legs * scaleRefill, drive: BUDGET.refill.drive * scaleRefill } });
const ARMS = {
  reserve: {},
  none: { budgets: budget('none') },
  fatigue: { budgets: budget('fatigue') },
  resist: { budgets: budget('resist') },
  load: { budgets: budget('load') },
  memory: { budgets: { ...budget('load'), loadTau: 4 } },
  shared: { budgets: { ...budget('load'), legLoad: true } },
};
const worlds = process.argv.slice(2).length ? process.argv.slice(2) : ['smooth', 'mixed', 'hills', 'ramp'];
const worldSeeds = env('WSEEDS', '1,2,3').split(',').map(Number);
const brains = [1, 2, 3];
const rows = [];
for (const kind of worlds) for (const arm of env('ARMS', Object.keys(ARMS).join(',')).split(',')) {
  for (const ws of worldSeeds) for (const bs of brains) {
    const world = course(kind, ws);
    const bug = createPillbug({ seed: bs, world, density, rollCost: 'motor', legClimb: true,
      mind: implant(bs, true, false), ...ARMS[arm] });
    let s = bug.snapshot(), maxLoad = 0, low = 1, upWalk = 0, upRoll = 0, minDrive = 1, minLegs = 1;
    for (let k = 0; k < 4500 && s.arrivedAt === null; k++) {
      const before = s.position;
      bug.step();
      s = bug.snapshot();
      low = Math.min(low, s.energy);
      if (s.local) { maxLoad = Math.max(maxLoad, s.local.load); minDrive = Math.min(minDrive, s.local.drive); minLegs = Math.min(minLegs, s.local.legs); }
      const d = Math.hypot(s.position[0] - before[0], s.position[1] - before[1]);
      if (world.height && d > 0 && world.height(s.position) - world.height(before) > 0.05 * d) {
        if (s.posture === 'roll') upRoll += d; else upWalk += d;
      }
    }
    const total = s.distanceWalked + s.distanceRolled, r = x => +x.toFixed(3);
    const row = { kind, arm, world: ws, brain: bs, density, arrived: s.arrivedAt === null ? null : r(s.arrivedAt),
      low: r(low), walked: r(s.distanceWalked / total), upWalked: upWalk + upRoll ? r(upWalk / (upWalk + upRoll)) : null,
      upDistance: r(upWalk + upRoll), switches: s.switches, minDrive: r(minDrive), minLegs: r(minLegs), maxLoad: r(maxLoad),
      spent: r(s.energySpent.roll + s.energySpent.walk + s.energySpent.curl) };
    rows.push(row);
    if (env('VERBOSE', '')) console.log(JSON.stringify(row));
  }
}
const groups = {};
for (const row of rows) (groups[`${row.kind} ${row.arm}`] ??= []).push(row);
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length, f = x => x.toFixed(2);
for (const [key, g] of Object.entries(groups)) {
  const up = g.filter(x => x.upWalked !== null).map(x => x.upWalked);
  console.log(key.padEnd(16), `arr ${g.filter(x => x.arrived !== null).length}/${g.length}`,
    `t ${f(mean(g.map(x => x.arrived ?? 90)))}`, `low ${f(Math.min(...g.map(x => x.low)))}-${f(Math.max(...g.map(x => x.low)))}`,
    `walked ${f(mean(g.map(x => x.walked)))}`, up.length ? `upWalked ${f(mean(up))} (${f(Math.min(...up))}-${f(Math.max(...up))})` : '',
    `sw ${f(mean(g.map(x => x.switches)))}`, `spent ${f(mean(g.map(x => x.spent)))}`,
    `minDrive ${f(mean(g.map(x => x.minDrive)))}`, `maxLoad ${f(mean(g.map(x => x.maxLoad)))}`);
}
if (env('OUT', '')) writeFileSync(env('OUT'), JSON.stringify({ budget: BUDGET, scaleCap, scaleRefill, density, rows }, null, 1));
