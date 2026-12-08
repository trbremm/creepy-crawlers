// Tentacle toy core: MuJoCo model + the shared segment cell (tentskill.py, motor, 356 numbers) + hand-written controllers.
// Python parity of the cell path checked in Node (parity.mjs). Plain script: the page inlines it; Node evaluates it.
// Objects of different size and shape for the 2-D world too (owner, 2026-12-05). Same kinds as the 3-D toy.
const KINDS2 = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
// Water (owner, 2026-12-05: "Would buoyancy be possible to add?"): MuJoCo's fluid option gives drag but no buoyancy here, so buoyancy is
// gravity compensation = water density / object density (above 1 rises, below 1 sinks). The arm has the density of water: neutral.
var WATER_RHO_STRONG = { small: 600, ball: 1000, big: 1300, rod: 800, box: 1500 }, WATER_RHO_MILD = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
var WATER_RHO = WATER_RHO_MILD;   // mild by default: things drift up or down slowly
function makeSim(mj, R, n, brain, mode, body = 'motor', opts = {}) {
  const L = 1.6, BASEZ = 2.2, JMAX = 1.2, M = 3, H = 12, NI = 20, NO = 8, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS2) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS2[1]);
  const K = POOL.length;
  const MOUTHS = [[0.75, 1.45], [-0.75, 1.45]];   // moved out from (±0.32, 1.88): 3-4x more eaten over 30 games;   // a mouth on either side of the base (owner, 2026-12-05)
  const MUS = body !== 'motor', na = MUS ? 2 * n : n;   // muscle bodies: 2 actuators per joint (R pulls one way, L the other), then the suckers
  const ROOT = opts.root || 'fixed';   // 'fixed' | 'arm' (anchored swing + telescope segment) | 'rail' (arm on a ceiling rail); owner, 2026-12-05
  let xml = MUS ? R.xml[body + '_' + n] : R.xml[String(n)];
  xml = xml.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');   // balls hit the roof and a floor at 0.4 m (owner, 2026-12-05); before, the roof's bits let balls pass through
  if (opts.water) { if (opts.waterDrag !== false) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>'); xml = xml.replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos'); }
  if (opts.shapes) { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  if (ROOT !== 'fixed') xml = xml.replace('<body name="base" pos="0 0 2.2">', '<body name="base" pos="0 0 2.2" mocap="true">');
  const m = mj.MjModel.from_xml_string(typeof squishXml === 'function' ? squishXml(xml) : xml), d = new mj.MjData(m);   // squishXml: the page's soft-arm switch (absent in Node: hard, as trained)
  const bid = [], gid = [], fb = [], fg = [];
  for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); }
  // collision bits: segments 1 (outer half 1|4), balls 2/1. A carried ball collides only with the outer half (bit 4), so the arm can cross
  // over itself without the ball wedging in the inner half (owner, 2026-12-05: the ball got stuck when the arm crossed itself).
  const fdof = []; for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  // muscle k: torque = G a(R) ... with G (1 - q/th) and damping: from MuJoCo's affine gain [G, -G/th, -c] (tentacle.py muscles=True)
  const mg = k => [m.actuator_gainprm[10 * k], -m.actuator_gainprm[10 * k + 1], -m.actuator_gainprm[10 * k + 2]];
  const gear = Array.from({ length: n }, (_, k) => MUS ? mg(k)[0] : m.actuator_gear[6 * k]), mk = Array.from({ length: n }, (_, k) => mg(k)[1]), mc = Array.from({ length: n }, (_, k) => mg(k)[2]), stiff = Array.from({ length: n }, (_, k) => m.jnt_stiffness[k]);
  let theta0 = MUS ? null : (R.theta[brain] || null);   // the learned cells speak motor torques: motor body only
  let up = Array.from({ length: n }, () => [0, 0, 0]), down = Array.from({ length: n }, () => [0, 0, 0]);
  const S = { water: !!opts.water, n, m, d, t: 0, tgt: [0.5, 1.2], ball: [], held: -1, eaten: 0, stage: 'reach', suck: new Array(n).fill(0), touch: new Array(n).fill(0), P: [], tq: new Array(n).fill(0), MOUTH: MOUTHS[0], MOUTHS, twoMouths: true, mode, brain, grip: 0, stageT: 0 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, z: 1.2, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 1] });
  S.points = 0; S.eatenBy = {}; S.kinds = KINDS2;
  for (let k = n >> 1; k < n; k++) m.geom_contype[gid[k]] = 5;
  if (opts.selfCollide) for (let k = 0; k < n; k++) { m.geom_conaffinity[gid[k]] |= 1; m.body_conaffinity[bid[k]] |= 1; }   // MuJoCo also filters by body-level bits, set when the model is compiled   // segments touch each other (MuJoCo skips parent-child pairs): no passing through itself
  S.crossFix = true;
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300; S.dropped = 0; S.gripCT = 0; S.mealCT = 0; S.carryCT = 0; S.lost = 0; S.passed = 0; S.faded = 0; S.lostT = -9; S.reachR = 1.6;
  // the anchored root: shoulder (sx, BASEZ) [sx moves on the rail], pivot = shoulder + r (sin phi, -cos phi), |phi| <= pi/2, 0 <= r <= RMAX.
  // No dynamics (a MuJoCo mocap body); the pivot and the shoulder each move at most VMAX m/s.
  const RMAX = opts.rmax ?? 0.6, VMAX = opts.vmax ?? 0.6, RAILW = opts.railw ?? 1.8, HANG = opts.hang ?? 0.9;
  S.root = ROOT; S.sh = 0; S.piv = [0, BASEZ]; S.segMove = 0; S.rootMove = 0;
  function clampPivot(x, z, sx) { let dx = x - sx, dz = Math.min(z, BASEZ) - BASEZ; const r = Math.hypot(dx, dz); if (r > RMAX) { dx *= RMAX / r; dz *= RMAX / r; } return [sx + dx, BASEZ + dz]; }
  function rootPlan(tgt, dt) {   // where to stand: the pivot HANG above the target, as near as the shoulder's half-disc allows
    if (ROOT === 'rail') { const want = Math.max(-RAILW, Math.min(RAILW, tgt[0])), st = VMAX * dt; S.sh += Math.max(-st, Math.min(st, want - S.sh)); }
    const g = clampPivot(tgt[0], tgt[1] + HANG, S.sh), ex = g[0] - S.piv[0], ez = g[1] - S.piv[1], e = Math.hypot(ex, ez), st = VMAX * dt;
    const np = e > st ? [S.piv[0] + ex * st / e, S.piv[1] + ez * st / e] : g; return clampPivot(np[0], np[1], S.sh);
  }
  function ballBits() { for (let i = 0; i < K; i++) { const h = S.crossFix && i === S.held; m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
  function act(X) {
    const theta = S.stage === 'mouth' && S.carry ? S.carry : theta0;   // step 4 may have its own cell (learned in imagination)
    const i1 = NI * H, j1 = i1 + H, j2 = j1 + NO * H, h = new Array(H), o = new Array(NO);
    for (let a = 0; a < H; a++) { let s = theta[i1 + a]; for (let k = 0; k < NI; k++) s += theta[a * NI + k] * X[k]; h[a] = Math.tanh(s); }
    for (let b = 0; b < NO; b++) { let s = theta[j2 + b]; for (let a = 0; a < H; a++) s += theta[j1 + b * H + a] * h[a]; o[b] = Math.tanh(s); } return o;
  }
  function points() {
    const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), lb = bid[n - 1];
    P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P;
  }
  function sense() {
    const touch = new Array(n).fill(0), ballTouch = new Array(K).fill(false), segBall = new Array(n).fill(-1);
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1]; let f = 0;
      for (let k = 0; k < 2 * (c.dim - 1); k++) f += d.efc_force[c.efc_address + k];
      const k1 = gid.indexOf(g1), k2 = gid.indexOf(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (k1 >= 0) touch[k1] += Math.abs(f); if (k2 >= 0) touch[k2] += Math.abs(f);
      if (k1 >= 0 && b2 >= 0) { ballTouch[b2] = true; segBall[k1] = b2; } if (k2 >= 0 && b1 >= 0) { ballTouch[b1] = true; segBall[k2] = b1; }
      if (c.delete) c.delete();   // each .get() makes a wasm-side copy: free it, or memory grows without end
    }
    return { touch, ballTouch, segBall };
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) { if (kind) return -1; i = 0; }
    const a = m.jnt_qposadr[mj.mj_name2id(m, 3, 'fj' + i)], v = m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0;   // turned by ang in the picture plane (rods)
    for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false }); mj.mj_forward(m, d); return i;
  };
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1;   // parked objects off-stage neither rise nor sink
    const a = m.jnt_qposadr[mj.mj_name2id(m, 3, 'fj' + i)], v = m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)];
    d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false;
  }
  S.kick = function (seed) {   // the training start: small random bend (as World.reset), still
    let s = seed >>> 0; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    for (let k = 0; k < n; k++) { const u = Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd()); d.qpos[k] = u * 0.25 * 8 / n; d.qvel[k] = 0; }
    mj.mj_forward(m, d); S.P = points();
  };
  S.kick(1);
  S.step = function () {
    const P = points(), q = [], v = [], a = []; let sum = 0;
    for (let k = 0; k < n; k++) { q.push(d.qpos[k]); v.push(d.qvel[k]); sum += q[k]; a.push(sum); }
    const { touch, ballTouch, segBall } = sense();
    for (let i = 0; i < K; i++) if (S.ball[i].on) { const p = ballPos(i); S.ball[i].x = p[0]; S.ball[i].z = p[1]; { const f2 = fb[i]; S.ball[i].ax = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]]; } if (Math.abs(p[0]) > 3 || p[1] < -0.5 || p[1] > 2.6) park(i); }
    // streaming balls (owner, 2026-12-05): a ball drifts across until the tentacle touches it, then it is an ordinary ball. A streaming ball that
    // leaves the far side is gone (passed); a touched ball knocked beyond the arm's reach is gone too (lost: the punished event).
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue;
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; if (S.held === i) S.held = -1; }
      else if (b.touched && Math.hypot(b.x - S.piv[0], b.z - S.piv[1]) > LOSTR && S.held !== i) { S.lostAt = [b.x, b.z]; park(i); S.lost++; S.lostT = S.t; }
      else if (b.touched && S.held !== i && S.t - b.tt > FADE) { park(i); S.faded++; } }   // left alone for 10 s after a touch: it fades (not punished)
    // goal (hunt: the hand-written ladder; the cell only ever sees a target point)
    let reflex = false;
    if (S.mode === 'hunt') {
      if (S.held >= 0 && !S.ball[S.held].on) S.held = -1;
      if (S.held < 0) {
        let hit = -1; for (let k = n >> 1; k < n; k++) if (segBall[k] >= 0 && S.ball[segBall[k]].on && !(S.t < (S.ball[segBall[k]].noCatch || 0))) hit = segBall[k];   // caught by the outer half only
        if (hit >= 0) { S.held = hit; S.stageT = 0; S.mouthPick = null; S.carryCT = 0; }
      }
      if (S.held >= 0) { let c = 0; for (let k = 0; k < n; k++) if (segBall[k] === S.held) c++; S.gripCT += c * TICK * 0.002; S.carryCT += c * TICK * 0.002; }   // segment-seconds touching the held ball
      if (S.held >= 0) {
        const b = S.ball[S.held], MS = S.twoMouths ? S.MOUTHS : [S.MOUTHS[0]], MOUTH = (S.mouthPick && MS.includes(S.mouthPick)) ? S.mouthPick : (S.mouthRule === 'far' ? MS.reduce((p, q) => Math.hypot(b.x - q[0], b.z - q[1]) > Math.hypot(b.x - p[0], b.z - p[1]) ? q : p) : S.mouthRule === 'left' ? MS[MS.length - 1] : MS.reduce((p, q) => Math.hypot(b.x - q[0], b.z - q[1]) < Math.hypot(b.x - p[0], b.z - p[1]) ? q : p)); S.MOUTH = S.mouthPick = MOUTH; /* the mouth is chosen once per catch */ const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        // still stuck to the tentacle? (contact, or within 1.5 radii of the surface)
        if (!ballTouch[S.held]) S.grip++; else S.grip = 0;
        if (S.grip > 25) { S.held = -1; S.stage = 'reach'; }
        else if (S.stageT > CARRYMAX) { b.noCatch = S.t + 3; S.held = -1; S.stage = 'reach'; S.dropped++; S.carryCT = 0; }   // stuck carrying for 6 s: let go (it cannot re-grab this ball for 3 s)
        else if (dm < 0.2 + (b.r || 0.05)) { S.points += b.pts || 1; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(S.held); S.held = -1; S.eaten++; S.mealCT += S.carryCT; S.carryCT = 0; S.stage = 'eat'; S.stageT = 0; }
        else { S.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const bx = S.piv[0], bz = S.piv[1], r = Math.hypot(gx - bx, gz - bz); if (ROOT === 'fixed' && r > 1.45) { gx = bx + (gx - bx) * 1.45 / r; gz = bz + (gz - bz) * 1.45 / r; } S.tgt = [gx, Math.min(gz, 2.0)]; reflex = true; }
      }
      if (S.held < 0) {
        let best = -1, bd = 1e9; const tip = P[n];
        for (let i = 0; i < K; i++) if (S.ball[i].on && Math.hypot(S.ball[i].x - S.piv[0], S.ball[i].z - S.piv[1]) < S.reachR) { const dd = Math.hypot(S.ball[i].x - tip[0], S.ball[i].z - tip[1]); if (dd < bd) { bd = dd; best = i; } }
        if (best >= 0) { S.stage = S.stage === 'eat' && S.stageT < 40 ? 'eat' : 'reach'; S.tgt = [S.ball[best].x + (S.ball[best].flow || 0) * (S.lead ?? 0.4), S.ball[best].z]; }
        else S.stage = 'idle';
      }
      S.stageT++;
    }
    ballBits();
    const tgt = S.tgt, tip = P[n], tip0 = [P[n][0], P[n][1]], piv0 = [S.piv[0], S.piv[1]], gflag = S.mode === 'hunt' ? 1 : 0;
    let tq = new Array(n).fill(0), sk = new Array(n).fill(0);
    if (theta0) {
      const nerve = S.cmd ? [S.cmd[0], S.cmd[1], 0, 0, 0] : [tgt[0] / L, (tgt[1] - BASEZ) / L, (tip[0] - tgt[0]) / L, (tip[1] - tgt[1]) / L, 0];   // S.cmd: the body school's command socket
      const nu = [], nd = [];
      for (let k = 0; k < n; k++) {
        const dx = tgt[0] - P[k + 1][0], dz = tgt[1] - P[k + 1][1], u0 = -Math.sin(a[k]), u1 = -Math.cos(a[k]), w0 = Math.cos(a[k]), w1 = -Math.sin(a[k]);
        const X = [q[k] / JMAX, Math.tanh(v[k] / 5), Math.sin(a[k]), Math.cos(a[k]), Math.tanh(touch[k] / 5), d.ctrl[na + k] > 0.5 ? 1 : 0,
          ...(k > 0 ? down[k - 1] : [0, 0, 0]), ...(k < n - 1 ? up[k + 1] : [0, 0, 0]), ...nerve, ...(S.cmd ? [k === 0 ? 1 : 0, 0] : [(dx * u0 + dz * u1) / L, (dx * w0 + dz * w1) / L]), 1];
        const o = act(X); tq[k] = o[0]; sk[k] = o[1] > 0 ? 1 : 0; nu.push(o.slice(2, 5)); nd.push(o.slice(5, 8));
      }
      up = nu; down = nd;
    } else if (brain === 'hand') {   // HandCtl: gravity comp + Jacobian-transpose spring to the target + damping (kp 40, kd 10: best of a 12-point grid)
      const kp = S.kp ?? 40, kd = S.kd ?? 10, ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); vx += rz * v[k]; vz += -rx * v[k]; }
      for (let k = 0; k < n; k++) {
        const tau = d.qfrc_bias[k] - d.qfrc_gravcomp[k] + stiff[k] * q[k] + gear[k] * (kp * (Jx[k] * ex + Jz[k] * ez) - kd * (Jx[k] * vx + Jz[k] * vz)) / L - (S.kpost || 0) * gear[k] * q[k];   // kpost: a gentle pull towards straight (anti-knot, owner 2026-12-05)
        tq[k] = Math.max(-1, Math.min(1, tau / gear[k]));
      }
    }
    if (reflex) for (let k = n >> 1; k < n; k++) sk[k] = 1;   // grip reflex while carrying: the outer half's suckers on
    if (MUS) {   // a wanted torque (fraction of full) -> the muscle pair: difference bends, sum stiffens; a little co-contraction (0.2) always
      for (let k = 0; k < n; k++) {
        const tau = tq[k] * gear[k], q0 = d.qpos[k], v0 = d.qvel[k]; let sg = S.cc ?? 0.2, dl = 0;
        for (let it = 0; it < 2; it++) { dl = (tau + mk[k] * sg * q0 + mc[k] * sg * v0) / gear[k]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
        d.ctrl[k] = Math.max(0, Math.min(1, (sg + dl) / 2)); d.ctrl[n + k] = Math.max(0, Math.min(1, (sg - dl) / 2)); d.ctrl[na + k] = sk[k];
      }
      S.act = Array.from({ length: n }, (_, k) => [d.ctrl[k], d.ctrl[n + k]]);
    } else for (let k = 0; k < n; k++) { d.ctrl[k] = tq[k]; d.ctrl[n + k] = sk[k]; }
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const v = fdof[i]; d.qvel[v] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[v + k] = 0; else d.qvel[v + 1] = 0; } }   // in water a drifting object still rises or sinks
    if (ROOT === 'fixed') for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    else { const calm = opts.calm && (Math.hypot(tip[0] - tgt[0], tip[1] - tgt[1]) < 0.35 || (S.held >= 0 && S.stageT < 40));   // post-hoc: hold the root still near the target and while the grip sets
      const goal = calm ? [S.piv[0], S.piv[1]] : rootPlan(tgt, TICK * 0.002), a0 = [S.piv[0], S.piv[1]];
      for (let i = 1; i <= TICK; i++) { d.mocap_pos[0] = a0[0] + (goal[0] - a0[0]) * i / TICK; d.mocap_pos[2] = a0[1] + (goal[1] - a0[1]) * i / TICK; mj.mj_step(m, d); }
      S.piv = goal; }
    S.t += TICK * 0.002; S.P = points();
    { let x = false; const Q = S.P; for (let a = 0; a < n && !x; a++) for (let b = a + 2; b < n; b++) { const p = Q[a], q2 = Q[a + 1], r = Q[b], u = Q[b + 1];   // does the arm cross itself?
        const d1 = (q2[0] - p[0]) * (r[1] - p[1]) - (q2[1] - p[1]) * (r[0] - p[0]), d2 = (q2[0] - p[0]) * (u[1] - p[1]) - (q2[1] - p[1]) * (u[0] - p[0]), d3 = (u[0] - r[0]) * (p[1] - r[1]) - (u[1] - r[1]) * (p[0] - r[0]), d4 = (u[0] - r[0]) * (q2[1] - r[1]) - (u[1] - r[1]) * (q2[0] - r[0]);
        if (d1 * d2 < 0 && d3 * d4 < 0) { x = true; break; } } S.crossed = x; S.crossT = (S.crossT || 0) + (x ? 1 : 0); }
    { const pm = Math.hypot(S.piv[0] - piv0[0], S.piv[1] - piv0[1]), tm = Math.hypot(S.P[n][0] - tip0[0] - (S.piv[0] - piv0[0]), S.P[n][1] - tip0[1] - (S.piv[1] - piv0[1])); S.rootMove += pm; S.segMove += tm; } S.touch = touch; S.suck = sk; S.tq = tq;
    S.dist = Math.hypot(S.P[n][0] - tgt[0], S.P[n][1] - tgt[1]);
    return S;
  };
  S.setTheta = function (th) { theta0 = th; };
  S.reset = function (seed) {   // a fresh episode on the same model (dreams reuse one model)
    mj.mj_resetData(m, d); S.dropped = 0; S.gripCT = 0; S.mealCT = 0; S.carryCT = 0; S.lost = 0; S.passed = 0; S.faded = 0; S.sh = 0; S.piv = [0, BASEZ]; S.segMove = 0; S.rootMove = 0; up = Array.from({ length: n }, () => [0, 0, 0]); down = Array.from({ length: n }, () => [0, 0, 0]);
    for (let i = 0; i < K; i++) park(i); S.held = -1; S.eaten = 0; S.grip = 0; S.stage = 'reach'; S.stageT = 0; S.t = 0; S.kick(seed);
  };
  S.stickBall = function () {   // the lift lesson's start: a ball pressed against the tip's sucker side
    const P = points(), a = P[n - 1], b = P[n], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, r = 0.018 + 0.05;
    const i = S.dropBall(b[0] - dx / l * 0.03 - dz / l * r * 0.98, b[1] - dz / l * 0.03 + dx / l * r * 0.98); S.held = i; return i;
  };
  S.free = function () { try { d.delete(); m.delete(); } catch (e) {} };
  S.P = points();
  return S;
}

