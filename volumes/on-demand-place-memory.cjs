'use strict';

const assert = require('node:assert/strict');
const { writeFileSync } = require('node:fs');
const { PlaceRegister, visitPlace, layouts } = require('../docs/bolt/place-memory.js');

const modes = ['none', 'recent', 'swap', 'all'];
const seeds = [11, 29, 47];

function worlds(layout, seed) {
  let state = seed;
  function error() {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return (state / 2 ** 32 - 0.5) * 0.004;
  }
  const sequence = [];
  function add(phase, lane, floor) {
    sequence.push({ phase, lane, floor, visit: sequence.length + 1, measurementError: error() });
  }
  for (let lap = 0; lap < 4; lap++) {
    for (let lane = 0; lane < 4; lane++) add('experience', lane, layout[lane]);
  }
  for (let lane = 0; lane < 4; lane++) add('revisit', lane, layout[lane]);
  add('unknown', 4, layout[4]);
  add('unknown', 5, layout[5]);
  const changed = layout[0] === 'slick' ? 'nominal' : 'slick';
  for (let lap = 0; lap < 5; lap++) add('changed', 0, changed);
  return sequence;
}

function bench() {
  return layouts.flatMap((layout, i) => {
    const sequence = worlds(layout, seeds[i]);
    const runs = modes.map(mode => {
      const memory = new PlaceRegister();
      return { mode, rows: sequence.map(input => ({
        phase: input.phase, ...visitPlace(memory, { ...input, mode }),
      })) };
    });
    const reference = runs[0].rows;
    for (const { mode, rows } of runs) {
      rows.forEach((row, j) => {
        assert.deepEqual(row.path, reference[j].path, 'Memory cannot change the probe stroke');
        assert.deepEqual(row.sensed, reference[j].sensed, 'Memory cannot change sensed motion');
        assert.equal(row.revised.senseOnly, reference[j].revised.senseOnly);
        assert.deepEqual(row.after, reference[j].after, 'Reads cannot change the facts written');
        if (row.phase === 'unknown') assert.equal(row.found, null);
        if (mode === 'none') assert.equal(row.asked, null);
        if (row.asked === row.place) assert.equal(row.found?.count ?? 0, row.after.count - 1);
      });
    }
    return [{ seed: seeds[i], layout, runs }];
  });
}

function summarize(worlds) {
  return modes.map(mode => {
    const rows = worlds.flatMap(world => world.runs.find(run => run.mode === mode).rows);
    const score = group => ({
      n: group.length,
      meanErrorMm: 1000 * group.reduce((sum, row) => sum + row.error, 0) / group.length,
      revisedErrorsMm: Object.fromEntries(['senseOnly', 'equal', 'weak'].map(arm => [
        arm, 1000 * group.reduce((sum, row) => sum + Math.abs(row.revised[arm] - row.actual), 0) / group.length,
      ])),
      reads: group.filter(row => row.asked !== null).length,
      known: group.filter(row => row.found).length,
    });
    return {
      mode, revisit: score(rows.filter(row => row.phase === 'revisit')),
      unknown: score(rows.filter(row => row.phase === 'unknown')),
      changed: Array.from({ length: 5 }, (_, i) =>
        score(rows.filter(row => row.phase === 'changed' && row.visit === 23 + i))),
    };
  });
}

if (require.main === module) {
  const rows = bench();
  console.log(JSON.stringify(summarize(rows), null, 2));
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows) + '\n', { flag: 'wx' });
}

module.exports = { bench, summarize };
