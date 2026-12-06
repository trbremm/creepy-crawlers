import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('/tmp/tf/run/ref16.json')), Wt = JSON.parse(fs.readFileSync('/tmp/tf/run/feel_weights.json'));
const makeFeel = new Function(fs.readFileSync('./feel.js', 'utf8') + '\nreturn makeFeel;')();
const FL = makeFeel(mj, { xml: R.xml, bend: Wt.bend, touch: Wt.touch });
let worst = { skin: 0, w: 0, img: 0, P: 0, obj: 0 }, heldSame = 0;
for (const C of R.cases) {
  const p = C.p, pr = FL.press(p, null);
  // skin: the JS press (no noise, light press unknown: compare only the last frame, where the press depth is the full depth)
  const sk = pr.skin(FL.NT - 1), ref = C.skin[FL.NT - 1].flat(); let ds = 0; for (let i = 0; i < sk.length; i++) ds = Math.max(ds, Math.abs(sk[i] - ref[i])); worst.skin = Math.max(worst.skin, ds);
  // brain on the Python skin
  const B = FL.touchNew(); for (let t = 0; t < FL.NT; t++) FL.touchStep(B, Float64Array.from(C.skin[t].flat())); const G = FL.touchRead(B);
  for (let k = 0; k < FL.N; k++) for (let i = 0; i < 3; i++) worst.w = Math.max(worst.w, Math.abs(G.w[k][i] - C.w[k][i]));
  const im = C.img.flat(); for (let i = 0; i < 576; i++) worst.img = Math.max(worst.img, Math.abs(G.img[i] - im[i]));
  if (G.seg !== C.guess.seg || G.side !== C.guess.side) console.log('guess differs', G.seg, G.side, C.guess);
  // the grab with the bend cell fed by that guess
  const W = FL.world(p); let dP = 0, dO = 0;
  for (let t = 0; t < C.P.length; t++) { W.tick(G); const P = W.points(), o = W.obj(); for (let k = 0; k <= FL.N; k++) dP = Math.max(dP, Math.hypot(P[k][0] - C.P[t][k][0], P[k][1] - C.P[t][k][1])); dO = Math.max(dO, Math.hypot(o.x - C.obj[t][0], o.z - C.obj[t][1])); }
  const v = W.verdict(); heldSame += v.held === C.held; worst.P = Math.max(worst.P, dP); worst.obj = Math.max(worst.obj, dO);
  console.log(`touch ${FL.SHAPES[p.shape]} ${(p.size * 100).toFixed(0)} cm seg ${p.seg} side ${p.side}: skin ${ds.toExponential(1)}, arm ${dP.toExponential(1)} m, object ${dO.toExponential(1)} m, held js ${v.held} py ${C.held} (drop ${v.drop.toFixed(3)} / ${C.drop_end.toFixed(3)})`); W.free();
}
console.log('worst', JSON.stringify(worst), 'held agrees', heldSame, 'of', R.cases.length);
