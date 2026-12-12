/** Check Python-to-JavaScript parity and export the learned reflex demo. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { makeLocalReflex, makeSchooledReflex, simulateLocalReflex } from '../docs/memory/local-reflex.mjs';

const paths = process.argv.slice(2);
assert.equal(paths.length, 5, 'Give the three joint results, schooled result and acceptance result');
const [joint11, joint29, joint47, schooled, acceptance] =
  paths.map(path => JSON.parse(readFileSync(path, 'utf8')));

function traceActions(rows, key) {
  return rows.flatMap((row, tick) => row[key] ? [[tick, row[key]]] : []);
}

function verify(step, fixture, expected, options) {
  const rows = simulateLocalReflex(step, fixture, options);
  assert.deepEqual(traceActions(rows, 'action'), expected.attempts);
  assert.deepEqual(traceActions(rows, 'realized'), expected.realized);
  if (expected.charge) {
    for (let tick = 0; tick < rows.length; tick++) {
      assert(Math.abs(rows[tick].charge - expected.charge[tick]) < 1e-12);
    }
  }
}

for (const model of schooled.models) {
  for (const fixture of schooled.fixtures) {
    verify(makeSchooledReflex(model.part), fixture, fixture);
  }
}
for (const model of acceptance.models) {
  for (const fixture of model.rows) {
    verify(makeSchooledReflex(model.part), fixture, fixture);
    verify(makeSchooledReflex(model.part), fixture,
      {attempts: fixture.exact_attempts, realized: fixture.exact_realized}, {acceptance: false});
  }
}

const kinds = ['clear', 'blocked', 'two', 'compact', 'spaced', 'silence'];
const joints = [joint11, joint29, joint47];
let jointVerified = 0;
for (const model of joints) {
  for (const kind of kinds) {
    const row = model.rows.find(fixture => fixture.kind === kind && fixture.delay === 9 && fixture.sign === 1);
    verify(makeLocalReflex(model.weights), row, row);
    jointVerified++;
  }
}

const chosen = acceptance.models[0];
const fixtures = kinds.map(kind => {
  const row = chosen.rows.find(fixture =>
    fixture.kind === kind && fixture.delay === 9 && fixture.sign === 1 && fixture.strength === 3.5);
  const {charge, ...fixture} = row;
  return fixture;
});
const output = new URL('../docs/memory/local-reflex-data.json', import.meta.url);
writeFileSync(output, JSON.stringify({
  fixtures,
  joint: joints.map(({seed, weights, by_fixture}) => ({seed, weights, summary: by_fixture})),
  schooled: schooled.models.map(({seed, part}) => ({seed, part})),
  accepted: acceptance.models.map(({seed, part, summary}) => ({seed, part, summary})),
}) + '\n');
console.log(`${schooled.models.length * schooled.fixtures.length + 2 * acceptance.models.length * chosen.rows.length} schooled loops and ${jointVerified} joint examples matched Python`);
