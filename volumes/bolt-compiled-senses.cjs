const assert = require('node:assert/strict');
const { readFileSync, writeFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { pathToFileURL } = require('node:url');
const { dt, fixtures, runSensorTrial } = require('../docs/bolt/sensors.js');
const { modules: { capacitor } } = require('./examples/capacitor.json');
const { modules: { memory } } = require('./examples/latch.json');

const limitMm = 100;
const requiredSamples = 3;
const seeds = [11, 23, 47];
const inputs = {
  encoder_x: 'scalar', encoder_y: 'scalar', inertial_x: 'scalar', inertial_y: 'scalar',
  fresh: 'flag', reset: 'flag',
};
const literal = value => ({ value });
const node = (op, ...inputs) => ({ op, inputs });

const disagreement = {
  inputs,
  parameters: { threshold_squared: limitMm ** 2 },
  nodes: {
    minus_x: node('half', '@inertial_x'),
    minus_y: node('half', '@inertial_y'),
    dx: node('add', '@encoder_x', 'minus_x.out'),
    dy: node('add', '@encoder_y', 'minus_y.out'),
    xx: node('mul', 'dx.out', 'dx.out'),
    yy: node('mul', 'dy.out', 'dy.out'),
    gap: node('add', 'xx.out', 'yy.out'),
    high: node('threshold', 'gap.out', literal({ param: 'threshold_squared' }), literal(1)),
    increment: node('select', '@fresh', 'high.out', literal(0)),
    minus_high: node('half', 'high.out'),
    low: node('add', literal(1), 'minus_high.out'),
    quiet: node('select', '@fresh', 'low.out', literal(0)),
    drain_value: node('select', '@reset', literal(1), 'quiet.out'),
    drain: node('nonzero', 'drain_value.out'),
    count: {
      use: 'capacitor',
      parameters: { capacity: requiredSamples, retain: 1, release_fraction: 1, initial_charge: 0 },
      inputs: { current: 'increment.out', drain: 'drain.out' },
    },
    enough: node('threshold', 'count.charge', literal(requiredSamples), literal(1)),
    set: node('nonzero', 'enough.out'),
    event: { use: 'memory', inputs: { set: 'set.out', reset: '@reset' } },
  },
  outputs: {
    gap_mm2: { type: 'scalar', source: 'gap.out' },
    evidence: { type: 'scalar', source: 'count.charge' },
    held: { type: 'flag', source: 'event.held' },
    active: { type: 'flag', source: 'set.out' },
  },
};

function makeCase(name, frames, checks) {
  const timeline = Object.fromEntries(Object.entries(inputs).map(([port, type]) => [
    port, { default: type === 'flag' ? false : 0, at: {} },
  ]));
  frames.forEach((frame, tick) => {
    for (const [port, value] of Object.entries(frame)) {
      if (value !== timeline[port].default) timeline[port].at[tick] = value;
    }
  });
  return { name, ticks: frames.length, inputs: timeline, checks };
}

function boundaryCase() {
  const fresh = encoder_x => ({ fresh: true, encoder_x });
  const high = fresh(100);
  const below = fresh(99);
  // The split-axis reading sits exactly on the same threshold.
  const diagonal = { ...fresh(60), encoder_y: 80 };
  const frames = [
    high, { encoder_x: 100 }, high, below, diagonal, high, high, below,
    { ...high, reset: true }, high, high, high,
  ];
  const evidence = [1, 1, 2, 0, 1, 2, 3, 0, 0, 1, 2, 3];
  const held = [false, false, false, false, false, false, true, true, false, false, false, true];
  const checks = frames.flatMap((_, tick) => [
    { tick, port: 'evidence', equals: evidence[tick] },
    { tick, port: 'held', equals: held[tick] },
  ]);
  return makeCase('boundaries', frames, checks);
}

function sensorCase(fixture, noisy, seed) {
  const { frames } = runSensorTrial({ fixture, noisy, seed });
  let latestTick = -1;
  const observations = frames.map(({ aligned }) => {
    if (!aligned) return {};
    const fresh = aligned.tick > latestTick;
    if (fresh) latestTick = aligned.tick;
    const [encoder_x, encoder_y, inertial_x, inertial_y] = [...aligned.encoder, ...aligned.inertial]
      .map(metres => Math.round(metres * 1000));
    return { fresh, encoder_x, encoder_y, inertial_x, inertial_y };
  });
  const name = `${fixture}_${noisy ? 'noisy' : 'clean'}_${seed}`;
  const checks = fixture === 'slick'
    ? [{ tick: frames.length - 1, port: 'held', equals: true }]
    : frames.map((_, tick) => ({ tick, port: 'held', equals: false }));
  return makeCase(name, observations, checks);
}

function descriptor() {
  const cases = [boundaryCase()];
  for (const fixture of Object.keys(fixtures)) {
    for (const noisy of [false, true]) {
      for (const seed of seeds) cases.push(sensorCase(fixture, noisy, seed));
    }
  }
  return { version: 1, entry: 'disagreement', modules: { disagreement, capacitor, memory }, cases };
}

function liveDescriptor() {
  const traction = {
    inputs,
    nodes: {
      motion: {
        use: 'disagreement',
        parameters: { threshold_squared: 200 ** 2 },
        inputs: Object.fromEntries(Object.keys(inputs).map(port => [port, '@' + port])),
      },
      gain: node('select', 'motion.active', literal('7/20'), literal(1)),
    },
    outputs: {
      evidence: { type: 'scalar', source: 'motion.evidence' },
      held: { type: 'flag', source: 'motion.held' },
      gain: { type: 'scalar', source: 'gain.out' },
    },
  };
  const fresh = encoder_x => ({ fresh: true, encoder_x });
  const high = fresh(200);
  const frames = [high, high, { encoder_x: 200 }, high, {}, fresh(199),
    high, high, high, { reset: true }];
  const gain = [1, 1, 1, '7/20', '7/20', 1, 1, 1, '7/20', 1];
  const held = [false, false, false, true, true, true, true, true, true, false];
  const checks = frames.flatMap((_, tick) => [
    { tick, port: 'gain', equals: gain[tick] },
    { tick, port: 'held', equals: held[tick] },
  ]);
  return {
    version: 1, entry: 'traction', modules: { traction, disagreement, capacitor, memory },
    cases: [makeCase('live_socket', frames, checks)],
  };
}

async function verify(full, pruned, emitted) {
  const { prepare, run, verify: verifyPython } = await import('./engine.mjs');
  verifyPython(full);
  verifyPython(pruned);
  assert.equal(full.runs.length, pruned.runs.length);
  const { runners } = emitted;
  assert.equal(runners.length, pruned.runs.length);
  const cases = pruned.runs.map((trial, index) => {
    const reference = full.runs[index];
    assert.equal(trial.name, reference.name);
    assert.deepEqual(trial.trace, reference.trace, trial.name);
    const prepared = prepare(trial.program, trial.timeline);
    const observed = run(prepared);
    assert.deepEqual(runners[index](prepared.timeline), observed, trial.name);
    const ports = Object.keys(trial.program.outputs);
    const firstHeld = observed.findIndex(row => row[ports.indexOf('held')]);
    return {
      name: trial.name,
      ticks: observed.length,
      firstHeldTick: firstHeld < 0 ? null : firstHeld,
      firstHeldMs: firstHeld < 0 ? null : Math.round(firstHeld * dt * 1000),
      peakGapMm: Math.round(Math.sqrt(Math.max(...observed.map(row => row[ports.indexOf('gap_mm2')])))),
    };
  });
  return {
    fullOps: full.runs[0].program.steps.length,
    prunedOps: pruned.runs[0].program.steps.length,
    ticks: cases.reduce((total, trial) => total + trial.ticks, 0),
    cases,
  };
}

const read = path => JSON.parse(readFileSync(path, 'utf8'));

async function main([command, ...args]) {
  if ((command === 'build' || command === 'build-live') && args.length === 1) {
    const graph = command === 'build-live' ? liveDescriptor() : descriptor();
    writeFileSync(args[0], JSON.stringify(graph, null, 2) + '\n');
    return;
  }
  if (command === 'verify' && args.length === 3) {
    const [full, pruned, emitted] = args;
    console.log(JSON.stringify(await verify(read(full), read(pruned),
      await import(pathToFileURL(resolve(emitted)).href)), null, 2));
    return;
  }
  throw new Error('Usage: node volumes/bolt-compiled-senses.cjs {build|build-live} DESCRIPTOR.json\n' +
    '   or: node volumes/bolt-compiled-senses.cjs verify FULL.json PRUNED.json EMITTED.mjs');
}

module.exports = { descriptor, liveDescriptor, verify };

if (require.main === module) {
  main(process.argv.slice(2)).catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
