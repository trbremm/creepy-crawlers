// Contact school in the browser: the same world and cell as walk/tentcontact.py (lessons 5-7), on MuJoCo WASM.
//   const CT = makeContact(mj, CELLS);  const W = CT.world(16, object, {halo: 0.10, tugx: 0, aim: false});  const C = CT.cell('wrap', 16);
//   each tick (0.02 s):  const a = C.act(W); W.step(a.aR, a.aL, a.suck);
// object: {shape 0 round | 1 square | 2 long, size, rot, side +1/-1, d0, v, u, vz, tug_f, tug_a, tgt_r, tgt_a}
function makeContact(mj, CELLS) {
  const K = CELLS.const, HID = K.HID, NOUT = K.NOUT, DTT = K.DTT, SUB = K.SUB, JMAX = K.JMAX, LENGTH = K.LENGTH, BASEZ = K.BASEZ;
  const f4 = x => x.toFixed(4);
  function objGeom(p) {
    const c = 'contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"', s = p.size, rot = p.rot;
    if (p.shape === 0) return `<geom name="obj" type="cylinder" size="${f4(s)} 0.05" euler="1.5708 0 0" mass="0.1" ${c}/>`;
    if (p.shape === 1) return `<geom name="obj" type="box" size="${f4(s)} 0.05 ${f4(s)}" euler="0 ${f4(rot)} 0" mass="0.1" ${c}/>`;
    const ux = s * Math.cos(rot), uz = -s * Math.sin(rot);
    return `<geom name="obj" type="capsule" fromto="${f4(-ux)} 0 ${f4(-uz)} ${f4(ux)} 0 ${f4(uz)}" size="${f4(0.5 * s)}" mass="0.1" ${c}/>`;
  }

  function world(n, p, opts = {}) {
    const HALO = opts.halo ?? 0.10, FIELD = HALO > 0, TUGX = opts.tugx || 0, AIM = !!opts.aim, TUG_AFTER = Math.round(1.0 / DTT);
    const ox = p.side * p.d0, oz = BASEZ - p.u * LENGTH;
    const xml = CELLS.xml[n].replace('</worldbody>', `<body name="obj" pos="${f4(ox)} 0 ${f4(oz)}" gravcomp="1"><joint name="oj" type="free" damping="0.6"/>${objGeom(p)}</body></worldbody>`);
    const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
    const bid = [], gidx = new Map();
    for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gidx.set(mj.mj_name2id(m, 5, 'g' + k), k); }
    const ob = mj.mj_name2id(m, 1, 'obj'), og = mj.mj_name2id(m, 5, 'obj'), jn = m.body_jntadr[ob], qa = m.jnt_qposadr[jn], va = m.jnt_dofadr[jn];
    const c6 = new mj.DoubleBuffer(6), ft = new mj.DoubleBuffer(6), sl = LENGTH / n;
    const V = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => i === j ? 0 : Math.pow(0.5, Math.abs(i - j) * sl / 0.2)));
    const z2 = () => Array.from({ length: n }, () => [0, 0]);
    const W = { n, p, m, d, bid, ob, og, tick: 0, touched: false, tTouch: null, tugOn: false, pres: z2(), selfp: z2(), field: z2(), vic: z2(), aim: z2(), suck: new Array(n).fill(0), tsegs: [], nself: 0, npatch: 0,
      vel: [-p.side * p.v, 0, p.vz], tArr: Math.round((p.d0 - 0.05) / p.v / DTT), halo: HALO,
      tgt: [(p.tgt_r ?? 1) * Math.sin(p.tgt_a ?? 0), BASEZ - (p.tgt_r ?? 1) * Math.cos(p.tgt_a ?? 0)] };
    mj.mj_forward(m, d);
    const loc0 = (b, x, y, z) => { const o = 9 * b, px = d.xpos[3 * b], py = d.xpos[3 * b + 1], pz = d.xpos[3 * b + 2]; return d.xmat[o] * (x - px) + d.xmat[o + 3] * (y - py) + d.xmat[o + 6] * (z - pz); };
    W.step = function (aR, aL, suck) {
      for (let k = 0; k < n; k++) { d.ctrl[k] = aR[k]; d.ctrl[n + k] = aL[k]; d.ctrl[2 * n + k] = suck ? suck[k] : 0; W.suck[k] = suck ? suck[k] : 0; }
      W.tick++;
      if (TUGX > 0 && W.tTouch !== null && W.tick - W.tTouch >= TUG_AFTER) {      // the stream tugs the object back the way it came, give or take tug_a
        const F = TUGX * (p.tug_f || 0), a = p.tug_a || 0; d.xfrc_applied[6 * ob] = F * p.side * Math.cos(a); d.xfrc_applied[6 * ob + 1] = 0; d.xfrc_applied[6 * ob + 2] = F * Math.sin(a); W.tugOn = true;
      }
      for (let s = 0; s < SUB; s++) {
        if (!W.touched) { d.qvel[va] = W.vel[0]; d.qvel[va + 1] = W.vel[1]; d.qvel[va + 2] = W.vel[2]; }      // the stream carries it until the first touch
        d.qpos[qa + 1] = 0; d.qvel[va + 1] = 0; d.qvel[va + 3] = 0; d.qvel[va + 5] = 0;                          // the object stays in the arm's plane
        mj.mj_step(m, d);
      }
      const pres = z2(), selfp = z2(), patches = new Set(), selfs = new Set();
      for (let i = 0; i < d.ncon; i++) {
        const c = d.contact.get(i), g = [c.geom[0], c.geom[1]], pos = [c.pos[0], c.pos[1], c.pos[2]]; if (c.delete) c.delete();
        for (let o = 0; o < 2; o++) {
          const me = g[o], other = g[1 - o];
          if (gidx.has(me) && (other === og || gidx.has(other))) {
            const k = gidx.get(me), s = loc0(bid[k], pos[0], pos[1], pos[2]) > 0 ? 0 : 1; mj.mj_contactForce(m, d, i, c6); const f = Math.abs(c6.GetView()[0]);
            if (other === og) { pres[k][s] += f; patches.add(k * 2 + s); } else { selfp[k][s] += f; selfs.add(k); }
          }
        }
      }
      if (patches.size) { W.touched = true; if (W.tTouch === null) W.tTouch = W.tick; }
      if (AIM) {      // target minus object, in every segment's own frame, squashed at half a metre
        const dx = W.tgt[0] - d.xpos[3 * ob], dz = W.tgt[1] - d.xpos[3 * ob + 2];
        for (let k = 0; k < n; k++) { const o = 9 * bid[k]; W.aim[k] = [Math.tanh((d.xmat[o] * dx + d.xmat[o + 6] * dz) / 0.5), Math.tanh((d.xmat[o + 2] * dx + d.xmat[o + 8] * dz) / 0.5)]; }
      }
      const field = z2();
      if (FIELD) for (const [gi, k] of gidx) {      // the touch-through layer: 0 at its edge, 1 at the surface
        const dm = mj.mj_geomDistance(m, d, gi, og, HALO, ft);
        if (dm < HALO) { const v = ft.GetView(), b = bid[k], l = dm > 0 ? loc0(b, v[3], v[4], v[5]) : loc0(b, d.xpos[3 * ob], d.xpos[3 * ob + 1], d.xpos[3 * ob + 2]); field[k][l > 0 ? 0 : 1] = Math.min(1, 1 - dm / HALO); }
      }
      const pin = pres.map((r, k) => [Math.max(Math.tanh(r[0] / 2), field[k][0]), Math.max(Math.tanh(r[1] / 2), field[k][1])]);
      W.vic = V.map(row => { let a = 0, b = 0; for (let j = 0; j < n; j++) { a += row[j] * pin[j][0]; b += row[j] * pin[j][1]; } return [Math.tanh(a), Math.tanh(b)]; });
      W.pres = pres; W.selfp = selfp; W.field = field; W.pin = pin; W.nself = selfs.size; W.npatch = patches.size; W.tsegs = [...new Set([...patches].map(x => x >> 1))].sort((a, b) => a - b);
      return patches.size;
    };
    W.pin = z2();
    W.points = function () {      // x, z of the base, every joint and the tip
      const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), b = bid[n - 1], o = 9 * b; P.push([d.xpos[3 * b] - d.xmat[o + 2] * sl, d.xpos[3 * b + 2] - d.xmat[o + 8] * sl]); return P;
    };
    W.obj = function () { const o = 9 * ob; return { x: d.xpos[3 * ob], z: d.xpos[3 * ob + 2], rot: Math.atan2(-d.xmat[o + 6], d.xmat[o]) }; };
    W.free = function () { try { c6.delete(); ft.delete(); d.delete(); m.delete(); } catch (e) {} };
    return W;
  }

  function cell(name, n, opts = {}) {
    const C = CELLS.cells[name], th = C.theta, NIN = C.nin, SUCK = opts.suck ?? (name === 'grab' || name.startsWith('deliver')), MIRROR = !!opts.mirror;
    let i = 0; const W1 = [], b1 = [], W2 = [], b2 = [];
    for (let h = 0; h < HID; h++) { W1.push(th.slice(i, i + NIN)); i += NIN; } for (let h = 0; h < HID; h++) b1.push(th[i++]);
    for (let o = 0; o < NOUT; o++) { W2.push(th.slice(i, i + HID)); i += HID; } for (let o = 0; o < NOUT; o++) b2.push(th[i++]);
    let up = [], down = [], own = []; const reset = () => { up = Array.from({ length: n }, () => [0, 0]); down = Array.from({ length: n }, () => [0, 0]); own = Array.from({ length: n }, () => [0, 0]); }; reset();
    const fwd = x => { const hd = new Array(HID); for (let h = 0; h < HID; h++) { let a = b1[h]; const w = W1[h]; for (let j = 0; j < NIN; j++) a += w[j] * x[j]; hd[h] = Math.tanh(a); } const o = new Array(NOUT); for (let k = 0; k < NOUT; k++) { let a = b2[k]; const w = W2[k]; for (let h = 0; h < HID; h++) a += w[h] * hd[h]; o[k] = a; } return o; };
    const sg = u => 1 / (1 + Math.exp(-(u - 2)));
    return { name, reset, nin: NIN,
      act(W) {
        const d = W.d, aR = new Array(n), aL = new Array(n), suck = SUCK ? new Array(n) : null, nu = [], nd = [], no = [];
        for (let k = 0; k < n; k++) {
          const q = d.qpos[k] / JMAX, v = Math.tanh(d.qvel[k] / 5); let p = W.pin[k], vic = W.vic[k]; const sf = [Math.tanh(W.selfp[k][0] / 2), Math.tanh(W.selfp[k][1] / 2)];
          if (MIRROR) { p = [p[1], p[0]]; vic = [vic[1], vic[0]]; }      // operation: the touch is reported on the other side
          const ab = k > 0 ? down[k - 1] : [0, 0], be = k < n - 1 ? up[k + 1] : [0, 0], ow = own[k], am = W.aim[k];
          const xa = [-q, -v, p[0], p[1], ab[0], ab[1], be[0], be[1], ow[0], ow[1], 1, vic[0], vic[1], sf[0], sf[1], am[0], am[1]];
          const xb = [q, v, p[1], p[0], ab[1], ab[0], be[1], be[0], ow[1], ow[0], 1, vic[1], vic[0], sf[1], sf[0], -am[0], am[1]];
          const oa = fwd(xa), ob = fwd(xb);
          nu.push([Math.tanh(oa[1]), Math.tanh(ob[1])]); nd.push([Math.tanh(oa[2]), Math.tanh(ob[2])]); no.push([Math.tanh(oa[3]), Math.tanh(ob[3])]);
          aR[k] = sg(ob[0]); aL[k] = sg(oa[0]); if (suck) suck[k] = Math.max(0, Math.tanh(0.5 * (oa[4] + ob[4])));
        }
        up = nu; down = nd; own = no;
        return { aR, aL, suck };
      } };
  }
  return { world, cell, K };
}
if (typeof module !== 'undefined') module.exports = { makeContact };
