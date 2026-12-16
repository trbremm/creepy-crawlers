// Replay the noise-free Python reference (volumes/chorus_reference.json) with the toy's JS volume.
import { readFileSync } from 'node:fs';
import { volume, LOUD, QUIET, SWITCH } from '../docs/volume/chorus.mjs';
const board = JSON.parse(readFileSync(new URL('../docs/volume/chorus-board.json', import.meta.url)));
const ref = JSON.parse(readFileSync(new URL('./chorus_reference.json', import.meta.url)));
let worst = 0;
for (const [arm, want] of Object.entries(ref.arms)) {
  const rate = board.homeo_rates[arm] || 0;
  const v = volume(board, arm, ref.gain, ref.spread, rate, ref.y0);
  v.hist = ref.bits.slice(0, 8);
  let err = 0;
  for (let t = 0; t < ref.ticks; t++) {
    const loud = Math.floor(t / SWITCH) % 2 ? LOUD : QUIET;
    v.step(ref.bits[t + 8], loud, () => 0, () => 0);
    err = Math.max(err, Math.abs(v.lyap - want.lyap[t]));
  }
  for (let i = 0; i < 50; i++) err = Math.max(err, Math.abs(v.x[i] - want.x[i]));
  worst = Math.max(worst, err);
  console.log(arm.padEnd(12), 'max difference', err.toExponential(2));
}
if (worst > 1e-6) { console.error('chorus replay differs from Python'); process.exit(1); }
console.log('chorus replay matches Python on', Object.keys(ref.arms).length, 'arms');
