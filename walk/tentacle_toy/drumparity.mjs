// Parity of the drum touch skin (walk/tentskin_drum.py) between Python (feel_ref/export_drum.py) and this page's feel.js, then the grab
// it drives: the field bend cell on the skin's field, 300 board touches, held compared touch by touch with tskindrum_boards.json n16_b1.
//   python feel_ref/export_drum.py /tmp/drumref --merge ; node drumparity.mjs /tmp/drumref [NGRAB]   (needs @mujoco/mujoco 4.1.0 reachable from here)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const dir = process.argv[2] || '/tmp/drumref', NG = +(process.argv[3] || 300), mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(dir + '/drum_ref16.json'));
const FD = JSON.parse(fs.readFileSync(new URL('./web/feel.json', import.meta.url)));
const FL = new Function(fs.readFileSync(new URL('./feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')()(mj, FD);
const D = FD.drum, L = D.L, BASEZ = FL.BASEZ;
const radius = z => D.R0 + (D.R1 - D.R0) * Math.min(1, Math.max(0, z / L));
function x0Of(p, zt) {     // tentskin.episode: object centre |x| at first contact with the skin (continuous radius, 801 samples)
  let lo = 0, hi = 1; for (let it = 0; it < 40; it++) { const mid = (lo + hi) / 2; let mn = Infinity;
    for (let i = 0; i <= 800; i++) { const z = L * i / 800, r = radius(z) + D.HS; mn = Math.min(mn, FL.sdf(p.shape, p.size, p.rot, p.side * mid, zt, p.side * r, z)); }
    if (mn > 0) hi = mid; else lo = mid; } return p.side * hi; }
const hang = Array.from({ length: FL.N + 1 }, (_, k) => [0, BASEZ - k * FL.SL]);
const fields = {};
for (const [Sk, ref] of Object.entries(R.spacings)) {
  const S = +Sk, { nc, s } = FL.drumCells(S), Kt = FL.drumKernel(nc, s); let ek = 0; for (let j = 0; j < nc; j++) ek = Math.max(ek, Math.abs(Kt[10 * nc + j] - ref.kernel_row10[j]));
  let ec = 0, es = 0, eg = 0, sameSeg = 0, n = 0; fields[Sk] = [];
  R.touches.forEach((p, i) => {
    const f = FL.drumField(Float64Array.from(ref.skin[i].flat()), S, 1); fields[Sk].push(f.seg);
    for (let c = 0; c < nc; c++) ec = Math.max(ec, Math.abs(f.cells[c] - ref.cells[i][c]));
    for (let k = 0; k < FL.N; k++) es = Math.max(es, Math.abs(f.seg[2 * k] - ref.seg[i][k][0]));
    // the same skin from this page's own geometry (straight hanging arm, object at the end of its press; Python adds 0.2 mm noise to pressed points)
    const zt = (p.seg + p.along) * FL.SL, xx = x0Of(p, zt) - p.side * ref.depth[i], sk = FL.drumSkinOf(hang, (x, z) => FL.sdf(p.shape, p.size, p.rot, xx, zt, x, BASEZ - z), S);
    if (sk) { const g = FL.drumField(sk, S, 1); let e = 0; for (let k = 0; k < FL.N; k++) e = Math.max(e, Math.abs(g.seg[2 * k] - f.seg[2 * k])); eg = Math.max(eg, e);
      const am = v => { let b = 0; for (let k = 1; k < FL.N; k++) if (Math.abs(v[2 * k]) > Math.abs(v[2 * b])) b = k; return b; }; sameSeg += am(g.seg) === am(f.seg); n++; }
  });
  console.log(`spacing ${S * 100} cm (${nc} skin cells): kernel (closed form vs eigh) ${ek.toExponential(1)}; field per skin cell ${ec.toExponential(1)}, per segment ${es.toExponential(1)} (300 touches, Python's skin readings)`);
  console.log(`   skin read by this page's geometry: segment field within ${eg.toFixed(3)} of Python's (noise), same peak segment ${sameSeg} of ${n}`);
}
let same = 0, held = 0, py = 0; const t0 = Date.now();
for (let i = 0; i < NG; i++) { const W = FL.world(R.touches[i]), G = { field: fields['0.025'][i], on: 0 }; while (!W.tick(G)); const v = W.verdict(); W.free();
  held += v.held; py += R.held_b1[i]; same += (v.held ? 1 : 0) === R.held_b1[i]; }
console.log(`grab, field bend cell 1 on skin 1 at 2.5 cm, ${NG} touches: held JS ${(100 * held / NG).toFixed(1)}%, Python ${(100 * py / NG).toFixed(1)}%, same verdict ${same} of ${NG} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
