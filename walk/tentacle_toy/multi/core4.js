var CELL_NIN = 11, CELL_H = 12, CELL_NOUT = 4;
function cellNet(p, x, out, v, s) {
  const H = CELL_H, NIN = CELL_NIN, NOUT = CELL_NOUT, h = new Float64Array(H);
  for (let i = 0; i < H; i++) { let a = p[NIN * H + i]; for (let j = 0; j < NIN; j++) a += p[i * NIN + j] * x[j]; h[i] = Math.tanh(a); }
  if (v && s !== 1) { let dt = 0; for (let i = 0; i < H; i++) dt += h[i] * v[i]; for (let i = 0; i < H; i++) h[i] += (s - 1) * dt * v[i]; }
  const o0 = NIN * H + H; for (let o = 0; o < NOUT; o++) { let a = p[o0 + H * NOUT + o]; for (let i = 0; i < H; i++) a += p[o0 + o * H + i] * h[i]; out[o] = a; }
}
var KINDS_H = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
var WATER_RHO_H = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
// Four arms from holes in the back wall, one mouth in the centre (owner, 2026-12-06: "come out of holes in the back", "feed a mouth at the
// center", "360 turn around their hole with a modified muscle (modified by operations, no full training)", "shouldn't be able to entangle").
// The arms lie at separate depths: they do not collide with each other, so they cannot knot. Everything else is the two-arm world.
// Operations on the learned reach cell and its root muscle (opts.ops, nothing is trained):
//   reflect   for a target on the cell's other side the same numbers are used mirrored: angle, speed and sideways error negated, the two
//             muscles swapped (the cell was trained to curl one way only)
//   anchor    the root joint has no limit and its muscle re-anchors: the rest angle of the pair creeps after the joint (RATE per second),
//             and the cell is told the root angle from that rest. The arm can so face any way round its hole.
function makeHoles(mj, R, n, opts = {}) {
  const L = 1.6, BASEZ = 2.2, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS_H) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS_H[1]);
  const K = POOL.length;
  const SPEC = opts.armSpec || (opts.arms || [-0.6, 0.6]).map(x => ({ x, z: BASEZ, up: false })), ARMX = SPEC.map(a => a.x), NA = SPEC.length, MOUTH = opts.mouth || (NA === 1 ? [0.75, 1.45] : [0, 1.5]);
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300, OPS = opts.ops || { reflect: true, anchor: true }, RATE = opts.rate || 2, FLH = opts.feel || null, TOUCH = FLH ? (opts.touch || 'feel') : 'reflex', RLIKE = TOUCH === 'reflex' || TOUCH === 'wrap';   // TOUCH: 'reflex' (outer suckers on at first contact, as before) | 'feel' (touch cells + bend cell, suckers only where it feels the object) | 'hook' (the same, no suckers at all) | 'wrap' (the reflex suckers as before, and the touch cells + bend cell curl the arm below the touch round the object)
  // ---------- model: copy the one-arm tentacle per arm, renamed and moved; arms collide with each other, not with themselves ----------
  const X = R.xml['musc24_' + n], t0 = X.indexOf('<body name="base"'), t1 = X.indexOf('<body name="f0"'), a0 = X.indexOf('<actuator>') + 10, a1 = X.indexOf('</actuator>');
  const tent = X.slice(t0, t1), act = X.slice(a0, a1);
  let trees = '', acts = '';
  for (let a = 0; a < NA; a++) {
    const p = 'ABCD'[a];
    const dm0 = Math.hypot(MOUTH[0] - SPEC[a].x, MOUTH[1] - SPEC[a].z) || 1, ang0 = Math.atan2(-(MOUTH[0] - SPEC[a].x) / dm0, -(MOUTH[1] - SPEC[a].z) / dm0);   // at rest the arm points from its hole at the mouth
    let t = tent.replace(/name="(base|s\d+|j\d+|g\d+)"/g, `name="${p}$1"`).replace('pos="0 0 2.2"', `pos="${SPEC[a].x} 0 ${SPEC[a].z}" euler="0 ${ang0.toFixed(5)} 0"`);
    if (OPS.anchor) t = t.replace('range="-1.2 1.2" limited="true"', 'limited="false"');      // the root joint turns freely (the first joint in the copy)
    // separate depths: every arm keeps bits 1 / 2, so arms meet food, roof and floor but never each other
    if (opts.water) t = t.replace(/<body name="(\w?s\d+)" pos/g, '<body name="$1" gravcomp="1" pos');
    trees += t;
    acts += act.replace(/name="(mR\d+|mL\d+|a\d+)"/g, `name="${p}$1"`).replace(/joint="(j\d+)"/g, `joint="${p}$1"`).replace(/body="(s\d+)"/g, `body="${p}$1"`);
  }
  let xml = X.slice(0, t0) + trees + X.slice(t1, a0) + acts + X.slice(a1);
  xml = xml.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');   // balls hit the roof and a floor at 0.4 m (owner, 2026-12-05); before, the roof's bits let balls pass through
  if (opts.water) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>');
  if (opts.shapes) { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
  const fb = [], fg = [], fdof = [];
  for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  const arms = [];
  for (let a = 0; a < NA; a++) {
    const p = 'ABCD'[a], A = { i: a, bid: [], gid: [], jid: [], dof: [], qa: [], piv: [SPEC[a].x, SPEC[a].z], up: !!SPEC[a].up, brain: SPEC[a].brain || 'hand', w: SPEC[a].w || 0, msgA: Array.from({ length: n }, () => [0, 0]), msgB: Array.from({ length: n }, () => [0, 0]), qref: 0, refl: false, G: null, bst: { up: new Float64Array(n * 3), down: new Float64Array(n * 3) }, held: -1, stage: 'reach', stageT: 0, grip: 0, carryCT: 0, job: -1, tgt: [ARMX[a], 1.2], P: [], suck: new Array(n).fill(0), touch: new Array(n).fill(0), act: null, catches: 0 };
    for (let k = 0; k < n; k++) {
      A.bid.push(mj.mj_name2id(m, 1, p + 's' + k)); A.gid.push(mj.mj_name2id(m, 5, p + 'g' + k)); const j = mj.mj_name2id(m, 3, p + 'j' + k);
      A.jid.push(j); A.dof.push(m.jnt_dofadr[j]); A.qa.push(m.jnt_qposadr[j]);
    }
    A.R = Array.from({ length: n }, (_, k) => 3 * n * a + k); A.Lm = A.R.map(r => r + n); A.S = A.R.map(r => r + 2 * n);   // actuators in file order: per arm R pulls, L pulls, suckers
    A.gear = A.R.map(r => m.actuator_gainprm[10 * r]); A.mk = A.R.map(r => -m.actuator_gainprm[10 * r + 1]); A.mc = A.R.map(r => -m.actuator_gainprm[10 * r + 2]); A.stiff = A.jid.map(j => m.jnt_stiffness[j]);
    for (let k = RLIKE ? n >> 1 : 0; k < n; k++) m.geom_contype[A.gid[k]] |= (4 << a);   // outer half also meets the ball this arm carries (its own bit: a carried ball is at its carrier's depth)
    arms.push(A);
  }
  const gArm = new Map(); arms.forEach(A => A.gid.forEach((g, k) => gArm.set(g, [A.i, k])));
  const S = { water: !!opts.water, cell: opts.cell || null, kpost: 0.03, points: 0, eatenBy: {}, touchStat: { n: 0, side: 0, near: 0, exact: 0, noskin: 0 }, touchMode: TOUCH, kinds: KINDS_H, n, m, d, t: 0, arms, ball: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, MOUTH, policy: opts.policy || 'claim', kp: 40, kd: 10, cc: 0.2, lead: 0.4, decideEvery: 25, horizon: 50, imagSteps: 0, lostAt: null, lostT: -9 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, z: 1.2, flow: 0, touched: false, tt: 0, noCatch: 0, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 1] });
  function points(A) { const P = A.bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), lb = A.bid[n - 1]; P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P; }
  function sense() {
    const segBall = arms.map(() => new Array(n).fill(-1)), touch = arms.map(() => new Array(n).fill(0)), ballTouch = new Array(K).fill(false); let clash = false;
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1]; let f = 0;
      for (let k = 0; k < 2 * (c.dim - 1); k++) f += d.efc_force[c.efc_address + k];
      const s1 = gArm.get(g1), s2 = gArm.get(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (s1) touch[s1[0]][s1[1]] += Math.abs(f); if (s2) touch[s2[0]][s2[1]] += Math.abs(f);
      if (s1 && b2 >= 0) { ballTouch[b2] = true; segBall[s1[0]][s1[1]] = b2; } if (s2 && b1 >= 0) { ballTouch[b1] = true; segBall[s2[0]][s2[1]] = b1; }
      if (s1 && s2 && s1[0] !== s2[0]) clash = true;
      if (c.delete) c.delete();
    }
    return { segBall, touch, ballTouch, clash };
  }
  function ballDist(i) {      // signed distance to object i, for the skin
    const b = S.ball[i], f2 = fb[i], cx = d.xpos[3 * f2], cz = d.xpos[3 * f2 + 2], az = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]], ax = [az[1], -az[0]];
    return (x, z) => { const dx = x - cx, dz = z - cz; if (b.kind === 'rod') { const u = dx * az[0] + dz * az[1], uu = Math.max(-b.half, Math.min(b.half, u)); return Math.hypot(dx - uu * az[0], dz - uu * az[1]) - b.r; }
      if (b.kind === 'box') { const u = Math.abs(dx * ax[0] + dz * ax[1]) - 0.06, v = Math.abs(dx * az[0] + dz * az[1]) - 0.06; return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0); }
      return Math.hypot(dx, dz) - b.r; };
  }
  function feelIt(A, i, kc) {      // the arm has just touched object i at segment kc: one skin reading, replayed to the touch cells -> where and which side
    const P = A.P, b = S.ball[i], a = P[kc], c = P[kc + 1], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, lat = [-(c[1] - a[1]) / l, (c[0] - a[0]) / l], sideT = ((b.x - (a[0] + c[0]) / 2) * lat[0] + (b.z - (a[1] + c[1]) / 2) * lat[1]) > 0 ? 1 : -1;
    const sk = FLH.skinOf(P, ballDist(i)), T = S.touchStat; T.n++; let G;
    if (sk) { const r = FLH.replay(sk); G = { seg: r.seg, side: r.side }; T.side += G.side === sideT ? 1 : 0; T.near += Math.abs(G.seg - kc) <= 1 ? 1 : 0; T.exact += G.seg === kc ? 1 : 0; } else { G = { seg: kc, side: sideT }; T.noskin++; }
    G.seg = Math.min(n - 2, G.seg); return G;
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1; const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO_H[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false, x, z, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { for (let i = 0; i < K; i++) { const c = arms.find(A => A.held === i); m.geom_contype[fg[i]] = c ? 0 : 2; m.geom_conaffinity[fg[i]] = c ? (4 << c.i) : 1; } }
  const inReach = (A, b) => b.on && Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) < LOSTR;
  const heldBy = i => arms.some(A => A.held === i);
  // ---------- coordination ----------
  function nearestFor(A, exclude) {
    let best = -1, bd = 1e9; const tip = A.P[n] || A.piv;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!inReach(A, b) || heldBy(i) || exclude.has(i)) continue; const dd = Math.hypot(b.x - tip[0], b.z - tip[1]); if (dd < bd) { bd = dd; best = i; } }
    return best;
  }
  function claimJobs() {   // greedy by distance: the closest (arm, ball) pair first
    const free = arms.filter(A => A.held < 0), taken = new Set(), out = new Map(), pairs = [];
    for (const A of free) { const tip = A.P[n] || A.piv; for (let i = 0; i < K; i++) { const b = S.ball[i]; if (inReach(A, b) && !heldBy(i)) pairs.push([Math.hypot(b.x - tip[0], b.z - tip[1]), A.i, i]); } }
    pairs.sort((p, q) => p[0] - q[0]);
    for (const [, a, i] of pairs) if (!out.has(a) && !taken.has(i)) { out.set(a, i); taken.add(i); }
    for (const A of free) if (!out.has(A.i)) out.set(A.i, -1);
    return out;
  }
  function options(A) { const o = [-1]; for (let i = 0; i < K; i++) if (inReach(A, S.ball[i]) && !heldBy(i)) o.push(i); return o; }
  let IM = null;   // the imagination: a second copy of the same world
  function imagine(jobs, ghost = -1) {   // play the world forward with these jobs fixed; return the predicted score
    if (!IM) IM = makeHoles(mj, R, n, { ...opts, policy: 'fixed', imagination: true });
    IM.copyFrom(S); for (const A of IM.arms) A.job = jobs.has(A.i) ? jobs.get(A.i) : A.job; IM.setGhost(ghost);
    const c0 = IM.arms.map(A => A.catches);
    for (let s = 0; s < S.horizon; s++) IM.step();
    S.imagSteps += S.horizon;
    let sc = 3 * IM.eaten - 2 * IM.lost - IM.clash / S.horizon * 5;
    for (const A of IM.arms) {
      if (A.i === ghost) continue;
      sc += A.catches - c0[A.i];
      if (A.held >= 0) { const b = IM.ball[A.held]; sc -= Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]); }
      else if (A.job >= 0 && IM.ball[A.job].on) { const b = IM.ball[A.job], tip = A.P[n]; sc -= Math.hypot(b.x - tip[0], b.z - tip[1]); }
      else sc -= 0.8;   // idle or its ball is gone: a flat cost, so waiting is not free
    }
    return sc;
  }
  function decide() {
    const free = arms.filter(A => A.held < 0);
    for (const A of free) if (A.job >= 0 && (!S.ball[A.job].on || heldBy(A.job) || !inReach(A, S.ball[A.job]))) { A.job = -1; S.needDecide = true; }
    if (S.policy === 'blind') { for (const A of free) A.job = nearestFor(A, new Set()); return; }
    if (S.policy === 'claim' || S.policy === 'fixed') { if (S.policy === 'claim') { const j = claimJobs(); for (const A of free) A.job = j.get(A.i); } return; }
    if (S.t - (S.lastDecide ?? -9) < S.decideEvery * TICK * 0.002 - 1e-9 && !S.needDecide) return;
    S.lastDecide = S.t; S.needDecide = false; if (!free.length) return;
    const base = claimJobs();   // what the others will do if nobody thinks: the claim rule
    if (S.policy === 'imagine' || S.policy === 'selfish') {   // each free arm plans alone; the other arm is played by its current job (or the claim rule's guess)
      const plan = new Map();
      for (const A of free) {
        let best = -1, bs = -1e9;
        for (const o of options(A)) { const j = new Map(); for (const B of arms) if (B !== A && B.held < 0) j.set(B.i, B.job >= 0 ? B.job : base.get(B.i)); j.set(A.i, o); const sc = imagine(j, S.policy === 'selfish' ? arms.find(B => B !== A)?.i ?? -1 : -1); if (sc > bs) { bs = sc; best = o; } }
        plan.set(A.i, best);
      }
      for (const A of free) A.job = plan.get(A.i);
    } else if (S.policy === 'central') {   // one brain tries every joint assignment of the free arms
      let combos = [new Map()];
      for (const A of free) { const nx = []; for (const c of combos) for (const o of options(A)) { const q = new Map(c); q.set(A.i, o); nx.push(q); } combos = nx; }
      let best = null, bs = -1e9; for (const c of combos) { const sc = imagine(c); if (sc > bs) { bs = sc; best = c; } }
      for (const A of free) A.job = best.get(A.i);
    }
  }
  // ---------- one control tick (0.02 s) ----------
  S.step = function () {
    for (const A of arms) A.P = points(A);
    const { segBall, touch, ballTouch, clash } = sense(); if (clash) S.clash++;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue; const p = ballPos(i); b.x = p[0]; b.z = p[1]; { const f2 = fb[i]; b.ax = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]]; }
      if (Math.abs(p[0]) > 3 || p[1] < -0.5 || p[1] > 2.6) { park(i); continue; }
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; }
      else if (b.touched && !heldBy(i) && arms.every(A => Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) > LOSTR)) { S.lostAt = [b.x, b.z]; S.lostT = S.t; park(i); S.lost++; }
      else if (b.touched && !heldBy(i) && S.t - b.tt > FADE) { park(i); S.faded++; } }
    for (const A of arms) {   // catches and the carry ladder
      if (A.held >= 0 && !S.ball[A.held].on) A.held = -1;
      if (A.held < 0 && A.i !== S.ghost) { let hit = -1, kc = -1; for (let k = RLIKE ? n >> 1 : 2; k < n; k++) { const i = segBall[A.i][k]; if (i >= 0 && S.ball[i].on && !heldBy(i) && S.t >= S.ball[i].noCatch) { hit = i; kc = k; } }
        if (hit >= 0) { A.held = hit; A.stageT = 0; A.grip = 0; A.catches++; A.job = -1; if (TOUCH !== 'reflex') { A.G = feelIt(A, hit, kc); A.bst = { up: new Float64Array(n * 3), down: new Float64Array(n * 3) }; } } }
      if (A.held < 0) A.G = null;
      if (A.held < 0 && A.wasHeld) S.needDecide = true; A.wasHeld = A.held >= 0;
    }
    decide();
    for (const A of arms) {
      let reflex = false; const P = A.P;
      if (A.held >= 0) {
        const b = S.ball[A.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[A.i][k] === A.held) still = true;
        A.grip = still ? 0 : A.grip + 1; const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        if (A.grip > (RLIKE ? 25 : (opts.patience ?? 75))) { S.slipped = (S.slipped || 0) + 1; S.slipD = (S.slipD || 0) + dm; A.held = -1; A.stage = 'reach'; }
        else if (A.stageT > CARRYMAX) { b.noCatch = S.t + 3; A.held = -1; A.stage = 'reach'; S.dropped++; }
        else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(A.held); A.held = -1; S.eaten++; A.stage = 'eat'; A.stageT = 0; }
        else { A.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const r = Math.hypot(gx - A.piv[0], gz - A.piv[1]); if (r > 1.45) { gx = A.piv[0] + (gx - A.piv[0]) * 1.45 / r; gz = A.piv[1] + (gz - A.piv[1]) * 1.45 / r; } A.tgt = [gx, gz]; reflex = true; }
      }
      if (A.held < 0) {
        if (A.job >= 0 && S.ball[A.job].on) { const b = S.ball[A.job]; A.stage = A.stage === 'eat' && A.stageT < 40 ? 'eat' : 'reach'; A.tgt = [b.x + (b.flow || 0) * S.lead, b.z]; }
        else { A.stage = 'wait'; const ux = MOUTH[0] - A.piv[0], uz = MOUTH[1] - A.piv[1], ul = Math.hypot(ux, uz) || 1; const wa = opts.waitA ?? 0.6, wr = opts.waitR ?? 1.25, cw = Math.cos(wa), sw = Math.sin(wa); A.tgt = [A.piv[0] + wr * (ux * cw - uz * sw) / ul, A.piv[1] + wr * (ux * sw + uz * cw) / ul]; }   // waiting: stretched out loosely past one side of the mouth (all arms turned the same way, like a pinwheel)
      }
      A.stageT++;
      // hand-written brain: gravity comp + Jacobian-transpose spring + damping, turned into muscle pairs
      const closing = !RLIKE && A.held >= 0 && A.stageT <= (opts.closeT ?? 30);      // just touched: the part above the touch holds still while the hook closes
      const tgt = closing ? P[n] : A.tgt, tip = P[n], ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); const v = d.qvel[A.dof[k]]; vx += rz * v; vz += -rx * v; }
      if (A.brain === 'cell' && S.cell) {   // the learned cell (trained hanging, in air); w blends in the eigen-mirrored copy
        const C = S.cell, x = new Float64Array(CELL_NIN), out = new Float64Array(CELL_NOUT), nA = [], nB = [], clip = u => Math.max(-1.5, Math.min(1.5, u));
        if (OPS.anchor) { const q0 = d.qpos[A.qa[0]]; A.qref += RATE * 0.02 * (q0 - A.qref); m.actuator_gainprm[10 * A.R[0]] = A.gear[0] + A.mk[0] * A.qref; m.actuator_gainprm[10 * A.Lm[0]] = A.gear[0] - A.mk[0] * A.qref; m.qpos_spring[A.qa[0]] = A.qref; }   // the root muscle re-anchors
        if (OPS.reflect) { const b0 = A.bid[0], ax0 = [-d.xmat[9 * b0 + 2], -d.xmat[9 * b0 + 8]], e0 = -((tgt[0] - P[0][0]) * -ax0[1] + (tgt[1] - P[0][1]) * ax0[0]); if (A.refl ? e0 > 0.1 : e0 < -0.1) A.refl = !A.refl; }   // which side of the root's heading the target lies on
        for (let k = 0; k < n; k++) {
          const b2 = A.bid[k], ax = [-d.xmat[9 * b2 + 2], -d.xmat[9 * b2 + 8]], lat = [-ax[1], ax[0]], eAx = ex * ax[0] + ez * ax[1], eLat = ex * lat[0] + ez * lat[1];
          const q0 = d.qpos[A.qa[k]] - (k === 0 ? A.qref : 0), v0 = d.qvel[A.dof[k]], pa = k > 0 ? A.msgA[k - 1] : [0, 0], na = k < n - 1 ? A.msgA[k + 1] : [0, 0], rf = A.refl ? -1 : 1;
          x[0] = rf * q0; x[1] = rf * v0 * 0.2; x[2] = rf * clip(eLat * 2); x[3] = clip(eAx * 2); x[4] = A.held >= 0 && A.G ? Math.min(1, k / Math.max(1, A.G.seg)) : k / (n - 1); x[5] = pa[0]; x[6] = pa[1]; x[7] = na[0]; x[8] = na[1]; x[9] = 1; x[10] = 0;
          cellNet(C.p, x, out, C.v, 1); let aR = 1 / (1 + Math.exp(-out[A.refl ? 1 : 0])), aL = 1 / (1 + Math.exp(-out[A.refl ? 0 : 1])); nA.push([Math.tanh(out[2]), Math.tanh(out[3])]);
          if (A.w > 0) { const pb = k > 0 ? A.msgB[k - 1] : [0, 0], nb = k < n - 1 ? A.msgB[k + 1] : [0, 0]; x[5] = pb[0]; x[6] = pb[1]; x[7] = nb[0]; x[8] = nb[1];
            cellNet(C.p, x, out, C.v, -1); nB.push([Math.tanh(out[2]), Math.tanh(out[3])]); aR = (1 - A.w) * aR + A.w / (1 + Math.exp(-out[0])); aL = (1 - A.w) * aL + A.w / (1 + Math.exp(-out[1])); } else nB.push([0, 0]);
          d.ctrl[A.R[k]] = aR; d.ctrl[A.Lm[k]] = aL; A.suck[k] = (reflex || (opts.armed && A.held < 0 && A.job >= 0)) && k >= (opts.armed ? 2 : n >> 1) ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];   // armed: the suckers are already on while it reaches, so the first touch can stick
        }
        A.msgA = nA; A.msgB = nB;
        if (A.held >= 0 && A.G) {      // it holds something it has felt: below the touch the bend cell takes the muscles (a hook towards the touched side); above it the reach cell carries
          const own = new Float64Array(n * 6); let ar = -A.qref; for (let k = 0; k < n; k++) { const q = d.qpos[A.qa[k]]; ar += q; own[k * 6] = (k === 0 ? q - A.qref : q) / 1.2; own[k * 6 + 1] = Math.tanh(d.qvel[A.dof[k]] / 5); own[k * 6 + 2] = Math.sin(ar); own[k * 6 + 3] = Math.cos(ar); own[k * 6 + 4] = Math.tanh(touch[A.i][k] / 5); }
          const B = FLH.bendStep(own, A.G, A.bst);
          for (let k = 0; k < n; k++) { if (k > A.G.seg) { d.ctrl[A.R[k]] = B.aR[k]; d.ctrl[A.Lm[k]] = B.aL[k]; } A.suck[k] = (TOUCH === 'feel' && Math.abs(k - A.G.seg) <= 1) || (TOUCH === 'wrap' && k >= n >> 1) ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k]; }
        }
      } else
      for (let k = 0; k < n; k++) {
        const q0 = d.qpos[A.qa[k]], v0 = d.qvel[A.dof[k]];
        const tau = Math.max(-A.gear[k], Math.min(A.gear[k], d.qfrc_bias[A.dof[k]] - d.qfrc_gravcomp[A.dof[k]] + A.stiff[k] * q0 + A.gear[k] * (S.kp * (Jx[k] * ex + Jz[k] * ez) - S.kd * (Jx[k] * vx + Jz[k] * vz)) / L - S.kpost * A.gear[k] * q0));
        let sg = S.cc, dl = 0; for (let it = 0; it < 2; it++) { dl = (tau + A.mk[k] * sg * q0 + A.mc[k] * sg * v0) / A.gear[k]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
        d.ctrl[A.R[k]] = Math.max(0, Math.min(1, (sg + dl) / 2)); d.ctrl[A.Lm[k]] = Math.max(0, Math.min(1, (sg - dl) / 2));
        A.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];
      }
      A.act = Array.from({ length: n }, (_, k) => [d.ctrl[A.R[k]], d.ctrl[A.Lm[k]]]); A.touch = touch[A.i];
    }
    ballBits();
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const v = fdof[i]; d.qvel[v] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[v + k] = 0; else d.qvel[v + 1] = 0; } }
    for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    S.t += TICK * 0.002; for (const A of arms) A.P = points(A);
    return S;
  };
  S.copyFrom = function (O) {   // load another world's full state (the imagination does this before each "what if")
    for (let i = 0; i < m.nq; i++) d.qpos[i] = O.d.qpos[i]; for (let i = 0; i < m.nv; i++) d.qvel[i] = O.d.qvel[i]; for (let i = 0; i < m.nu; i++) d.ctrl[i] = O.d.ctrl[i];
    d.time = O.d.time; S.t = O.t;
    S.ball.forEach((b, i) => Object.assign(b, O.ball[i]));
    S.arms.forEach((A, a) => { const B = O.arms[a]; Object.assign(A, { held: B.held, stage: B.stage, stageT: B.stageT, grip: B.grip, job: B.job, tgt: B.tgt.slice(), catches: 0 }); });
    Object.assign(S, { eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, kp: O.kp, kd: O.kd, cc: O.cc, lead: O.lead });
    mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  };
  const gBits = arms.map(A => A.gid.map(g => [m.geom_contype[g], m.geom_conaffinity[g]]));
  S.ghost = -1;
  S.setGhost = function (gh) {   // an arm that is in the world but not in this imagination: no collisions, no catches
    if (gh === S.ghost) return; S.ghost = gh;
    arms.forEach((A, a) => A.gid.forEach((g, k) => { m.geom_contype[g] = a === gh ? 0 : gBits[a][k][0]; m.geom_conaffinity[g] = a === gh ? 0 : gBits[a][k][1]; }));
    if (gh >= 0 && arms[gh].held >= 0) arms[gh].held = -1;
  };
  S.free = function () { try { if (IM) IM.free(); d.delete(); m.delete(); } catch (e) {} };
  mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  return S;
}
