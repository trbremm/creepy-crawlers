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
  `${extract('var CELL_NIN', '\nconst $ = id =>').replace(
    'const B = FLH.bendStep(own, A.G, A.bst);',
    'const B = opts.wrapStroke ? opts.wrapStroke(A, segBall[A.i], d, () => FLH.bendStep(own, A.G, A.bst)) : FLH.bendStep(own, A.G, A.bst);',
  )}
  ${extract('const SQUISH_ATTR =', ';')};
  ${extract('const HOLES =', ', ARMS_MAX')};
  function squishXml(xml) {
    return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
  }
  return { makeHoles, makeFeel, CELL_STRETCH, HOLES };`,
)();
const part = JSON.parse(read('contact-reflex.json')).part;
const twistPart = JSON.parse(read('twist-part.json'));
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
  const shear = mode === 'shear';
  const capsuleShear = mode.startsWith('capsule');
  const twist = mode === 'twist' || shear || capsuleShear ? 'active' : mode === 'neutral' ? 'neutral' : null;
  const feedingTwistRun = twist || mode === 'twist-off';
  const strokeStats = {completed: 0, regrasp: 0};
  const strokes = new WeakMap();
  function wrapStroke(arm, ballContacts, data, bend) {
    let stroke = strokes.get(arm);
    const position = arm.qa.map(index => data.qpos[index]);
    if (!stroke || stroke.grasp !== arm.G) {
      stroke = {grasp: arm.G, position, touch: 0, missing: 0, held: null};
      strokes.set(arm, stroke);
    }
    const distalTouch = ballContacts.some((ball, k) => k >= arm.G.seg && ball === arm.held);
    stroke.touch = distalTouch ? stroke.touch + 1 : 0;
    stroke.missing = distalTouch ? 0 : stroke.missing + 1;
    if (stroke.held) {
      if (mode !== 'capsule-regrasp' || stroke.missing !== 3) return stroke.held;
      strokeStats.regrasp++;
      stroke.held = null;
      stroke.position = position;
      arm.bst = {up: new Float64Array(N * 3), down: new Float64Array(N * 3)};
    }
    const command = bend();
    const moved = position.some((q, k) => k > arm.G.seg && Math.abs(q - stroke.position[k]) >= 0.02);
    if (stroke.touch >= 3 && moved) {
      stroke.held = {aR: command.aR.slice(), aL: command.aL.slice()};
      strokeStats.completed++;
    }
    return command;
  }
  const world = makeHoles(mj, body, N, {
    armSpec: HOLES.slice(0, 4).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, shapes: true, policy: 'claim', mouth: [0, 1.33],
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, reachR: 1.6, tipGrip: 40,
    selfSolid: true, crossSolid: true, spatial, twist, twistPart, shear, capsuleShear,
    contactPart: feedingTwistRun || ['learned', 'buffered'].includes(mode) ? part : null,
    contactFilter: feedingTwistRun || mode === 'buffered',
    wrapStroke: ['capsule-held', 'capsule-regrasp'].includes(mode) ? wrapStroke : null,
  });
  const samples = [], offered = [];
  let prey = 0, kick = 0;
  try {
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.depth?.joints.length ?? 0), 0), spatial ? 64 : 0);
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.twist?.length ?? 0), 0), twist ? 32 : 0);
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.shear?.flat().length ?? 0), 0), shear ? 64 : 0);
    assert.equal(world.arms.reduce((sum, arm) => sum + (arm.capsuleShear?.filter(Boolean).length ?? 0), 0), capsuleShear ? 32 : 0);
    for (let tick = 0; tick < TICKS; tick++) {
      const arrival = scripted.arrivals[prey];
      if (arrival?.tick === tick) {
        const { side, height, kind, angle } = arrival;
        const depth = feedingTwistRun ? -0.07 - 0.60 * angle / (2 * Math.PI) : 0;
        offered.push(world.dropBall(1.95 * side, height, -0.3 * side, kind, angle, depth) >= 0);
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
    if (capsuleShear) {
      assert(world.capsuleStats.peak > 0.003 && world.capsuleStats.preyContacts > 0);
      assert(world.capsuleStats.volumeError < 1e-12);
    }
    return {
      seed, mode, sampled: samples, initial: world.initialContacts, offered: offered.length,
      depth: world.depthStats, betweenSeconds: world.clash * DT, selfSeconds: world.selfClash * DT,
      deliveries: world.eaten, catches: world.arms.reduce((sum, arm) => sum + arm.catches, 0),
      slipped: world.slipped ?? 0, twist: world.twistStats ?? null,
      shear: world.shearStats ?? null,
      capsule: world.capsuleStats ?? null,
      strokeStats,
    };
  } finally { world.free(); }
}

const selected = process.argv[2] ? [Number(process.argv[2])] : SEEDS;
assert(selected.every(seed => SEEDS.includes(seed)));
const result = selected.map(seed => {
  const scripted = schedule(seed);
  const modes = process.argv[3] === 'compare-twist' ? ['twist-off', 'neutral', 'twist']
    : process.argv[3] === 'compare-regrasp' ? ['capsule', 'capsule-held', 'capsule-regrasp']
    : process.argv[3] ? [process.argv[3]] : ['planar', 'servo', 'learned', 'buffered'];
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
if (!process.argv.includes('--no-save')) {
  writeFileSync(output, JSON.stringify(result) + '\n', { flag: 'wx' });
  console.log(output.pathname);
}
