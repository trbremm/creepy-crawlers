import assert from 'node:assert/strict';
import { course, createPillbug, HEIGHT, WIDTH } from '../docs/pillbug/sim.mjs';
import { BODY_RADIUS } from '../docs/pillbug/terrain.mjs';

const round = value => Number(value.toFixed(3));
const goal = [2.55, 0.82];

function run(options) {
  const bug = createPillbug(options);
  let state = bug.snapshot(), openingSpeed = 0, roughSpeed = null, roughFound = null;
  let touch = null, hit = null;
  while (state.arrivedAt === null && state.time < 50) {
    const previous = state;
    bug.step();
    state = bug.snapshot();
    assert.ok(state.position[0] >= BODY_RADIUS - 1e-8 && state.position[0] <= WIDTH - BODY_RADIUS + 1e-8);
    assert.ok(state.position[1] >= BODY_RADIUS - 1e-8 && state.position[1] <= HEIGHT - BODY_RADIUS + 1e-8);
    for (const stone of options.world.stones) {
      assert.ok(Math.hypot(...state.position.map((x, i) => x - stone.position[i])) >= stone.radius + BODY_RADIUS - 1e-8);
    }
    if (previous.posture === 'roll' && state.posture !== 'roll') openingSpeed = Math.max(openingSpeed, state.speed);
    if (roughFound === null && state.senses.tips.some(x => x >= 0.5)) roughFound = round(state.time);
    if (roughSpeed === null && state.senses.contact >= 0.5) roughSpeed = { time: round(state.time), speed: round(state.speed) };
    if (touch === null && state.senses.whiskers.some(x => x > 0.08)) touch = round(state.time);
    if (hit === null && state.stoneContacts) hit = round(state.time);
  }
  return {
    seconds: state.arrivedAt === null ? null : round(state.arrivedAt),
    rolling: round(state.distanceRolled), roughRolled: round(state.gravelRolled),
    openingSpeed: round(openingSpeed), roughFound, roughSpeed, touch, hit, contacts: state.stoneContacts,
    end: state.position.map(round),
  };
}

function reflected(world) {
  return {
    ...world, start: [world.start[0], HEIGHT - world.start[1]], heading: -world.heading,
    roughness: ([x, y]) => world.roughness([x, HEIGHT - y]),
    height: ([x, y]) => world.height([x, HEIGHT - y]),
    stones: world.stones.map(({ position: [x, y], radius }) => ({ position: [x, HEIGHT - y], radius })),
  };
}

const seeds = process.argv.includes('--development') ? [12, 31, 57]
  : process.argv.includes('--tuning') ? [719, 823, 929] : [1061, 1171, 1201];
const results = [1, 2, 3].map(seed => ({
  seed,
  routes: seeds.map(worldSeed => {
    const uneven = course('uneven', worldSeed), stones = course('stones', worldSeed);
    return {
      worldSeed,
      uneven: run({ world: uneven, goal, seed }),
      contact: run({ world: uneven, goal, seed, feelers: false }),
      stones: run({ world: stones, goal, seed }),
      quiet: run({ world: stones, goal, seed, avoid: false }),
      mirrored: run({ world: reflected(stones), goal: [goal[0], HEIGHT - goal[1]], seed, clockAngle: Math.PI }),
    };
  }),
}));
console.log(JSON.stringify(results, null, 2));

if (!process.argv.includes('--report')) {
  for (const { routes } of results) for (const row of routes) {
    for (const result of [row.uneven, row.stones, row.mirrored]) {
      assert.notEqual(result.seconds, null);
      assert.ok(result.openingSpeed <= 0.13);
    }
    assert.ok(row.uneven.roughRolled < row.contact.roughRolled);
    assert.ok(row.stones.touch !== null && (row.stones.hit === null || row.stones.touch < row.stones.hit));
    assert.ok(row.quiet.seconds === null || row.stones.contacts < row.quiet.contacts);
    assert.ok(Math.abs(row.stones.seconds - row.mirrored.seconds) <= 0.04);
    assert.ok(Math.abs(row.stones.end[0] - row.mirrored.end[0]) <= 0.002);
    assert.ok(Math.abs(row.stones.end[1] + row.mirrored.end[1] - HEIGHT) <= 0.002);
  }
}
