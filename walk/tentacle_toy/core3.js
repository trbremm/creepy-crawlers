// 3-D tentacle (owner, 2026-12-05: "Could we 2.5D this? So that the tentacle also moves in 3D?").
// Built from the 2-D redesigned-muscle model: every joint gets a second hinge at right angles (bend left/right AND forward/back),
// and a second antagonist muscle pair for it. Self-collision on (no knots), roof and floor solid.
// Feeding game: balls drift across at different depths until touched; knocked out of reach = lost; one mouth point.
// Plain script: Node evaluates it with makeSim3 at the end; the toy page inlines it.
function make3dXml(xml2, n) {
  let x = xml2;
  x = x.replace(/<joint name="j(\d+)" type="hinge" axis="0 1 0"([^>]*)\/>/g, (m0, k, rest) => `<joint name="j${k}" type="hinge" axis="0 1 0"${rest}/><joint name="k${k}" type="hinge" axis="1 0 0"${rest}/>`);
  x = x.replace(/contype="1" conaffinity="2"/g, 'contype="1" conaffinity="3"');   // segments touch each other (parent-child pairs are skipped by MuJoCo)
  for (let k = n >> 1; k < n; k++) x = x.replace(new RegExp(`(<geom name="g${k}"[^>]*?)contype="1"`), '$1contype="5"');   // outer half also meets a carried ball (bit 4)
  x = x.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>',
    '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');
  // second muscle pair per segment, after the existing actuators: F (forward) and B (back) on joint k<k>
  const acts = [...x.matchAll(/<general name="mR(\d+)" joint="j\d+"([^>]*)\/>/g)];
  let add = ''; for (const a of acts) add += `<general name="mF${a[1]}" joint="k${a[1]}"${a[2]}/>`;
  for (const a of x.matchAll(/<general name="mL(\d+)" joint="j\d+"([^>]*)\/>/g)) add += `<general name="mB${a[1]}" joint="k${a[1]}"${a[2]}/>`;   // B copies L (pulls the other way)
  x = x.replace('</actuator>', add + '</actuator>');
  return x;
}
// Objects of different size and shape (owner, 2026-12-05). Three of each in a pool; at most three in play.
const KINDS3 = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
// Water (owner, 2026-12-05: "Would buoyancy be possible to add?"): MuJoCo's fluid option gives drag but no buoyancy here, so buoyancy is
// gravity compensation = water density / object density (above 1 rises, below 1 sinks). The arm has the density of water: neutral.
var WATER_RHO_STRONG = { small: 600, ball: 1000, big: 1300, rod: 800, box: 1500 }, WATER_RHO_MILD = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
var WATER_RHO = WATER_RHO_MILD;   // mild by default: things drift up or down slowly
function makeSim3(mj, R, n, opts = {}) {
  const L = 1.6, BASE = [0, 0, 2.2], TICK = 10, sl = L / n;
  let xml = make3dXml(R.xml['musc24_' + n], n);
  if (opts.water) { if (opts.waterDrag !== false) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>'); xml = xml.replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos'); }
  const POOL = []; if (opts.shapes !== false) for (const kd of KINDS3) for (let c = 0; c < 3; c++) POOL.push(kd); else for (let c = 0; c < R.K; c++) POOL.push(KINDS3[1]);
  const K = POOL.length;
  { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  const m = mj.MjModel.from_xml_string(typeof squishXml === 'function' ? squishXml(xml) : xml), d = new mj.MjData(m);   // squishXml: the page's soft-arm switch (absent in Node: hard, as trained)
  const bid = [], gid = [], jid = [], fb = [], fg = [], fdof = [];
  for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); jid.push(mj.mj_name2id(m, 3, 'j' + k), mj.mj_name2id(m, 3, 'k' + k)); }
  for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  const NJ = 2 * n, dof = jid.map(j => m.jnt_dofadr[j]), qa = jid.map(j => m.jnt_qposadr[j]), stiff = jid.map(j => m.jnt_stiffness[j]);
  // actuators in file order: mR 0..n-1, mL n..2n-1, suckers 2n..3n-1, mF 3n..4n-1, mB 4n..5n-1. Joint index h: 2k = j<k> (pair R/L), 2k+1 = k<k> (pair F/B)
  const pos = h => (h & 1) ? 3 * n + (h >> 1) : (h >> 1), neg = h => (h & 1) ? 4 * n + (h >> 1) : n + (h >> 1), SUCK = k => 2 * n + k;
  const G = [], MK = [], MC = []; for (let h = 0; h < NJ; h++) { const r = pos(h); G.push(m.actuator_gainprm[10 * r]); MK.push(-m.actuator_gainprm[10 * r + 1]); MC.push(-m.actuator_gainprm[10 * r + 2]); }
  const MOUTH = opts.mouth || [0.75, 0, 1.45], STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300;
  const S = { water: !!opts.water, n, m, d, t: 0, ball: [], held: -1, stage: 'reach', stageT: 0, grip: 0, tgt: [0, 0, 1.2], P: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, lostAt: null, lostT: -9, MOUTH,
    kp: 40, kd: 10, cc: 0.2, lead: 0.4, kpost: 0.03, limp: !!opts.limp, dims: 3, suck: new Array(n).fill(0), act: null, crossT: 0, catches: 0, reachR: 1.6 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, y: 0, z: 1.2, flow: 0, touched: false, tt: 0, noCatch: 0, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 0, 1] });
  S.points = 0; S.eatenBy = {}; S.kinds = KINDS3;
  function points() {   // base of each segment, then the tip
    const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]]), lb = bid[n - 1];
    P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 1] - d.xmat[9 * lb + 5] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P;
  }
  function sense() {
    const segBall = new Array(n).fill(-1), ballTouch = new Array(K).fill(false); let self = false;
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1], k1 = gid.indexOf(g1), k2 = gid.indexOf(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (k1 >= 0 && b2 >= 0) { segBall[k1] = b2; ballTouch[b2] = true; } if (k2 >= 0 && b1 >= 0) { segBall[k2] = b1; ballTouch[b1] = true; }
      if (k1 >= 0 && k2 >= 0) self = true;
      if (c.delete) c.delete();
    }
    return { segBall, ballTouch, self };
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1;   /* parked objects off-stage neither rise nor sink */ const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; if (S.held === i) S.held = -1; }
  S.dropBall = function (x, y, z, vx = 0, kind = null, yaw = 0) {
    const i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = y; d.qpos[a + 2] = z;
    { const c = Math.cos(yaw / 2), s2 = Math.sin(yaw / 2), h = Math.SQRT1_2; d.qpos[a + 3] = c * h; d.qpos[a + 4] = c * h; d.qpos[a + 5] = s2 * h; d.qpos[a + 6] = s2 * h; }   // lying flat, turned by yaw (rods lie across)
    for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, x, y, z, flow: vx, touched: false, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { for (let i = 0; i < K; i++) { const h = i === S.held; m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  S.kick = function (seed = 1) {   // a random gentle start pose
    let s = seed >>> 0; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    for (let h = 0; h < NJ; h++) d.qpos[qa[h]] = (r() - 0.5) * 0.3; mj.mj_forward(m, d); S.P = points();
  };
  S.step = function () {
    const P = S.P = points(), tip = P[n];
    const { segBall, ballTouch, self } = sense(); if (self) S.crossT++;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue; const p = ballPos(i); b.x = p[0]; b.y = p[1]; b.z = p[2]; { const fb2 = fb[i]; b.ax = [d.xmat[9 * fb2 + 2], d.xmat[9 * fb2 + 5], d.xmat[9 * fb2 + 8]]; }
      if (Math.abs(p[0]) > 3 || Math.abs(p[1]) > 3 || p[2] < -0.5 || p[2] > 2.6) { park(i); continue; }
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; }
      else if (b.touched && S.held !== i && dist(p, BASE) > LOSTR) { S.lostAt = p; S.lostT = S.t; park(i); S.lost++; }
      else if (b.touched && S.held !== i && S.t - b.tt > FADE) { park(i); S.faded++; } }
    // the ladder
    if (S.held >= 0 && !S.ball[S.held].on) S.held = -1;
    if (S.held < 0) { let hit = -1; for (let k = n >> 1; k < n; k++) { const i = segBall[k]; if (i >= 0 && S.ball[i].on && S.t >= S.ball[i].noCatch) hit = i; }
      if (hit >= 0) { S.held = hit; S.stageT = 0; S.grip = 0; S.catches++; } }
    let reflex = false;
    if (S.held >= 0) {
      const b = S.ball[S.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[k] === S.held) still = true;
      S.grip = still ? 0 : S.grip + 1; const bp = [b.x, b.y, b.z], dm = dist(bp, MOUTH);
      if (S.grip > 25) { S.held = -1; S.stage = 'reach'; }
      else if (S.stageT > CARRYMAX) { b.noCatch = S.t + 3; S.held = -1; S.stage = 'reach'; S.dropped++; }
      else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(S.held); S.held = -1; S.eaten++; S.stage = 'eat'; S.stageT = 0; }
      else { S.stage = 'mouth'; reflex = true; let g = [tip[0] + MOUTH[0] - b.x, tip[1] + MOUTH[1] - b.y, tip[2] + MOUTH[2] - b.z]; const r = dist(g, BASE); if (r > 1.45) g = g.map((v, a) => BASE[a] + (v - BASE[a]) * 1.45 / r); g[2] = Math.min(g[2], 2.0); S.tgt = g; }
    }
    if (S.held < 0) {
      let best = -1, bd = 1e9; for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on || dist([b.x, b.y, b.z], BASE) > S.reachR) continue; const dd = dist([b.x, b.y, b.z], tip); if (dd < bd) { bd = dd; best = i; } }
      if (best >= 0) { const b = S.ball[best]; S.tgt = [b.x + (b.flow || 0) * S.lead, b.y, b.z]; if (S.stage !== 'eat' || S.stageT > 40) S.stage = 'reach'; }
      else if (S.fixTgt) { S.stage = 'reach'; S.tgt = S.fixTgt; }   // tests: a fixed target
      else { S.stage = 'wait'; S.tgt = [0.35, 0, 1.0]; }
    }
    S.stageT++;
    // hand-written brain in 3-D: gravity comp + Jacobian-transpose spring + damping + a gentle pull to straight, split into muscle pairs
    const e = [S.tgt[0] - tip[0], S.tgt[1] - tip[1], S.tgt[2] - tip[2]], J = [];
    let v = [0, 0, 0];
    for (let h = 0; h < NJ; h++) { const j = jid[h], ax = [d.xaxis[3 * j], d.xaxis[3 * j + 1], d.xaxis[3 * j + 2]], an = [d.xanchor[3 * j], d.xanchor[3 * j + 1], d.xanchor[3 * j + 2]], r = [tip[0] - an[0], tip[1] - an[1], tip[2] - an[2]];
      const Jh = [ax[1] * r[2] - ax[2] * r[1], ax[2] * r[0] - ax[0] * r[2], ax[0] * r[1] - ax[1] * r[0]]; J.push(Jh); const qd = d.qvel[dof[h]]; v = [v[0] + Jh[0] * qd, v[1] + Jh[1] * qd, v[2] + Jh[2] * qd]; }
    S.act = [];
    for (let h = 0; h < NJ; h++) {
      const q0 = d.qpos[qa[h]], v0 = d.qvel[dof[h]], Jh = J[h];
      let tau = d.qfrc_bias[dof[h]] - d.qfrc_gravcomp[dof[h]] + stiff[h] * q0 + G[h] * (S.kp * (Jh[0] * e[0] + Jh[1] * e[1] + Jh[2] * e[2]) - S.kd * (Jh[0] * v[0] + Jh[1] * v[1] + Jh[2] * v[2])) / L - S.kpost * G[h] * q0;
      tau = Math.max(-G[h], Math.min(G[h], tau));
      let sg = S.cc, dl = 0; for (let it = 0; it < 2; it++) { dl = (tau + MK[h] * sg * q0 + MC[h] * sg * v0) / G[h]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
      const a1 = Math.max(0, Math.min(1, (sg + dl) / 2)), a2 = Math.max(0, Math.min(1, (sg - dl) / 2)); d.ctrl[pos(h)] = a1; d.ctrl[neg(h)] = a2; S.act.push([a1, a2]);
    }
    for (let k = 0; k < n; k++) { S.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[SUCK(k)] = S.suck[k]; }
    if (S.limp) { for (let i = 0; i < m.nu; i++) d.ctrl[i] = 0; S.suck.fill(0); S.act = S.act.map(() => [0, 0]); }
    ballBits();
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const vv = fdof[i]; d.qvel[vv] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[vv + k] = 0; else d.qvel[vv + 1] = 0; } }   // in water a drifting object still rises or sinks
    for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    S.t += TICK * 0.002; S.P = points();
    return S;
  };
  S.free = function () { try { d.delete(); m.delete(); } catch (e) {} };
  mj.mj_forward(m, d); S.P = points();
  return S;
}
