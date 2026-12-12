'use strict';

const assert = require('node:assert/strict');
const { writeFileSync } = require('node:fs');
const vbug = require('../walk/web/vbug.js');
const seebug = require('../walk/web/seebug.js');
const libbug = require('../walk/web/libbug.js');

vbug.load(require('../walk/web/vbug_parts.json'));
seebug.load(require('../walk/web/seebug_parts.json'));
libbug.load(require('../walk/web/libbug_parts.json'));

const recoveryHypothesis = 25; // Seconds. Fixed before the replay.
const arms = ['none', 'timeless', 'annotated'];

class PlaceRecall {
  #map = new libbug.MemMap();
  #recent = new Map();
  #tick = 0;

  advanceTo(seconds) {
    const tick = seconds * 50;
    assert.ok(tick >= this.#tick);
    // MemMap stops changing after the 3-tick write and 60 quiet ticks.
    for (let i = 0; i < Math.min(tick - this.#tick, 63); i++) this.#map.step();
    this.#tick = tick;
  }

  observe({ position, seconds, event, sourceSeen }) {
    this.advanceTo(seconds);
    const key = this.#map.key(...position);
    const observation = { event, seconds };
    if (sourceSeen !== undefined) observation.sourceSeen = sourceSeen;
    const recent = [...(this.#recent.get(key) ?? []), observation].slice(-3);
    this.#recent.set(key, recent);
    this.#map.write(...position, event === 'harvest' ? 1 : -1);
  }

  read(position) {
    const bit = this.#map.at(...position);
    if (!bit) return null;
    const recent = this.#recent.get(this.#map.key(...position));
    return {
      ring: bit.x,
      visits: recent.map(({ seconds, ...observation }) => ({ ...observation, age: this.#tick / 50 - seconds })),
    };
  }
}

// Request and admission are outside the factual port. A true result denotes a
// candidate cue, with no movement or test-world labels available to this rule.
function admit(arm, recalled, secondsToArrival) {
  if (!recalled) return false;
  if (arm === 'timeless') return recalled.ring >= 0.3;
  const [last, previous] = recalled.visits.filter(visit => visit.event === 'harvest').reverse();
  if (!previous || previous.age - last.age < recoveryHypothesis) return false;
  if (last.age + secondsToArrival < recoveryHypothesis) return false;
  return !recalled.visits.some(({ event, age }) =>
    event === 'empty' && last.age - age >= recoveryHypothesis);
}

const harvest = offset => ({ offset, event: 'harvest' });
const empty = offset => ({ offset, event: 'empty' });
const repeated = [harvest(-56), harvest(-28)];
const single = [harvest(-29)];
const overdue = [harvest(-65), harvest(-37), empty(-8)];
// Ready and removed are scorer-only offsets relative to the request. Null
// denotes no recurring bed there. Food is hidden at request time in every case.
const cases = [
  { name: 'steady ripe', visits: repeated, ready: -3 },
  { name: 'steady early return', visits: [harvest(-41), harvest(-13)], ready: 12 },
  { name: 'steady after early empty', visits: [harvest(-84), ...repeated, empty(-20)], ready: -3 },
  { name: 'slower replenishment', visits: [harvest(-71), harvest(-31)], ready: 6 },
  { name: 'faster replenishment', visits: [harvest(-55), harvest(-17)], ready: -1 },
  { name: 'ripe only by arrival', visits: [harvest(-53), harvest(-24)], ready: 1 },
  { name: 'single harvest renewed', visits: single, ready: -4 },
  { name: 'single harvest moved away', visits: single, ready: null },
  { name: 'silently depleted', visits: repeated, ready: -3, removed: -4 },
  { name: 'confirmed empty', visits: overdue, ready: null },
  { name: 'late recovery after overdue empty', visits: overdue, ready: 1 },
  { name: 'unfamiliar available', visits: [], ready: -10 },
  { name: 'unfamiliar empty', visits: [], ready: null },
];
const placements = [
  { cell: [0, 0], seconds: 100 },
  { cell: [-3, 5], seconds: 229 },
  { cell: [6, -2], seconds: 487 },
];

function requestAt({ cell, seconds, secondsToArrival = 2 }) {
  const position = cell.map(index => 4 * index + 2);
  return { position, query: { position: [position[0] + 1, position[1]], seconds, secondsToArrival } };
}

function replayCase({ position, query }, visits) {
  const memory = new PlaceRecall();
  // A positive adjacent address should never supply evidence to this query.
  memory.observe({ position: [position[0] + 4, position[1]], seconds: query.seconds - 90, event: 'harvest' });
  const writes = visits.map(({ offset, ...observation }) => ({ position, seconds: query.seconds + offset, ...observation }));
  for (const write of writes) memory.observe(write);
  memory.advanceTo(query.seconds);
  const facts = memory.read(query.position);

  assert.deepEqual(memory.read(query.position), facts, 'resampling is read-only');
  if (visits.length) {
    assert.equal(facts.ring >= 0.3, visits.at(-1).event === 'harvest');
    assert.deepEqual(facts.visits, visits.slice(-3).map(({ offset, ...observation }) => ({
      ...observation, age: -offset,
    })));
  } else {
    assert.equal(facts, null, 'the query is for an unwritten address');
  }
  return { writes, facts };
}

function replay(placement) {
  const request = requestAt(placement);
  const { query } = request;
  const rows = cases.map(({ name, visits, ready, removed = null }) => {
    const { writes, facts } = replayCase(request, visits);
    const returned = { none: null, timeless: facts && { ring: facts.ring }, annotated: facts };
    const admitted = Object.fromEntries(arms.map(arm => [arm, admit(arm, returned[arm], query.secondsToArrival)]));
    // The future label is computed only after all arms have answered.
    const available = ready !== null && ready <= query.secondsToArrival &&
      (removed === null || query.secondsToArrival < removed);

    return { name, writes, returned, admitted, available };
  });

  const byName = name => rows.find(row => row.name === name);
  const ripe = byName('steady ripe');
  const early = byName('steady early return');
  assert.equal(ripe.admitted.timeless, early.admitted.timeless);
  assert.notEqual(ripe.admitted.annotated, early.admitted.annotated);
  for (const [yes, no] of [
    ['steady ripe', 'silently depleted'],
    ['single harvest renewed', 'single harvest moved away'],
    ['late recovery after overdue empty', 'confirmed empty'],
  ]) {
    assert.deepEqual(byName(yes).returned, byName(no).returned);
    assert.deepEqual(byName(yes).admitted, byName(no).admitted);
    assert.equal(byName(yes).available, true);
    assert.equal(byName(no).available, false);
  }
  return { query, rows };
}

function tally(rows, arm) {
  return {
    useful: rows.filter(row => row.available && row.admitted[arm]).length,
    falseRevisits: rows.filter(row => !row.available && row.admitted[arm]).length,
    missed: rows.filter(row => row.available && !row.admitted[arm]).length,
    missedVisited: rows.filter(row => row.writes.length && row.available && !row.admitted[arm]).length,
    missedUnfamiliar: rows.filter(row => !row.writes.length && row.available && !row.admitted[arm]).length,
  };
}

function main() {
  const runs = placements.map(replay);
  const summary = Object.fromEntries(arms.map(arm => [arm, tally(runs.flatMap(run => run.rows), arm)]));
  const liveGate = runs.map(({ query, rows }) => {
    const timely = tally(rows, 'annotated');
    const timeless = tally(rows, 'timeless');
    const visitedRecall = timely.useful / (timely.useful + timely.missedVisited);
    const halvesFalseRevisits = 2 * timely.falseRevisits <= timeless.falseRevisits;
    const admitsRipeControl = rows.find(row => row.name === 'steady ripe').admitted.annotated;
    return {
      position: query.position, visitedRecall, halvesFalseRevisits, admitsRipeControl,
      pass: halvesFalseRevisits && admitsRipeControl && visitedRecall >= 0.75,
    };
  });

  console.log(JSON.stringify({ summary, liveGate }, null, 2));
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify({ summary, liveGate, runs }, null, 2) + '\n', { flag: 'wx' });
}

if (require.main === module) main();
module.exports = { admit, requestAt, replayCase, recoveryHypothesis, tally };
