// Feel, then grab on the tentacle page with the drum touch skin (2026-12-08): the game's own steps, run headless on the 300 board touches
// of tskindrum_boards.json (16 segments), and compared touch by touch with Python. makeFeel is taken from the page itself.
//   python feel_ref/export_drum.py /tmp/drumref ; python feel_ref/drum_depths.py /tmp/drumref ; node feeldrum.mjs /tmp/drumref COND [NT]
//   COND: d2.5_fnow | d2.5_flate | d1.25_fnow | ... (drum skin, cm, at once / 0.4 s late) | old_fnow | old_flate (the old touch school + field port)
// The drum skin is read as the game reads it: its pressure points on the hanging arm with the object where the press ends (no noise).
// The old touch school gets the game's whole 1.8 s press (with its noise, seeded), as the page does.
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const dir = process.argv[2] || '/tmp/drumref', cond = process.argv[3] || 'd2.5_fnow', NG = +(process.argv[4] || 300);
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(dir + '/drum_ref16.json')), DEP = JSON.parse(fs.readFileSync(dir + '/drum_depths16.json'));   // the press depths Python drew at each spacing
const page = fs.readFileSync(new URL('../../docs/tentacle/index.html', import.meta.url), 'utf8'), a = page.indexOf('function makeFeel('), b = page.indexOf('\nvar KINDS_H');
const FD = JSON.parse(fs.readFileSync(new URL('../../docs/tentacle/feel.json', import.meta.url))), FL = new Function(page.slice(a, b) + '\nreturn makeFeel;')()(mj, FD);
const RES = new URL('../results/feel/', import.meta.url), late = cond.endsWith('flate'), on = late ? 20 : 0;
let s = 4242; const rnd = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hang = Array.from({ length: FL.N + 1 }, (_, k) => [0, FL.BASEZ - k * FL.SL]);
let py = null; if (cond[0] === 'd') { const S = +cond.slice(1, cond.indexOf('_')) / 100, key = `drum1_S${S}${late ? '_late' : ''}`, f = late ? 'tskindrum_boards16late.json' : 'tskindrum_boards.json';
  try { py = JSON.parse(fs.readFileSync(new URL(f, RES)))['n16_b1'][key]._h; } catch (e) { py = null; } }
let held = 0, same = 0, pyh = 0, side = 0, near = 0; const h = [], t0 = Date.now();
for (let i = 0; i < NG; i++) {
  const p = { ...R.touches[i], depth: DEP[cond[0] === 'd' ? String(+cond.slice(1, cond.indexOf('_')) / 100) : '0.025'][i] }, pr = FL.press(p, cond[0] === 'o' ? rnd : undefined); let G = null;
  if (cond[0] === 'd') { const S = +cond.slice(1, cond.indexOf('_')) / 100, xx = pr.xAt(FL.NT - 1), sk = FL.drumSkinOf(hang, (x, z) => FL.sdf(p.shape, p.size, p.rot, xx, pr.zc, x, FL.BASEZ - z), S);
    if (sk) { const f = FL.drumField(sk, S, 1); let k0 = 0; for (let k = 1; k < FL.N; k++) if (Math.abs(f.seg[2 * k]) > Math.abs(f.seg[2 * k0])) k0 = k; G = { field: f.seg, on }; side += (f.seg[2 * k0] > 0 ? 1 : -1) === p.side; near += Math.abs(k0 - p.seg) <= 1; } }
  else { const B = FL.touchNew(); for (let t = 0; t < FL.NT; t++) FL.touchStep(B, pr.skin(t)); const rd = FL.touchRead(B, false); G = { field: FL.touchField(B).m, on }; side += rd.side === p.side; near += Math.abs(rd.seg - p.seg) <= 1; }
  const W = FL.world(p); while (!W.tick(G)); const v = W.verdict(); W.free(); h.push(v.held ? 1 : 0); held += v.held ? 1 : 0;
  if (py) { pyh += py[i]; same += (v.held ? 1 : 0) === py[i]; }
}
const out = { cond, n: NG, held: held / NG, side: side / NG, near: near / NG, python_held: py ? pyh / NG : null, same_verdict: py ? same : null, _h: h };
console.log(`${cond}: held ${(100 * held / NG).toFixed(1)}% of ${NG}` + (py ? `, Python ${(100 * pyh / NG).toFixed(1)}%, same verdict ${same} of ${NG}` : '') + `; side right ${(100 * side / NG).toFixed(0)}%, segment within one ${(100 * near / NG).toFixed(0)}% (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
fs.mkdirSync('/tmp/feeldrum', { recursive: true }); fs.writeFileSync(`/tmp/feeldrum/${cond}.json`, JSON.stringify(out));
