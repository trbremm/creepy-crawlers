import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { compare, sortingPhase } from '../docs/volume/comparison.mjs';

const data = JSON.parse(readFileSync(process.argv[2], 'utf8'));
let pairs = 0, maxError = 0;
for (const part of data.models) {
  const outputs = data.pairs.filter(row =>
    row.shelf_seed === part.seed && row.density === 1 && row.cloud === 101 && row.fixture !== 'noise');
  for (const row of outputs) {
    for (const [i, [a, b]] of data.fixtures[row.fixture].entries()) {
      const actual = compare(part, a, b, {
        layout: row.layout, banded: row.mode === 'band', late: row.fixture === 'late_tie', settle: data.settle,
      });
      const error = Math.abs(actual.score - row.score[i]);
      assert(error < 2e-6);
      assert.equal(actual.order, row.output[i]);
      maxError = Math.max(maxError, error);
      pairs++;
    }
  }
}
let chains = 0;
for (const part of data.models) {
  const cache = new Map();
  const greater = (a, b) => {
    const id = `${a},${b}`;
    if (!cache.has(id)) cache.set(id, compare(part, a, b).greater);
    return cache.get(id);
  };
  for (const row of data.chains.filter(r => r.shelf_seed === part.seed && r.density === 1 && r.cloud === 101)) {
    let items = row.values.map((key, id) => ({key, id}));
    for (let phase = 0; phase < items.length; phase++) items = sortingPhase(items, phase, greater);
    assert.deepEqual(items.map(item => item.id), row.output_ids);
    chains++;
  }
}
writeFileSync(new URL('../docs/volume/comparison-data.json', import.meta.url),
              JSON.stringify({models: data.models, settle: data.settle}) + '\n');
console.log(`${pairs} paired and split predictions, ${chains} stable chains; maximum score error ${maxError}`);
