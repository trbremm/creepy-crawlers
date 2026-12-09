// Stretch school (2026-12-09, owner: the arm 'making a little hand instead of using the tip' at full reach): mirror/school.mjs with
// NSEG (default 16) segments, half the practice targets far (1.2-1.55 m), the check = curl then far stretch, started from the shelf cell
// (INIT=multi/cell.json), smaller ES steps (SIG, LR). Exams left only (the game mirrors right targets). Original header:
// Mirror school (owner, 2026-12-05: "adding a mirrored version of the volumes to try to transpose the curl skill to stretch skill").
// 2-D tentacle, redesigned muscles, 8 segments, no hand-written brain: a learned shared cell drives the muscle pairs.
//   single : one cell per segment sees [own angle, own speed, error in the segment's frame, place along the arm, messages from both neighbours]
//            and drives BOTH muscles of its joint (free to be lopsided).
//   twin   : push-pull. Each muscle has its own unit; the R unit sees the inputs as they are, the L unit sees them mirrored
//            (angle, speed and sideways error negated) and both run the SAME rule. Each chain of units passes its own messages.
// Practice: reach targets on the LEFT only, 0.55–1.15 m from the base (curling). Exams (30 targets each, after a practised curl first):
//   left 0.8 m (practised), right 0.8 m (mirror), far 1.45 / 1.55 m both sides (stretch out of a curl), near 0.35 m both sides.
// Usage: node mirror/school.mjs <single|twin> <seed> [generations]
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const ARM = process.argv[2], SEED = +process.argv[3], GENS = +(process.argv[4] || 500), n = +(process.env.NSEG || 16), L = 1.6, TICK = 10, H = 12;
const FLOOR = !!+process.env.FLOOR, WATER = !!+process.env.WATER, BASEZ = FLOOR ? 0.4 : 2.2, UP = FLOOR ? -1 : 1;   // FLOOR: the arm stands on the floor, pointing up (owner: 'the mirrored at the bottom in water')
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url)));
let XML = R.xml['musc24_' + n];
XML = XML.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.3" size="10 10 0.1" contype="7" conaffinity="7"/>');
if (FLOOR) XML = XML.replace('<body name="base" pos="0 0 2.2">', '<body name="base" pos="0 0 0.4" euler="0 3.14159265 0">');
if (WATER) { XML = XML.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>'); XML = XML.replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos'); }
const m = mj.MjModel.from_xml_string(XML), d = new mj.MjData(m);
const bid = [], qa = [], dv = []; for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); const j = mj.mj_name2id(m, 3, 'j' + k); qa.push(m.jnt_qposadr[j]); dv.push(m.jnt_dofadr[j]); }
const sl = L / n, NIN = 11, NMSG = 2, NOUT = ARM === 'twin' ? 1 + NMSG : 2 + NMSG;
const NP = NIN * H + H + H * NOUT + NOUT;
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
const BLEND = { w: null }, DIAL = { v: null, s: 1 }, TAP = { on: false, G: null };   // DIAL: scale the hidden activity along v by s (owner: mirror along eigenvectors, scale by eigenvalues)
function net(p, x, out) {   // tanh hidden, raw outputs
  const h = new Float64Array(H);
  for (let i = 0; i < H; i++) { let s = p[NIN * H + i]; for (let j = 0; j < NIN; j++) s += p[i * NIN + j] * x[j]; h[i] = Math.tanh(s); }
  if (DIAL.v) { let dt = 0; for (let i = 0; i < H; i++) dt += h[i] * DIAL.v[i]; for (let i = 0; i < H; i++) h[i] += (DIAL.s - 1) * dt * DIAL.v[i]; }
  if (TAP.on) TAP.hook(p, h);
  const o0 = NIN * H + H; for (let o = 0; o < NOUT; o++) { let s = p[o0 + H * NOUT + o]; for (let i = 0; i < H; i++) s += p[o0 + o * H + i] * h[i]; out[o] = s; }
}
const sig = v => 1 / (1 + Math.exp(-v));
function tipAndFrames() {
  const P = [], ax = [];
  for (let k = 0; k < n; k++) { const b = bid[k]; P.push([d.xpos[3 * b], d.xpos[3 * b + 2]]); ax.push([-d.xmat[9 * b + 2], -d.xmat[9 * b + 8]]); }   // segment axis points down the arm
  const lb = bid[n - 1]; P.push([P[n - 1][0] + ax[n - 1][0] * sl, P[n - 1][1] + ax[n - 1][1] * sl]); return { P, ax };
}
// one rollout: a list of [target, seconds, scoreFrom]; returns mean tip error over the scored windows
function rollout(p, plan, start = null) {
  mj.mj_resetData(m, d); if (start) for (let k = 0; k < n; k++) d.qpos[qa[k]] = start[k]; mj.mj_forward(m, d);
  const msgA = Array.from({ length: n }, () => [0, 0]), msgB = Array.from({ length: n }, () => [0, 0]), out = new Float64Array(NOUT), x = new Float64Array(NIN);
  let err = 0, cnt = 0;
  for (const [tgt, secs, scoreFrom] of plan) {
    const ticks = Math.round(secs / (TICK * 0.002));
    for (let t = 0; t < ticks; t++) {
      const { P, ax } = tipAndFrames(), tip = P[n], e = [tgt[0] - tip[0], tgt[1] - tip[1]];
      const nA = msgA.map(v => v.slice()), nB = msgB.map(v => v.slice());
      for (let k = 0; k < n; k++) {
        const a = ax[k], lat = [-a[1], a[0]], eAx = e[0] * a[0] + e[1] * a[1], eLat = e[0] * lat[0] + e[1] * lat[1], q = d.qpos[qa[k]], qd = d.qvel[dv[k]];
        const prevA = k > 0 ? msgA[k - 1] : [0, 0], nextA = k < n - 1 ? msgA[k + 1] : [0, 0];
        x[0] = q; x[1] = qd * 0.2; x[2] = Math.max(-1.5, Math.min(1.5, eLat * 2)); x[3] = Math.max(-1.5, Math.min(1.5, eAx * 2)); x[4] = k / (n - 1);
        x[5] = prevA[0]; x[6] = prevA[1]; x[7] = nextA[0]; x[8] = nextA[1]; x[9] = 1; x[10] = 0;
        if (ARM === 'single' && BLEND.w !== null) {   // mirror AND combine (owner): the original (s = 1) and the eigen-mirrored copy (s = -1) run side by side, outputs blended by w
          DIAL.s = 1; net(p, x, out); const aR1 = sig(out[0]), aL1 = sig(out[1]); nA[k] = [Math.tanh(out[2]), Math.tanh(out[3])];
          const prevB = k > 0 ? msgB[k - 1] : [0, 0], nextB = k < n - 1 ? msgB[k + 1] : [0, 0]; x[5] = prevB[0]; x[6] = prevB[1]; x[7] = nextB[0]; x[8] = nextB[1];
          DIAL.s = -1; net(p, x, out); nB[k] = [Math.tanh(out[2]), Math.tanh(out[3])];
          d.ctrl[k] = (1 - BLEND.w) * aR1 + BLEND.w * sig(out[0]); d.ctrl[n + k] = (1 - BLEND.w) * aL1 + BLEND.w * sig(out[1]);
        } else if (ARM === 'single') {
          net(p, x, out); d.ctrl[k] = sig(out[0]); d.ctrl[n + k] = sig(out[1]); nA[k] = [Math.tanh(out[2]), Math.tanh(out[3])];
        } else {
          net(p, x, out); d.ctrl[k] = sig(out[0]); nA[k] = [Math.tanh(out[1]), Math.tanh(out[2])];   // R unit: the world as it is
          const prevB = k > 0 ? msgB[k - 1] : [0, 0], nextB = k < n - 1 ? msgB[k + 1] : [0, 0];
          x[0] = -q; x[1] = -qd * 0.2; x[2] = -x[2]; x[5] = prevB[0]; x[6] = prevB[1]; x[7] = nextB[0]; x[8] = nextB[1];   // L unit: the mirrored world, same rule
          net(p, x, out); d.ctrl[n + k] = sig(out[0]); nB[k] = [Math.tanh(out[1]), Math.tanh(out[2])];
        }
        d.ctrl[2 * n + k] = 0;   // suckers off
      }
      for (let k = 0; k < n; k++) { msgA[k] = nA[k]; msgB[k] = nB[k]; }
      for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
      if (REC) REC.push({ P: tipAndFrames().P.map(q => [+q[0].toFixed(4), +q[1].toFixed(4)]), tgt, a: Array.from({ length: n }, (_, k) => [+d.ctrl[k].toFixed(3), +d.ctrl[n + k].toFixed(3)]) });
      if (t * TICK * 0.002 >= scoreFrom) { const tp = tipAndFrames().P[n]; err += Math.hypot(tp[0] - tgt[0], tp[1] - tgt[1]); cnt++; }
    }
  }
  const out2 = { err: err / Math.max(1, cnt), q: Array.from({ length: n }, (_, k) => d.qpos[qa[k]]) };
  return out2;
}
let REC = null;
const polar = (r, th) => [Math.sin(th) * r, BASEZ - UP * Math.cos(th) * r];   // th < 0 = left; on the floor the angle is measured from straight up
const curlP = r => polar(0.55 + r() * 0.6, -(0.1 + r() * 1.3));
// stretch school: half the practice targets far (1.2-1.55 m from the base, left, 0.05-1.4 rad from straight down), half the old curl range
const farP = r => polar(1.2 + r() * 0.35, -(0.05 + r() * 1.35));
const practise = r => (r() < 0.5 ? farP(r) : curlP(r));
// ---------- tools (MODE=demo | eigen | dial) on the best cell so far ----------
const MODE = process.env.MODE;
if (MODE) {
  const st = JSON.parse(fs.readFileSync(new URL(`./stretch_state_${ARM}_${SEED}.json`, import.meta.url).pathname)), best = Float64Array.from(st.best);
  const DEMO = [[polar(0.7, -0.6), 2.0, 99], [polar(0.5, -1.1), 2.0, 99], [polar(1.45, 0.3), 3.0, 99]];   // two curls on the left, then a far stretch to the right
  const sig2 = v => { const q = 1 / (1 + Math.exp(-v)); return q * (1 - q); };
  if (MODE === 'demo') { REC = []; if (process.env.V) { DIAL.v = JSON.parse(fs.readFileSync(process.env.V)).v; DIAL.s = +(process.env.S ?? 1); } if (process.env.W) BLEND.w = +process.env.W; rollout(best, DEMO);
    fs.writeFileSync(process.env.OUT, JSON.stringify({ gen: st.gen, s: DIAL.v ? DIAL.s : null, frames: REC })); console.log('demo', st.gen, REC.length); }
  if (MODE === 'eigen') {   // function-based: gradient of the bend command (aR - aL) vs of everything else the cell outputs, per site and tick
    const Gc = Array.from({ length: H }, () => new Float64Array(H)), Gr = Array.from({ length: H }, () => new Float64Array(H)), o0 = NIN * H + H, W = (o, i) => best[o0 + o * H + i], b = o => best[o0 + H * NOUT + o];
    const acc = (G, g) => { for (let i = 0; i < H; i++) for (let j = 0; j < H; j++) G[i][j] += g[i] * g[j]; };
    TAP.on = true; TAP.hook = (pp, h) => { const o = [0, 1, 2, 3].map(k => { let s = b(k); for (let i = 0; i < H; i++) s += W(k, i) * h[i]; return s; });
      const gc = Array.from({ length: H }, (_, i) => sig2(o[0]) * W(0, i) - sig2(o[1]) * W(1, i)); acc(Gc, gc);
      acc(Gr, Array.from({ length: H }, (_, i) => sig2(o[0]) * W(0, i) + sig2(o[1]) * W(1, i)));
      for (const k of [2, 3]) { const t2 = Math.tanh(o[k]); acc(Gr, Array.from({ length: H }, (_, i) => (1 - t2 * t2) * W(k, i))); } };
    let es2 = 4242; const r2 = () => { es2 = (es2 * 1664525 + 1013904223) >>> 0; return es2 / 4294967296; };
    for (let i = 0; i < 16; i++) rollout(best, [[practise(r2), 2.0, 99], [practise(r2), 2.0, 99]]);
    fs.writeFileSync(process.env.OUT, JSON.stringify({ Gc: Gc.map(r => Array.from(r)), Gr: Gr.map(r => Array.from(r)) })); console.log('eigen saved'); }
  if (MODE === 'blend') {   // w sweep: 0 = original only, 1 = mirrored only, 0.5 = both equally
    const V = JSON.parse(fs.readFileSync(process.env.V)); DIAL.v = V.v; const out = {};
    for (const w of (process.env.WS || '0,0.25,0.5,0.75,1').split(',').map(Number)) { BLEND.w = w; const row = {};
      for (const [bn, r0, sd0] of [['left_0_8', 0.8, -1], ['right_0_8', 0.8, 1], ['far', 1.5, 0], ['near_0_35', 0.35, 0]]) { let es = 555; const er = () => { es = (es * 1664525 + 1013904223) >>> 0; return es / 4294967296; }; const errs = [], curl = [];
        for (let i = 0; i < 20; i++) { const sd = sd0 || (i % 2 ? 1 : -1), th = sd * (r0 > 1.4 ? 0.05 + er() * 0.55 : 0.3 + er() * 0.9), first = practise(er); const r = rollout(best, [[first, 1.5, 99], [polar(r0 + (r0 > 1.4 ? (er() - 0.5) * 0.1 : 0), th), 3.0, 2.0]]); errs.push(r.err); curl.push(Math.abs(r.q.reduce((a, q) => a + q, 0))); }
        errs.sort((a, b) => a - b); row[bn] = { within10: errs.filter(e => e < 0.1).length / 20, median_cm: +(errs[10] * 100).toFixed(1), meanCurl: +(curl.reduce((a, c) => a + c, 0) / 20).toFixed(2) }; }
      out['w' + w] = row; console.error('w', w, JSON.stringify(row)); }
    fs.writeFileSync(process.env.OUT, JSON.stringify(out)); console.log(JSON.stringify(out)); }
  if (MODE === 'dial') {   // exams with the dial: share within 10 cm, median error, and how curled the arm ends (sum of joint angles)
    const V = JSON.parse(fs.readFileSync(process.env.V)), out = {};
    for (const [name, v, svals] of [['eigen', V.v, [-1, -0.5, 0, 0.5, 1, 1.5, 2]], ['random', V.rand, [-1, 0]]]) {
      for (const sv of svals) { DIAL.v = v; DIAL.s = sv; const row = {};
        for (const [bn, r0, sd0] of [['left_0_8', 0.8, -1], ['far', 1.5, 0], ['near_0_35', 0.35, 0]]) { let es = 555; const er = () => { es = (es * 1664525 + 1013904223) >>> 0; return es / 4294967296; }; const errs = [], curl = [];
          for (let i = 0; i < 20; i++) { const sd = sd0 || (i % 2 ? 1 : -1), th = sd * (r0 > 1.4 ? 0.05 + er() * 0.55 : 0.3 + er() * 0.9), first = practise(er); const r = rollout(best, [[first, 1.5, 99], [polar(r0 + (r0 > 1.4 ? (er() - 0.5) * 0.1 : 0), th), 3.0, 2.0]]); errs.push(r.err); curl.push(Math.abs(r.q.reduce((a, q) => a + q, 0))); }
          errs.sort((a, b) => a - b); row[bn] = { within10: errs.filter(e => e < 0.1).length / 20, median_cm: +(errs[10] * 100).toFixed(1), meanCurl: +(curl.reduce((a, c) => a + c, 0) / 20).toFixed(2) }; }
        out[`${name}_s${sv}`] = row; console.error(name, sv, JSON.stringify(row)); } }
    fs.writeFileSync(process.env.OUT, JSON.stringify(out)); console.log(JSON.stringify(out)); }
  process.exit(0);
}
// ---------- training: evolution strategies with keep-if-better on a fixed check set ----------
let p = new Float64Array(NP); for (let i = 0; i < NP; i++) p[i] = gauss() * 0.3;
if (process.env.INIT) { const c = JSON.parse(fs.readFileSync(process.env.INIT)).p; for (let i = 0; i < NP; i++) p[i] = c[i]; }   // start from the shelf reach cell (multi/cell.json)
const SIG = +(process.env.SIG || 0.04), LR = +(process.env.LR || 0.03), POP = 16, mom = new Float64Array(NP);
let cs = 99991 * SEED; const crnd = () => { cs = (cs * 1664525 + 1013904223) >>> 0; return cs / 4294967296; };
const CHECK = Array.from({ length: 12 }, () => [[curlP(crnd), 2.0, 1.0], [farP(crnd), 2.5, 1.5]]);   // every check plan: a curl, then a far stretch
const scoreSet = (pp, set) => set.reduce((a, plan) => a + rollout(pp, plan).err, 0) / set.length;
let best = p.slice(), bestS = scoreSet(p, CHECK), hist = [], gen0 = 1; const t0 = Date.now(), STATE = new URL(`./stretch_state_${ARM}_${SEED}.json`, import.meta.url).pathname, BUDGET = +(process.env.BUDGET || 1e9);
if (fs.existsSync(STATE)) { const st = JSON.parse(fs.readFileSync(STATE)); p = Float64Array.from(st.p); best = Float64Array.from(st.best); bestS = st.bestS; hist = st.hist; gen0 = st.gen + 1; rs = st.rs; st.mom.forEach((v, i) => { mom[i] = v; }); }
const save = gen => fs.writeFileSync(STATE + '.tmp', JSON.stringify({ p: Array.from(p), best: Array.from(best), bestS, hist, gen, rs, mom: Array.from(mom) })) || fs.renameSync(STATE + '.tmp', STATE);
for (let gen = gen0; gen <= GENS; gen++) {
  const plans = Array.from({ length: 2 }, () => [[practise(rnd), 2.0, 1.0], [practise(rnd), 2.0, 1.0]]);
  const eps = [], fit = [];
  for (let i = 0; i < POP; i++) { const e = Float64Array.from({ length: NP }, () => gauss()); eps.push(e);
    for (const s of [1, -1]) { const pp = p.map((v, j) => v + s * SIG * e[j]); fit.push(-plans.reduce((a, pl) => a + rollout(pp, pl).err, 0)); } }
  const order = fit.map((f, i) => [f, i]).sort((a, b) => a[0] - b[0]), rank = new Float64Array(fit.length); order.forEach(([, i], r) => { rank[i] = r / (fit.length - 1) - 0.5; });
  const g = new Float64Array(NP); for (let i = 0; i < POP; i++) { const w = rank[2 * i] - rank[2 * i + 1]; for (let j = 0; j < NP; j++) g[j] += w * eps[i][j]; }
  for (let j = 0; j < NP; j++) { mom[j] = 0.9 * mom[j] + g[j] / (POP * SIG); p[j] += LR * mom[j]; }
  if (gen % 20 === 0) { const s = scoreSet(p, CHECK); if (s < bestS - 0.002) { bestS = s; best = p.slice(); } else p = best.slice(); hist.push([gen, +s.toFixed(4), +bestS.toFixed(4)]);
    console.error(`${ARM} s${SEED} gen ${gen} check ${s.toFixed(3)} best ${bestS.toFixed(3)} ${Math.round((Date.now() - t0) / 1000)}s`); save(gen);
    if ((Date.now() - t0) / 1000 > BUDGET && gen < GENS) { console.error('chunk done'); process.exit(0); } }
}
// ---------- exams: first a practised curl (1.5 s), then the exam target (3 s, scored over the last 1 s) ----------
let es = 7777 + SEED; const ernd = () => { es = (es * 1664525 + 1013904223) >>> 0; return es / 4294967296; };
const bins = { left_0_8: [0.8, -1], far_1_3: [1.3, -1], far_1_45: [1.45, -1], far_1_55: [1.55, -1], near_0_35: [0.35, -1] };   // left only: the game reflects targets on the right
const exam = {};
for (const [name, [r0, side]] of Object.entries(bins)) {
  const errs = [];
  for (let i = 0; i < 30; i++) {
    const sd = side || (i % 2 ? 1 : -1), th = sd * (r0 > 1.4 ? 0.05 + ernd() * 0.55 : 0.3 + ernd() * 0.9), first = curlP(ernd);
    errs.push(rollout(best, [[first, 1.5, 99], [polar(r0, th), 3.0, 2.0]]).err);
  }
  errs.sort((a, b) => a - b);
  exam[name] = { within10: errs.filter(e => e < 0.1).length / 30, median_cm: +(errs[15] * 100).toFixed(1) };
}
const res = { arm: ARM, seed: SEED, gens: GENS, nparams: NP, checkBest: bestS, hist, exam, best: Array.from(best), seconds: Math.round((Date.now() - t0) / 1000) };
fs.writeFileSync(new URL(`./stretch_res_${ARM}_${SEED}${process.env.TAG || ''}.json`, import.meta.url), JSON.stringify(res));
console.log(JSON.stringify({ arm: ARM, seed: SEED, nparams: NP, checkBest: +bestS.toFixed(3), exam, seconds: res.seconds }));
