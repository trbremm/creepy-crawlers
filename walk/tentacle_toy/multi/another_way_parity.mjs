import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {makeReaction} from './another_way_live.mjs';
const root = new URL('../../../decide/results/', import.meta.url);
const parts = JSON.parse(readFileSync(new URL('another_way_live_parts_20261211.json', root)));
const reference = JSON.parse(readFileSync(new URL('another_way_parity_20261211.json', root)));
let maxError = 0;
for (const seed of [1, 2]) {
  const r = makeReaction(parts[seed]);
  for (let t = 0; t < 60; t++) {
    const distance = 1 - .007 * Math.min(t, 12) + .002 * Math.max(t - 24, 0);
    const actual = r.step(distance, .01, t >= 35 && t < 40 ? 0 : 1).urge;
    maxError = Math.max(maxError, Math.abs(actual - reference[seed][t]));
  }
}
assert(maxError < 1e-5, `Python/JS mismatch ${maxError}`);
console.log(`120 samples, maximum difference ${maxError}`);
