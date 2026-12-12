import assert from 'node:assert/strict';
import { createPillbug, course } from '../docs/pillbug/sim.mjs';
import { GAP_TRIALS, GAP_GOAL, gapCourse, gapObserver } from '../docs/pillbug/gap.mjs';
import { createSpatialTwin, rotateBy } from '../docs/sphero/spatial.mjs';
import { createController as brake } from '../sphero/brake-on-bump.mjs';
import { HEIGHT } from '../docs/pillbug/sim.mjs';

const round = value => Number(value.toFixed(3));
const maxTime = 40;

function pillbug(world, seed, avoid = true, mirror = false) {
  const scorer = gapObserver(world);
  const animal = createPillbug({ world, goal: mirror ? [GAP_GOAL[0], HEIGHT - GAP_GOAL[1]] : GAP_GOAL,
    seed, avoid, clockAngle: mirror ? Math.PI : 0 });
  let state = animal.snapshot(), maxHeight = state.pose.center[2], maxBias = 0;
  let enteredWithBias = null;
  while (state.time < maxTime && state.arrivedAt === null) {
    animal.step();
    state = animal.snapshot();
    scorer.update(state);
    maxHeight = Math.max(maxHeight, state.pose.center[2]);
    maxBias = Math.max(maxBias, Math.abs(state.reflexes.turnAway));
    if (enteredWithBias === null && scorer.result().entered) enteredWithBias = round(state.reflexes.turnAway);
    for (const stone of world.stones) {
      const medial = Math.hypot(state.position[0] - stone.position[0], state.position[1] - stone.position[1]);
      assert.ok(medial + 1e-8 >= stone.radius + 0.036, 'body must not overlap a stone');
    }
  }
  return { ...scorer.result(), arrived: state.arrivedAt === null ? null : round(state.arrivedAt),
    contacts: state.stoneContacts, maxHeight: round(maxHeight), maxBias: round(maxBias), enteredWithBias };
}

function bolt(world, period, controller = () => ({ speed: 0.62, heading: 0 })) {
  const { height, roughness, stones } = world;
  const twin = createSpatialTwin({ height, roughness, stones, start: [world.start[0], world.centre[1]],
    parameters: { observeEvery: period / 5 } });
  const scorer = gapObserver(world);
  let sample = twin.observe(), largest = 0, stopped = 0;
  let shortfall = 0, window = 0, furthest = sample.position[0];
  for (let frame = 0; frame < 5_000 / period; frame++) {
    // Match the Python host's adapter. No pose, whiskers, contacts or terrain enter here.
    assert.deepEqual(Object.keys(sample).sort(), ['acceleration', 'command', 'position', 't', 'velocity']);
    const command = controller(sample);
    if (!command.speed) stopped++;
    for (let i = 0; i < period / 5; i++) {
      twin.step(command);
      scorer.update(twin.snapshot().robot);
    }
    sample = twin.observe();
    largest = Math.max(largest, Math.hypot(...sample.acceleration));
    furthest = Math.max(furthest, sample.position[0]);
    if (sample.t >= 2.70 - 1e-8 && sample.t < 3.20 - 1e-8 && sample.command.speed > 0) {
      const angle = sample.command.heading;
      const progress = sample.velocity[0] * Math.cos(angle) + sample.velocity[1] * Math.sin(angle);
      shortfall += sample.command.speed - progress;
      window++;
    }
    if (sample.position[0] >= GAP_GOAL[0] - 0.09) break;
  }
  return { ...scorer.result(), contacts: twin.contactCount('stone'),
    finalX: round(sample.position[0]), peakAcceleration: round(largest), stopped,
    progressShortfall: window ? round(shortfall / window) : null,
    retreatedMetres: round(furthest - sample.position[0]) };
}

const slope = createSpatialTwin({ start: [1, 0.8], height: ([x]) => 0.10 * x });
const before = slope.pose();
for (let i = 0; i < 80; i++) slope.step({ speed: 0, heading: 0 });
const after = slope.pose();
assert.ok(after.center[0] < before.center[0] && after.center[2] < before.center[2]);
assert.ok(after.velocity[2] < 0 && Math.abs(after.normal[0]) > 0.09);
assert.ok(Math.abs(Math.hypot(...after.rotation) - 1) < 1e-9);
assert.ok(rotateBy(after.rotation, [0, 0, 1])[0] < 0);

const cases = [0.85, 0.98, 1.05, 1.30, 1.80, 2.40].map(ratio => {
  const runs = GAP_TRIALS.map((fixture, index) => {
    const world = gapCourse(ratio, fixture);
    const mirrored = { ...world, start: [world.start[0], HEIGHT - world.start[1]], heading: -world.heading };
    const active = pillbug(world, index + 1), reflected = pillbug(mirrored, index + 1, true, true);
    for (const key of ['entered', 'bilateral', 'crossed', 'withdrew', 'backed']) assert.equal(active[key], reflected[key]);
    assert.equal(active.arrived === null, reflected.arrived === null);
    assert.ok(Math.abs((active.arrived ?? 0) - (reflected.arrived ?? 0)) <= 0.06);
    assert.ok(Math.abs(active.contacts - reflected.contacts) <= 3);
    assert.ok(Math.abs((active.enteredWithBias ?? 0) + (reflected.enteredWithBias ?? 0)) <= 0.01);
    if (ratio < 1) assert.notEqual(active.crossed, 'through');
    return { fixture, seed: index + 1, active, reflected, quiet: pillbug(world, index + 1, false) };
  });
  const world = gapCourse(ratio);
  const telemetry = [20, 100].map(ms => ({ ms, open: bolt(world, ms), brake: bolt(world, ms, brake()) }));
  if (ratio < 1) for (const row of telemetry) {
    // Scheduled motor-capacity control. The sweep never ships this as a controller.
    row.reversePulse = bolt(world, row.ms, sample =>
      sample.t < 3.2 ? { speed: 0.62, heading: 0 } :
        { speed: sample.t < 4.45 ? 0.24 : 0, heading: Math.PI });
    assert.ok(row.reversePulse.retreatedMetres > 0.12);
    assert.equal(row.open.crossed, null);
    assert.equal(row.brake.crossed, null);
  }
  return { ratio, runs, telemetry };
});
const hillside = [1, 2, 3].map(seed => {
  const animal = createPillbug({ world: course('spatial', 12), seed });
  let state = animal.snapshot(), peak = state.pose.center[2], initial = peak;
  while (state.time < maxTime && state.arrivedAt === null) {
    animal.step();
    state = animal.snapshot();
    peak = Math.max(peak, state.pose.center[2]);
  }
  return { seed, arrived: state.arrivedAt === null ? null : round(state.arrivedAt), climb: round(peak - initial), contacts: state.stoneContacts };
});
assert.ok(hillside.every(row => row.arrived !== null && row.climb > 0.06));
console.log(JSON.stringify({ cases, hillside }, null, 2));
