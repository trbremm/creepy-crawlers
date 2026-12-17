// Replay the noise-free Python reference (volumes/arrow_reference.json) with the toy's JS volume.
import { readFileSync } from 'node:fs';
import { volume } from '../docs/volume/arrow.mjs';
const board = JSON.parse(readFileSync(new URL('../docs/volume/chorus-board.json', import.meta.url)));
const ref = JSON.parse(readFileSync(new URL('./arrow_reference.json', import.meta.url)));
let worst = 0;
for (const [name, want] of Object.entries(ref.arms)) {
  const [arm, slices] = name.split('-');
  const v = volume(board, +slices, arm, ref.gain);
  for (let t = 0; t < ref.ticks; t++) v.step(ref.bits[t], ref.loudness, () => 0);
  let err = 0;
  for (let i = 0; i < 50; i++) err = Math.max(err, Math.abs(v.x[i] - want.x[i]));
  worst = Math.max(worst, err);
  console.log(name.padEnd(10), 'max difference', err.toExponential(2));
}
if (worst > 1e-6) { console.error('arrow replay differs from Python'); process.exit(1); }
console.log('arrow replay matches Python on', Object.keys(ref.arms).length, 'arms');
