// E2b: an operation instead of waiting: take ONE skin reading soon after first contact and play it to the touch cells as if it were a
// whole trained press (20 quiet readings, then the same reading held for the rest). How good is the guess then?
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), FD = JSON.parse(fs.readFileSync(new URL('../web/feel.json', import.meta.url))), R = JSON.parse(fs.readFileSync(process.env.REF16 || new URL('../feel_ref/ref16.json', import.meta.url)));
const makeFeel = new Function(fs.readFileSync(new URL('../feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')(); const FL = makeFeel(mj, FD);
let s = 7; const rnd = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const zero = new Float64Array(FL.N * 16);
for (const HOLD of [10, 30, 70]) for (const lag of [1, 3, 8, 70]) { const a = [0, 0, 0, 0];
  for (const p of R.touches) { const pr = FL.press(p, rnd); let first = -1, snap = null;
    for (let t = 0; t < FL.NT; t++) { const sk = pr.skin(t); if (first < 0 && sk.some(v => v > 0)) first = t; if (first >= 0 && t - first + 1 === Math.min(lag, FL.NT - first)) { snap = sk; break; } }
    if (!snap) continue; const B = FL.touchNew(); for (let t = 0; t < 20; t++) FL.touchStep(B, zero); for (let t = 0; t < HOLD; t++) FL.touchStep(B, snap); const G = FL.touchRead(B, false);
    a[0]++; a[1] += G.side === p.side; a[2] += G.seg === p.seg; a[3] += Math.abs(G.seg - p.seg) <= 1; }
  console.log(`one reading taken ${lag} tick(s) after first contact, held ${HOLD} ticks in the replay: side ${(100 * a[1] / a[0]).toFixed(0)}%, segment ${(100 * a[2] / a[0]).toFixed(0)}%, within one ${(100 * a[3] / a[0]).toFixed(0)}% (${a[0]})`); }
