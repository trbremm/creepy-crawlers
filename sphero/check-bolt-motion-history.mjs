import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {gunzipSync, gzipSync} from 'node:zlib';
import {captureMotionTape} from './check-bolt-fresh-motion-cues.mjs';
import {omit, reacquisition, replay, score} from './check-bolt-motion-gap.mjs';

const archive = new URL('./results/bolt-motion-gap-2026-12-12.json.gz', import.meta.url);
const {dt, windows, fixtures} = JSON.parse(gunzipSync(readFileSync(archive)));
const holdoutGaps = new Map([[31, 32], [56, 54], [70, 72]]);
const accelerationDelay = 3;
const tagged = {keepEstimatedAnchor: true};
const isHigh = row => row.known && row.cue.evidence >= 0.5;
const withoutTags = ({estimatedPositionStored, usedEstimatedAnchor, ...row}) => row;

function run({tape, variant, missing, archived, originalGap}) {
  const clean = replay(tape, true, tagged);
  const oneMissing = omit(tape, [missing]);
  const discardsAnchor = replay(oneMissing, true);
  const retainsAnchor = replay(oneMissing, true, tagged);
  const adjacent = replay(omit(tape, [missing, missing + 1]), true, tagged);
  const deliveryTick = missing + accelerationDelay;
  assert.deepEqual(clean.map(withoutTags), archived.traces.full);
  if (missing === originalGap) {
    assert.deepEqual(discardsAnchor, archived.traces.isolated);
    assert.deepEqual(adjacent.map(withoutTags), archived.traces.adjacent);
  }
  assert.deepEqual(retainsAnchor.slice(0, deliveryTick), clean.slice(0, deliveryTick));
  const inserts = retainsAnchor.filter(row => row.estimatedPositionStored);
  const reads = retainsAnchor.filter(row => row.usedEstimatedAnchor);
  const estimatedAligned = missing % 2 === 0;
  assert.equal(inserts.length, Number(estimatedAligned));
  assert.equal(reads.length, Number(estimatedAligned));
  for (const row of inserts) {
    assert.equal(row.alignedTick, missing);
    assert.deepEqual(row.cue, {evidence: retainsAnchor[row.tick - 1].cue.evidence, fresh: false});
  }
  for (const row of reads) {
    assert.equal(row.alignedTick, missing + 4);
    assert.ok(row.cue.fresh && row.measuredAcquisitions.includes(row.alignedTick));
  }
  assert.ok(retainsAnchor.every(row => !row.measuredAcquisitions.includes(missing)));
  assert.ok(retainsAnchor.every(row => !row.alignedIsEstimated || !row.cue.fresh));

  const unknown = adjacent.find(row => row.tick >= deliveryTick && !row.known);
  const adjacentUnknown = unknown !== undefined && (unknown.tick - deliveryTick) * dt <= 0.100;
  assert.ok(adjacent.every(row => !row.estimatedPositionStored && row.repairs.length === 0));
  assert.ok(adjacent.every(row => row.alignedTick < missing || !row.cue.fresh));
  assert.ok(adjacentUnknown);

  return {variant, scored: {
    clean: score(variant, clean),
    discardsAnchor: score(variant, discardsAnchor),
    retainsAnchor: score(variant, retainsAnchor),
  }, reacquired: reacquisition(retainsAnchor, missing), adjacentUnknown,
  addedFreeOrBriefHigh: ['free', 'brief'].includes(variant)
    ? windows.approach.filter(tick => isHigh(retainsAnchor[tick]) && !isHigh(clean[tick])).length : 0,
  anchorUsage: reads.map(row => ({consumerTick: row.tick, sampleTick: row.alignedTick,
    cleanEvidence: clean[row.tick].cue.evidence, repairedEvidence: row.cue.evidence,
    originalFresh: discardsAnchor[row.tick].cue.fresh})),
  traces: {clean, discardsAnchor, retainsAnchor, adjacent}};
}

function summarize(worlds) {
  const rows = worlds.flatMap(world => world.runs);
  const scores = Object.fromEntries(['clean', 'discardsAnchor', 'retainsAnchor'].map(arm => {
    const passed = variant => rows.filter(row => row.variant === variant && row.scored[arm].passed).length;
    return [arm, {
      joint: worlds.filter(world => world.runs.every(run => run.scored[arm].passed)).length,
      free: passed('free'), brief: passed('brief'), sustained: passed('sustained'), release: passed('recovery'),
    }];
  }));
  const passage = worlds.every(world =>
    world.runs.some(run => !run.scored.clean.passed) || world.runs.every(run => run.scored.retainsAnchor.passed));
  return {scores, gate: scores.retainsAnchor.joint >= 5 && scores.retainsAnchor.sustained === 6 && passage,
    reacquiredWithin240: rows.filter(row => row.reacquired?.afterAcquisitionMs <= 240).length,
    adjacentUnknown: rows.filter(row => row.adjacentUnknown).length,
    usedTaggedAnchor: rows.filter(row => row.anchorUsage.length !== 0).length,
    addedFreeOrBriefHigh: rows.reduce((count, row) => count + row.addedFreeOrBriefHigh, 0),
  };
}

const groups = Object.fromEntries(['diagnostic', 'shiftedPhases'].map(group => [group,
  fixtures.map(({floor, start, runs}) => {
    const missing = group === 'diagnostic' ? start.gap : holdoutGaps.get(start.gap);
    return {floor, start, missing, runs: runs.map(archived => {
      const {variant} = archived;
      const tape = captureMotionTape({start, floor, variant, peakPitch: start.pitch});
      return run({tape, variant, missing, archived, originalGap: start.gap});
    })};
  }),
]));
const summary = Object.fromEntries(Object.entries(groups).map(([group, worlds]) => [group, summarize(worlds)]));
console.log(JSON.stringify(summary, null, 2));
if (process.argv[2]) writeFileSync(process.argv[2], gzipSync(JSON.stringify({dt, windows, summary, groups})),
  {flag: 'wx'});
