// Talking organ grown by mendel/talk.py onto Spark (Yin) or Yang.
// Same organ as docs/chatter/chatter.mjs, written per animal with its whole state saveable.
// Ports read: bell (place in the round, supplied by the world like a dinner bell), compass
// (one-hot sector of what this animal senses), air (the wave heard this tick), applied_ir
// (own last send, existing feedback port), energy (the shared store, existing kind of port).
// It writes the IR byte (voice) and a heading want. The parent volume keeps every other action.
const EPS = 1e-12;

function rngFrom(state) {
  return {
    next() {
      state = (state + 0x6D2B79F5) | 0;
      let t = Math.imul(state ^ (state >>> 15), 1 | state);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    },
    get state() { return state; },
  };
}
function gauss(r) { let u = 0; while (u === 0) u = r.next(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r.next()); }

export function pitch(g, sym) { return sym === g.pitches ? [0, 0] : [Math.cos(sym * 2 * Math.PI / g.pitches), Math.sin(sym * 2 * Math.PI / g.pitches)]; }

export function organ(g, saved) {
  const V = g.pitches + 1, SIL = g.pitches, K = g.sectors, M = g.want_points, T = g.ticks, G = g.ear_grid, EAR = G * G;
  const sheets = g.own_copy ? V : 1, gap = 2 * g.ear_span / (G - 1);
  let s;
  if (saved === undefined) {
    const r = rngFrom(g.seed * 7919 + 17);
    s = {
      wv: Array.from({ length: K * T * V }, () => g.initial * gauss(r)),
      wa: Array.from({ length: T * sheets * EAR * M }, () => g.initial * gauss(r)),
      we: Array.from({ length: K * M }, () => g.initial * gauss(r)),
      rbar: 1 / K, rng: r.state, round: null, rounds: 0,
    };
  } else {
    s = structuredClone(saved);
    for (const [k, n] of [['wv', K * T * V], ['wa', T * sheets * EAR * M], ['we', K * M]])
      if (!Array.isArray(s[k]) || s[k].length !== n || !s[k].every(Number.isFinite)) throw Error('bad talk checkpoint');
  }
  const rng = rngFrom(s.rng);
  function ear(z) {
    const idx = [], act = []; let sum = 0; const r2 = (3 * g.ear_width) ** 2;
    for (let i = 0; i < G; i++) for (let j = 0; j < G; j++) {
      const dx = z[0] - (-g.ear_span + i * gap), dy = z[1] - (-g.ear_span + j * gap), d2 = dx * dx + dy * dy;
      if (d2 < r2) { const a = Math.exp(-d2 / (2 * g.ear_width ** 2)); idx.push(i * G + j); act.push(a); sum += a; }
    }
    if (sum < EPS) { // outside the sheet: the nearest edge point
      const i = Math.max(0, Math.min(G - 1, Math.round((z[0] + g.ear_span) / gap))), j = Math.max(0, Math.min(G - 1, Math.round((z[1] + g.ear_span) / gap)));
      return { idx: [i * G + j], act: [1] };
    }
    return { idx, act: act.map(a => a / sum) };
  }
  function pick(logits) {
    const m = Math.max(...logits), e = logits.map(l => Math.exp(l - m)), z = e.reduce((a, b) => a + b, 0), p = e.map(x => x / z);
    let r = rng.next(), c = 0; for (let i = 0; i < p.length; i++) { c += p[i]; if (r < c) return [i, p]; } return [p.length - 1, p];
  }
  const sheetOf = applied => !g.own_copy ? 0 : (applied && applied.slice(1).some(Boolean) ? applied[0] : SIL);
  // one tick. Returns {ir: fields or null, want: sector or null, learned: bool}
  function step(ports, cut = {}) {
    const bell = ports.bell;
    let ir = null, want = null, learned = false;
    if (!Number.isInteger(bell)) { s.rng = rng.state; return { ir, want, learned }; }
    if (bell === 0) {
      const eye = (ports.compass ?? []).indexOf(1);
      if (eye < 0 || ports.compass.length !== K) throw Error('compass');
      s.round = { eye, says: [], heard: [], decision: null, energy: ports.energy[0] };
    }
    const R = s.round;
    if (!R) { s.rng = rng.state; return { ir, want, learned }; }
    if (bell >= 1 && bell <= T) { // what was said one tick ago arrives now
      const z = cut.deaf ? [0, 0] : ports.air ?? [0, 0];
      R.heard.push({ ...ear(z), sheet: cut.noCopy ? 0 : sheetOf(ports.applied_ir) });
    }
    if (bell < T) {
      const base = (R.eye * T + bell) * V, [sym, p] = pick(s.wv.slice(base, base + V));
      R.says.push({ base, sym, p });
      ir = sym === SIL ? [0, 0, 0, 0, 0] : [sym << 5, 1, 1, 1, 1];
    }
    if (bell === T) {
      const logits = Array.from({ length: M }, (_, j) => s.we[R.eye * M + j]);
      R.heard.forEach((h, t) => { const off = (t * sheets + h.sheet) * EAR; h.idx.forEach((k, i) => { for (let j = 0; j < M; j++) logits[j] += h.act[i] * s.wa[(off + k) * M + j]; }); });
      const [choice, p] = pick(logits); R.decision = { choice, p };
    }
    if (bell >= T && R.decision) want = R.decision.choice;
    if (ports.learn_now && R.decision && !cut.talkFreeze) { // the store has had time to change
      const gain = ports.energy[0] - R.energy, d = gain - s.rbar; s.rbar += g.expectation * (gain - s.rbar);
      for (const sy of R.says) for (let j = 0; j < V; j++) s.wv[sy.base + j] += g.eta_voice * d * ((j === sy.sym ? 1 : 0) - sy.p[j]);
      for (let j = 0; j < M; j++) {
        const u = g.eta_act * d * ((j === R.decision.choice ? 1 : 0) - R.decision.p[j]);
        s.we[R.eye * M + j] += u;
        R.heard.forEach((h, t) => { const off = (t * sheets + h.sheet) * EAR; h.idx.forEach((k, i) => { s.wa[(off + k) * M + j] += u * h.act[i]; }); });
      }
      learned = true; s.rounds++;
    }
    if (ports.learn_now) s.round = null;
    s.rng = rng.state;
    return { ir, want, learned };
  }
  return { step, save: () => structuredClone({ ...s, rng: rng.state }), state: () => s };
}

