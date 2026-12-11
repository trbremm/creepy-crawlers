/** Matched planar and spatial trials using the live feeding world's code. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';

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
const part = JSON.parse(read('contact-reflex.json')).part;
const mj = await loadMujoco();
const body = JSON.parse(read('tent.json'));
const feel = makeFeel(mj, JSON.parse(read('feel.json')));
const N = 16, TICKS = 1200, DT = 0.02, SEEDS = [11, 29, 47];

function schedule(seed) {
  let state = seed;
  const rng = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
  return {
    arrivals: Array.from({length: 8}, (_, k) => ({
      tick: 50 + 125 * k, side: k % 2 ? -1 : 1, height: 0.84 + 0.98 * rng(),
      angle: 2 * Math.PI * rng(), kind: ['ball', 'box', 'small'][k % 3],
    })),
    kicks: [300, 600, 900].map(tick => ({
      tick, velocity: Array.from({length: N * 4}, () => 3 * (rng() - 0.5)),
    })),
  };
}

function run(seed, mode, scripted) {
  const spatial = mode !== 'planar' ? Spatial : null;
  const world = makeHoles(mj, body, N, {
    armSpec: HOLES.slice(0, 4).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, shapes: true, policy: 'claim', mouth: [0, 1.33],
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, reachR: 1.6, tipGrip: 40,
    selfSolid: true, crossSolid: true, spatial, contactPart: ['learned', 'buffered'].includes(mode) ? part : null, contactFilter: mode === 'buffered',
  });
  const samples = [], offered = [];
  let prey = 0, kick = 0;
  try {
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.depth?.joints.length ?? 0), 0), spatial ? 64 : 0);
    for (let tick = 0; tick < TICKS; tick++) {
      const arrival = scripted.arrivals[prey];
      if (arrival?.tick === tick) {
        const { side, height, kind, angle } = arrival;
        offered.push(world.dropBall(1.95 * side, height, -0.3 * side, kind, angle) >= 0);
        prey++;
      }
      const disturbance = scripted.kicks[kick];
      if (disturbance?.tick === tick) {
        if (spatial) for (const [k, dof] of world.arms.flatMap(arm => arm.depth.dof).entries()) {
          world.d.qvel[dof] += disturbance.velocity[k];
        }
        kick++;
      }
      world.step();
      assert(Math.abs(world.t - world.d.time) < 1e-6, 'The physics clock reset');
      if (tick % 50 === 49) {
        assert(world.d.qpos.every(Number.isFinite) && world.d.ctrl.every(Number.isFinite));
        samples.push({ t: world.t, contacts: world.clash, self: world.selfClash,
                       depth: world.depthStats.maxDepth, deliveries: world.eaten,
                       acts: world.depthStats.acts, accepted: world.depthStats.accepted });
      }
    }
    assert(offered.every(Boolean), 'Matched prey pool exhausted');
    if (spatial) assert(world.depthStats.maxDepth > 0.1);
    else assert.equal(world.depthStats.maxDepth, 0);
    if (['learned', 'buffered'].includes(mode)) assert(world.depthStats.acts > 0 && world.depthStats.accepted > 0);
    return {
      seed, mode, sampled: samples, initial: world.initialContacts, offered: offered.length,
      depth: world.depthStats, betweenSeconds: world.clash * DT, selfSeconds: world.selfClash * DT,
      deliveries: world.eaten, catches: world.arms.reduce((sum, arm) => sum + arm.catches, 0),
    };
  } finally { world.free(); }
}

const selected = process.argv[2] ? [Number(process.argv[2])] : SEEDS;
assert(selected.every(seed => SEEDS.includes(seed)));
const result = selected.map(seed => {
  const scripted = schedule(seed);
  const modes = process.argv[3] ? [process.argv[3]] : ['planar', 'servo', 'learned', 'buffered'];
  const runs = modes.map(mode => {
    const row = run(seed, mode, scripted);
    const {sampled, ...summary} = row;
    console.log(JSON.stringify(summary));
    return row;
  });
  return { seed, scripted, runs };
});
const stamp = new Date().toISOString().replaceAll(/[-:.]/g, '');
const output = new URL(`../../results/tentacle_spatial_${stamp}_${selected.join('-')}.json`, import.meta.url);
writeFileSync(output, JSON.stringify(result) + '\n', { flag: 'wx' });
console.log(output.pathname);
