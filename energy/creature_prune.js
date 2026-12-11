// node energy/creature_prune.js <directory from creature_trials.py> [new-report.json]
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {measureSymbols} = require('./probe.js');
const {pruneUnits} = require('./prune.js');

const WIDTHS = [0.0625, 0.125];
const MODES = {
  flight: ['climb', 'turn'],
  'fixed-speed': ['mark'],
  'walk-to-mark': ['mark'],
  seeing: ['steer'],
};

function probeMetrics(row, baseline, width) {
  const {targets, ports} = row.probe ?? baseline.probe;
  const trials = targets.map(target => ({target}));
  const symbols = {};
  const task = {};
  for (const [name, arrows] of Object.entries(ports)) {
    const quantized = arrows.map(arrow => arrow.map((value, i) => {
      if (row.cuts.includes(name) || (i === 1 && row.cuts.includes(name + '-y'))) return 0;
      assert.ok(Number.isFinite(value), 'Port output is not finite');
      return Math.round(value / width);
    }));
    symbols[name] = quantized.map(arrow => arrow.join(','));
    task[name] = quantized.map(arrow => String(arrow[0]));
  }
  const joined = (readouts, names) => trials.map((_, i) => names.map(name => readouts[name][i]).join(':'));
  const joint = measureSymbols(trials, joined(symbols, Object.keys(symbols)));
  const taskReadout = measureSymbols(trials, joined(task, MODES[row.mode]));
  return {
    width,
    trials: targets.length,
    jointLeakedBits: joint.leakedBits,
    taskLostBits: taskReadout.lostBits,
    taskPortLoss: Object.fromEntries(MODES[row.mode]
      .map(name => [name, measureSymbols(trials, task[name]).lostBits])),
    portLeakage: Object.fromEntries(Object.entries(symbols)
      .map(([name, values]) => [name, measureSymbols(trials, values).leakedBits])),
  };
}

function responseMetrics(reference, probe, cuts, taskPorts) {
  const {targets, ports} = reference;
  assert.deepEqual(probe.targets, targets);
  const levels = [...new Set(targets.map(target => target[0]))];
  const stride = targets.length / levels.length;
  const trials = targets.map(target => ({target}));
  const maxAbs = values => Math.max(...values.map(Math.abs));
  // The target grid is evenly spaced, with the same nuisance order at each level.
  const curvature = values => values.slice(2 * stride)
    .map((value, i) => value - 2 * values[i + stride] + values[i]);
  return Object.fromEntries(taskPorts.map(name => {
    const before = ports[name].map(arrow => arrow[0]);
    const after = probe.ports[name].map(arrow => cuts.includes(name) ? 0 : arrow[0]);
    const beforeCurve = curvature(before);
    const afterCurve = curvature(after);
    const linearized = before.map((_, i) => {
      const sample = i % stride;
      const fraction = Math.floor(i / stride) / (levels.length - 1);
      return before[sample] * (1 - fraction) + before[before.length - stride + sample] * fraction;
    });
    const bits = (values, width) => measureSymbols(trials, values.map(value => String(Math.round(value / width))));
    return [name, {
      responseMaxDelta: maxAbs(after.map((value, i) => value - before[i])),
      originalCurvature: maxAbs(beforeCurve),
      remainingCurvature: maxAbs(afterCurve),
      curvatureMaxDelta: maxAbs(afterCurve.map((value, i) => value - beforeCurve[i])),
      linearizedControl: WIDTHS.map(width => ({
        width, originalLostBits: bits(before, width).lostBits,
        linearizedLostBits: bits(linearized, width).lostBits,
      })),
    }];
  }));
}

