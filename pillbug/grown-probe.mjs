// The pillbug grown from its genome against the hand design and the designed one, on the same 432 trips.
// (log 2026-12-13 17:00)   node pillbug/grown-probe.mjs [arenas...]
// env: ARMS, WSEEDS, DENSITIES, COST=motor|flat, OUT, HORIZON (metres), NURSERY (comma list of world seeds)
// Arms: hand; designed (designer's rules, measured costs); naive (grown, every trip starts from the genome);
// lived (grown, after a childhood of 6 trips at 8 points, memory carried through the molt, still learning);
// nolearn (the genome's belief only); nogrow (learning, stone strip kept at 0 cells); lived_nogrow.
import { writeFileSync } from 'node:fs';
import { course, createPillbug } from '../docs/pillbug/sim.mjs';
import { designedHead } from '../docs/pillbug/designed.mjs';
import { DESIGNS } from '../docs/pillbug/designed-numbers.mjs';
import { grownHead } from '../docs/pillbug/grown.mjs';
import { GENOME } from '../docs/pillbug/grown-genome.mjs';

const env = (k, d) => process.env[k] ?? d;
const arenas = process.argv.slice(2).length ? process.argv.slice(2) : ['smooth', 'mixed', 'gravel', 'hills', 'ramp', 'stones'];
const worldSeeds = env('WSEEDS', '1301,1409,1511,1607,1709,1811').split(',').map(Number);
const densities = env('DENSITIES', '8,16,32,48').split(',').map(Number);
const cost = env('COST', 'motor');
const nursery = env('NURSERY', '2003,2111,2221').split(',').map(Number);
const genome = structuredClone(GENOME);
if (env('HORIZON', '')) genome.cost_memory.horizon_m = +env('HORIZON');
if (env('GROWBY', '')) genome.stone_memory.grow_by = +env('GROWBY');
const typed = structuredClone(genome); typed.wants.design = typed.wants.typed;      // born with the typed cost table
const handedOnly = structuredClone(genome); handedOnly.accelerometer.lean = true;                              // control: the cleverer way out (lost)
const twitchy = structuredClone(genome); twitchy.accelerometer.smooth = false;                                  // control: felt speed read tick by tick
const eager = structuredClone(genome); eager.accelerometer.startup = false;                                    // control: getting going counts as a stall
const oneusual = structuredClone(genome); oneusual.accelerometer.slopes = false;                               // control: one usual speed for all slopes
const notouch = structuredClone(genome); notouch.accelerometer.touch = false;                                  // control: any slowness is a stall
const bill = cost === 'motor' ? { rollCost: 'motor', legClimb: true } : {};