// Wrap a parent volume (Spark's or Yang's). The organ owns the message port and the IR byte.
export function develop(board, saved, parent) {
  const { talk: old, ...base } = saved ?? {};
  if (saved && !old) throw Error('missing talk state');
  const o = organ(board.talk, old);
  const core = parent(board, saved ? base : undefined);
  return {
    save: () => ({ ...core.save(), talk: o.save() }),
    organ: o,
    sense(packet, cut = {}) {
      const ports = { ...packet.ports };
      const said = o.step(ports, cut);
      const { talkFreeze, noCopy, noWant, ...parentCut } = cut;
      for (const k of ['message', 'bell', 'compass', 'air', 'learn_now']) delete ports[k];
      const result = core.sense({ ...packet, ports }, parentCut);
      const actions = { ...result.actions };
      if (said.ir) actions.ir = said.ir; else if (Number.isInteger(packet.ports.bell)) actions.ir = [0, 0, 0, 0, 0];
      let { speed, heading } = result;
      if (said.want !== null && !cut.noWant) { // the chosen want point pushes along its place on the body
        const a = 2 * Math.PI * said.want / board.talk.want_points, g = board.talk.motor_gain;
        const x = speed * Math.cos(heading) + g * Math.cos(a), y = speed * Math.sin(heading) + g * Math.sin(a);
        speed = Math.hypot(x, y); heading = Math.atan2(y, x);
        if (actions.roll) actions.roll = [speed, heading];
      }
      return { ...result, speed, heading, actions, want: said.want, talk: said };
    },
  };
}