function rankMode(rows, responses, mode) {
  const id = cuts => [...cuts].sort().join(',');
  const baseline = new Map(rows.filter(row => row.cuts.length === 0)
    .map(row => [row.fold + ':' + row.seed, row]));
  assert.equal(baseline.size, 6, 'Expected three paired seeds in each fold');
  const units = [...new Set(rows.flatMap(row => row.cuts))].map(id => ({id, prunable: true}));
  const responseByCase = new Map(responses.map(row => [row.fold + ':' + row.seed + ':' + id(row.cuts), row.probe]));
  function evaluate(spec, fold) {
    const removed = units.filter(unit => !spec.units.includes(unit)).map(unit => unit.id);
    const measured = rows.filter(row => row.fold === fold && id(row.cuts) === id(removed)).map(row => {
      const base = baseline.get(fold + ':' + row.seed);
      const readouts = WIDTHS.map(width => probeMetrics(row, base, width));
      const prefix = fold + ':' + row.seed + ':';
      const reference = responseByCase.get(prefix);
      assert.equal(Boolean(reference), mode !== 'fixed-speed', 'Missing task-port response sweep');
      const observed = mode === 'seeing' ? responseByCase.get(prefix + id(row.cuts)) : reference;
      assert.equal(Boolean(observed), Boolean(reference), 'Missing candidate response sweep');
      const response = reference && responseMetrics(reference, observed, row.cuts, MODES[mode]);
      const taskMatches = readouts.every(result => {
        const reference = probeMetrics(base, base, result.width);
        return result.taskLostBits <= reference.taskLostBits && Object.entries(result.taskPortLoss)
          .every(([name, loss]) => loss <= reference.taskPortLoss[name]);
      }) && Object.values(response ?? {}).every(port => port.responseMaxDelta <= 1e-8);
      return {
        seed: row.seed, world: row.world, seconds: row.seconds, ticks: row.ticks,
        bodyMaxDelta: row.body_max_delta, behaviorMatches: row.behavior_matches, taskMatches,
        score: row.score, readouts, response: response ?? null,
      };
    });
    assert.equal(measured.length, 3, 'Expected one trial per seed for ' + id(removed));
    const avg = values => values.reduce((a, b) => a + b, 0) / values.length;
    return {
      removed,
      behaviorMatches: measured.filter(row => row.behaviorMatches).length,
      taskMatches: measured.filter(row => row.taskMatches).length,
      jointLeakedBits: avg(measured.map(row => row.readouts[0].jointLeakedBits)),
      secondaryLeakedBits: avg(measured.map(row => row.readouts[1].jointLeakedBits)),
      worlds: measured,
    };
  }
  const original = {units};
  const meetsTask = metrics => metrics.behaviorMatches === 3 && metrics.taskMatches === 3;
  const result = pruneUnits(original, spec => evaluate(spec, 'compile'), meetsTask);
  const validationBefore = evaluate(original, 'validation');
  const validationAfter = evaluate(result.circuit, 'validation');
  const validated = meetsTask(validationAfter)
    && validationAfter.jointLeakedBits <= validationBefore.jointLeakedBits
    && validationAfter.secondaryLeakedBits <= validationBefore.secondaryLeakedBits;
  return {
    mode, original, ...result,
    validated,
    approvedCuts: validated ? validationAfter.removed : [],
    validation: {
      before: validationBefore,
      after: validationAfter,
      singleCuts: units.map(unit => evaluate({units: units.filter(other => other !== unit)}, 'validation')),
    },
  };
}

const inputs = process.argv[2];
assert.ok(inputs, 'Pass the directory containing the three *-entropy-trials.json files');
const report = {widths: WIDTHS, creatures: {}};
for (const creature of ['fly', 'biped', 'bug']) {
  const data = JSON.parse(fs.readFileSync(path.join(inputs, creature + '-entropy-trials.json'), 'utf8'));
  const responses = JSON.parse(fs.readFileSync(path.join(inputs, creature + '-entropy-response.json'), 'utf8'));
  assert.equal(data.creature, creature);
  assert.equal(responses.creature, creature);
  assert.equal(data.probe_ticks, responses.probe_ticks);
  const modes = [...new Set(data.rows.map(row => row.mode))];
  report.creatures[creature] = {
    probeTicks: data.probe_ticks,
    modes: modes.map(mode => rankMode(data.rows.filter(row => row.mode === mode),
      responses.rows.filter(row => row.mode === mode), mode)),
  };
}
const json = JSON.stringify(report, null, 2) + '\n';
if (process.argv[3]) fs.writeFileSync(process.argv[3], json, {flag: 'wx'});
else process.stdout.write(json);
