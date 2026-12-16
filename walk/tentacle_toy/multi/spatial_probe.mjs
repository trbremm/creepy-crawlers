/** Matched planar and spatial trials using the live feeding world's code. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync, gunzipSync } from 'node:zlib';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';
import { makeFeedback } from './tissue_feedback.mjs';
import { makeCascade, scenes, scoreCascade, SPAN } from './reflex_cascade.mjs';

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

function schedule(seed, arms = 4) {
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
      tick, velocity: Array.from({length: N * arms}, () => 3 * (rng() - 0.5)),
    })),
  };
}

function run(seed, mode, scripted, arms = 4, tissueMode = null, scene = null) {
  const feedback = scene ? makeCascade(Spatial, N, seed, tissueMode, scene)
    : tissueMode ? makeFeedback(Spatial, arms, N, seed, tissueMode) : null;
  const spatial = feedback?.spatial ?? (mode !== 'planar' ? Spatial : null);
  const observations = [];
  const world = makeHoles(mj, body, N, {
    armSpec: HOLES.slice(0, arms).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, shapes: true, policy: 'claim', mouth: [0, 1.33],
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, reachR: 1.6, tipGrip: 40,
    selfSolid: true, crossSolid: true, spatial, contactPart: ['learned', 'buffered'].includes(mode) ? part : null, contactFilter: mode === 'buffered',
    contactDetails: !!scene,
    observe: feedback ? (frame, details) => {
      const row = feedback.observe(frame, details);
      if (row) observations.push(row);
    }
      : process.argv[4] === 'observe' ? frame => observations.push(frame) : null,
  });
  const samples = [], offered = [];
  let prey = 0, kick = 0;
  try {
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.depth?.joints.length ?? 0), 0), spatial ? N * arms : 0);
    const horizon = scene ? scene.start + SPAN : TICKS;
    for (let tick = 0; tick < horizon; tick++) {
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
    if (!scene && ['learned', 'buffered'].includes(mode)) assert(world.depthStats.acts > 0 && world.depthStats.accepted > 0);
    return {
      seed, mode: tissueMode ?? mode, sampled: samples, ...(observations.length ? { observations } : {}), initial: world.initialContacts, offered: offered.length,
      depth: world.depthStats, betweenSeconds: world.clash * DT, selfSeconds: world.selfClash * DT,
      deliveries: world.eaten, catches: world.arms.reduce((sum, arm) => sum + arm.catches, 0),
    };
  } finally { world.free(); }
}

const cascade = process.argv[3] === 'cascade';
const corpus = process.argv[3] === 'cascade_corpus';
const closed = process.argv[3] === 'tissue';
const arms = closed ? Number(process.argv[4]) : 4;
const recorded = cascade ? JSON.parse(gunzipSync(readFileSync(process.argv[4]))) : null;
const seeds = corpus ? [103, 127, 149, 173, 197, 211] : closed ? [103, 127, 149]
  : cascade ? recorded.map(row => row.seed) : SEEDS;
const selected = process.argv[2] && process.argv[2] !== 'all' ? [Number(process.argv[2])] : seeds;
assert(!closed || arms === 4 || arms === 8);
assert.strictEqual(selected.every(seed => seeds.includes(seed)), true);
const result = selected.map(seed => {
  const scripted = schedule(seed, arms);
  if (cascade) {
    const episodes = scenes(recorded.find(row => row.seed === seed));
    const runs = episodes.map(scene => {
      const layouts = ['cascade_stock', 'cascade_local', 'cascade_rewired'].map(mode => {
        const row = run(seed, 'buffered', scripted, arms, mode, scene);
        assert.equal(row.observations.length, SPAN);
        return {...row, scores: scoreCascade(scene, row, N)};
      });
      assert(layouts.every(row => JSON.stringify(row.observations[0].prefix) ===
        JSON.stringify(layouts[0].observations[0].prefix)));
      console.log(JSON.stringify({seed, scene, layouts: layouts.map(row => [row.mode, row.scores])}));
      return {scene, layouts};
    });
    return {seed, scripted, runs};
  }
  const modes = corpus ? ['buffered'] : closed ? ['buffered', 'local', 'continuous', 'seams', 'rewired']
    : process.argv[3] ? [process.argv[3]] : ['planar', 'servo', 'learned', 'buffered'];
  const runs = modes.map(mode => {
    const row = run(seed, closed ? 'buffered' : mode, scripted, arms, closed ? mode : null);
    const {sampled, observations, ...summary} = row;
    console.log(JSON.stringify(summary));
    return row;
  });
  return {seed, scripted, runs};
});
const stamp = new Date().toISOString().replaceAll(/[-:.]/g, '');
const capture = cascade || corpus || closed || process.argv[4] === 'observe';
const name = cascade ? 'tentacle_cascade' : corpus ? 'tentacle_cascade_inputs' : closed ? `tentacle_tissue_live_${arms}` : capture ? 'tentacle_tissue_inputs' : 'tentacle_spatial';
const output = new URL(`../../results/${name}_${stamp}_${selected.join('-')}.json${capture ? '.gz' : ''}`, import.meta.url);
const serialized = JSON.stringify(result) + '\n';
writeFileSync(output, capture ? gzipSync(serialized) : serialized, {flag: 'wx'});
console.log(output.pathname);