function trip(kind, ws, seed, density, brain) {
  const bug = createPillbug({ world: course(kind, ws), seed, density, ...bill, ...(brain ? { brain } : {}) });
  let s = bug.snapshot(), low = 1;
  while (s.arrivedAt === null && s.time < 90) { bug.step(); s = bug.snapshot(); low = Math.min(low, s.energy); }
  return s;
}
// A childhood: one trip per arena kind on nursery worlds, at the smallest board, memory carried along.
const KINDS = ['smooth', 'mixed', 'gravel', 'hills', 'ramp', 'stones'];
function childhood(seed, options) {
  let memory = null;
  const diary = [];
  KINDS.forEach((kind, i) => {
    const brain = grownHead({ genome, memory, ...options });
    const s = trip(kind, nursery[i % nursery.length], seed, genome.molts[0], brain);
    memory = brain.memory();
    diary.push({ kind, arrived: s.arrivedAt !== null, spent: +(s.energySpent.curl + s.energySpent.walk + s.energySpent.roll).toFixed(3), ...brain.report() });
  });
  return { memory, diary };
}
const lives = {};
const life = (seed, key, options) => (lives[`${seed} ${key}`] ??= childhood(seed, options));
const ARMS = {
  hand: () => null,
  designed: () => designedHead(DESIGNS.motor),
  naive: () => grownHead({ genome }),
  lived: seed => grownHead({ genome, memory: life(seed, 'full', {}).memory }),
  typed: () => grownHead({ genome: typed }),
  noslope: () => grownHead({ genome, slope: false }),
  lived_noslope: seed => grownHead({ genome, slope: false, memory: life(seed, 'noslope', { slope: false }).memory }),
  unclean: () => grownHead({ genome, clean: false }),
  raw: () => grownHead({ genome, inertia: 'none' }),
  steady: () => grownHead({ genome, inertia: 'steady' }),
  second: () => grownHead({ genome, inertia: 'second' }),
  nostall: () => grownHead({ genome, stall: false }),
  lived_nostall: seed => grownHead({ genome, stall: false, memory: life(seed, 'nostall', { stall: false }).memory }),
  leaning: () => grownHead({ genome: handedOnly }),
  twitchy: () => grownHead({ genome: twitchy }),
  eager: () => grownHead({ genome: eager }),
  oneusual: () => grownHead({ genome: oneusual }),
  notouch: () => grownHead({ genome: notouch }),
  go2: () => grownHead({ genome, runs: false, aborted: true }),                                  // the 18:03 bug
  lived_go2: seed => grownHead({ genome, runs: false, aborted: true, memory: life(seed, 'go2', { runs: false, aborted: true }).memory }),
  runmean: () => grownHead({ genome, runs: 'mean' }),
  norun: () => grownHead({ genome, runs: false }),
  newest: () => grownHead({ genome, stoneRead: 'newest' }),
  lived_newest: seed => grownHead({ genome, stoneRead: 'newest', memory: life(seed, 'newest', { stoneRead: 'newest' }).memory }),
  nolearn: () => grownHead({ genome, learn: false, grow: false }),
  nogrow: () => grownHead({ genome, grow: false }),
  lived_nogrow: seed => grownHead({ genome, grow: false, memory: life(seed, 'nogrow', { grow: false }).memory }),
};
const arms = env('ARMS', 'hand,designed,naive,lived').split(',');
const rows = [];
for (const kind of arenas) for (const arm of arms) for (const density of densities) {
  for (const ws of worldSeeds) for (const seed of [1, 2, 3]) {
    const brain = ARMS[arm](seed);
    const s = trip(kind, ws, seed, density, brain);
    const e = s.energySpent, r = x => +x.toFixed(3);
    rows.push({ kind, arm, density, world: ws, seed, arrived: s.arrivedAt === null ? null : r(s.arrivedAt),
      spent: r(e.curl + e.walk + e.roll), walked: r(s.distanceWalked), rolled: r(s.distanceRolled), roughRolled: r(s.gravelRolled),
      switches: s.switches, stones: s.stoneContacts, left: r(s.distance), grown: s.grown });
  }
}
const mean = xs => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length), f = (x, n = 2) => x.toFixed(n);
const groups = {};
for (const row of rows) (groups[`${row.kind} ${row.arm}`] ??= []).push(row);
for (const [key, g] of Object.entries(groups)) {
  const ok = g.filter(x => x.arrived !== null);
  const per = densities.map(d => g.filter(x => x.density === d && x.arrived !== null).length).join('/');
  console.log(key.padEnd(20), `arr ${ok.length}/${g.length} (${per})`, `t ${f(mean(ok.map(x => x.arrived)), 1)}`,
    `spent ${f(mean(ok.map(x => x.spent)), 3)}`, `walked ${f(mean(g.map(x => x.walked)))}`, `rough ${f(mean(g.map(x => x.roughRolled)))}`,
    `sw ${f(mean(g.map(x => x.switches)), 1)}`, `stone ${f(mean(g.map(x => x.stones)), 1)}`,
    g[0].grown ? `cells ${f(mean(g.map(x => x.grown.cells)), 1)} rollRough ${f(mean(g.map(x => x.grown.rates.roll[1])))} rollSmooth ${f(mean(g.map(x => x.grown.rates.roll[0])), 3)} switch ${f(mean(g.map(x => x.grown.switchCost)), 3)}` + (g[0].grown.rates.up ? ` up walk ${f(mean(g.map(x => x.grown.rates.up.walk)))} roll ${f(mean(g.map(x => x.grown.rates.up.roll)))}` : '') : '');
}
for (const [key, l] of Object.entries(lives)) console.log('childhood', key, l.diary.map(d => `${d.kind}:${d.arrived ? d.spent : 'X'}`).join(' '), 'cells', l.memory.cells);
if (env('OUT', '')) writeFileSync(env('OUT'), JSON.stringify({ cost, genome: { cost_memory: genome.cost_memory, stone_memory: genome.stone_memory }, worldSeeds, densities, nursery, lives, rows }, null, 1));
