import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { frozenBoard } from '../docs/pillbug/board.mjs';
import { Crawler } from '../docs/pillbug/crawler.mjs';
import { course, createPillbug, DT, WIDTH, HEIGHT, ARRIVAL } from '../docs/pillbug/sim.mjs';

const source = readFileSync(new URL('../walk/web/sim.js', import.meta.url), 'utf8');
const walker = readFileSync(new URL('../docs/pillbug/crawler.mjs', import.meta.url), 'utf8');
assert.ok(walker.includes(source.replaceAll('\r\n', '\n').split('const C =')[1].split('// Millipede:')[0]));
assert.equal(new Crawler(14).feet().length, 14);

const round = x => Number(x.toFixed(3));
const report = process.argv.includes('--report');
const worlds = process.argv.includes('--development') ? [12, 31, 57]
  : process.argv.includes('--original-holdout') ? [103, 211, 307] : [401, 503, 601];

function run(options) {
  const bug = createPillbug(options);
  let state = bug.snapshot(), handoffs = 0, openingSpeed = 0;
  let previous = state;
  while (state.arrivedAt === null && state.time < 65) {
    bug.step();
    state = bug.snapshot();
    const [x, y] = state.position;
    assert.ok(x > 0 && x < WIDTH && y > 0 && y < HEIGHT);
    assert.ok(Math.hypot(x - previous.position[0], y - previous.position[1]) <= 0.9 * DT + 1e-8);
    if (previous.posture === 'roll' && state.posture !== 'roll') {
      openingSpeed = Math.max(openingSpeed, state.speed);
      handoffs++;
    }
    previous = state;
  }
  if (state.arrivedAt !== null) assert.ok(state.distance <= ARRIVAL);
  return {
    seconds: state.arrivedAt === null ? null : round(state.arrivedAt),
    distance: round(state.distance), walking: round(state.distanceWalked),
    rolling: round(state.distanceRolled), gravelRolled: round(state.gravelRolled),
    entries: state.switches, handoffs, openingSpeed: round(openingSpeed),
  };
}

function checkMirror(seed) {
  const world = course('mixed', 103);
  const goal = [2.55, 1.06];
  const a = createPillbug({ world, goal, seed });
  const b = createPillbug({
    world: { ...world, start: [world.start[0], HEIGHT - world.start[1]], heading: -world.heading },
    goal: [goal[0], HEIGHT - goal[1]], seed, clockAngle: Math.PI,
  });
  let maxError = 0;
  for (let tick = 0; tick < 800; tick++) {
    a.step();
    b.step();
    const left = a.snapshot(), right = b.snapshot();
    maxError = Math.max(maxError, Math.hypot(left.position[0] - right.position[0],
      left.position[1] + right.position[1] - HEIGHT));
  }
  return maxError;
}

function checkResettling(seed) {
  const bug = createPillbug({ world: course('smooth', 57), goal: [0.55, 0.82], seed });
  for (let tick = 0; tick < 900; tick++) bug.step();
  const first = bug.snapshot();
  bug.setGoal([0.60, 1.34]);
  for (let tick = 0; tick < 1500; tick++) bug.step();
  const moved = bug.snapshot();
  return {
    settled: first.senses.cover === 1 && first.speed < 0.01,
    needFell: first.need < 0.1,
    recovered: first.energy > 0.99,
    resettled: moved.arrivedAt !== null && moved.senses.cover === 1 && moved.speed < 0.01,
  };
}

const results = [1, 2, 3].map(seed => {
  const board = frozenBoard(seed);
  const wants = {
    low: board.roll(0.31, 0.2, 0.2, 0, 0)[0],
    high: board.roll(0.31, 0.85, 0.2, 0, 0)[0],
    spent: board.roll(0.31, 0.85, 0.8, 0, 0)[0],
    rough: board.roll(0.31, 0.85, 0.2, 0.5, 0)[0],
    sheltered: board.seek(0.96, 0.85, 1)[0],
  };
  assert.ok(wants.high > wants.low + 0.16 && wants.spent > wants.high + 0.04);
  assert.ok(wants.rough < wants.high - 0.35 && wants.sheltered < 0.065);
  return {
    seed, wants, mirrorError: checkMirror(seed), resettling: checkResettling(seed),
    routes: worlds.map(worldSeed => {
      const goal = [2.55, 0.82];
      const mixed = course('mixed', worldSeed);
      return {
        worldSeed,
        near: run({ world: course('smooth', worldSeed), goal: [0.55, 0.82], seed }),
        far: run({ world: course('smooth', worldSeed), goal, seed }),
        gravel: run({ world: course('gravel', worldSeed), goal, seed }),
        mixed: run({ world: mixed, goal, seed }),
        contact: run({ world: mixed, goal, seed, feelers: false }),
        reverse: run({ world: { ...mixed, start: goal, heading: Math.PI }, goal: mixed.start, seed }),
        quietRoll: run({ world: mixed, goal, seed, board: { ...board, roll: () => [0] } }),
      };
    }),
  };
});
console.log(JSON.stringify(results, null, 2));

if (!report) for (const { seed, routes, mirrorError, resettling } of results) {
  assert.ok(mirrorError < 1e-6, 'The swap must preserve travel under reflection');
  assert.ok(Object.values(resettling).every(Boolean), 'Settle, recover and follow a moved shelter');
  for (const { worldSeed, near, far, gravel, mixed, contact, reverse, quietRoll } of routes) {
    for (const [name, result] of Object.entries({ near, far, gravel, mixed, contact, reverse, quietRoll })) {
      assert.notEqual(result.seconds, null, `seed ${seed}, world ${worldSeed}, ${name} must reach shelter`);
      assert.ok(result.openingSpeed <= 0.13, `seed ${seed}, world ${worldSeed}, ${name} opened at speed`);
    }
    assert.equal(near.entries, 0);
    assert.equal(gravel.entries, 0);
    assert.ok(far.rolling > 1);
    assert.ok(mixed.rolling > 0.35 && mixed.walking > 0.65);
    assert.ok(reverse.rolling > 0.35 && reverse.walking > 0.65);
    assert.ok(mixed.gravelRolled < contact.gravelRolled);
    assert.equal(quietRoll.entries, 0);
  }
}
