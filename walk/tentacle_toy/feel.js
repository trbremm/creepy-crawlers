// Feel, then grab (the tentacle thread's tentfeel.py, tenttouch.py, tentcomb.py; LOG_tentacle.md 2026-12-05 / 06). Plain script: the page
// inlines it; Node evaluates it. Everything the arm does here is learned:
//   touch school   one small cell on every segment (a GRU on its own 16 pressure points plus its two neighbours' messages) guesses
//                  which segment is touched, on which side, what shape and size, and draws what it imagines (24 x 24). 16 segments.
//   bend cell      one shared cell (16 units, 408 numbers) that copied a scale-free local rule on 8, 12 and 16 segments: joints just
//                  below the touch curl towards the touched side, every joint holds itself against gravity. Its only touch input is the
//                  touch school's guess (where the touch ends relative to this joint, the side, its own segment length).
// The world is the same as in training: the object is pressed in (1.8 s, the arm only feels), the hand holds it for 1 s while the arm
// acts, then lets go for 2 s. Suckers are off, so the arm has to hold the object by its shape.
// Port (2026-12-08, walk/tentport.py): with FW.port, the two cells can instead meet at a standard port: the touch cells write a smooth
// touch spot into one slot per segment, and a port bend cell reads only its own slot. Nothing hand-written passes between them.
// Field port (2026-12-08, walk/tentfield.py + tentfield_es.py): with FW.field, each touch cell instead drives a ring of 16 points; the
// ring's field (an arrow: which side, how sure) is written back by a hand-written port slice as a clean ring at even angles, and an
// ES fine-tuned field bend cell reads only its own segment's ring.
// Parity with Python is checked in Node (feelparity.mjs; the port: portparity.mjs; the field port: fieldparity.mjs).
function makeFeel(mj, FW, opts = {}) {
  const N = 16, L = 1.6, SL = L / N, BASEZ = 2.2, JMAX = 1.2, R0 = 0.05, R1 = 0.018, KP = 8, HS = 0.01, TICK = 10, DTT = 0.02, TA = 1.0, TB = 2.0, MASS = 0.1, REACH = 0.4;
  const T_APP = 0.4, T_LIGHT = 0.3, T_LHOLD = 0.3, T_PRESS = 0.4, T_HOLD = 0.4, NT = Math.round((T_APP + T_PRESS + T_HOLD + T_LIGHT + T_LHOLD) / DTT), NOISE = 0.0002;
  const radii = Array.from({ length: N }, (_, k) => R0 + (R1 - R0) * k / (N - 1)), SEGS = []; for (let k = 0; k < N; k++) if (k * SL >= 0.2 - 1e-9 && k * SL < 1.2 - 1e-9) SEGS.push(k);
  const SHAPES = ['round', 'square', 'long'];
  const F64 = o => { const r = {}; for (const k in o) r[k] = Float64Array.from(o[k]); return r; }, WB = F64(FW.bend), WT = F64(FW.touch), PORT = !!FW.port, WH = PORT ? F64(FW.port.head) : null, WPB = PORT ? F64(FW.port.bend) : null;
  const FIELD = !!FW.field, WFH = FIELD ? F64(FW.field.head) : null, WFB = FIELD ? F64(FW.field.bend) : null, K = 16, CK = Float64Array.from({ length: K }, (_, k) => Math.cos(2 * Math.PI * k / K)), SK = Float64Array.from({ length: K }, (_, k) => Math.sin(2 * Math.PI * k / K));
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
  // touchPort: the standard port (walk/tentport.py, 2026-12-08). Each segment's touch cell writes its own slot from its own state only
  // (a small head, 48 -> 16 -> 2): a smooth spot (0.1 m wide) where it thinks the touch is, and the spot times the side. Returns N x 2.
  function touchPort(B) { const h = B.h, out = new Float64Array(N * 2), hid = new Float64Array(16);
    for (let k = 0; k < N; k++) { for (let o = 0; o < 16; o++) { let s = WH.f_0_bias[o]; for (let i = 0; i < H; i++) s += WH.f_0_weight[o * H + i] * h[k * H + i]; hid[o] = Math.tanh(s); }
      for (let o = 0; o < 2; o++) { let s = WH.f_2_bias[o]; for (let i = 0; i < 16; i++) s += WH.f_2_weight[o * 16 + i] * hid[i]; out[k * 2 + o] = Math.tanh(s); } }
    return out; }
  // touchField: the field port's sender (walk/tentfield.py RingHead). Each segment's touch cell drives its own ring of 16 points (activities
  // a = tanh(W tanh(W h + b) + b), at learned angles th); the ring's field is m = (2/16) sum a (cos th, sin th). Returns { m: N x 2, a: N x 16 }.
  function touchField(B) { const h = B.h, m = new Float64Array(N * 2), act = new Float64Array(N * K), hid = new Float64Array(16);
    for (let k = 0; k < N; k++) { for (let o = 0; o < 16; o++) { let s = WFH.f_0_bias[o]; for (let i = 0; i < H; i++) s += WFH.f_0_weight[o * H + i] * h[k * H + i]; hid[o] = Math.tanh(s); }
      for (let j = 0; j < K; j++) { let s = WFH.f_2_bias[j]; for (let i = 0; i < 16; i++) s += WFH.f_2_weight[j * 16 + i] * hid[i]; const a = Math.tanh(s); act[k * K + j] = a; m[2 * k] += 2 / K * a * Math.cos(WFH.th[j]); m[2 * k + 1] += 2 / K * a * Math.sin(WFH.th[j]); } }
    return { m, a: act }; }
  // fieldRing: the port slice (hand-written, not trained): a field written back as a clean ring at even angles, p_k = m_x cos th_k + m_y sin th_k
  function fieldRing(m) { const r = new Float64Array(N * K); for (let k = 0; k < N; k++) for (let j = 0; j < K; j++) r[k * K + j] = m[2 * k] * CK[j] + m[2 * k + 1] * SK[j]; return r; }
  // the bend cell's touch inputs (X[12..14]) and its weights. G: { seg, side } -> the old hand-written glue (where the touch ends relative to
  // this joint / 0.4 m, the side, segment length; every cell is told the same guess); G: { port, on } -> the port: this segment's own slot
  // (zeros until tick `on`) and its segment length, read by the port bend cell (tport_bend_1_trk), which never sees the guess.
  // G: { field, on } -> the field port: this segment's clean ring of 16 (zeros until tick `on`), segment length, 1 (X[12..29]), read by
  // the field bend cell.
  function bendIn(G, k, t, X) {
    if (G && G.field) { const live = t >= (G.on || 0), r = G.ring || (G.ring = fieldRing(G.field)); for (let j = 0; j < K; j++) X[12 + j] = live ? r[k * K + j] : 0; X[12 + K] = SL / 0.2; X[13 + K] = 1; return WFB; }
    X[15] = 1;
    if (G && G.port) { const live = t >= (G.on || 0); X[12] = live ? G.port[2 * k] : 0; X[13] = live ? G.port[2 * k + 1] : 0; X[14] = SL / 0.2; return WPB; }
    const zend = G ? (G.seg + 1) * SL : 0; X[12] = G ? (k * SL - zend) / REACH : 0; X[13] = G ? G.side : 0; X[14] = G ? SL / 0.2 : 0; return WB; }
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
    W.tick = function (G) {      // G: { seg, side } (the touch school's guess, or the truth; old glue), { port, on } (the port), { field, on } (the field port), or null for no touch sense
      const own = new Float64Array(N * 6), ct = contacts(); let a = 0;
      for (let k = 0; k < N; k++) { a += d.qpos[k]; own[k * 6] = d.qpos[k] / JMAX; own[k * 6 + 1] = Math.tanh(d.qvel[k] / 5); own[k * 6 + 2] = Math.sin(a); own[k * 6 + 3] = Math.cos(a); own[k * 6 + 4] = d.ncon ? Math.tanh(ct.touch[k] / 5) : 0; }
      const up2 = new Float64Array(N * 3), down2 = new Float64Array(N * 3), X = new Float64Array(14 + K), hid = new Float64Array(16);
      for (let k = 0; k < N; k++) { for (let i = 0; i < 6; i++) X[i] = own[k * 6 + i]; for (let i = 0; i < 3; i++) { X[6 + i] = k > 0 ? W.down[(k - 1) * 3 + i] : 0; X[9 + i] = k < N - 1 ? W.up[(k + 1) * 3 + i] : 0; }
        const WB = bendIn(G, k, W.t, X), ni = WB.l1_weight.length / 16;
        for (let o = 0; o < 16; o++) { let s = WB.l1_bias[o]; for (let i = 0; i < ni; i++) s += WB.l1_weight[o * ni + i] * X[i]; hid[o] = Math.tanh(s); }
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
  // ---- for a moving, curved arm (the four-arm game): the same two cells, used through three operations, nothing retrained
  // skinOf: what the 16 pressure points of every segment read for one object, on the arm as it lies now. P: the joints and the tip (N + 1
  // points); dist(x, z): the object's signed distance. Side + is the side that is +x on a hanging arm.
  function skinOf(P, dist) { const out = new Float64Array(N * 2 * KP); let any = false;
    for (let k = 0; k < N; k++) { const dx = P[k + 1][0] - P[k][0], dz = P[k + 1][1] - P[k][1], l = Math.hypot(dx, dz) || 1, ax = [dx / l, dz / l], lat = [-ax[1], ax[0]];
      for (let j = 0; j < KP; j++) { const a = (j + 0.5) / KP, rr = radii[k] + (radii[Math.min(k + 1, N - 1)] - radii[k]) * a + HS, cx = P[k][0] + dx * a, cz = P[k][1] + dz * a;
        for (let sd = 0; sd < 2; sd++) { const sg = sd ? -1 : 1, pen = Math.max(0, -dist(cx + sg * lat[0] * rr, cz + sg * lat[1] * rr)); if (pen > 0) { out[(k * 2 + sd) * KP + j] = Math.log1p(1000 * pen); any = true; } } } }
    return any ? out : null; }
  // replay: ONE skin reading played to the touch cells as if it were a whole trained press (20 quiet readings, then that reading held).
  // Read live, the cells know the side only after 0.4-0.8 s of contact; replayed, a reading taken 0.06 s after first contact gives the
  // side in 96% and the segment within one in 97% (300 test touches).
  let QUIET = null;
  function replay(skin, hold = 70) { if (!QUIET) { const B0 = touchNew(), z = new Float64Array(N * 2 * KP); for (let t = 0; t < 20; t++) touchStep(B0, z); QUIET = B0.h; }
    const B = { h: Float64Array.from(QUIET), t: 20 }; for (let t = 0; t < hold; t++) touchStep(B, skin); return touchRead(B, false); }
  // bendStep: the bend cell on every segment. own: N x 6 senses (angle / 1.2, tanh(speed / 5), sin and cos of the angle from the arm's
  // rest heading, tanh(force / 5), 0); G: { seg, side } or null; st: { up, down } messages. Returns the two muscle commands per segment.
  function bendStep(own, G, st) { const up2 = new Float64Array(N * 3), down2 = new Float64Array(N * 3), X = new Float64Array(14 + K), hid = new Float64Array(16), aR = new Float64Array(N), aL = new Float64Array(N);
    for (let k = 0; k < N; k++) { X.fill(0); for (let i = 0; i < 6; i++) X[i] = own[k * 6 + i]; for (let i = 0; i < 3; i++) { X[6 + i] = k > 0 ? st.down[(k - 1) * 3 + i] : 0; X[9 + i] = k < N - 1 ? st.up[(k + 1) * 3 + i] : 0; }
      const WX = bendIn(G, k, 1e9, X), ni = WX.l1_weight.length / 16;      // G: { seg, side } -> the old cell and glue; G: { field } -> the field bend cell on its clean ring
      for (let o = 0; o < 16; o++) { let v = WX.l1_bias[o]; for (let i = 0; i < ni; i++) v += WX.l1_weight[o * ni + i] * X[i]; hid[o] = Math.tanh(v); }
      const o8 = new Float64Array(8); for (let o = 0; o < 8; o++) { let v = WX.l2_bias[o]; for (let i = 0; i < 16; i++) v += WX.l2_weight[o * 16 + i] * hid[i]; o8[o] = Math.tanh(v); }
      aR[k] = (o8[0] + 1) / 2; aL[k] = (o8[1] + 1) / 2; for (let i = 0; i < 3; i++) { up2[k * 3 + i] = o8[2 + i]; down2[k * 3 + i] = o8[5 + i]; } }
    st.up = up2; st.down = down2; return { aR, aL }; }
  // ---- the drum touch skin (walk/tentskin_drum.py, PR 44; exported by feel_ref/export_drum.py into feel.json 'drum').
  // Skin cells every S metres along the arm, whatever the number of muscle segments; each reads KT = 4 pressure points per side over its own
  // patch. The trained part is a local cell per skin cell (8 readings -> 16 tanh -> 2; f(x) - f(0), so an untouched cell says exactly 0):
  // q = |o0| how much is pressed, side = tanh(4 o1). The spread is not trained: the heat kernel exp(t L) of the skin chain (links 1/s^2,
  // reflecting ends), t = W^2 / 2, a 10 cm spot in metres at any spacing. Its eigenvectors are cosines, so the kernel is written in closed
  // form here (Python takes it from numpy's eigh; the check compares them). field_x = sqrt(2 pi) W (q s side) K / (sum q s) / s, field_y = 0.
  // Each muscle segment reads the field at its centre (linear interpolation), as the port slice does in Python.
  const DR = FW.drum || null, DRUM = !!DR, DKT = DR ? DR.KT : 4, DWID = DR ? DR.W : 0.1, DWS = DR ? Object.fromEntries(Object.entries(DR.seeds).map(([g, w]) => [g, F64(w)])) : null;
  const drumRad = z => DR.R0 + (DR.R1 - DR.R0) * Math.min(1, Math.max(0, z / DR.L)), DKER = {};
  function drumCells(S) { const nc = Math.round(DR.L / S), s = DR.L / nc, zc = Float64Array.from({ length: nc }, (_, c) => (c + 0.5) * s); return { nc, s, zc }; }
  function drumKernel(nc, s) { const key = nc; if (DKER[key]) return DKER[key];
    const t = DWID * DWID / 2, Kt = new Float64Array(nc * nc), lam = Array.from({ length: nc }, (_, m) => Math.exp(-t * 2 / (s * s) * (1 - Math.cos(Math.PI * m / nc))));
    for (let i = 0; i < nc; i++) for (let j = 0; j < nc; j++) { let v = 0; for (let m = 0; m < nc; m++) v += lam[m] * (m ? 2 / nc : 1 / nc) * Math.cos(Math.PI * m * (i + 0.5) / nc) * Math.cos(Math.PI * m * (j + 0.5) / nc); Kt[i * nc + j] = v; }
    return (DKER[key] = Kt); }
  function drumLocal(w, x, o) { const h = new Float64Array(16), z = new Float64Array(16), ni = 2 * DKT;    // o = f(x) - f(0)
    for (let a = 0; a < 16; a++) { let v = w.f_0_bias[a]; for (let i = 0; i < ni; i++) v += w.f_0_weight[a * ni + i] * x[i]; h[a] = Math.tanh(v); z[a] = Math.tanh(w.f_0_bias[a]); }
    for (let b = 0; b < 2; b++) { let v = 0; for (let a = 0; a < 16; a++) v += w.f_2_weight[b * 16 + a] * (h[a] - z[a]); o[b] = v; } return o; }
  // drumField: one skin reading (nc x 2 KT: side 0 points, then side 1) -> { cells: field_x per skin cell, seg: N x 2 at the segment centres, q, side }
  function drumField(skin, S, seed = 1) { const { nc, s, zc } = drumCells(S), w = DWS[seed], Kt = drumKernel(nc, s), q = new Float64Array(nc), sd = new Float64Array(nc), o = new Float64Array(2), x = new Float64Array(2 * DKT); let M = 1e-6;
    for (let c = 0; c < nc; c++) { for (let i = 0; i < 2 * DKT; i++) x[i] = skin[c * 2 * DKT + i]; drumLocal(w, x, o); q[c] = Math.abs(o[0]); sd[c] = Math.tanh(4 * o[1]); M += q[c] * s; }
    const cells = new Float64Array(nc), A = Math.sqrt(2 * Math.PI) * DWID / M / s;
    for (let i = 0; i < nc; i++) { let v = 0; for (let j = 0; j < nc; j++) v += q[j] * s * sd[j] * Kt[i * nc + j]; cells[i] = A * v; }
    const seg = new Float64Array(N * 2);
    for (let k = 0; k < N; k++) { const z = (k + 0.5) * SL; let v; if (z <= zc[0]) v = cells[0]; else if (z >= zc[nc - 1]) v = cells[nc - 1]; else { const f = z / s - 0.5, c = Math.floor(f); v = cells[c] + (cells[c + 1] - cells[c]) * (f - c); } seg[2 * k] = v; }
    return { cells, seg, q, side: sd, zc }; }
  // drumSkinOf: what the skin cells of spacing S read on the arm as it lies now (P: the N + 1 joints and tip; dist: the object's signed
  // distance). Side 0 is the side that is +x on a hanging arm, as in skinOf. null if nothing touches.
  function drumSkinOf(P, dist, S) { const { nc, s, zc } = drumCells(S), out = new Float64Array(nc * 2 * DKT); let any = false;
    for (let c = 0; c < nc; c++) for (let j = 0; j < DKT; j++) { const z = zc[c] + ((j + 0.5) / DKT - 0.5) * s, k = Math.min(N - 1, Math.max(0, Math.floor(z / SL))), a = z / SL - k;
      const dx = P[k + 1][0] - P[k][0], dz = P[k + 1][1] - P[k][1], l = Math.hypot(dx, dz) || 1, lat = [-dz / l, dx / l], cx = P[k][0] + dx * a, cz = P[k][1] + dz * a, rr = drumRad(z) + DR.HS;
      for (let sd = 0; sd < 2; sd++) { const sg = sd ? -1 : 1, pen = Math.max(0, -dist(cx + sg * lat[0] * rr, cz + sg * lat[1] * rr)); if (pen > 0) { out[c * 2 * DKT + sd * DKT + j] = Math.log1p(1000 * pen); any = true; } } }
    return any ? out : null; }
  return { PORT, touchPort, FIELD, touchField, fieldRing, K, N, SL, L, BASEZ, NT, TA, TB, DTT, SHAPES, SEGS, radii, sdf, sample, press, touchNew, touchStep, touchRead, world, SKX, SKZ, KP, HS, skinOf, replay, bendStep, bendIn, DRUM, drumCells, drumKernel, drumField, drumSkinOf };
}
