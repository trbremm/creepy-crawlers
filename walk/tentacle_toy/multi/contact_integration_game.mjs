/** Compare closed-loop sensor integration on matched live feeding schedules. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';
import { makeContactIntegrator } from './contact_integration.mjs';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const read = name => readFileSync(new URL(name, assets), 'utf8');
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return page.slice(a, b);
}
const { makeHoles, makeFeel, CELL_STRETCH, HOLES } = new Function(
  `${extract('var CELL_NIN', '\nconst $ = id =>')}
  ${extract('const SQUISH_ATTR =', ';')};
  ${extract('const HOLES =', ', ARMS_MAX')};
  function squishXml(xml) {
    return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
  }
  return { makeHoles, makeFeel, CELL_STRETCH, HOLES };`,
)();
const mj = await loadMujoco();
const body = JSON.parse(read('tent.json'));
const part = JSON.parse(read('contact-reflex.json')).part;
const feel = makeFeel(mj, JSON.parse(read('feel.json')));
const N = 16, TICKS = 1200, DT = 0.02, LEVER = 0.10;
const modes = ['raw', 'buffered', 'confirmed', 'release'];

function schedule(seed) {
  let state = seed;
  const rng = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
  const arrivals = Array.from({length: 8}, (_, k) => ({
    tick: 50 + 125 * k, side: k % 2 ? -1 : 1, height: 0.84 + 0.98 * rng(),
    angle: 2 * Math.PI * rng(), kind: ['ball', 'box', 'small'][k % 3],
  }));
  const kicks = [300, 600, 900].map(tick => ({
    tick, velocity: Array.from({length: N * 4}, () => 3 * (rng() - 0.5)),
  }));
  return { arrivals, kicks };
}

function play(seed, mode, dropout, {arrivals, kicks}) {
  let tick = 0, prey = 0, kick = 0, streak = 0;
  const bouts = [], samples = [];
  const states = HOLES.slice(0, 4).map(() => Array.from({length: N}, () => makeContactIntegrator(mode)));
  const signals = { masked: 0, bridged: 0, bridgedWithContact: 0, released: 0, unsupportedActions: 0 };
  const spatial = {
    ...Spatial,
    driveDepth(sim, arm, tip, target, contactLoad, signedLoad) {
      const jointLoad = sim.d.qfrc_constraint;
      const adapted = signedLoad.map((touch, joint) => {
        const absent = dropout && (tick + 3 * arm.i + joint) % 12 < 2;
        if (absent && Math.abs(touch) >= 2) signals.masked++;
        const effort = jointLoad[arm.depth.dof[joint]] / LEVER;
        assert(Number.isFinite(effort));
        const sample = states[arm.i][joint](absent ? 0 : touch, effort, tick);
        if (sample.bridged) {
          signals.bridged++;
          if (contactLoad[joint] > 0) signals.bridgedWithContact++;
        }
        if (sample.released) signals.released++;
        return sample.signed;
      });
      Spatial.driveDepth(sim, arm, tip, target, contactLoad, adapted);
      for (const [k, reflex] of arm.depth.reflex.entries()) {
        if (reflex.last && contactLoad[k] === 0) signals.unsupportedActions++;
      }
    },
  };
  const world = makeHoles(mj, body, N, {
    armSpec: HOLES.slice(0, 4).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, shapes: true, policy: 'claim', mouth: [0, 1.33],
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, reachR: 1.6, tipGrip: 40,
    selfSolid: true, crossSolid: true, spatial, contactPart: part, contactFilter: false,
  });
  try {
    assert.equal(world.arms.length, 4);
    for (; tick < TICKS; tick++) {
      const arrival = arrivals[prey];
      if (arrival?.tick === tick) {
        const { side, height, kind, angle } = arrival;
        assert(world.dropBall(1.95 * side, height, -0.3 * side, kind, angle, 0) >= 0);
        prey++;
      }
      if (kicks[kick]?.tick === tick) {
        const { velocity } = kicks[kick++];
        world.arms.flatMap(arm => arm.depth.dof).forEach((dof, k) => { world.d.qvel[dof] += velocity[k]; });
      }
      const before = world.clash;
      world.step();
      if (world.clash > before) streak++;
      else if (streak) {
        bouts.push(streak);
        streak = 0;
      }
      if (tick % 20 === 19) {
        assert(Math.abs(world.t - world.d.time) < 1e-6);
        assert(world.d.qpos.every(Number.isFinite));
        samples.push({ tick, clash: world.clash, pulses: world.depthStats.acts, deliveries: world.eaten,
          tips: world.arms.map(arm => arm.P3.at(-1)) });
      }
    }
    if (streak) bouts.push(streak);
    assert.equal(bouts.reduce((sum, length) => sum + length, 0), world.clash);
    return {
      seed, mode, dropout, signals, bouts, samples, arrivals: prey,
      betweenSeconds: world.clash * DT, selfSeconds: world.selfClash * DT,
      deliveries: world.eaten, catches: world.arms.reduce((sum, arm) => sum + arm.catches, 0),
      slipped: world.slipped ?? 0, ...world.depthStats,
    };
  } finally { world.free(); }
}

const output = process.argv[2];
if (!output) throw new Error('Provide an output JSON path.');
const seeds = process.argv[3] ? [Number(process.argv[3])] : [11, 29, 47];
const runs = [];
for (const seed of seeds) {
  const scripted = schedule(seed);
  for (const dropout of [false, true]) {
    for (const mode of modes) {
      const row = play(seed, mode, dropout, scripted);
      runs.push(row);
      console.log(JSON.stringify({seed, dropout, mode, deliveries: row.deliveries,
        betweenSeconds: row.betweenSeconds, pulses: row.acts, ...row.signals}));
    }
  }
}
writeFileSync(output, JSON.stringify({ tickSeconds: DT, runs }) + '\n', { flag: 'wx' });
