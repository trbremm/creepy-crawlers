// node energy/prune_demo.js [new-report.json]
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const {Adder} = require('../docs/fly/adder.js');
const {arrowSymbol, loadExport, sumTrials, measureArrows, measureSymbols} = require('./probe.js');
const {pruneUnits} = require('./prune.js');

const TICKS = 32;
const WIDTH = 0.0625;
const MAX_COMPONENT_ERROR = 0.09;
const circuit = {
  units: [
    {id: 'duplicate-adder', kind: 'adder', seed: 1, density: 1, port: 'mean', prunable: true},
    {id: 'main-adder', kind: 'adder', seed: 1, density: 1, port: 'mean', prunable: true},
    {id: 'sum-split-path', kind: 'split', gain: 0.3, port: 'bias', prunable: true},
    {id: 'monitor-split-path', kind: 'split', gain: 1, port: 'monitor', prunable: true},
  ],
};

function runCircuit(spec, trials, shelf) {
  return trials.map(({a, b}) => {
    const values = {mean: [0, 0], bias: [0, 0], monitor: [0, 0]};
    let meanCount = 0;
    for (const unit of spec.units) {
      let output;
      if (unit.kind === 'adder') {
        const adder = new Adder(shelf.seeds[unit.seed].adder[unit.density], shelf.consts.ALPHA);
        for (let tick = 0; tick < TICKS; tick++) adder.step(a, b);
        output = adder.out;
      } else {
        output = a.map((value, i) => unit.gain * (value - b[i]) / 2);
      }
      for (let i = 0; i < 2; i++) values[unit.port][i] += output[i];
      if (unit.port === 'mean') meanCount++;
    }
    return {
      sum: values.mean.map((value, i) => value / Math.max(1, meanCount) + values.bias[i]),
      monitor: values.monitor,
    };
  });
}

function audit(spec, trials, shelf) {
  const outputs = runCircuit(spec, trials, shelf);
  const sums = outputs.map(({sum}) => sum);
  const sum = measureArrows(trials, sums, WIDTH);
  const monitorSymbols = outputs.map(({monitor}) => arrowSymbol(monitor, WIDTH));
  const monitor = measureSymbols(trials, monitorSymbols);
  const joint = measureSymbols(trials, sums.map((sum, i) => arrowSymbol(sum, WIDTH) + ':' + monitorSymbols[i]));
  const errors = sums.map((value, i) =>
    Math.max(...value.map((component, axis) => Math.abs(component - trials[i].target[axis]))));
  return {
    jointLeakedBits: joint.leakedBits,
    sumLeakedBits: sum.leakedBits,
    monitorLeakedBits: monitor.leakedBits,
    sumLostBits: sum.lostBits,
    sumRmse: sum.rmse,
    maxComponentError: Math.max(...errors),
    violations: errors.filter(error => error > MAX_COMPONENT_ERROR).length,
  };
}

const meetsTask = metrics => metrics.violations === 0 && metrics.sumLostBits === 0;

function demo() {
  const shelf = loadExport('fly_parts.js', 'FLY_PARTS');
  const compilation = {sums: [-0.25, 0, 0.25], splits: [-0.1875, 0, 0.1875]};
  const validation = {sums: [-0.1875, 0, 0.1875], splits: [-0.15625, 0, 0.15625]};
  const trials = sumTrials(compilation.sums, compilation.splits);
  const heldOut = sumTrials(validation.sums, validation.splits);
  const pruned = pruneUnits(circuit, spec => audit(spec, trials, shelf), meetsTask);
  const verified = {
    before: audit(circuit, heldOut, shelf),
    after: audit(pruned.circuit, heldOut, shelf),
  };

  assert.ok(pruned.before.sumLeakedBits > 0 && pruned.before.monitorLeakedBits > 0);
  assert.equal(pruned.after.jointLeakedBits, 0);
  assert.equal(pruned.circuit.units.length, 1);
  assert.equal(pruned.circuit.units[0].kind, 'adder');
  assert.equal(pruned.rounds.at(-1).candidates[0].reason, 'task contract');
  assert.ok(meetsTask(verified.before) && meetsTask(verified.after), 'Held-out sum contract failed');
  assert.ok(verified.after.jointLeakedBits < verified.before.jointLeakedBits, 'Held-out leakage did not fall');
  return {
    design: {compilation, validation, trialsPerGrid: trials.length, ticks: TICKS, width: WIDTH, maxComponentError: MAX_COMPONENT_ERROR},
    originalCircuit: circuit,
    ...pruned,
    validation: verified,
  };
}

const report = JSON.stringify(demo(), null, 2) + '\n';
if (process.argv[2]) fs.writeFileSync(process.argv[2], report, {flag: 'wx'});
else process.stdout.write(report);
