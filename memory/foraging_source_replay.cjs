'use strict';

const assert = require('node:assert/strict');
const { writeFileSync } = require('node:fs');
const { admit, requestAt, replayCase, recoveryHypothesis, tally } = require('./foraging_place_replay.cjs');

const shortRecovery = 18;
const arms = ['none', 'timeless', 'annotated', 'sourceOracle'];

function admitWithSource(facts, secondsToArrival, ageAdmitted) {
  if (ageAdmitted) return true;
  if (!facts) return false;
  const harvests = facts.visits.filter(visit => visit.event === 'harvest');
  const last = harvests.at(-1);
  if (!last?.sourceSeen) return false;
  if (facts.visits.some(({ event, age }) =>
    event === 'empty' && last.age - age >= recoveryHypothesis)) return false;
  const wait = harvests.length >= 2 ? shortRecovery : recoveryHypothesis;
  return last.age + secondsToArrival >= wait;
}

const harvest = (offset, sourceSeen = true) => ({ offset, event: 'harvest', sourceSeen });
const empty = offset => ({ offset, event: 'empty' });

// Each schedule holds both the visit tape and a separate scoring tape. Offsets
// are seconds from request. Food is hidden at request in every case.
const schedules = [
  { cell: [2, -4], seconds: 163, secondsToArrival: 1, early: -13, fast: -19, single: -27, readyFast: -2 },
  { cell: [-5, -1], seconds: 311, secondsToArrival: 3, early: -15, fast: -16, single: -23, readyFast: 2 },
  { cell: [7, 3], seconds: 581, secondsToArrival: 4, early: -12, fast: -13, single: -28, readyFast: -1 },
];

function casesFor({ secondsToArrival, early, fast, single, readyFast }) {
  const repeated = [harvest(-63), harvest(-32)];
  const overdue = [harvest(-79), harvest(-44), empty(-11)];
  const ahead = secondsToArrival;
  return [
    { name: 'steady ripe', visits: repeated, ready: -5 },
    { name: 'steady early return', visits: [harvest(-52), harvest(early)], ready: ahead + 5 },
    { name: 'steady after early empty', visits: [harvest(-87), ...repeated, empty(-25)], ready: -3 },
    { name: 'slower replenishment', visits: [harvest(-72), harvest(-35)], ready: ahead + 2 },
    { name: 'faster replenishment', visits: [harvest(-58), harvest(fast)], ready: readyFast },
    { name: 'ripe only by arrival', visits: [harvest(-61), harvest(ahead - 25)], ready: ahead },
    { name: 'single source renewed', visits: [harvest(single)], ready: -1 },
    { name: 'single one-off item', visits: [harvest(single, false)], ready: null },
    { name: 'single source removed out of sight', visits: [harvest(single)], ready: -1, removed: -7 },
    { name: 'confirmed empty', visits: overdue, ready: null },
    { name: 'late recovery after overdue empty', visits: overdue, ready: 1 },
    { name: 'unfamiliar available', visits: [], ready: -9 },
    { name: 'unfamiliar empty', visits: [], ready: null },
  ];
}

function replay(schedule) {
  const request = requestAt(schedule);
  const { query } = request;
  const rows = casesFor(schedule).map(({ name, visits, ready, removed = null }) => {
    const { writes, facts } = replayCase(request, visits);
    const aged = facts && {
      ring: facts.ring,
      visits: facts.visits.map(({ event, age }) => ({ event, age })),
    };
    const returned = {
      none: null,
      timeless: facts && { ring: facts.ring },
      annotated: aged,
      sourceOracle: facts,
    };
    const arrival = query.secondsToArrival;
    const admitted = {};
    for (const arm of ['none', 'timeless', 'annotated']) {
      admitted[arm] = admit(arm, returned[arm], arrival);
    }
    admitted.sourceOracle = admitWithSource(returned.sourceOracle, arrival, admitted.annotated);

    const available = ready !== null && ready <= arrival && (removed === null || arrival < removed);
    return { name, writes, returned, admitted, scoring: { ready, removed }, available };
  });

  const byName = name => rows.find(row => row.name === name);
  const renewed = byName('single source renewed');
  const oneOff = byName('single one-off item');
  const removed = byName('single source removed out of sight');
  assert.deepEqual(renewed.writes, removed.writes);
  assert.deepEqual(renewed.returned, removed.returned);
  assert.deepEqual(renewed.admitted, removed.admitted);
  assert.equal(renewed.available, true);
  assert.equal(removed.available, false);
  for (const arm of ['none', 'timeless', 'annotated']) {
    assert.deepEqual(renewed.returned[arm], oneOff.returned[arm]);
    assert.equal(renewed.admitted[arm], oneOff.admitted[arm]);
  }
  assert.equal(renewed.returned.sourceOracle.visits.at(-1).sourceSeen, true);
  assert.equal(oneOff.returned.sourceOracle.visits.at(-1).sourceSeen, false);
  assert.equal(oneOff.admitted.sourceOracle, false);
  assert.ok(rows.every(row => !row.admitted.annotated || row.admitted.sourceOracle));

  const scores = Object.fromEntries(arms.map(arm => [arm, tally(rows, arm)]));
  const oracle = scores.sourceOracle;
  const visitedRecall = oracle.useful / (oracle.useful + oracle.missedVisited);
  const halvesFalseRevisits = 2 * oracle.falseRevisits <= scores.timeless.falseRevisits;
  const admitsRipeControl = byName('steady ripe').admitted.sourceOracle;
  const gate = { visitedRecall, halvesFalseRevisits, admitsRipeControl,
    pass: visitedRecall >= 0.75 && halvesFalseRevisits && admitsRipeControl };
  return { query, scores, gate, rows };
}

const runs = schedules.map(replay);
const summary = Object.fromEntries(arms.map(arm => [arm, tally(runs.flatMap(run => run.rows), arm)]));
const gates = runs.map(({ query, gate }) => ({ query, ...gate }));
console.log(JSON.stringify({ summary, gates }, null, 2));
if (process.argv[2]) {
  const result = { shortRecovery, recoveryHypothesis, summary, gates, runs };
  writeFileSync(process.argv[2], JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
}
