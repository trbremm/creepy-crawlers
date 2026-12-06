// E2a: how soon after first contact do the touch cells know the segment and the side? (the trained press, read at every tick)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), FD = JSON.parse(fs.readFileSync(new URL('../web/feel.json', import.meta.url))), R = JSON.parse(fs.readFileSync(process.env.REF16 || new URL('../feel_ref/ref16.json', import.meta.url)));
const makeFeel = new Function(fs.readFileSync(new URL('../feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')(); const FL = makeFeel(mj, FD);
let s = 7; const rnd = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const LAGS = [1, 2, 3, 5, 8, 12, 20, 40], acc = LAGS.map(() => [0, 0, 0, 0]);
for (const p of R.touches) { const pr = FL.press(p, rnd), B = FL.touchNew(); let first = -1;
  for (let t = 0; t < FL.NT; t++) { const sk = pr.skin(t); FL.touchStep(B, sk); if (first < 0 && sk.some(v => v > 0)) first = t;
    if (first >= 0) { const i = LAGS.indexOf(t - first + 1); if (i >= 0) { const G = FL.touchRead(B, false); acc[i][0]++; acc[i][1] += G.side === p.side; acc[i][2] += G.seg === p.seg; acc[i][3] += Math.abs(G.seg - p.seg) <= 1; } } } }
console.log('ticks of contact (0.02 s each): side right / segment right / within one segment');
LAGS.forEach((l, i) => console.log(`${String(l).padStart(3)}: ${(100 * acc[i][1] / acc[i][0]).toFixed(0)}% / ${(100 * acc[i][2] / acc[i][0]).toFixed(0)}% / ${(100 * acc[i][3] / acc[i][0]).toFixed(0)}%  (${acc[i][0]} touches)`));