// Live tuning (owner, 2026-12-05: "and if we can live punish that"). A hill-climber on four knobs of the hand-written brain:
// kp, kd (the Jacobian spring), cc (muscle co-contraction) and lead (how far ahead of a streaming ball it aims).
// Score of a 30 s window = balls eaten - PUN x balls knocked out of reach. Windows alternate: champion, candidate, champion, ...
// A candidate replaces the champion if it beats the mean of the champion's last 3 windows by more than 1.
function makeTuner(seed = 1, PUN = 2, WIN = 30, MODE = 'plain', CW = 0.05) {
  let s = seed >>> 0; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
  const T = { champ: { kp: 40, kd: 10, cc: 0.2, lead: 0.4 }, cand: null, phase: 'champ', champHist: [], hist: [], kept: 0, tried: 0, t0: 0, e0: 0, l0: 0, g0: 0, m0: 0, PUN, WIN, MODE, CW, last: null };
  const lim = { kp: [5, 200], kd: [1, 60], cc: [0.02, 0.8], lead: [0, 1] }, cl = (k, v) => Math.max(lim[k][0], Math.min(lim[k][1], v));
  function perturb(c) { return { kp: cl('kp', c.kp * Math.exp(0.3 * gauss())), kd: cl('kd', c.kd * Math.exp(0.3 * gauss())), cc: cl('cc', c.cc * Math.exp(0.3 * gauss())), lead: cl('lead', c.lead + 0.15 * gauss()) }; }
  T.knobs = () => T.phase === 'cand' ? T.cand : T.champ;
  T.apply = S => Object.assign(S, T.knobs());
  T.start = S => { T.t0 = S.t; T.e0 = S.eaten; T.l0 = S.lost; T.g0 = S.gripCT; T.m0 = S.mealCT; T.apply(S); };
  T.score = S => (S.eaten - T.e0) - T.PUN * (S.lost - T.l0) + (T.MODE === 'contact' ? T.CW * (S.gripCT - T.g0) : T.MODE === 'meal' ? T.CW * (S.mealCT - T.m0) : 0);
  T.tick = S => {   // call after each S.step(); returns true when a window ended
    if (S.t - T.t0 < T.WIN) return false;
    const sc = Math.round(T.score(S) * 10) / 10; T.hist.push({ phase: T.phase, sc, eat: S.eaten - T.e0, grip: S.gripCT - T.g0, knobs: { ...T.knobs() } }); if (T.hist.length > 200) T.hist.shift();
    if (T.phase === 'champ') { T.champHist.push(sc); if (T.champHist.length > 3) T.champHist.shift(); T.cand = perturb(T.champ); T.phase = 'cand'; }
    else { const base = T.champHist.reduce((a, b) => a + b, 0) / T.champHist.length; T.tried++;
      T.last = { sc, base, keep: sc > base + 1 };
      if (T.last.keep) { T.champ = T.cand; T.kept++; T.champHist = [sc]; }
      T.cand = null; T.phase = 'champ'; }
    T.start(S); return true;
  };
  return T;
}
