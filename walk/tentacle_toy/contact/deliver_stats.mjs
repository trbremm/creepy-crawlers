// node contact/deliver_stats.mjs : school 2 in the browser code against Python, as outcomes over the 100 test objects (single episodes drift apart after about 2 s: tiny rounding differences grow)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), rd = f => JSON.parse(fs.readFileSync(new URL(f, import.meta.url)));
const CELLS = rd('./cells.json'), { makeContact } = await import('./contact.js').then(m => m.default || m), CT = makeContact(mj, CELLS), R = rd('./ref_deliver_stats.json');
const J = { end: 0, rel: 0, ok: 0, w30: 0 }, P = { end: 0, rel: 0, ok: 0, w30: 0 }, N = R.objs.length; let same = 0;
R.objs.forEach((p, i) => { const W = CT.world(16, p, { halo: 0.10, tugx: 0, aim: true }), C = CT.cell('deliver', 16); let on = [];
  for (let t = 0; t < 300; t++) { const a = C.act(W), k = W.step(a.aR, a.aL, a.suck); on.push(k > 0 ? 1 : 0); }
  const o = W.obj(), de = Math.hypot(o.x - W.tgt[0], o.z - W.tgt[1]), rel = 1 - on.slice(-25).reduce((a, b) => a + b, 0) / 25; W.free();
  J.end += de; J.rel += rel; J.ok += de < 0.15 && rel > 0.9 ? 1 : 0; J.w30 += de < 0.3 ? 1 : 0; P.end += R.d_end[i]; P.rel += R.released[i]; P.ok += R.d_end[i] < 0.15 && R.released[i] > 0.9 ? 1 : 0; P.w30 += R.d_end[i] < 0.3 ? 1 : 0;
  same += (de < 0.15 && rel > 0.9) === (R.d_end[i] < 0.15 && R.released[i] > 0.9) ? 1 : 0; });
const f = (X) => `end ${(100 * X.end / N).toFixed(1)} cm from the target, let go ${(100 * X.rel / N).toFixed(0)}%, within 15 cm and let go ${X.ok} of ${N}, within 30 cm ${X.w30} of ${N}`;
console.log('browser: ' + f(J)); console.log('python:  ' + f(P)); console.log(`same verdict (within 15 cm and let go, or not) on ${same} of ${N} objects`);
