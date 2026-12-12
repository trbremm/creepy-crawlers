import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { Adder } from '../docs/fly/adder.js';
import makeTwistUrge from '../library/twist-urge.cjs';
import { createNeedReaction } from './need-reaction.mjs';

const cadences = [1, 2, 3];
const seeds = [11, 23, 47];
const highNeed = 0.90;
const lowNeed = 0.12;
const risingTick = 12;
const releaseTick = 36;
const delayTicks = 6;
const checks = {
  pickup: value => value >= 0.60,
  lowNeed: value => value <= 0.18,
  release: value => value <= 0.12
};

function phases(cadence) {
  return Array.from({ length: 60 }, (_, tick) => ({
    evidence: tick >= risingTick && tick < releaseTick ? 0.90 : 0,
    fresh: tick % cadence === 0 && tick !== risingTick + cadence && tick !== releaseTick + cadence
  }));
}

function randomSequence(seed, cadence, trial) {
  let state = seed + trial * 1777;
  const random = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
  let evidence, need;
  let nextEvidence = 0;
  let nextNeed = 0;
  return Array.from({ length: 144 }, (_, tick) => {
    if (tick === nextEvidence) {
      evidence = random() < 0.25 ? 0 : random();
      nextEvidence += 9 + Math.floor(16 * random());
    }
    if (tick === nextNeed) {
      need = random() < 0.15 ? 0 : random();
      nextNeed += 6 + Math.floor(15 * random());
    }
    const fresh = tick % cadence === 0 && random() >= 0.12;
    return { evidence, fresh, need };
  });
}

function heldCueOracle(samples) {
  let held = 0;
  let changeTick = -Infinity;
  return samples.map(({ evidence, fresh, need }, tick) => {
    if (fresh && evidence !== held) {
      held = evidence;
      changeTick = tick;
    }
    return { urge: held * need, settled: tick - changeTick >= delayTicks };
  });
}

function run(make, input, getNeed = row => row.need) {
  const reaction = make();
  return input.map((row, tick) => reaction(row, getNeed(row, tick)));
}

function timing(make, cadence) {
  const input = phases(cadence);
  const roomy = run(make, input, () => highNeed);
  const satiated = run(make, input, () => lowNeed);
  const values = {
    pickup: roomy[risingTick + delayTicks],
    lowNeed: satiated[risingTick + delayTicks],
    release: roomy[releaseTick + delayTicks]
  };
  const lastHighTick = releaseTick - cadence;
  const absent = [
    ...input.slice(0, lastHighTick + 1),
    ...Array.from({ length: 25 }, () => ({ evidence: 0, fresh: false })),
    { evidence: 0, fresh: true }
  ];
  const held = run(make, absent, () => highNeed);
  const changedNeed = run(make, absent, (_, tick) => tick <= lastHighTick ? highNeed : lowNeed);
  const expectedNeedShift = held[lastHighTick] * lowNeed / highNeed;
  return {
    cadenceMs: 20 * cadence,
    values,
    passed: Object.entries(values).every(([test, value]) => checks[test](value)),
    outage: {
      holdError: Math.max(...held.slice(lastHighTick + 1, -1).map(urge => Math.abs(urge - held[lastHighTick]))),
      needShiftError: Math.abs(changedNeed[lastHighTick + 1] - expectedNeedShift),
      previous: held[lastHighTick],
      after500Ms: held.at(-2),
      firstFreshZero: held.at(-1)
    }
  };
}

function grade(make) {
  const summary = cadences.map(cadence => ({
    ...timing(make, cadence),
    cases: 0,
    settledCount: 0,
    squaredError: 0,
    allTickSquaredError: 0,
    changedStalePayloads: 0
  }));
  for (const [index, cadence] of cadences.entries()) {
    const row = summary[index];
    for (const seed of seeds) for (let trial = 0; trial < 8; trial++) {
      const input = randomSequence(seed, cadence, trial);
      const perturbed = input.map(sample => sample.fresh ? sample : { ...sample, evidence: 1 - sample.evidence });
      const expected = heldCueOracle(input);
      const values = run(make, input);
      const perturbedValues = run(make, perturbed);
      row.cases++;
      values.forEach((value, tick) => {
        assert.ok(Number.isFinite(value) && value >= 0 && value <= 1);
        const error = (value - expected[tick].urge) ** 2;
        row.allTickSquaredError += error;
        if (expected[tick].settled) {
          row.squaredError += error;
          row.settledCount++;
        }
        row.changedStalePayloads += Number(value !== perturbedValues[tick]);
      });
    }
    row.settledRmse = Math.sqrt(row.squaredError / row.settledCount);
    row.allTickRmse = Math.sqrt(row.allTickSquaredError / (144 * row.cases));
    delete row.squaredError;
    delete row.allTickSquaredError;
    row.passed &&= row.changedStalePayloads === 0 && row.settledRmse <= 0.10 &&
      row.outage.holdError === 0 && row.outage.needShiftError < 1e-12;
  }
  return { cadences: summary, passed: summary.every(row => row.passed) };
}

const [, , modelsPath, resultPath] = process.argv;
assert.ok(modelsPath, 'Provide the frozen models JSON path from export_need_reaction.py');
const { alpha, models } = JSON.parse(readFileSync(modelsPath, 'utf8'));
const reference = grade(() => createNeedReaction());
const cueOnly = grade(() => {
  const hold = createNeedReaction();
  return sample => hold(sample, 1);
});
const needOnly = grade(() => (_sample, need) => need);
assert.ok(reference.passed, 'The arithmetic reference must obey the contract');
assert.ok(cueOnly.cadences.every(row => !checks.lowNeed(row.values.lowNeed)));
assert.ok(needOnly.cadences.every(row => !checks.release(row.values.release)));

const shelf = models.map(({ seed, density, placement, model }) => ({
  seed, density, placement,
  ...grade(() => {
    const project = makeTwistUrge(Adder, model, alpha);
    return createNeedReaction(evidence => project(evidence, 1));
  })
}));

const result = { tickMs: 20, reference, cueOnly, needOnly, shelf };
if (resultPath) writeFileSync(resultPath, JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
console.log(JSON.stringify({
  reference: reference.passed,
  shelf: shelf.filter(row => row.passed).length,
  placements: shelf.length,
  passByCadence: cadences.map((_, index) => shelf.filter(row => row.cadences[index].passed).length)
}));
