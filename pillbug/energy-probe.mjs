import assert from 'node:assert/strict';
import { frozenBoard } from '../docs/pillbug/board.mjs';
import { course, createPillbug, ENERGY } from '../docs/pillbug/sim.mjs';

const world = { ...course('smooth'), start: [0.25, 0.825], heading: 0 };
const goal = [2.55, 0.825];
const startEnergy = 0.84;
const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-8, `${actual} != ${expected}`);
const spent = ({ energySpent }) => Object.values(energySpent).reduce((a, b) => a + b, 0);
const round = value => Math.round(value * 10000) / 10000;

function travel(distance, rolling, seed) {
  const board = frozenBoard(seed);
  const animal = createPillbug({ world, goal, board: { ...board,
    shell: () => [rolling ? 1 : -1], drive: () => [0.72] } });
  let state = animal.snapshot();
  while (state.time < 40 && state.distanceWalked + state.distanceRolled < distance) {
    animal.step();
    state = animal.snapshot();
  }
  assert.ok(state.distanceWalked + state.distanceRolled >= distance);
  close(startEnergy - state.energy, spent(state));
  close(state.energySpent.curl, rolling ? ENERGY.curl : 0);
  close(state.energySpent.walk, ENERGY.walk * state.distanceWalked);
  close(state.energySpent.roll, ENERGY.roll * state.distanceRolled);
  return spent(state);
}

const results = [1, 2, 3].map(seed => {
  const board = frozenBoard(seed);
  const active = createPillbug({ world, goal, seed });
  let state = active.snapshot();
  while (state.curl === 0 && state.time < 1) {
    active.step();
    state = active.snapshot();
  }
  assert.ok(state.energySpent.curl > 0 && state.distanceRolled === 0);
  while (state.arrivedAt === null && state.time < 40) {
    active.step();
    state = active.snapshot();
  }
  assert.notEqual(state.arrivedAt, null);
  const arrivedReserve = state.energy;
  for (let tick = 0; tick < 500; tick++) active.step();
  close(active.snapshot().energy, 1);

  let shell = 1;
  const interrupted = createPillbug({ world, goal, board: { ...board, shell: () => [shell] } });
  interrupted.step();
  const partial = interrupted.snapshot();
  assert.ok(partial.curl > 0 && partial.curl < 1);
  close(partial.energySpent.curl, partial.curl * ENERGY.curl);
  shell = -1;
  interrupted.step(); // Sample the changed command for the next physics tick.
  const paidBeforeOpening = interrupted.snapshot().energySpent.curl;
  interrupted.step();
  const reopened = interrupted.snapshot();
  assert.ok(reopened.curl < 0.2 && reopened.curl > 0);
  assert.ok(paidBeforeOpening > 0 && paidBeforeOpening < ENERGY.curl);
  close(reopened.energySpent.curl, paidBeforeOpening);
  assert.equal(reopened.switches, 0);

  const low = createPillbug({ world, goal, energy: 0.01, board: { ...board, shell: () => [1] } });
  for (let tick = 0; tick < 100; tick++) low.step();
  const exhausted = low.snapshot();
  close(exhausted.energy, 0);
  close(exhausted.energySpent.curl, 0.01);
  assert.ok(exhausted.curl < 1 && exhausted.switches === 0);

  const empty = createPillbug({ world, goal, energy: 0, board: { ...board, shell: () => [-1] } });
  for (let tick = 0; tick < 50; tick++) empty.step();
  assert.equal(empty.snapshot().distanceWalked, 0);

  const shortWalk = travel(0.25, false, seed), shortRoll = travel(0.25, true, seed);
  const longWalk = travel(1.50, false, seed), longRoll = travel(1.50, true, seed);
  assert.ok(shortWalk < shortRoll && longWalk > longRoll);
  return { seed, shortWalk: round(shortWalk), shortRoll: round(shortRoll),
    longWalk: round(longWalk), longRoll: round(longRoll), arrivedReserve: round(arrivedReserve) };
});

assert.ok(ENERGY.roll + ENERGY.rough < ENERGY.walk);
console.log(JSON.stringify({ smoothBreakEvenMetres: round(ENERGY.curl / (ENERGY.walk - ENERGY.roll)), results }, null, 2));
