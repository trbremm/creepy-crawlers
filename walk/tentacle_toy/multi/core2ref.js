var CELL_NIN = 11, CELL_H = 12, CELL_NOUT = 4;
function cellNet(p, x, out, v, s) {
  const H = CELL_H, NIN = CELL_NIN, NOUT = CELL_NOUT, h = new Float64Array(H);
  for (let i = 0; i < H; i++) { let a = p[NIN * H + i]; for (let j = 0; j < NIN; j++) a += p[i * NIN + j] * x[j]; h[i] = Math.tanh(a); }
  if (v && s !== 1) { let dt = 0; for (let i = 0; i < H; i++) dt += h[i] * v[i]; for (let i = 0; i < H; i++) h[i] += (s - 1) * dt * v[i]; }
  const o0 = NIN * H + H; for (let o = 0; o < NOUT; o++) { let a = p[o0 + H * NOUT + o]; for (let i = 0; i < H; i++) a += p[o0 + o * H + i] * h[i]; out[o] = a; }
}
var KINDS_D = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
var WATER_RHO_D = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
function makeTwo(mj, R, n, opts = {}) {
  const L = 1.6, BASEZ = 2.2, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS_D) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS_D[1]);
  const K = POOL.length;
  const SPEC = opts.armSpec || (opts.arms || [-0.6, 0.6]).map(x => ({ x, z: BASEZ, up: false })), ARMX = SPEC.map(a => a.x), NA = SPEC.length, MOUTH = opts.mouth || (NA === 1 ? [0.75, 1.45] : [0, 1.5]);
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300;
  // ---------- model: copy the one-arm tentacle per arm, renamed and moved; arms collide with each other, not with themselves ----------
  const X = R.xml['musc24_' + n], t0 = X.indexOf('<body name="base"'), t1 = X.indexOf('<body name="f0"'), a0 = X.indexOf('<actuator>') + 10, a1 = X.indexOf('</actuator>');
  const tent = X.slice(t0, t1), act = X.slice(a0, a1);
  let trees = '', acts = '';
  for (let a = 0; a < NA; a++) {
    const p = 'AB'[a];
    let t = tent.replace(/name="(base|s\d+|j\d+|g\d+)"/g, `name="${p}$1"`).replace('pos="0 0 2.2"', `pos="${SPEC[a].x} 0 ${SPEC[a].z}"${SPEC[a].up ? ' euler="0 3.14159265 0"' : ''}`);   // up: stands on the floor
    if (NA > 1) t = t.replace(/contype="1" conaffinity="2"/g, opts.selfCollide ? (a === 0 ? 'contype="1" conaffinity="11"' : 'contype="8" conaffinity="11"') : (a === 0 ? 'contype="1" conaffinity="10"' : 'contype="8" conaffinity="3"'));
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
    const p = 'AB'[a], A = { i: a, bid: [], gid: [], jid: [], dof: [], qa: [], piv: [SPEC[a].x, SPEC[a].z], up: !!SPEC[a].up, brain: SPEC[a].brain || 'hand', w: SPEC[a].w || 0, msgA: Array.from({ length: n }, () => [0, 0]), msgB: Array.from({ length: n }, () => [0, 0]), held: -1, stage: 'reach', stageT: 0, grip: 0, carryCT: 0, job: -1, tgt: [ARMX[a], 1.2], P: [], suck: new Array(n).fill(0), touch: new Array(n).fill(0), act: null, catches: 0 };
    for (let k = 0; k < n; k++) {
      A.bid.push(mj.mj_name2id(m, 1, p + 's' + k)); A.gid.push(mj.mj_name2id(m, 5, p + 'g' + k)); const j = mj.mj_name2id(m, 3, p + 'j' + k);
      A.jid.push(j); A.dof.push(m.jnt_dofadr[j]); A.qa.push(m.jnt_qposadr[j]);
    }
    A.R = Array.from({ length: n }, (_, k) => 3 * n * a + k); A.Lm = A.R.map(r => r + n); A.S = A.R.map(r => r + 2 * n);   // actuators in file order: per arm R pulls, L pulls, suckers
    A.gear = A.R.map(r => m.actuator_gainprm[10 * r]); A.mk = A.R.map(r => -m.actuator_gainprm[10 * r + 1]); A.mc = A.R.map(r => -m.actuator_gainprm[10 * r + 2]); A.stiff = A.jid.map(j => m.jnt_stiffness[j]);
    for (let k = n >> 1; k < n; k++) m.geom_contype[A.gid[k]] |= 4;   // outer half also meets a carried ball (bit 4)
    arms.push(A);
  }
  const gArm = new Map(); arms.forEach(A => A.gid.forEach((g, k) => gArm.set(g, [A.i, k])));
  const S = { water: !!opts.water, cell: opts.cell || null, kpost: 0.03, points: 0, eatenBy: {}, kinds: KINDS_D, n, m, d, t: 0, arms, ball: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, MOUTH, policy: opts.policy || 'claim', kp: 40, kd: 10, cc: 0.2, lead: 0.4, decideEvery: 25, horizon: 50, imagSteps: 0, lostAt: null, lostT: -9 };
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
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1; const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO_D[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false, x, z, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { const held = new Set(arms.map(A => A.held)); for (let i = 0; i < K; i++) { const h = held.has(i); m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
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
    if (!IM) IM = makeTwo(mj, R, n, { ...opts, policy: 'fixed', imagination: true });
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
      if (A.held < 0 && A.i !== S.ghost) { let hit = -1; for (let k = n >> 1; k < n; k++) { const i = segBall[A.i][k]; if (i >= 0 && S.ball[i].on && !heldBy(i) && S.t >= S.ball[i].noCatch) hit = i; }
        if (hit >= 0) { A.held = hit; A.stageT = 0; A.grip = 0; A.catches++; A.job = -1; } }
      if (A.held < 0 && A.wasHeld) S.needDecide = true; A.wasHeld = A.held >= 0;
    }
    decide();
    for (const A of arms) {
      let reflex = false; const P = A.P;
      if (A.held >= 0) {
        const b = S.ball[A.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[A.i][k] === A.held) still = true;
        A.grip = still ? 0 : A.grip + 1; const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        if (A.grip > 25) { A.held = -1; A.stage = 'reach'; }
        else if (A.stageT > CARRYMAX) { b.noCatch = S.t + 3; A.held = -1; A.stage = 'reach'; S.dropped++; }
        else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(A.held); A.held = -1; S.eaten++; A.stage = 'eat'; A.stageT = 0; }
        else { A.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const r = Math.hypot(gx - A.piv[0], gz - A.piv[1]); if (r > 1.45) { gx = A.piv[0] + (gx - A.piv[0]) * 1.45 / r; gz = A.piv[1] + (gz - A.piv[1]) * 1.45 / r; } A.tgt = [gx, Math.min(gz, 2.0)]; reflex = true; }
      }
      if (A.held < 0) {
        if (A.job >= 0 && S.ball[A.job].on) { const b = S.ball[A.job]; A.stage = A.stage === 'eat' && A.stageT < 40 ? 'eat' : 'reach'; A.tgt = [b.x + (b.flow || 0) * S.lead, b.z]; }
        else { A.stage = 'wait'; const out = NA === 1 ? 0 : (Math.sign(A.piv[0]) || -1); A.tgt = A.up ? [A.piv[0] + out * 0.45, A.piv[1] + 0.6] : [A.piv[0] + out * 0.45, NA > 1 && arms.some(B => B.up) ? 1.6 : 1.05]; }   // waiting: hang a little outwards, out of the other's way
      }
      A.stageT++;
      // hand-written brain: gravity comp + Jacobian-transpose spring + damping, turned into muscle pairs
      const tgt = A.tgt, tip = P[n], ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); const v = d.qvel[A.dof[k]]; vx += rz * v; vz += -rx * v; }
      if (A.brain === 'cell' && S.cell) {   // the learned cell (trained hanging, in air); w blends in the eigen-mirrored copy
        const C = S.cell, x = new Float64Array(CELL_NIN), out = new Float64Array(CELL_NOUT), nA = [], nB = [], clip = u => Math.max(-1.5, Math.min(1.5, u));
        for (let k = 0; k < n; k++) {
          const b2 = A.bid[k], ax = [-d.xmat[9 * b2 + 2], -d.xmat[9 * b2 + 8]], lat = [-ax[1], ax[0]], eAx = ex * ax[0] + ez * ax[1], eLat = ex * lat[0] + ez * lat[1];
          const q0 = d.qpos[A.qa[k]], v0 = d.qvel[A.dof[k]], pa = k > 0 ? A.msgA[k - 1] : [0, 0], na = k < n - 1 ? A.msgA[k + 1] : [0, 0];
          x[0] = q0; x[1] = v0 * 0.2; x[2] = clip(eLat * 2); x[3] = clip(eAx * 2); x[4] = k / (n - 1); x[5] = pa[0]; x[6] = pa[1]; x[7] = na[0]; x[8] = na[1]; x[9] = 1; x[10] = 0;
          cellNet(C.p, x, out, C.v, 1); let aR = 1 / (1 + Math.exp(-out[0])), aL = 1 / (1 + Math.exp(-out[1])); nA.push([Math.tanh(out[2]), Math.tanh(out[3])]);
          if (A.w > 0) { const pb = k > 0 ? A.msgB[k - 1] : [0, 0], nb = k < n - 1 ? A.msgB[k + 1] : [0, 0]; x[5] = pb[0]; x[6] = pb[1]; x[7] = nb[0]; x[8] = nb[1];
            cellNet(C.p, x, out, C.v, -1); nB.push([Math.tanh(out[2]), Math.tanh(out[3])]); aR = (1 - A.w) * aR + A.w / (1 + Math.exp(-out[0])); aL = (1 - A.w) * aL + A.w / (1 + Math.exp(-out[1])); } else nB.push([0, 0]);
          d.ctrl[A.R[k]] = aR; d.ctrl[A.Lm[k]] = aL; A.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];
        }
        A.msgA = nA; A.msgB = nB;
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

