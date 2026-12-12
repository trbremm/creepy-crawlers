import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Crawler } from '../docs/pillbug/crawler.mjs';
import { course, createPillbug, DT, travelWants, WIDTH, HEIGHT, ARRIVAL } from '../docs/pillbug/sim.mjs';

const source = readFileSync(new URL('../walk/web/sim.js', import.meta.url), 'utf8');
const walker = readFileSync(new URL('../docs/pillbug/crawler.mjs', import.meta.url), 'utf8');
assert.ok(walker.includes(source.replaceAll('\r\n', '\n').split('const C =')[1].split('// Millipede:')[0]));
assert.equal(new Crawler(14).feet().length, 14);

const cues = { distance: 1.1, ahead: 0, speed: 0.2, urgency: 0.8, energy: 0.84 };
const base = travelWants(cues);
assert.ok(base.roll > base.walk);
for (const change of [{ distance: 0.25 }, { ahead: 1 }, { urgency: 0 }]) {
  const wants = travelWants({ ...cues, ...change });
  assert.ok(wants.walk > wants.roll);
}
assert.ok(travelWants({ ...cues, energy: 0.4 }).roll > base.roll);
assert.ok(travelWants({ ...cues, speed: 0.6 }).roll > base.roll);

function run(world, goal, mode, lookAhead = true) {
  const bug = createPillbug({ world, goal, mode, lookAhead });
  let state = bug.snapshot();
  let handoffs = 0;
  let previous = state;
  while (!state.arrived && state.time < 65) {
    bug.step();
    state = bug.snapshot();
    const [x, y] = state.position;
    assert.ok(x > 0 && x < WIDTH && y > 0 && y < HEIGHT);
    assert.ok(Math.hypot(x - previous.position[0], y - previous.position[1]) <= 0.9 * DT + 1e-8);
    if (previous.posture === 'roll' && state.posture === 'uncurl') {
      assert.ok(state.speed <= 0.12);
      handoffs++;
    }
    previous = state;
  }
  assert.ok(state.arrived && state.distance <= ARRIVAL);
  assert.equal(state.posture, 'walk');
  const round = x => Number(x.toFixed(3));
  return {
    seconds: round(state.arrivedAt), walking: round(state.distanceWalked),
    rolling: round(state.distanceRolled), gravelRolled: round(state.gravelRolled),
    rollEntries: state.switches, handoffs, energy: round(state.energy),
  };
}

const seeds = process.argv.includes('--development') ? [12, 31, 57] : [103, 211, 307];
const results = seeds.map(seed => {
  const near = run(course('smooth', seed), [0.55, 0.82], 'auto');
  const far = run(course('smooth', seed), [2.55, 0.82], 'auto');
  const gravel = run(course('gravel', seed), [2.55, 0.82], 'auto');
  assert.equal(near.rolling, 0);
  assert.ok(far.rolling > 1.5 && far.handoffs === 1);
  assert.equal(gravel.rolling, 0);

  const mixed = course('mixed', seed);
  const goal = [2.55, 0.82];
  const auto = run(mixed, goal, 'auto');
  const walk = run(mixed, goal, 'walk');
  const roll = run(mixed, goal, 'roll');
  const contact = run(mixed, goal, 'auto', false);
  assert.equal(auto.rollEntries, 2);
  assert.equal(auto.handoffs, 2);
  assert.ok(auto.walking > 0.65);
  assert.ok(auto.gravelRolled < contact.gravelRolled);
  assert.ok(auto.seconds <= 0.9 * walk.seconds);
  assert.ok(auto.seconds <= 0.9 * roll.seconds);
  const reverse = run({ ...mixed, start: goal, heading: Math.PI }, mixed.start, 'auto');
  assert.equal(reverse.rollEntries, 2);
  assert.equal(reverse.gravelRolled, 0);
  return { seed, near, far, gravel, mixed: { auto, walk, roll, contact, reverse } };
});
console.log(JSON.stringify(results, null, 2));
