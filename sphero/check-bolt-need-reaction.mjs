import { writeFileSync } from 'node:fs';
import { createNeedReaction } from './bolt-need-reaction.mjs';

const seeds = [11, 29, 47];
const tickMs = 20;
const gate = { active: 0.50, quiet: 0.10, pairedGap: 0.45 };
const bands = {
  evidence: { high: [0.82, 0.96], low: [0.02, 0.15] },
  need: { high: [0.90, 1.00], low: [0.05, 0.15] },
};

function fixtureDraw(seed) {
  let state = seed;
  return ([lower, upper]) => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return lower + (upper - lower) * state / 2 ** 32;
  };
}

function makeInputs(draw, cue, need, fresh) {
  return { evidence: draw(bands.evidence[cue]), fresh, need: draw(bands.need[need]) };
}

function runMatched(draw, createStep) {
  const steps = { highHigh: createStep(), highLow: createStep(),
    lowHigh: createStep(), lowLow: createStep() };
  return Array.from({ length: 12 }, (_, tick) => {
    const high = makeInputs(draw, 'high', 'high', true);
    const low = makeInputs(draw, 'low', 'low', true);
    const cases = {
      highHigh: high,
      highLow: { ...high, need: low.need },
      lowHigh: { ...low, need: high.need },
      lowLow: low,
    };
    const responses = Object.fromEntries(
      Object.entries(cases).map(([name, input]) => [name, steps[name](input)]),
    );
    return { tick, cases, responses };
  });
}

// Each fresh segment starts with a transition or a telemetry reacquisition.
// Stale values deliberately disagree with the fresh observations around them.
const history = [
  ['startup repeat', 4, 'high', 'high', false],
  ['late quiet input', 3, 'low', 'high', true],
  ['cue rises at high need', 3, 'high', 'high', true],
  ['single repeat after rise', 1, 'low', 'low', false],
  ['cue reverses at high need', 3, 'low', 'high', true],
  ['cue returns at high need', 3, 'high', 'high', true],
  ['stale burst at high urge', 12, 'low', 'low', false],
  ['need falls under same cue', 3, 'high', 'low', true],
  ['repeat after need release', 4, 'high', 'high', false],
  ['need returns under same cue', 3, 'high', 'high', true],
  ['late evidence release', 3, 'low', 'high', true],
  ['repeat after cue release', 4, 'high', 'high', false],
  ['urgency falls with weak cue', 3, 'low', 'low', true],
  ['cue rises at low need', 3, 'high', 'low', true],
  ['urgency rises again', 3, 'high', 'high', true],
  ['repeat at high urge', 1, 'low', 'high', false],
  ['reacquire with high urge', 3, 'high', 'high', true],
  ['late cue release again', 3, 'low', 'high', true],
];

function runHistory(draw, step) {
  const rows = [];
  const levels = {
    evidence: { high: draw(bands.evidence.high), low: draw(bands.evidence.low) },
    need: { high: draw(bands.need.high), low: draw(bands.need.low) },
  };
  let staleTicks = 0;
  let previousUrge = 0;
  for (const [phase, count, cue, need, fresh] of history) {
    for (let i = 0; i < count; i++) {
      const input = fresh
        ? { evidence: levels.evidence[cue], fresh, need: levels.need[need] }
        : makeInputs(draw, cue, need, fresh);
      const output = step(input);
      const tick = rows.length;
      const reacquiredAfter = fresh && staleTicks > 0 ? staleTicks : null;
      const expected = fresh ? (cue === 'high' && need === 'high' ? 'active' : 'quiet') : 'hold';
      const passed = expected === 'hold'
        ? output === previousUrge
        : expected === 'active' ? output >= gate.active : output <= gate.quiet;
      rows.push({ tick, tMs: tick * tickMs, phase, firstInPhase: i === 0,
        input, output, expected, reacquiredAfter, passed });
      staleTicks = fresh ? 0 : staleTicks + 1;
      previousUrge = output;
    }
  }
  return rows;
}

function score(matched, rows) {
  const minActive = Math.min(...matched.map(({ responses }) => responses.highHigh));
  const maxQuiet = Math.max(...matched.flatMap(({ responses }) =>
    [responses.highLow, responses.lowHigh, responses.lowLow]));
  const minNeedGap = Math.min(...matched.map(({ responses }) => responses.highHigh - responses.highLow));
  const minCueGap = Math.min(...matched.map(({ responses }) => responses.highHigh - responses.lowHigh));
  const repeatRows = rows.filter(({ input }) => !input.fresh);
  const transitionRows = rows.filter(({ input, firstInPhase }) => input.fresh && firstInPhase);
  const reacquisitions = rows.filter(({ reacquiredAfter }) => reacquiredAfter !== null);
  const count = samples => [samples.filter(({ passed }) => passed).length, samples.length];
  const inRange = [...matched.flatMap(({ responses }) => Object.values(responses)),
    ...rows.map(({ output }) => output)].every(value => value >= 0 && value <= 1);
  return {
    minActive, maxQuiet, minNeedGap, minCueGap, inRange,
    repeatPass: count(repeatRows),
    firstFreshPass: count(transitionRows),
    reacquisitionPass: count(reacquisitions),
    historyPass: count(rows),
    passed: inRange && minActive >= gate.active && maxQuiet <= gate.quiet &&
      minNeedGap >= gate.pairedGap && minCueGap >= gate.pairedGap && rows.every(({ passed }) => passed),
  };
}

function reactionArm(overrides) {
  return () => {
    const react = createNeedReaction();
    return input => react({ ...input, ...overrides }).urgeToChange;
  };
}

const arms = {
  scaffold: reactionArm(),
  sensoryOnly: reactionArm({ fresh: true, need: 0.95 }),
  needOnly: reactionArm({ fresh: true, evidence: 0.90 }),
  withoutHold: reactionArm({ fresh: true }),
};

const runs = [];
for (const seed of seeds) {
  for (const [arm, createStep] of Object.entries(arms)) {
    const draw = fixtureDraw(seed);
    const matched = runMatched(draw, createStep);
    const rows = runHistory(draw, createStep());
    runs.push({ seed, arm, metrics: score(matched, rows), matched, rows });
  }
}

const summaries = runs.map(({ seed, arm, metrics }) => ({ seed, arm, ...metrics }));
console.log(JSON.stringify({ tickMs, gate, summaries }, null, 2));
if (process.argv[2]) {
  // One line per run keeps the detailed trace easy to stream and compare.
  const lines = [JSON.stringify({ tickMs, gate, bands }), ...runs.map(run => JSON.stringify(run))];
  writeFileSync(process.argv[2], lines.join('\n') + '\n', { flag: 'wx' });
}
if (!summaries.every(({ arm, passed }) => passed === (arm === 'scaffold'))) process.exitCode = 1;
