// The kraken: a mantle that jets through a steerable funnel and eight sucker arms round a mouth, in simple water.
// grow(card, shape)  -> plan (mantle, arms, funnel, mass) from the body card and kraken/kraken.shape.json
// Body               -> the water of water/web/water.js (drag on every piece, the body's own shape changes push it)
//                       plus mass: momentum carries the kraken between squeezes (inertia: false gives the old drag-only water)
// Brain              -> grown pulse ring (kraken/grown/clock16) for the mantle, shelf Seer for sight, one shelf relay
//                       cord per arm for the curl; a birth trial read by its own statocyst sets the funnel's sign and size
// day(...)           -> one minute in a lagoon with shrimp that dart away from anything that comes near
// Loads in the browser (window.KRAKEN, after libbug.js, seebug.js, water.js) and in Node (require).
(function (root) {
  'use strict';
  const TAU = 2 * Math.PI, clip = (v, a, b) => Math.max(a, Math.min(b, v));
  const KC = { DT: 0.02, CN: 1.0, CT: 0.35, BMAX: 1.0, R: 10, NPREY: 8, NEYE: 12,
               SHRIMP: { swim: 0.3, dart: 2.5, fade: 0.3, wary: 0.4, rest: 3.0 } };

  function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---------------------------------------------------------------- grow: card + shape -> plan
  function grow(card, shape) {
    const problems = [], A = shape.arms, M = shape.mantle, cr = shape.crown.radius;
    if (card.body.segments !== A.pieces) problems.push(`card: ${card.body.segments} pieces per arm, shape: ${A.pieces}`);
    for (const port of ['skin', 'arm_bends', 'suckers']) {
      const p = card.senses[port] || card.actions[port];
      if (!p || p.size !== A.count * A.pieces) problems.push(`${port}: ${p && p.size} elements for ${A.count} arms x ${A.pieces} pieces`);
    }
    if (card.senses.held.size !== A.count) problems.push(`held: ${card.senses.held.size} elements for ${A.count} arms`);
    if (card.senses.eye.size !== KC.NEYE) problems.push(`eye: ${card.senses.eye.size} directions, the shelf Seer reads ${KC.NEYE}`);
    const arms = [];
    for (let i = 0; i < A.count; i++) {
      const a = A.count === 1 ? 0 : -A.fan + 2 * A.fan * i / (A.count - 1);
      arms.push({ id: 'arm' + i, angle: a, left: a > 0, anchor: [cr * Math.cos(a), cr * Math.sin(a)], dir: a, n: A.pieces, L: A.piece_length,
        drag: Array.from({ length: A.pieces }, (_, k) => 1 - A.taper * k / Math.max(1, A.pieces - 1)) });
    }
    const mantle = Array.from({ length: 3 }, (_, k) => ({ at: [-(M.gap + M.length * (k + 0.5) / 3), 0], L: M.length / 3,
      cn: 1 + 2 * M.width * Math.sin(Math.PI * (k + 0.5) / 3) }));
    return { format: 'kraken-plan', version: 1, card: card.name, arms, mantle, mantleShape: M, crown: cr, mouth: [0, 0],
      funnel: { at: shape.funnel.at.slice(), axis: shape.funnel.axis === 'mirrored' ? -1 : 1 }, mass: Object.assign({}, shape.mass), problems };
  }

  // ---------------------------------------------------------------- the water
  const solve3 = (A, b) => {
    const M = A.map((r, i) => r.concat([b[i]]));
    for (let c = 0; c < 3; c++) { let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]];
      for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; } }
    const x = [0, 0, 0]; for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; } return x;
  };

  class Body {
    constructor(plan, { inertia = true, jetN = 6.0, funnelMax = 0.6 } = {}) {
      this.plan = plan; this.inertia = inertia; this.jetN = jetN; this.funnelMax = funnelMax; this.reset(); }
    reset(x = 0, y = 0, th = 0) {
      this.x = x; this.y = y; this.th = th; this.v = [0, 0]; this.w = 0; this.dist = 0;
      this.bends = this.plan.arms.map(a => new Array(a.n).fill(0)); this.prev = this.shape(); this.thrust = 0; }
    shape(bends = this.bends) {                          // every piece in the body frame: [centre, unit tangent, length, normal drag]
      const out = this.plan.mantle.map(m => [m.at, [1, 0], m.L, KC.CN * m.cn]);
      this.plan.arms.forEach((c, ci) => { let p = c.anchor.slice(), a = c.dir;
        for (let k = 0; k < c.n; k++) { a += bends[ci][k]; const t = [Math.cos(a), Math.sin(a)];
          out.push([[p[0] + t[0] * c.L / 2, p[1] + t[1] * c.L / 2], t, c.L, c.drag[k] * KC.CN]); p = [p[0] + t[0] * c.L, p[1] + t[1] * c.L]; } });
      return out; }
    world(p) { const c = Math.cos(this.th), s = Math.sin(this.th); return [this.x + c * p[0] - s * p[1], this.y + s * p[0] + c * p[1]]; }
    armPoints() { return this.plan.arms.map((c, ci) => { let p = c.anchor.slice(), a = c.dir; const pts = [this.world(p)];
      for (let k = 0; k < c.n; k++) { a += this.bends[ci][k]; p = [p[0] + c.L * Math.cos(a), p[1] + c.L * Math.sin(a)]; pts.push(this.world(p)); } return pts; }); }
    mouth() { return this.world(this.plan.mouth); }
    step({ bends, jet = 0, funnel = 0 }) {
      this.bends = bends.map(b => Array.from(b, v => clip(v, -KC.BMAX, KC.BMAX)));
      const nw = this.shape(), A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0], DT = KC.DT;
      for (let i = 0; i < nw.length; i++) {                // resistive force theory, as water.js
        const p0 = this.prev[i][0], [p, t, L, cn] = nw[i], w = [(p[0] - p0[0]) / DT, (p[1] - p0[1]) / DT];
        const D = [[L * (KC.CT * t[0] * t[0] + cn * (1 - t[0] * t[0])), L * (KC.CT - cn) * t[0] * t[1]], [L * (KC.CT - cn) * t[0] * t[1], L * (KC.CT * t[1] * t[1] + cn * (1 - t[1] * t[1]))]];
        const J = [[1, 0, -p[1]], [0, 1, p[0]]], Fl = [0, 1].map(r => [0, 1, 2].map(c => D[r][0] * J[0][c] + D[r][1] * J[1][c])), Fw = [D[0][0] * w[0] + D[0][1] * w[1], D[1][0] * w[0] + D[1][1] * w[1]];
        for (let c = 0; c < 3; c++) { A[0][c] += Fl[0][c]; A[1][c] += Fl[1][c]; A[2][c] += p[0] * Fl[1][c] - p[1] * Fl[0][c]; }
        b[0] -= Fw[0]; b[1] -= Fw[1]; b[2] -= p[0] * Fw[1] - p[1] * Fw[0];
      }
      // the jet: water squeezed out of the funnel pushes the other way; the funnel points back, turned by `funnel`
      const F = this.plan.funnel, al = F.axis * clip(funnel, -1, 1) * this.funnelMax, T = this.jetN * clip(jet, 0, 1);
      const Fx = T * Math.cos(al), Fy = T * Math.sin(al); b[0] += Fx; b[1] += Fy; b[2] += F.at[0] * Fy - F.at[1] * Fx; this.thrust = T;
      const c = Math.cos(this.th), s = Math.sin(this.th);
      if (this.inertia) {                                  // momentum: M (v - v_old) / dt = drag + thrust (implicit in v)
        const m = this.plan.mass.kg, I = this.plan.mass.turn, U0 = c * this.v[0] + s * this.v[1], V0 = -s * this.v[0] + c * this.v[1];
        A[0][0] += m / DT; A[1][1] += m / DT; A[2][2] += I / DT; b[0] += m * U0 / DT; b[1] += m * V0 / DT; b[2] += I * this.w / DT;
      }
      const [U, V, W] = solve3(A, b); this.prev = nw;
      this.v = [c * U - s * V, s * U + c * V]; this.w = W;
      this.x += this.v[0] * DT; this.y += this.v[1] * DT; this.th += W * DT; this.dist += Math.hypot(this.v[0], this.v[1]) * DT;
      return [U, V, W]; }
  }

  // ---------------------------------------------------------------- the brain
  // The grown pulse ring (same reading as docs/pillbug/grown.mjs grownClock): a spark runs round 8 cells and changes
  // sign at the seam, so one lap of 8 ticks is + and the next is -. Squeeze while the spark is +: 8 ticks on, 8 off.
  function grownClock(ring) {
    const names = Object.keys(ring).filter(n => /^c\d+$/.test(n)), link = n => ring[n].inputs.find(i => i && i.from);
    let cells = names.map(n => link(n).initial);
    const tick = () => { const out = names.map((n, i) => (ring[n].op === 'half' ? -cells[i] : cells[i])); cells = names.map(n => out[names.indexOf(link(n).from.split('.')[0])]); return out; };
    let out = tick();
    return { step() { out = tick(); return out; }, cells: () => out.slice(), squeeze: () => out.reduce((s, v) => s + v, 0) > 0 };
  }

  // genome: kraken/genome.json (+ .ring: the grown ring's nodes); mix: {bearing, steer, cord}; opts:
  //   cut: {eye, statocyst, clock, cord, reflex} switch one path off; belief: {sign, size} skips the trial (a restart or a typed control)
  //   steerMeans: +1 if a positive steer from the Seer asks for a counter-clockwise turn (a fact of the shelf parts, measured)
  // How far the fan of arms is closed (0 = fully spread, 1 = bundled ahead). 'beat': closes with the squeeze and opens on
  // the refill; 'pounce': as beat, but spreads wide while a shrimp is close in sight (eye > pounce level).
  function fanClose(kind, squeeze, sight) {
    if (kind === 'open') return 0.25; if (kind === 'shut') return 0.5;
    const beat = 0.5 * (1 - 0.5 * (1 - squeeze));
    if (kind === 'pounce' && sight > 0.9) return 0.0;
    return beat;
  }

  class Brain {
    constructor(genome, plan, mix, { cut = {}, belief = null, steerMeans = 1 } = {}) {
      const LB = root.LIBBUG, SB = root.SEEBUG;
      this.g = genome; this.plan = plan; this.cut = cut; this.steerMeans = steerMeans; this.t = 0;
      this.clock = grownClock(genome.ring); this.seer = new SB.Seer(mix.bearing, mix.steer, KC.NEYE);
      this.mix = mix; this.cords = plan.arms.map(a => new LB.Chain([[mix.cord, a.n]])); this.fetch = plan.arms.map(() => null); this.cprev = plan.arms.map(() => [0, 0]);
      this.belief = belief ? Object.assign({}, belief) : null; this.trial = { plus: 0, minus: 0, n: 0 };
      this.s0 = 0; this.u = 0; this.jet = 0; this.curl = plan.arms.map(a => new Array(a.n).fill(0)); this.gripping = plan.arms.map(a => new Array(a.n).fill(0));
    }
    get gain() { const b = this.belief; if (!b || !b.size) return 0; return this.steerMeans * this.g.funnel.want_rate / (b.sign * b.size) ; }
    step(sense) {
      const g = this.g, T = g.funnel.trial.ticks, cut = this.cut;
      const pulse = cut.clock ? null : this.clock.step(), squeeze = cut.clock ? 1 : (pulse.reduce((s, v) => s + v, 0) > 0 ? 1 : 0);
      const eye = cut.eye ? sense.eye.map(() => 0) : sense.eye, s0 = this.seer.step(eye); this.s0 = s0;
      const sight = Math.max(...eye), hunger = 1 - sense.energy, arousal = Math.max(hunger, sight);
      let drive = g.jet.rest + (1 - g.jet.rest) * arousal, u;
      if (!this.belief) {                                   // birth trial: funnel full one way, then the other; the statocyst keeps score
        u = this.t < T / 2 ? 1 : -1; drive = g.jet.rest; const felt = cut.statocyst ? 0 : sense.statocyst;
        if (this.t >= 8 && this.t < T / 2) this.trial.plus += felt; if (this.t >= T / 2 + 8) this.trial.minus += felt; this.trial.n++;
        if (this.t === T - 1) { const k = T / 2 - 8, r = (this.trial.plus / k - this.trial.minus / k) / 2;
          this.belief = { sign: r > 0 ? 1 : r < 0 ? -1 : 0, size: Math.abs(r), from: 'statocyst' }; }
      } else u = clip(this.gain * s0, -1, 1);
      this.u = u; this.jet = squeeze * drive;
      const bends = [], suckers = [];
      this.plan.arms.forEach((a, i) => {
        const at = sense.held[i], hold = at > 0 ? 1 : 0, side = a.left ? -1 : 1, b = new Array(a.n).fill(0);
        const c = this.cords[i].step(this.cprev[i]); this.cprev[i] = [cut.cord ? 0 : hold, 0]; this.curl[i] = c;
        const close = -a.angle * fanClose(g.fan || 'beat', squeeze, sight);
        b[0] = close / 2; b[1] = close / 2;                 // the fan closes while the mantle squeezes and opens while it refills
        if ((g.grip.fetch || 'elbow') === 'coil') {         // one cord: every joint it reaches curls the same way
          for (let k = 2; k < a.n; k++) b[k] = side * g.grip.curl_rad * Math.max(0, c[k]);
        } else {                                            // two cords: one from the root out, one from the grip in; where they meet is the elbow
          const k = at - 1, F = this.fetch[i];
          if (!hold) { this.fetch[i] = null; }
          else {
            if (!F || F.k !== k) this.fetch[i] = { k, chain: new root.LIBBUG.Chain([[this.mix.cord, k + 1]]), prev: [0, 0], inward: new Array(k + 1).fill(0), elbow: null };
            const f = this.fetch[i], o = f.chain.step(f.prev); f.prev = [cut.cord ? 0 : 1, 0];
            for (let j = 0; j <= k; j++) f.inward[k - j] = o[j];          // slice j of the inward cord sits on piece k - j
            if (f.elbow === null) { let best = -1, m = 0.25;
              for (let p = 1; p <= k; p++) { const v = Math.max(0, c[p]) * Math.max(0, f.inward[p]); if (v > m) { m = v; best = p; } }
              if (best > 0) f.elbow = best; }
            if (f.elbow !== null) for (let p = f.elbow - 1; p <= f.elbow + 1; p++) if (p >= 0 && p <= k) b[p] += side * g.grip.fold_rad;
          }
        }
        bends.push(b);
        const sk = sense.skin[i]; suckers.push(sk.map(v => (cut.reflex ? 0 : v)));
      });
      this.t++;
      return { bends, suckers, jet: this.jet, funnel: u };
    }
    memory() { return { belief: this.belief }; }
  }

  // ---------------------------------------------------------------- a day in the lagoon
  function newShrimp(rnd, far, R) { for (;;) { const r = R * Math.sqrt(rnd()), a = rnd() * TAU, p = [r * Math.cos(a), r * Math.sin(a)];
    if (!far || Math.hypot(p[0] - far[0], p[1] - far[1]) > 4) return { p, h: rnd() * TAU, v: KC.SHRIMP.swim, dart: 0, rest: 0, held: null }; } }

  function senseOf(body, prey, energy) {
    const pts = body.armPoints(), mouth = body.mouth(), free = prey.filter(q => !q.held).map(q => q.p);
    const eye = root.SEEBUG.ringEyes(mouth, body.th, free, KC.NEYE);
    const skin = pts.map(arm => arm.slice(1).map((q, k) => { const m = [(arm[k][0] + q[0]) / 2, (arm[k][1] + q[1]) / 2];
      return prey.some(s => !s.held && Math.hypot(s.p[0] - m[0], s.p[1] - m[1]) < KC.touch) ? 1 : 0; }));
    const held = body.plan.arms.map((_, i) => { const s = prey.find(q => q.held && q.held[0] === i); return s ? s.held[1] + 1 : 0; });
    return { eye, statocyst: body.w, skin, held, energy, pts, mouth };
  }

  // One lagoon: the kraken, its brain and the shrimp, stepped one tick at a time (the page and day() both use it).
  class Lagoon {
    constructor(body, brain, seed, { genome = brain.g, nprey = KC.NPREY } = {}) {
      this.rnd = mulberry32(seed); this.body = body; this.brain = brain; this.g = genome; KC.touch = genome.touch_m || 0.15;
      body.reset(0, 0, this.rnd() * TAU); this.prey = Array.from({ length: nprey }, () => newShrimp(this.rnd, [0, 0], KC.R));
      this.energy = genome.energy.start; this.eaten = 0; this.grabs = 0; this.darts = 0; this.firstMeal = null; this.minEnergy = this.energy; this.t = 0;
    }
    step() {
      const body = this.body, E = this.g.energy, S = KC.SHRIMP, rnd = this.rnd, prey = this.prey;
      const sense = senseOf(body, prey, this.energy), cmd = this.brain.step(sense); body.step(cmd); this.sense = sense; this.cmd = cmd;
      this.energy = clip(this.energy - E.basal_per_s * KC.DT - E.jet_per_Ns * body.thrust * KC.DT, 0, 1);
      const pts = body.armPoints(), mouth = body.mouth(); this.pts = pts;
      for (const s of prey) {
        if (s.held) { const arm = pts[s.held[0]], k = s.held[1]; s.p = [(arm[k][0] + arm[k + 1][0]) / 2, (arm[k][1] + arm[k + 1][1]) / 2];
          if (Math.hypot(s.p[0] - mouth[0], s.p[1] - mouth[1]) < this.g.eat_radius_m) { s.eaten = true; } continue; }
        let near = null, nd = Infinity;                  // nearest piece of the kraken
        for (const arm of pts) for (const q of arm) { const d = Math.hypot(q[0] - s.p[0], q[1] - s.p[1]); if (d < nd) { nd = d; near = q; } }
        const dm = Math.hypot(mouth[0] - s.p[0], mouth[1] - s.p[1]); if (dm < nd) { nd = dm; near = mouth; }
        // a touched piece whose sucker is on holds the shrimp
        let caught = false;
        pts.forEach((arm, i) => { if (caught) return; for (let k = 0; k < arm.length - 1; k++) { const m = [(arm[k][0] + arm[k + 1][0]) / 2, (arm[k][1] + arm[k + 1][1]) / 2];
          if (cmd.suckers[i][k] > 0.5 && Math.hypot(s.p[0] - m[0], s.p[1] - m[1]) < KC.touch) { s.held = [i, k]; caught = true; this.grabs++; break; } } });
        if (caught) continue;
        s.rest = Math.max(0, s.rest - KC.DT);
        if (nd < S.wary && s.rest === 0) { s.h = Math.atan2(s.p[1] - near[1], s.p[0] - near[0]) + (rnd() - 0.5) * 0.6; s.dart = S.dart; s.rest = S.rest; this.darts++; }
        s.dart *= Math.exp(-KC.DT / S.fade); s.h += (rnd() - 0.5) * 0.3;
        const v = S.swim + s.dart; s.p = [s.p[0] + v * Math.cos(s.h) * KC.DT, s.p[1] + v * Math.sin(s.h) * KC.DT];
        const r = Math.hypot(s.p[0], s.p[1]); if (r > KC.R) { s.p = [s.p[0] * KC.R / r, s.p[1] * KC.R / r]; s.h = Math.atan2(-s.p[1], -s.p[0]) + (rnd() - 0.5); }
      }
      this.justAte = null;
      for (let j = 0; j < prey.length; j++) if (prey[j].eaten) { this.justAte = prey[j].p; this.eaten++; this.energy = clip(this.energy + E.shrimp, 0, 1); if (this.firstMeal === null) this.firstMeal = this.t * KC.DT; prey[j] = newShrimp(rnd, [body.x, body.y], KC.R); }
      const r = Math.hypot(body.x, body.y); if (r > KC.R) { body.x *= KC.R / r; body.y *= KC.R / r; body.v = [0, 0]; }
      this.minEnergy = Math.min(this.minEnergy, this.energy); this.t++;
    }
  }

  // one 60 s day; returns what happened. opts: secs, trace (array to fill)
  function day(body, brain, seed, { secs = 60, trace = null, genome = brain.g } = {}) {
    const L = new Lagoon(body, brain, seed, { genome }), T = Math.round(secs / KC.DT);
    for (let t = 0; t < T; t++) {
      L.step();
      if (trace) trace.push({ x: body.x, y: body.y, th: body.th, jet: L.cmd.jet, u: L.cmd.funnel, e: L.energy, pts: L.pts, prey: L.prey.map(s => [s.p[0], s.p[1], s.held ? 1 : 0]) });
    }
    return { eaten: L.eaten, grabs: L.grabs, darts: L.darts, firstMeal: L.firstMeal, energy: L.energy, minEnergy: L.minEnergy, dist: body.dist, belief: brain.belief };
  }

  const api = { KC, grow, Body, Brain, Lagoon, grownClock, day, senseOf, mulberry32 };
  root.KRAKEN = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
