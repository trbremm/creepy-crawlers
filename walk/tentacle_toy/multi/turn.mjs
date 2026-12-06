// E1: can one arm reach all round its hole? Water, root joint free, the learned reach cell unchanged; operations only.
//   node multi/turn.mjs <n segments> <variant> [seed]      (env SGN: which side the mirrored cell serves; -1 is right and is what core4.js uses; +1 is the wrong way round)
//   variants: base (root limited, cell as trained) | mirror (cell blended with its mirror by the side of the target)
//             anchor (free root whose muscle re-anchors: its rest angle creeps after the joint; the cell is told the angle from that rest)
//             both (anchor + mirror)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const n = +process.argv[2] || 8, VAR = process.argv[3] || 'base', SEED = +(process.argv[4] || 1), RATE = +(process.env.RATE || 2), GM = +(process.env.GM || 4), SGN = +(process.env.SGN || -1);
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url))), C = JSON.parse(fs.readFileSync(new URL('./cell.json', import.meta.url)));
const L = 1.6, sl = L / n, TICK = 10, NIN = 11, H = 12, NOUT = 4, FREE = VAR === 'anchor' || VAR === 'both' || VAR === 'anchor+reflect', MIR = VAR === 'mirror' || VAR === 'both', REF = VAR === 'reflect' || VAR === 'anchor+reflect';
let X = R.xml['musc24_' + n]; const t1 = X.indexOf('<body name="f0"'), t2 = X.indexOf('</worldbody>'); X = X.slice(0, t1) + X.slice(t2);
X = X.replace(/<geom name="ceiling"[^>]*\/>/, '').replace('<body name="base" pos="0 0 2.2">', '<body name="base" pos="0 0 1.3">').replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>').replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos');
if (FREE) X = X.replace('range="-1.2 1.2" limited="true"', 'limited="false"');
const m = mj.MjModel.from_xml_string(X), d = new mj.MjData(m), bid = [], qa = [], dv = [];
for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); const j = mj.mj_name2id(m, 3, 'j' + k); qa.push(m.jnt_qposadr[j]); dv.push(m.jnt_dofadr[j]); }
const kth = m.actuator_gainprm[0], kk = -m.actuator_gainprm[1];
function net(p, x, out, s) { const h = new Float64Array(H); for (let i = 0; i < H; i++) { let a = p[NIN * H + i]; for (let j = 0; j < NIN; j++) a += p[i * NIN + j] * x[j]; h[i] = Math.tanh(a); }
  if (s !== 1) { let dt = 0; for (let i = 0; i < H; i++) dt += h[i] * C.v[i]; for (let i = 0; i < H; i++) h[i] += (s - 1) * dt * C.v[i]; }
  const o0 = NIN * H + H; for (let o = 0; o < NOUT; o++) { let a = p[o0 + H * NOUT + o]; for (let i = 0; i < H; i++) a += p[o0 + o * H + i] * h[i]; out[o] = a; } }
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
const points = () => { const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), b = bid[n - 1]; P.push([d.xpos[3 * b] - d.xmat[9 * b + 2] * sl, d.xpos[3 * b + 8 - 6] - d.xmat[9 * b + 8] * sl]); return P; };
mj.mj_resetData(m, d); mj.mj_forward(m, d);
let refl = false, flips = 0, qref = 0, msgA = Array.from({ length: n }, () => [0, 0]), msgB = Array.from({ length: n }, () => [0, 0]), wNow = 0, turns = 0;
function tick(tgt) {
  const P = points(), tip = P[n], ex = tgt[0] - tip[0], ez = tgt[1] - tip[1], x = new Float64Array(NIN), out = new Float64Array(NOUT), nA = [], nB = [], clip = u => Math.max(-1.5, Math.min(1.5, u));
  if (FREE) { const q0 = d.qpos[qa[0]]; qref += RATE * 0.02 * (q0 - qref); m.actuator_gainprm[0] = kth + kk * qref; m.actuator_gainprm[10 * n] = kth - kk * qref; m.qpos_spring[qa[0]] = qref; }
  if (MIR) { const b0 = bid[0], ax = [-d.xmat[9 * b0 + 2], -d.xmat[9 * b0 + 8]], lat = [-ax[1], ax[0]], e0 = (tgt[0] - P[0][0]) * lat[0] + (tgt[1] - P[0][1]) * lat[1]; wNow = 0.5 - 0.5 * Math.tanh(GM * SGN * e0); } else wNow = 0;
  if (REF) { const b0 = bid[0], ax = [-d.xmat[9 * b0 + 2], -d.xmat[9 * b0 + 8]], lat = [-ax[1], ax[0]], e0 = SGN * ((tgt[0] - P[0][0]) * lat[0] + (tgt[1] - P[0][1]) * lat[1]); if (refl ? e0 > 0.1 : e0 < -0.1) { refl = !refl; flips++; } }
  for (let k = 0; k < n; k++) { const b2 = bid[k], ax = [-d.xmat[9 * b2 + 2], -d.xmat[9 * b2 + 8]], lat = [-ax[1], ax[0]], eAx = ex * ax[0] + ez * ax[1], eLat = ex * lat[0] + ez * lat[1];
    const q0 = d.qpos[qa[k]] - (k === 0 ? qref : 0), v0 = d.qvel[dv[k]], pa = k > 0 ? msgA[k - 1] : [0, 0], na = k < n - 1 ? msgA[k + 1] : [0, 0];
    x[0] = q0; x[1] = v0 * 0.2; x[2] = clip(eLat * 2); x[3] = clip(eAx * 2); x[4] = k / (n - 1); x[5] = pa[0]; x[6] = pa[1]; x[7] = na[0]; x[8] = na[1]; x[9] = 1; x[10] = 0;
    if (refl) { x[0] = -x[0]; x[1] = -x[1]; x[2] = -x[2]; }      // the reflected cell: the same numbers, seeing its angle, speed and sideways error mirrored, its two muscles swapped
    net(C.p, x, out, 1); let aR = 1 / (1 + Math.exp(-out[refl ? 1 : 0])), aL = 1 / (1 + Math.exp(-out[refl ? 0 : 1])); nA.push([Math.tanh(out[2]), Math.tanh(out[3])]);
    if (wNow > 0.001) { const pb = k > 0 ? msgB[k - 1] : [0, 0], nb = k < n - 1 ? msgB[k + 1] : [0, 0]; x[5] = pb[0]; x[6] = pb[1]; x[7] = nb[0]; x[8] = nb[1]; net(C.p, x, out, -1); nB.push([Math.tanh(out[2]), Math.tanh(out[3])]); aR = (1 - wNow) * aR + wNow / (1 + Math.exp(-out[0])); aL = (1 - wNow) * aL + wNow / (1 + Math.exp(-out[1])); } else nB.push([0, 0]);
    d.ctrl[k] = aR; d.ctrl[n + k] = aL; d.ctrl[2 * n + k] = 0; }
  msgA = nA; msgB = nB; for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
}
const T = []; for (const r of [0.7, 1.1]) for (let a = 0; a < 12; a++) T.push([r, a * 30]); for (let i = T.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [T[i], T[j]] = [T[j], T[i]]; }
const res = [];
const TT = []; let turned = 0, lastq = 0;
for (const [r, deg] of T) { const a = deg * Math.PI / 180, tgt = [r * Math.sin(a), 1.3 - r * Math.cos(a)]; let e = 0, tt = 5;   // 0 deg = straight down from the hole, 90 = to the right
  for (let t = 0; t < 250; t++) { tick(tgt); turned += Math.abs(d.qpos[qa[0]] - lastq); lastq = d.qpos[qa[0]]; { const tp = points()[n]; if (tt === 5 && Math.hypot(tp[0] - tgt[0], tp[1] - tgt[1]) < 0.3) tt = t * 0.02; } if (t >= 200) { const tip = points()[n]; e += Math.hypot(tip[0] - tgt[0], tip[1] - tgt[1]) / 50; } }
  res.push([r, deg, e]); TT.push(tt); }
