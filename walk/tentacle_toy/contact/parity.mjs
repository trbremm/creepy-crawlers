// node contact/parity.mjs : the browser code against walk/tentcontact.py on the same episodes
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), rd = f => JSON.parse(fs.readFileSync(new URL(f, import.meta.url)));
const CELLS = rd('./cells.json'), { makeContact } = await import('./contact.js').then(m => m.default || m), CT = makeContact(mj, CELLS);
for (const [name, file] of [['push', './ref_push.json'], ['wrap', './ref_wrap.json'], ['grab', './ref_grab.json'], ['deliver', './ref_deliver.json']]) {
  const R = rd(file); let worst = 0, kdiff = 0, kn = 0;
  for (const e of R.eps) {
    const W = CT.world(16, e.p, { halo: R.halo, tugx: R.tugx, aim: !!R.aim }), C = CT.cell(name, 16), nt = Math.round(R.t_end / 0.02); let j = 0;
    for (let t = 0; t < nt; t++) {
      const a = C.act(W), k = W.step(a.aR, a.aL, a.suck);
      if (t % 5 === 0) { const P = W.points(), o = W.obj(); worst = Math.max(worst, Math.hypot(P[16][0] - e.tip[j][0], P[16][1] - e.tip[j][1]), Math.hypot(o.x - e.obj[j][0], o.z - e.obj[j][1])); kdiff += k !== e.k[j] ? 1 : 0; kn++; j++; }
    }
    W.free();
  }
  console.log(`${name}: ${R.eps.length} episodes of ${R.t_end} s, largest difference in tip or object position ${(worst * 1000).toFixed(3)} mm; touch count differs at ${kdiff} of ${kn} samples`);
}