// Feel, then grab (the tentacle thread's tentfeel.py, tenttouch.py, tentcomb.py; LOG_tentacle.md 2026-12-05 / 06). Plain script: the page
// inlines it; Node evaluates it. Everything the arm does here is learned:
//   touch school   one small cell on every segment (a GRU on its own 16 pressure points plus its two neighbours' messages) guesses
//                  which segment is touched, on which side, what shape and size, and draws what it imagines (24 x 24). 16 segments.
//   bend cell      one shared cell (16 units, 408 numbers) that copied a scale-free local rule on 8, 12 and 16 segments: joints just
//                  below the touch curl towards the touched side, every joint holds itself against gravity. Its only touch input is the
//                  touch school's guess (where the touch ends relative to this joint, the side, its own segment length).
// The world is the same as in training: the object is pressed in (1.8 s, the arm only feels), the hand holds it for 1 s while the arm
// acts, then lets go for 2 s. Suckers are off, so the arm has to hold the object by its shape.
// Parity with Python is checked in Node (feelparity.mjs).
function makeFeel(mj, FW, opts = {}) {
  const N = 16, L = 1.6, SL = L / N, BASEZ = 2.2, JMAX = 1.2, R0 = 0.05, R1 = 0.018, KP = 8, HS = 0.01, TICK = 10, DTT = 0.02, TA = 1.0, TB = 2.0, MASS = 0.1, REACH = 0.4;
  const T_APP = 0.4, T_LIGHT = 0.3, T_LHOLD = 0.3, T_PRESS = 0.4, T_HOLD = 0.4, NT = Math.round((T_APP + T_PRESS + T_HOLD + T_LIGHT + T_LHOLD) / DTT), NOISE = 0.0002;
  const radii = Array.from({ length: N }, (_, k) => R0 + (R1 - R0) * k / (N - 1)), SEGS = []; for (let k = 0; k < N; k++) if (k * SL >= 0.2 - 1e-9 && k * SL < 1.2 - 1e-9) SEGS.push(k);
  const SHAPES = ['round', 'square', 'long'];
  const F64 = o => { const r = {}; for (const k in o) r[k] = Float64Array.from(o[k]); return r; }, WB = F64(FW.bend), WT = F64(FW.touch);
  // ---- geometry shared with the touch school
  function sdf(shape, size, rot, cx, cz, X, Z) {      // signed distance from (X across, Z down from the ceiling) to the object; negative inside
    X -= cx; Z -= cz; if (shape === 0) return Math.hypot(X, Z) - size;
    const ca = Math.cos(rot), sa = Math.sin(rot), u = ca * X + sa * Z, v = -sa * X + ca * Z;
    if (shape === 1) { const qu = Math.abs(u) - size, qv = Math.abs(v) - size; return Math.hypot(Math.max(qu, 0), Math.max(qv, 0)) + Math.min(Math.max(qu, qv), 0); }
    const uu = Math.max(-size, Math.min(size, u)); return Math.hypot(u - uu, v) - 0.5 * size;
  }
  const bisect = ok => { let lo = 0, hi = 1; for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (ok(mid)) hi = mid; else lo = mid; } return hi; };
  function coreX(p, zc) {       // object centre |x| at which it presses 1 mm into the arm's hard core
    return bisect(mid => { let mn = Infinity; for (let i = 0; i <= 1600; i++) { const z = L * i / 1600, r = radii[Math.min(Math.floor(z / SL), N - 1)]; mn = Math.min(mn, sdf(p.shape, p.size, p.rot, p.side * mid, zc, p.side * r, z)); } return mn > -0.001; });
  }
  function touchX(p, zc) {      // object centre x at first contact with the skin
    const rr = z => { const f = z / L * (N - 1), i = Math.min(N - 2, Math.floor(f)); return radii[i] + (radii[i + 1] - radii[i]) * (f - i) + HS; };
    return p.side * bisect(mid => { let mn = Infinity; for (let i = 0; i <= 800; i++) { const z = L * i / 800; mn = Math.min(mn, sdf(p.shape, p.size, p.rot, p.side * mid, zc, p.side * rr(z), z)); } return mn > 0; });
  }
  const SKX = new Float64Array(N * 2 * KP), SKZ = new Float64Array(N * 2 * KP);     // pressure points: [segment][side 0 = +x, 1 = -x][place]
  for (let k = 0; k < N; k++) for (let j = 0; j < KP; j++) { const a = (j + 0.5) / KP, rr = radii[k] + (radii[Math.min(k + 1, N - 1)] - radii[k]) * a; SKZ[(k * 2) * KP + j] = SKZ[(k * 2 + 1) * KP + j] = (k + a) * SL; SKX[(k * 2) * KP + j] = rr + HS; SKX[(k * 2 + 1) * KP + j] = -(rr + HS); }
  function sample(rnd) { const shape = Math.floor(rnd() * 3) % 3, size = 0.03 + 0.12 * rnd(), rot = rnd() * (shape === 1 ? Math.PI / 2 : Math.PI);
    return { shape, size, rot, seg: SEGS[Math.floor(rnd() * SEGS.length) % SEGS.length], along: 0.15 + 0.7 * rnd(), side: rnd() < 0.5 ? -1 : 1, depth: 0.004 + 0.021 * rnd() }; }
  // ---- the press: where the object's centre is at sense reading i (0 .. NT - 1), and what the skin reads there
  function press(p, rnd) {
    const zc = (p.seg + p.along) * SL, x0 = touchX(p, zc), light = Math.min(0.002 + 0.003 * (rnd ? rnd() : 0.5), 0.8 * p.depth), gauss = rnd ? () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(6.283185307 * rnd()) : () => 0;
    const xAt = i => { const t = (i + 1) * DTT; if (t < T_APP) return x0 + p.side * 0.08 * (1 - t / T_APP); if (t < T_APP + T_LIGHT) return x0 - p.side * light * (t - T_APP) / T_LIGHT; if (t < T_APP + T_LIGHT + T_LHOLD) return x0 - p.side * light;
      const u = t - T_APP - T_LIGHT - T_LHOLD; return x0 - p.side * (light + (p.depth - light) * Math.min(1, u / T_PRESS)); };
    const skin = i => { const xx = xAt(i), out = new Float64Array(N * 2 * KP); for (let q = 0; q < out.length; q++) { let pen = Math.max(0, -sdf(p.shape, p.size, p.rot, xx, zc, SKX[q], SKZ[q])); if (pen > 0) pen = Math.max(0, pen + NOISE * gauss()); out[q] = Math.log1p(1000 * pen); } return out; };
    return { zc, x0, xAt, skin, NT };
  }
  // ---- the touch school's brain
  const H = 48, sig = x => 1 / (1 + Math.exp(-x));
  function touchNew() { return { h: new Float64Array(N * H), t: 0 }; }
  function touchStep(B, skin) {            // one sense reading: every segment's cell hears its two neighbours, then updates
    const h = B.h, h2 = new Float64Array(N * H), nb = new Float64Array(2 * H), m = new Float64Array(H), x = new Float64Array(2 * KP + H), gi = new Float64Array(3 * H), gh = new Float64Array(3 * H);
    for (let k = 0; k < N; k++) {
      for (let i = 0; i < H; i++) { nb[i] = k > 0 ? h[(k - 1) * H + i] : 0; nb[H + i] = k < N - 1 ? h[(k + 1) * H + i] : 0; }
      for (let o = 0; o < H; o++) { let s = WT.msg_0_bias[o]; const w = o * 2 * H; for (let i = 0; i < 2 * H; i++) s += WT.msg_0_weight[w + i] * nb[i]; m[o] = Math.tanh(s); }
      for (let i = 0; i < 2 * KP; i++) x[i] = skin[k * 2 * KP + i]; for (let i = 0; i < H; i++) x[2 * KP + i] = m[i];
      for (let o = 0; o < 3 * H; o++) { let s = WT.cells_0_bias_ih[o], s2 = WT.cells_0_bias_hh[o]; const w = o * (2 * KP + H), w2 = o * H; for (let i = 0; i < 2 * KP + H; i++) s += WT.cells_0_weight_ih[w + i] * x[i]; for (let i = 0; i < H; i++) s2 += WT.cells_0_weight_hh[w2 + i] * h[k * H + i]; gi[o] = s; gh[o] = s2; }
      for (let i = 0; i < H; i++) { const r = sig(gi[i] + gh[i]), z = sig(gi[H + i] + gh[H + i]), nn = Math.tanh(gi[2 * H + i] + r * gh[2 * H + i]); h2[k * H + i] = (1 - z) * nn + z * h[k * H + i]; }
    }
    B.h = h2; B.t++;
  }
  function touchRead(B, withImage = true) {
    const h = B.h, w = [], lin = (W, b, x, no, ni, act) => { const out = new Float64Array(no); for (let o = 0; o < no; o++) { let s = b[o]; for (let i = 0; i < ni; i++) s += W[o * ni + i] * x[i]; out[o] = act ? Math.tanh(s) : s; } return out; };
    for (let k = 0; k < N; k++) w.push(lin(WT.where_weight, WT.where_bias, h.subarray(k * H, (k + 1) * H), 3, H, false));
    let mx = -Infinity, seg = 0; for (let k = 0; k < N; k++) if (w[k][0] > mx) { mx = w[k][0]; seg = k; }
    const att = w.map(v => Math.exp(v[0] - mx)), sa = att.reduce((a, b) => a + b, 0), pooled = new Float64Array(H); for (let k = 0; k < N; k++) for (let i = 0; i < H; i++) pooled[i] += att[k] / sa * h[k * H + i];
    const what = lin(WT.what_2_weight, WT.what_2_bias, lin(WT.what_0_weight, WT.what_0_bias, pooled, 64, H, true), 5, 64, false);
    const es = [0, 1, 2].map(c => Math.exp(what[c] - Math.max(what[0], what[1], what[2]))), se = es[0] + es[1] + es[2];
    const out = { seg, side: w[seg][2] > 0 ? 1 : -1, along: sig(w[seg][1]), att: att.map(a => a / sa), pshape: es.map(e => e / se), shape: es.indexOf(Math.max(...es)), size: Math.exp(what[3]), w, what };
    if (withImage) out.img = lin(WT.imag_2_weight, WT.imag_2_bias, lin(WT.imag_0_weight, WT.imag_0_bias, pooled, 128, H, true), 576, 128, false);   // logits, [across the arm (towards the object = +)][along the arm (down = +)], 36 cm square centred on the touch
    return out;
  }
  // ---- the world for the grab
  function world(p) {
    const zc = (p.seg + p.along) * SL, hx = coreX(p, zc), obj0 = [p.side * hx, BASEZ - zc], c = 'contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"';
    const f4 = v => v.toFixed(4); let geom;
    if (p.shape === 0) geom = `<geom name="obj" type="cylinder" size="${f4(p.size)} 0.05" euler="1.5708 0 0" mass="${MASS}" ${c}/>`;
    else if (p.shape === 1) geom = `<geom name="obj" type="box" size="${f4(p.size)} 0.05 ${f4(p.size)}" euler="0 ${f4(p.rot)} 0" mass="${MASS}" ${c}/>`;
    else { const ux = p.size * Math.cos(p.rot), uz = -p.size * Math.sin(p.rot); geom = `<geom name="obj" type="capsule" fromto="${f4(-ux)} 0 ${f4(-uz)} ${f4(ux)} 0 ${f4(uz)}" size="${f4(0.5 * p.size)}" mass="${MASS}" ${c}/>`; }
    const xml = FW.xml.replace('</worldbody>', `<body name="obj" pos="${obj0[0].toFixed(5)} 0 ${obj0[1].toFixed(5)}"><freejoint name="oj"/>${geom}</body></worldbody>`);
    const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m), bid = [], gid = [];
    for (let k = 0; k < N; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); }
    const ob = mj.mj_name2id(m, 1, 'obj'), og = mj.mj_name2id(m, 5, 'obj'), jn = mj.mj_name2id(m, 3, 'oj'), qa = m.jnt_qposadr[jn], va = m.jnt_dofadr[jn];
    mj.mj_resetData(m, d); mj.mj_forward(m, d); const q0 = Array.from(d.qpos.subarray(qa, qa + 7));
    const W = { p, m, d, obj0, t: 0, nseg: 0, drops: [], nsegs: [], up: new Float64Array(N * 3), down: new Float64Array(N * 3) };
    W.heldByHand = () => { for (let i = 0; i < 7; i++) d.qpos[qa + i] = q0[i]; for (let i = 0; i < 6; i++) d.qvel[va + i] = 0; mj.mj_forward(m, d); };
    function contacts() {        // force felt by each segment, and which segments touch the object
      const touch = new Float64Array(N); const on = new Set();
      for (let i = 0; i < d.ncon; i++) { const cc = d.contact.get(i), g1 = cc.geom[0], g2 = cc.geom[1]; let f = 0; for (let k = 0; k < 2 * (cc.dim - 1); k++) f += d.efc_force[cc.efc_address + k];
        const k1 = gid.indexOf(g1), k2 = gid.indexOf(g2); if (k1 >= 0) touch[k1] += Math.abs(f); if (k2 >= 0) touch[k2] += Math.abs(f);
        if (g1 === og && k2 >= 0) on.add(k2); if (g2 === og && k1 >= 0) on.add(k1); if (cc.delete) cc.delete(); }
      return { touch, on };
    }
    W.points = () => { const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), b = bid[N - 1], R = d.xmat.subarray(9 * b, 9 * b + 9); P.push([d.xpos[3 * b] - R[2] * SL, d.xpos[3 * b + 2] - R[8] * SL]); return P; };
    W.obj = () => { const R = d.xmat.subarray(9 * ob, 9 * ob + 9); return { x: d.xpos[3 * ob], z: d.xpos[3 * ob + 2], ax: [R[0], R[6]], az: [R[2], R[8]] }; };   // centre and the object's own x and z axes in the side view
    // one control tick (0.02 s): the bend cell reads each segment's senses and the guess; the hand holds the object for the first TA seconds
    W.tick = function (G) {      // G: { seg, side } (the touch school's guess, or the truth), or null for no touch sense
      const own = new Float64Array(N * 6), ct = contacts(); let a = 0;
      for (let k = 0; k < N; k++) { a += d.qpos[k]; own[k * 6] = d.qpos[k] / JMAX; own[k * 6 + 1] = Math.tanh(d.qvel[k] / 5); own[k * 6 + 2] = Math.sin(a); own[k * 6 + 3] = Math.cos(a); own[k * 6 + 4] = d.ncon ? Math.tanh(ct.touch[k] / 5) : 0; }
      const up2 = new Float64Array(N * 3), down2 = new Float64Array(N * 3), X = new Float64Array(16), hid = new Float64Array(16), zend = G ? (G.seg + 1) * SL : 0;
      for (let k = 0; k < N; k++) { for (let i = 0; i < 6; i++) X[i] = own[k * 6 + i]; for (let i = 0; i < 3; i++) { X[6 + i] = k > 0 ? W.down[(k - 1) * 3 + i] : 0; X[9 + i] = k < N - 1 ? W.up[(k + 1) * 3 + i] : 0; }
        X[12] = G ? (k * SL - zend) / REACH : 0; X[13] = G ? G.side : 0; X[14] = G ? SL / 0.2 : 0; X[15] = 1;
        for (let o = 0; o < 16; o++) { let s = WB.l1_bias[o]; for (let i = 0; i < 16; i++) s += WB.l1_weight[o * 16 + i] * X[i]; hid[o] = Math.tanh(s); }
        const o8 = new Float64Array(8); for (let o = 0; o < 8; o++) { let s = WB.l2_bias[o]; for (let i = 0; i < 16; i++) s += WB.l2_weight[o * 16 + i] * hid[i]; o8[o] = Math.tanh(s); }
        d.ctrl[k] = (o8[0] + 1) / 2; d.ctrl[N + k] = (o8[1] + 1) / 2; d.ctrl[2 * N + k] = 0; for (let i = 0; i < 3; i++) { up2[k * 3 + i] = o8[2 + i]; down2[k * 3 + i] = o8[5 + i]; } }
      W.up = up2; W.down = down2; for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
      const na = Math.round(TA / DTT);
      if (W.t < na) W.heldByHand(); else { const c2 = contacts(); W.nseg = c2.on.size; W.drops.push(obj0[1] - d.xpos[3 * ob + 2]); W.nsegs.push(c2.on.size); }
      W.t++; return W.t >= na + Math.round(TB / DTT);
    };
    W.verdict = () => { const D = W.drops, S2 = W.nsegs, nb = D.length, last = D[nb - 1]; let te = 0; for (let i = Math.max(0, nb - 10); i < nb; i++) te = Math.max(te, S2[i]);
      return { held: last < 0.10 && te > 0, caught: S2[nb - 1] > 0 && last < 0.5, launched: obj0[1] - Math.min(...D) > BASEZ + 0.1, drop: last }; };
    W.free = () => { try { d.delete(); m.delete(); } catch (e) {} };
    return W;
  }
  return { N, SL, L, BASEZ, NT, TA, TB, DTT, SHAPES, SEGS, radii, sdf, sample, press, touchNew, touchStep, touchRead, world, SKX, SKZ, KP, HS };
}
