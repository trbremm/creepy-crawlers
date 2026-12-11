/** Reproduce the archived trajectories while recording the native touch port. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { trial } from './grip_probe.mjs';

const source = new URL('../../results/tentacle_another_way_live_20261211T212722839Z.json', import.meta.url);
const archive = JSON.parse(readFileSync(source, 'utf8'));
const captures = archive.map(row => {
  const capture = { trigger: row.trigger, samples: [] };
  const actual = trial(row.segment, row.degrees, 'learned', row.farther, capture);
  for (const key of ['contactTicks', 'longest', 'last', 'tick', 'delivered', 'slipped', 'timedOut']) {
    assert.equal(actual[key], row[key], JSON.stringify([row.segment, row.degrees, row.partSeed, row.active, key]));
  }
  for (const sample of row.trace) {
    const replay = capture.samples[sample.tick];
    assert.equal(replay.contact, sample.contact);
    assert(Math.abs(replay.distance - sample.distance) < 1e-10);
  }
  assert(capture.samples.every(sample => Number.isFinite(sample.touch) && sample.touch >= 0));
  return { ...row, samples: capture.samples };
});
console.log(JSON.stringify(captures));