const med = a => { const s = [...a].sort((p, q) => p - q); return s[s.length >> 1]; }, E = res.map(x => x[2]);
const by = d0 => res.filter(x => d0.includes(x[1])).map(x => x[2]);
console.log(`${n} segs ${VAR} seed ${SEED}: median ${(100 * med(E)).toFixed(0)} cm, within 15 cm ${E.filter(e => e < 0.15).length} of ${E.length} | down (300-60 deg) ${(100 * med(by([300, 330, 0, 30, 60]))).toFixed(0)} cm, sides (90, 270) ${(100 * med(by([90, 270]))).toFixed(0)} cm, up (120-240) ${(100 * med(by([120, 150, 180, 210, 240]))).toFixed(0)} cm | time to within 30 cm: mean ${(TT.reduce((a, b) => a + b, 0) / TT.length).toFixed(2)} s, never ${TT.filter(t => t === 5).length} | root travel ${(turned * 180 / Math.PI).toFixed(0)} deg, side switches ${flips} | root at ${(d.qpos[qa[0]] * 180 / Math.PI).toFixed(0)} deg, max joint ${(Math.max(...qa.slice(1).map(a => Math.abs(d.qpos[a])))).toFixed(2)}`);
if (process.env.DUMP) console.log(res.sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => `${x[0]}@${x[1]}:${(100 * x[2]).toFixed(0)}`).join(' '));
