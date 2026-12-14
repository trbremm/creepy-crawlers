// Enumerate frozen readers without consulting teachers or fitting weights.
'use strict';
const {features} = require('./hive_ca/grow.cjs');
const {predict} = require('./hive_ca/read.cjs');
const {hatch} = require('./hive_tm/hatch.cjs');
const tables = {};
for (const {rule, seed, brain} of require('./hive_ca/brains.json')) {
  tables[rule + '_' + seed] = features(brain.g).map(row => [predict(brain.weights, row)]);
}
for (const brain of require('./hive_tm/brains.json').brains) {
  for (const program of ['counter', 'alternate']) {
    const read = hatch({g: brain.g, weights: program === 'counter' ? brain.weights : brain.alternate});
    tables[program + '_' + brain.seed] = Array.from({length: 9}, (_, i) => read(Math.floor(i/3), i%3));
  }
}
process.stdout.write(JSON.stringify(tables));
