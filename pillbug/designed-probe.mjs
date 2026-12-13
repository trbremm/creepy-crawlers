// The designed pillbug against the hand-designed one, on the same arenas, boards and worlds.
// (thread "Redesign the pillbug through the compiler", log 2026-12-13 16:28)
//   node pillbug/designed-probe.mjs [arenas...]      env: ARMS, WSEEDS, DENSITIES, COST=flat|motor, OUT, CELLS
// Arms: hand (the original pillbug: board wants + hand steer), bolt (the toy's default: hand + BOLT echo),
// designed (the designer's want layer as exact rules), cells (the same lines as schooled field cells).
import { writeFileSync } from 'node:fs';
import { implant } from '../docs/pillbug/implant.mjs';
import { course, createPillbug } from '../docs/pillbug/sim.mjs';
import { designedHead } from '../docs/pillbug/designed.mjs';
import { DESIGNS } from '../docs/pillbug/designed-numbers.mjs';
const DESIGN = DESIGNS[process.env.DESIGN ?? 'flat'];

const env = (k, d) => process.env[k] ?? d;
const arenas = process.argv.slice(2).length ? process.argv.slice(2) : ['smooth', 'mixed', 'gravel', 'hills', 'ramp', 'stones', 'uneven'];
const worldSeeds = env('WSEEDS', '1301,1409,1511,1607,1709,1811').split(',').map(Number);
const densities = env('DENSITIES', '8,16,32,48').split(',').map(Number);
const cost = env('COST', 'flat');
const variant = env('VARIANT', '') ? JSON.parse(env('VARIANT')) : null;   // overrides of DESIGN, for controls
let cellBoards = null;
if (env('CELLS', '')) cellBoards = (await import('../docs/pillbug/designed-cells.mjs')).designedBoard;
const design = variant ? { ...DESIGN, ...variant, gait: { ...DESIGN.gait, ...(variant.gait ?? {}) } } : DESIGN;
const ARMS = {
  hand: () => ({}),
  bolt: seed => ({ mind: implant(seed, true, false) }),
  designed: () => ({ brain: designedHead(design) }),
  cells: (seed, density) => ({ brain: designedHead(design, cellBoards(seed, density)) }),
};
const arms = env('ARMS', cellBoards ? 'hand,designed,cells' : 'hand,bolt,designed').split(',');
const rows = [];
for (const kind of arenas) for (const arm of arms) for (const density of densities) {
  for (const ws of worldSeeds) for (const seed of [1, 2, 3]) {
    const world = course(kind, ws);
    const bug = createPillbug({ world, seed, density, ...(cost === 'motor' ? { rollCost: 'motor', legClimb: true } : {}), ...ARMS[arm](seed, density) });
    let s = bug.snapshot(), low = 1, opening = 0, previous = s;
    while (s.arrivedAt === null && s.time < 90) {
      bug.step(); s = bug.snapshot(); low = Math.min(low, s.energy);
      if (previous.posture === 'roll' && s.posture !== 'roll') opening = Math.max(opening, s.speed);
      previous = s;
    }
    const e = s.energySpent, r = x => +x.toFixed(3);
    rows.push({ kind, arm, density, world: ws, seed, arrived: s.arrivedAt === null ? null : r(s.arrivedAt),
      spent: r(e.curl + e.walk + e.roll), walked: r(s.distanceWalked), rolled: r(s.distanceRolled), roughRolled: r(s.gravelRolled),
      switches: s.switches, stones: s.stoneContacts, low: r(low), opening: r(opening), left: r(s.distance) });
  }
}
const mean = xs => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length), f = (x, n = 2) => x.toFixed(n);
const groups = {};
for (const row of rows) (groups[`${row.kind} ${row.arm} d${row.density}`] ??= []).push(row);
for (const [key, g] of Object.entries(groups)) {
  const ok = g.filter(x => x.arrived !== null);
  console.log(key.padEnd(22), `arr ${ok.length}/${g.length}`, `t ${f(mean(ok.map(x => x.arrived)), 1)}`,
    `spent ${f(mean(ok.map(x => x.spent)), 3)}`, `walked ${f(mean(g.map(x => x.walked)))}`, `rolled ${f(mean(g.map(x => x.rolled)))}`,
    `rough ${f(mean(g.map(x => x.roughRolled)))}`, `sw ${f(mean(g.map(x => x.switches)), 1)}`, `stone ${f(mean(g.map(x => x.stones)), 1)}`,
    `low ${f(Math.min(...g.map(x => x.low)))}`, `open ${f(Math.max(...g.map(x => x.opening)))}`);
}
if (env('OUT', '')) writeFileSync(env('OUT'), JSON.stringify({ cost, design, worldSeeds, densities, rows }, null, 1));
