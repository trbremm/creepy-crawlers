// Run with Node from the repo root: node energy/leakage.js [new-report.json]
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const {Adder} = require('../docs/fly/adder.js');
const {sumTrials, measureArrows, loadExport} = require('./probe.js');

const TICKS = [2, 8, 32];
const WIDTHS = [0.25, 0.125, 0.0625];
const TRIALS = sumTrials([-0.25, 0, 0.25], [-0.1875, 0, 0.1875]);

function audit() {
  const shelf = loadExport('fly_parts.js', 'FLY_PARTS');
  const field = loadExport('fly_field.js', 'FLY_FIELD');
  const {ALPHA: alpha} = shelf.consts;
  const controls = {
    exact: ({target}) => target,
    lossy: ({target}) => [0, target[1]],
    leaky: ({target, split}) => target.map((value, i) => value + 0.3 * split[i]),
  };
  const controlRows = Object.entries(controls).flatMap(([model, read]) =>
    WIDTHS.map(width => ({model, width, ...measureArrows(TRIALS, TRIALS.map(read), width)})));
  for (const row of controlRows) {
    const lost = row.model === 'lossy' ? Math.log2(3) : 0;
    const leaked = row.model === 'leaky' && row.width === 0.0625 ? Math.log2(9) : 0;
    assert.ok(Math.abs(row.lostBits - lost) < 1e-7, 'Control has unexpected sum loss');
    assert.ok(Math.abs(row.leakedBits - leaked) < 1e-7, 'Control has unexpected split leakage');
  }
  const rows = [];
  for (const [model, seeds] of Object.entries({shelf: shelf.seeds, field: field.seeds})) {
    for (const [seed, spec] of Object.entries(seeds)) {
      for (const [density, part] of Object.entries(model === 'shelf' ? spec.adder : spec)) {
        const byTick = TICKS.map(() => []);
        for (const {a, b} of TRIALS) {
          const adder = new Adder(part, alpha);
          let tick = 0;
          for (const [index, finalTick] of TICKS.entries()) {
            while (tick < finalTick) {
              adder.step(a, b);
              tick++;
            }
            byTick[index].push(adder.out);
          }
        }
        for (const [index, tick] of TICKS.entries()) {
          for (const width of WIDTHS) {
            rows.push({
              model, seed: Number(seed), density: Number(density), tick, width,
              ...measureArrows(TRIALS, byTick[index], width),
            });
          }
        }
      }
    }
  }
  return {
    design: {
      sums: [...new Set(TRIALS.map(trial => trial.target))],
      splits: [...new Set(TRIALS.map(trial => trial.split))],
      trialsPerPart: TRIALS.length, ticks: TICKS, widths: WIDTHS,
    },
    controls: controlRows,
    rows,
  };
}

const report = JSON.stringify(audit(), null, 2) + '\n';
if (process.argv[2]) fs.writeFileSync(process.argv[2], report, {flag: 'wx'});
else process.stdout.write(report);
