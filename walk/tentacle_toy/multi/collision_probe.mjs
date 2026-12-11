/** Matched contact comparison on the current feeding toy and its bundled MuJoCo. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import loadMujoco from '../../../docs/tentacle/mujoco.js';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const read = name => readFileSync(new URL(name, assets), 'utf8');
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, `Could not find ${start} in the toy`);
  return page.slice(a, b);
}
const core = extract('var CELL_NIN', '\nconst $ = id =>');
const squish = extract('const SQUISH_ATTR =', ';');
const holes = extract('const HOLES =', ', ARMS_MAX');
const { makeHoles, makeFeel, CELL, CELL_STRETCH, HOLES } = new Function(
  `${core}\n${squish};\n${holes};
  function squishXml(xml) {
    return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
  }
  return { makeHoles, makeFeel, CELL, CELL_STRETCH, HOLES };`,
)();
const fish = new Function('module', `${read('fishkit.js')}\nreturn module.exports;`)({});
const mj = await loadMujoco();
const body = JSON.parse(read('tent.json'));
const feel = makeFeel(mj, JSON.parse(read('feel.json')));
const DT = 0.02, TICKS = 3000, N = 16;
const SEEDS = [11, 29, 47];
const modes = [
  { name: 'neither', selfSolid: false, crossSolid: false },
  { name: 'self', selfSolid: true, crossSolid: false },
  { name: 'between', selfSolid: false, crossSolid: true },
  { name: 'both', selfSolid: true, crossSolid: true },
];
const fixtures = [
  { name: 'regular', arms: 4, interval: 4, disturbances: [] },
  { name: 'crowded', arms: 8, interval: 2, disturbances: [12, 24, 36, 48] },
];

function rng(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

function schedule(fixture, seed, draw) {
  const random = rng(Math.imul(seed, 2654435761) + Math.imul(draw, 2246822519));
  const arrivals = [];
  for (let t = 2; t <= 58; t += fixture.interval) {
    const side = random() < 0.5 ? -1 : 1;
    arrivals.push({
      tick: Math.round(t / DT), x: side * 1.95, z: 0.7 + random() * 1.3, direction: -side,
      target: 0.7 + random() * 1.3, mix: 1 + Math.floor(random() * 3),
      shape: fish.TF.SHAPES[Math.floor(random() * fish.TF.SHAPES.length)],
    });
  }
  const kicks = fixture.disturbances.map(t => ({
    tick: Math.round(t / DT),
    delta: Array.from({ length: fixture.arms * N }, () => (2 * random() - 1) * 4),
  }));
  return { arrivals, kicks };
}

function eligible(model, a, b) {
  return !!((model.geom_contype[a] & model.geom_conaffinity[b]) |
    (model.geom_contype[b] & model.geom_conaffinity[a]));
}

function verifyMasks(world, mode, preyCount) {
  const { arms, m } = world;
  for (const A of arms) {
    assert.equal(eligible(m, A.gid[0], A.gid[N - 1]), mode.selfSolid);
    for (const B of arms.slice(A.i + 1)) {
      assert.equal(eligible(m, A.gid[0], B.gid[0]), mode.crossSolid);
    }
    for (let i = 0; i < preyCount; i++) {
      const g = mj.mj_name2id(m, 5, `fg${i}`);
      assert(eligible(m, A.gid[0], g), 'Free prey must meet every arm');
    }
  }
  // Fold a temporary pose to test actual self-contact and adjacent-link filtering.
  const original = world.d.qpos.slice();
  for (const A of arms) for (const address of A.qa.slice(1)) world.d.qpos[address] = 0.72;
  mj.mj_forward(m, world.d);
  const byGeom = new Map(arms.flatMap(A => A.gid.map((g, k) => [g, [A.i, k]])));
  let sawSelf = false;
  const contacts = world.d.contact;
  for (let i = 0; i < world.d.ncon; i++) {
    const contact = contacts.get(i);
    const a = byGeom.get(contact.geom[0]), b = byGeom.get(contact.geom[1]);
    contact.delete?.();
    if (a && b && a[0] === b[0]) {
      assert(Math.abs(a[1] - b[1]) > 1, 'Neighboring links should have no contact');
      sawSelf = true;
    }
  }
  contacts.delete?.();
  assert.equal(sawSelf, mode.selfSolid, 'Folded pose should exercise the self-contact mask');
  world.d.qpos.set(original);
  mj.mj_forward(m, world.d);
}

function experiment(fixture, mode, input) {
  const { arrivals, kicks } = input;
  let nextFish = 0, nextKick = 0;
  const world = makeHoles(mj, body, N, {
    armSpec: HOLES.slice(0, fixture.arms).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, shapes: true, policy: 'claim', mouth: [0, 1.33],
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL.v },
    feel, touch: 'wrap', skin: 0.025, reachR: 1.6, tipGrip: 40,
    fish, fishGain: 3, fishShapes: arrivals.map(a => a.shape),
    // dropFish starts its search at this event's dedicated slot.
    rnd: () => (nextFish + 0.25) / arrivals.length,
    selfSolid: mode.selfSolid, crossSolid: mode.crossSolid,
  });
  let beforeFeeding, peakPrey = 0;
  const checks = [];
  try {
    verifyMasks(world, mode, arrivals.length);
    for (let tick = 0; tick < TICKS; tick++) {
      if (tick === arrivals[0].tick) beforeFeeding = { self: world.selfClash, between: world.clash };
      const a = arrivals[nextFish];
      if (a?.tick === tick) {
        const slot = world.dropFish(a.x, a.z, a.direction, a.target, a.mix, true);
        assert.equal(slot, nextFish);
        nextFish++;
        peakPrey = Math.max(peakPrey, world.ball.filter(b => b.on).length);
      }
      const kick = kicks[nextKick];
      if (kick?.tick === tick) {
        world.arms.flatMap(arm => arm.dof).forEach((address, i) => { world.d.qvel[address] += kick.delta[i]; });
        nextKick++;
      }
      world.step();
      assert(Math.abs(world.d.time - world.t) < 1e-6, 'MuJoCo clock reset or drifted');
      if (tick % 50 === 49) {
        assert(world.d.qpos.every(Number.isFinite) && world.d.qvel.every(Number.isFinite), 'Non-finite state');
        checks.push({
          second: Math.round(world.t), eaten: world.eaten, self: world.selfClash, between: world.clash,
        });
      }
    }
    assert.equal(nextFish, arrivals.length);
    assert.equal(nextKick, kicks.length);
    if (!mode.selfSolid) assert.equal(world.selfClash, 0);
    if (!mode.crossSolid) assert.equal(world.clash, 0);
    return {
      mode: mode.name, spawned: nextFish, peakPrey, eaten: world.eaten, catches: world.arms.reduce((a, arm) => a + arm.catches, 0),
      slips: world.slipped || 0, escaped: world.escaped, fishTouched: world.fishTouched,
      passed: world.passed, dropped: world.dropped,
      initialContacts: world.initialContacts, beforeFeeding, contactTicks: { self: world.selfClash, between: world.clash },
      checkpoints: checks,
    };
  } finally { world.free(); }
}

const selected = process.argv[2] ? [Number(process.argv[2])] : SEEDS;
assert(selected.every(seed => SEEDS.includes(seed)), 'Choose seed 11, 29 or 47');
const stamp = new Date().toISOString().replaceAll(/[-:.]/g, '');
const output = new URL(`../../results/tentacle_collisions_${stamp}_${selected.join('-')}.json`, import.meta.url);
const worlds = [];
for (const fixture of fixtures) for (const seed of selected) for (let draw = 0; draw < 2; draw++) {
  const input = schedule(fixture, seed, draw);
  const runs = modes.map(mode => {
    const run = experiment(fixture, mode, input);
    console.log(fixture.name, seed, draw, run.mode, run.eaten, run.contactTicks);
    return run;
  });
  worlds.push({ fixture: fixture.name, arms: fixture.arms, seed, draw, input, runs });
}
writeFileSync(output, JSON.stringify({ dt: DT, ticks: TICKS, worlds }) + '\n', { flag: 'wx' });
console.log(fileURLToPath(output));
