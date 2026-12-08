// Parity of the field-port grab (touch cells -> ring head -> field -> clean ring -> field bend cell) between Python
// (feel_ref/export_field.py) and this page's feel.js.
//   python feel_ref/export_field.py /tmp/fieldref ; node fieldparity.mjs /tmp/fieldref   (needs @mujoco/mujoco 4.1.0 reachable from here)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const dir = process.argv[2] || '/tmp/fieldref', mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(dir + '/field_ref16.json')), FW = JSON.parse(fs.readFileSync(dir + '/field_weights.json'));
const FD = JSON.parse(fs.readFileSync(new URL('./web/feel.json', import.meta.url))); FD.field = FW;
const FL = new Function(fs.readFileSync(new URL('./feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')()(mj, FD);
let worst = { field: 0, P: 0, obj: 0 }, same = 0;
for (const C of R.cases) {
  const B = FL.touchNew(); for (let t = 0; t < FL.NT; t++) FL.touchStep(B, Float64Array.from(C.skin[t].flat())); const m = FL.touchField(B).m;
  let dq = 0; for (let k = 0; k < FL.N; k++) for (let i = 0; i < 2; i++) dq = Math.max(dq, Math.abs(m[2 * k + i] - C.field[k][i])); worst.field = Math.max(worst.field, dq);
  const W = FL.world(C.p), G = { field: m, on: 0 }; let dP = 0, dO = 0;
  for (let t = 0; t < C.P.length; t++) { W.tick(G); const P = W.points(), o = W.obj(); for (let k = 0; k <= FL.N; k++) dP = Math.max(dP, Math.hypot(P[k][0] - C.P[t][k][0], P[k][1] - C.P[t][k][1])); dO = Math.max(dO, Math.hypot(o.x - C.obj[t][0], o.z - C.obj[t][1])); }
  const v = W.verdict(); same += v.held === C.held; worst.P = Math.max(worst.P, dP); worst.obj = Math.max(worst.obj, dO);
  console.log(`${FL.SHAPES[C.p.shape]} ${(C.p.size * 100).toFixed(0)} cm seg ${C.p.seg} side ${C.p.side}: field ${dq.toExponential(1)}, arm ${dP.toExponential(1)} m, object ${dO.toExponential(1)} m, held js ${v.held} py ${C.held}`); W.free();
}
console.log('worst', JSON.stringify(worst), 'held agrees', same, 'of', R.cases.length);
