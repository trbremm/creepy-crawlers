/* One knock stream for two readers. The floor carries the beat and the
   sayings together. Nobody cuts the sayings out. Input everywhere is pulse
   times in ms (the port after the tap ear). Nothing here is trained: the
   word contacts come from Knocks.Listener, the ring from Franken.Brain.
   Hand rules are marked SCAFFOLD. */
globalThis.OneStream = (() => {
  const {Brain, World} = globalThis.Franken, K = globalThis.Knocks;
  const TICK = 200, TOL = 80, REFRACTORY = 120, GUARD = 125, BEFORE = 350, LONG = 1280, SILENCE = 1400;

  function rng(seed) {
    let a = seed >>> 0;
    const uniform = (lo = 0, hi = 1) => {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return lo + (hi - lo) * (((t ^ (t >>> 14)) >>> 0) / 4294967296);
    };
    const normal = (m = 0, s = 1) => m + s * Math.sqrt(-2 * Math.log(1 - uniform())) * Math.cos(2 * Math.PI * uniform());
    return {uniform, normal};
  }

  // The four words as the Listener holds them: contacts are ages before the
  // last knock, in 10 ms sites. off = ms after the first knock.
  function vocabulary() {
    const listener = new K.Listener();
    for (const [w, code] of Object.entries(K.words)) listener.teach(w, K.example(code));
    const words = [...listener.branches.values()].map(b => {
      const span = b.contacts.at(-1) * K.step;
      return {label: b.label, span, off: b.contacts.map(c => span - c * K.step).reverse()};
    });
    return {listener, words};
  }

  const beatOf = t => t >= 100 && t < 250 ? 12 : 8;

  // One floor. Every arm of one seed meets the same pulses.
  function makeWorld(seed, {ticks = 400, drop = .05, falseEvery = 30, say = [7, 11], gapJit = 30, beatJit = 30,
    schedule = beatOf, pick = null, quietBeat = false, twice = false} = {}) {
    const R = rng(seed), {words} = vocabulary(), end = ticks * TICK;
    const beats = [], sayings = [], raw = [];
    if (!quietBeat) for (let t = 0; t < ticks; t += schedule(t)) {
      const time = t * TICK + TICK / 2 + R.normal(0, beatJit);
      beats.push({tick: t, time, interval: schedule(t)});
      raw.push({t: time, src: 'beat', beat: beats.length - 1});
    }
    // twice: the speaker says every word again 1.5 to 2.5 s after it ends.
    const utter = (w, start, group) => {
      const knocks = [start];
      for (let i = 1; i < w.off.length; i++) knocks.push(knocks[i - 1] + Math.max(130, w.off[i] - w.off[i - 1] + R.normal(0, gapJit)));
      sayings.push({word: w.label, start, end: knocks.at(-1), knocks, group, regime: schedule(Math.floor(start / TICK)), tick: Math.floor(start / TICK)});
      knocks.forEach((t, i) => raw.push({t, src: 'word', say: sayings.length - 1, i}));
      return knocks.at(-1);
    };
    for (let start = R.uniform(2000, 5000), k = 0; say && start < end - (twice ? 9000 : 4000); start += 1000 * R.uniform(say[0], say[1]), k++) {
      const w = pick ? words.find(x => x.label === pick[k % pick.length]) : words[Math.floor(R.uniform(0, words.length))];
      const stop = utter(w, start, k);
      if (twice) utter(w, stop + R.uniform(1500, 2500), k);
    }
    if (falseEvery) for (let t = R.uniform(0, 2000 * falseEvery); t < end; t += R.uniform(0, 2000 * falseEvery)) raw.push({t, src: 'false'});
    raw.sort((a, b) => a.t - b.t);
    // Pulse damage: a knock is dropped, or swallowed by the ear's refractory.
    const pulses = [];
    for (const p of raw) {
      p.lost = p.src !== 'false' && R.uniform() < drop ? 'drop' : pulses.length && p.t - pulses.at(-1).t < REFRACTORY ? 'merge' : null;
      if (!p.lost) pulses.push(p);
    }
    return {seed, ticks, beats, sayings, raw, pulses, schedule};
  }

  // ---- beat readers -------------------------------------------------
  // SCAFFOLD (a): the gap rule of whole.js. Two equal consecutive gaps
  // after a surprise, a gap counted as the nearest multiple of four.
  class GapBrain extends Brain {
    sense(beat) {
      const surprise = beat !== this.pred;
      if (surprise) this.error = true;
      if (beat) {
        if (this.last !== null) {
          const gap = 4 * Math.round((this.t - this.last) / 4);
          this.repeat = gap === this.gap ? this.repeat + 1 : 1;
          this.gap = gap;
          if (this.repeat >= 2 && this.error && !this.plan && gap >= 8 && gap <= 16) {
            if (gap !== this.ring.body.length * 2 || !this.pred) this.plan = {target: gap, at: this.t};
            this.error = false;
          }
        }
        this.last = this.t;
      }
      return surprise;
    }
  }
  // SCAFFOLD (b): three pulses equally spaced by 8, 12 or 16 ticks, whatever
  // lies between them. The smallest spacing wins. `slack` ticks of play.
  class LagBrain extends Brain {
    // missOnly: only an unmet forecast (a knock that did not come) opens
    // the ring to change. An extra knock is the word ear's business.
    // octave: a spacing that is a multiple of the ring's own beat is what a
    // lost knock looks like; believe it only after two unmet forecasts in a row.
    constructor(mode, slack = 1, missOnly = false, octave = false) { super(mode); this.heard = new Set(); this.slack = slack; this.missOnly = missOnly; this.octave = octave; this.unmet = 0; }
    find(t, g) {
      for (const a of [0, -1, 1]) {
        if (Math.abs(a) > this.slack || !this.heard.has(t - g + a)) continue;
        for (const b of [0, -1, 1]) if (Math.abs(a + b) <= this.slack && this.heard.has(t - 2 * g + a + b)) return true;
      }
      return false;
    }
    sense(beat) {
      const surprise = beat !== this.pred;
      if (this.missOnly ? this.pred && !beat : surprise) this.error = true;
      if (this.pred) this.unmet = beat ? 0 : this.unmet + 1;
      if (beat) {
        this.heard.add(this.t);
        this.heard.delete(this.t - 40);
        const g = [8, 12, 16].find(x => this.find(this.t, x));
        if (g) {
          this.gap = g; this.repeat = 2;
          const size = this.ring.body.length * 2;
          if (this.error && !this.plan && !(this.octave && g > size && g % size === 0 && this.unmet < 2)) {
            if (g !== size || !this.pred) this.plan = {target: g, at: this.t};
            this.error = false;
          }
        }
        this.last = this.t;
      }
      return surprise;
    }
  }
  const READERS = {gap: () => new GapBrain('position'), lag: () => new LagBrain('position'),
    lag0: () => new LagBrain('position', 0), lagMiss: () => new LagBrain('position', 1, true), lag0Miss: () => new LagBrain('position', 0, true),
    lagOct: () => new LagBrain('position', 0, false, true), ideal: () => new Brain('position')};

  // Run a ring over the floor. Returns per tick: forecast, heard, ring size.
  function follow(world, reader = 'lagOct') {
    const brain = READERS[reader](), heard = new Uint8Array(world.ticks), flash = new Uint8Array(world.ticks);
    for (const p of world.pulses) { const t = Math.floor(p.t / TICK); if (t >= 0 && t < world.ticks) heard[t] = 1; }
    for (const b of world.beats) flash[b.tick] = 1;
    const rows = [];
    for (let t = 0; t < world.ticks; t++) {
      const pred = brain.forecast();
      brain.sense(reader === 'ideal' ? !!flash[t] : !!heard[t]);
      rows.push({t, pred, heard: !!heard[t], n: brain.ring.body.length, edit: brain.edit ? {from: brain.edit.from * 2, to: brain.edit.to * 2} : null});
    }
    return rows;
  }
  function ringScore(world, rows) {
    let hits = 0, near = 0, extra = 0;
    const on = new Set(world.beats.map(b => b.tick));
    for (const b of world.beats) {
      if (rows[b.tick].pred) hits++;
      if ([-1, 0, 1].some(d => rows[b.tick + d]?.pred)) near++;
    }
    for (const r of rows) if (r.pred && !on.has(r.t)) extra++;
    const edits = rows.filter(r => r.edit).map(r => ({t: r.t, ...r.edit}));
    return {beats: world.beats.length, hits, near, extra, edits};
  }

  // ---- what the ear may ignore ---------------------------------------
  // Windows in ms. `forecast`: the ring's own forecast ticks, `width` wide
  // about the middle of the tick (ASSUMED: knocks fall mid-tick; the ring
  // only knows the tick). `shift`: the same windows half a beat late.
  function masks(world, rows, kind, width = TICK) {
    if (kind === 'forecast' || kind === 'shift')
      return rows.filter(r => r.pred).map(r => {
        const c = (r.t + .5 + (kind === 'shift' ? r.n : 0)) * TICK;
        return [c - width / 2, c + width / 2];
      });
    // `truth`: the world's own beat knocks, and the refractory round them.
    if (kind === 'truth') return world.beats.map(b => [b.time - REFRACTORY, b.time + REFRACTORY]);
    return [];
  }

  // ---- word ears on the live stream ------------------------------------
  // A candidate is a word laid from a pulse taken as its first (or second)
  // knock. hits = contacts with a pulse within TOL. closed = no other pulse
  // from `before` ms ahead of the span to GUARD ms after it. wild = a
  // contact inside an ignored window counts as unknown and may stand in
  // for a hit (the first design; it leaks, see log 2026-12-13).
  // The answer leaves at the end of the span plus the guard, so every
  // decision uses the past only.
  function listen(world, {need = 4, closed = false, windows = [], claim = false, wild = false, before = GUARD, after = GUARD, gone = null} = {}) {
    const {words} = vocabulary();
    const inWin = t => windows.some(([a, b]) => t >= a && t < b);
    const P = world.pulses.filter(p => gone ? !gone(p) : !inWin(p.t));
    const cands = [];
    for (const p of P) for (const w of words) for (const a of need < w.off.length ? [0, 1] : [0]) {
      const start = p.t - w.off[a], used = [];
      let unknown = 0;
      for (const o of w.off) {
        const e = start + o;
        let best = null;
        for (const q of P) if (Math.abs(q.t - e) <= TOL && (!best || Math.abs(q.t - e) < Math.abs(best.t - e))) best = q;
        if (best) used.push(best); else if (wild && inWin(e)) unknown++;
      }
      if (used.length < (wild ? 3 : need) || used.length + unknown < need) continue;
      if (closed && P.some(q => q.t >= start - before && q.t <= start + w.span + after && !used.includes(q))) continue;
      cands.push({word: w.label, start, at: start + w.span + TOL + (closed ? after : 0), used, hits: used.length, unknown});
    }
    cands.sort((x, y) => x.at - y.at || y.hits - x.hits);
    const out = [], taken = new Set();
    for (const c of cands) {
      // One saying heard from two anchors is one command.
      if (out.some(o => o.word === c.word && Math.abs(o.start - c.start) < 1500 && o.used.some(q => c.used.includes(q)))) continue;
      if (claim) {
        if (c.used.filter(q => !taken.has(q)).length < need) continue;
        c.used.forEach(q => taken.add(q));
      }
      out.push(c);
    }
    return out;
  }
  // Supplied framing: the world hands over each saying's own pulses.
  function supplied(world) {
    const {listener} = vocabulary(), out = [];
    world.sayings.forEach((s, k) => {
      const used = world.pulses.filter(p => p.src === 'word' && p.say === k);
      const answer = used.length >= 4 ? listener.hear(used.map(p => p.t)).answer : null;
      if (answer) out.push({word: answer, start: s.start, at: s.end + TOL + GUARD, used, hits: used.length, unknown: 0});
    });
    return out;
  }
  // The ear cuts for itself wherever the floor is silent for 1.4 s.
  function silenceCut(world) {
    const {listener} = vocabulary(), out = [];
    let seg = [];
    const flush = () => {
      if (seg.length >= 4 && seg.length <= 5 && seg.at(-1).t - seg[0].t <= 4200) {
        const answer = listener.hear(seg.map(p => p.t)).answer;
        if (answer) out.push({word: answer, start: seg[0].t, at: seg.at(-1).t + SILENCE, used: seg, hits: seg.length, unknown: 0});
      }
      seg = [];
    };
    for (const p of world.pulses) { if (seg.length && p.t - seg.at(-1).t > SILENCE) flush(); seg.push(p); }
    flush();
    return out;
  }

  // Which saying a command belongs to: the one most of its pulses came from.
  function score(world, commands) {
    const per = world.sayings.map(s => ({said: s.word, regime: s.regime, tick: s.tick, heard: []}));
    let outside = 0;
    for (const c of commands) {
      const n = new Map();
      for (const q of c.used) if (q.src === 'word') n.set(q.say, (n.get(q.say) || 0) + 1);
      const top = [...n].sort((a, b) => b[1] - a[1])[0];
      if (top && top[1] >= 2) per[top[0]].heard.push(c.word); else outside++;
    }
    for (const s of per) {
      s.wrong = s.heard.some(w => w !== s.said);
      s.obeyed = s.heard.length > 0 && !s.wrong;
      s.silent = !s.heard.length;
      s.last = s.heard.at(-1) ?? 'none';
    }
    // Sayings of one group are one request, said more than once.
    const groups = [];
    world.sayings.forEach((s, k) => {
      const g = groups[s.group] ??= {said: s.word, regime: s.regime, tick: s.tick, heard: []};
      g.heard.push(...per[k].heard);
    });
    for (const g of groups) {
      g.wrong = g.heard.some(w => w !== g.said);
      g.obeyed = g.heard.length > 0 && !g.wrong;
      g.silent = !g.heard.length;
      g.last = g.heard.at(-1) ?? 'none';
    }
    return {per, outside, groups};
  }

  // ---- the animal -------------------------------------------------------
  // World of live.js (ring, planar twin, parked flag). One pulse stream
  // feeds the ring (a pulse in a tick = heard) and the ear. stop parks,
  // here releases; again and me move nothing.
  function animal(world, {reader = 'lagOct', ear = 'forecast', width = TICK} = {}) {
    const rows = follow(world, reader);
    const commands = EARS[ear](world, rows, width);
    const w = new World('position');
    w.brain = READERS[reader]();
    w.parked = false;
    const flash = new Uint8Array(world.ticks), heard = new Uint8Array(world.ticks);
    for (const b of world.beats) flash[b.tick] = 1;
    for (const p of world.pulses) { const t = Math.floor(p.t / TICK); if (t >= 0 && t < world.ticks) heard[t] = 1; }
    const queue = commands.slice().sort((a, b) => a.at - b.at), trace = [];
    // What the sayings ask for, two ticks after a request's last saying
    // ends. From its first saying until then either state is fine (2).
    const asked = new Uint8Array(world.ticks);
    const acts = [];
    for (const s of world.sayings) if (s.word === 'stop' || s.word === 'here') {
      const a = acts[s.group] ??= {word: s.word, from: s.start, to: s.end};
      a.to = s.end;
    }
    let state = 0, k = 0;
    const list = acts.filter(Boolean);
    for (let t = 0; t < world.ticks; t++) {
      while (k < list.length && list[k].to + TOL + GUARD + 2 * TICK < t * TICK) state = +(list[k++].word === 'stop');
      asked[t] = k < list.length && list[k].from < t * TICK ? 2 : state;
    }
    let same = 0, freeBeats = 0, pushed = 0, q = 0, parkedPush = 0;
    for (let t = 0; t < world.ticks; t++) {
      while (q < queue.length && queue[q].at < t * TICK) {
        const c = queue[q++];
        if (c.word === 'stop') w.parked = true;
        if (c.word === 'here') w.parked = false;
      }
      const r = w.tick(reader === 'ideal' ? !!flash[t] : !!heard[t]);
      if (asked[t] === 2 || +w.parked === asked[t]) same++;
      if (flash[t] && !asked[t]) { freeBeats++; if (r.drive) pushed++; }
      if (asked[t] === 1 && r.drive) parkedPush++;
      trace.push({t, pred: r.pred, n: r.n, x: r.x, drive: r.drive, parked: w.parked, asked: asked[t], beat: !!flash[t], heard: !!heard[t], edit: r.edit ? [r.edit.from * 2, r.edit.to * 2] : null});
    }
    return {rows, commands, trace, same: same / world.ticks, freeBeats, pushed, parkedPush};
  }

  // ---- a graded gain (log 2026-12-13 21:13) ------------------------------
  // The ring's confidence: the share of its last four forecasts that were met.
  function confidence(rows) {
    const out = [], past = [];
    for (const r of rows) if (r.pred) {
      out.push({t: r.t, n: r.n, c: past.length ? past.reduce((a, b) => a + b, 0) / past.length : 1});
      past.push(+r.heard); if (past.length > 4) past.shift();
    }
    return out;
  }
  // Every pulse keeps a weight 1 - c * k, k a triangle about the middle of a
  // forecast tick. A word needs matched weights of `need` or more and other
  // weights of at most `spare` within `quiet` ms either side. conf: 'ring' or a number.
  function listenSoft(world, rows, {half = 100, conf = 'ring', need = 3.5, spare = .5, quiet = LONG, gateVeto = false} = {}) {
    const {words} = vocabulary(), fc = confidence(rows);
    const weight = t => {
      let g = 0;
      for (const f of fc) { const d = Math.abs(t - (f.t + .5) * TICK); if (d < half) g = Math.max(g, (conf === 'ring' ? f.c : conf) * (1 - d / half)); }
      return 1 - g;
    };
    // gateVeto: the gain weighs a knock as evidence for a word, but as a
    // breaker of silence a knock inside a forecast tick is simply off.
    const off = t => fc.some(f => Math.abs(t - (f.t + .5) * TICK) < TICK / 2);
    const P = world.pulses.map(p => ({p, w: weight(p.t), v: gateVeto ? +!off(p.t) : weight(p.t)})), cands = [];
    for (const a0 of P) for (const w of words) for (const a of [0, 1]) {
      const start = a0.p.t - w.off[a], used = [];
      for (const o of w.off) {
        const e = start + o;
        let best = null;
        for (const q of P) if (Math.abs(q.p.t - e) <= TOL && (!best || Math.abs(q.p.t - e) < Math.abs(best.p.t - e))) best = q;
        if (best) used.push(best);
      }
      const sum = used.reduce((x, q) => x + q.w, 0);
      if (sum < need) continue;
      let other = 0;
      for (const q of P) if (q.p.t >= start - quiet && q.p.t <= start + w.span + quiet && !used.includes(q)) other += q.v;
      if (other > spare) continue;
      cands.push({word: w.label, start, at: start + w.span + TOL + quiet, used: used.map(q => q.p), hits: sum, unknown: 0});
    }
    cands.sort((x, y) => x.at - y.at || y.hits - x.hits);
    const out = [];
    for (const c of cands) if (!out.some(o => o.word === c.word && Math.abs(o.start - c.start) < 1500 && o.used.some(q => c.used.includes(q)))) out.push(c);
    return out;
  }
  // The confidence alone: the hard window, on only where c >= .5.
  function gated(world, rows, width = TICK) {
    const windows = confidence(rows).filter(f => f.c >= .5).map(f => [(f.t + .5) * TICK - width / 2, (f.t + .5) * TICK + width / 2]);
    return listen(world, {need: 4, closed: true, before: LONG, after: LONG, windows});
  }

  const EARS = {
    supplied: w => supplied(w),
    silence: w => silenceCut(w),
    openStrict: w => listen(w, {need: 5}),
    open: w => listen(w, {need: 4}),
    openClaim: w => listen(w, {need: 4, claim: true}),
    // first designs (predicted 19:18): short guard, unknown contacts stand in
    closed1: w => listen(w, {need: 4, closed: true}),
    forecast1: (w, rows, width) => listen(w, {need: 4, closed: true, wild: true, windows: masks(w, rows, 'forecast', width)}),
    truth1: (w, rows) => listen(w, {need: 4, closed: true, wild: true, windows: masks(w, rows, 'truth'), gone: p => p.src === 'beat'}),
    // second designs: silence before a word longer than its shortest gap, four real knocks
    closed: w => listen(w, {need: 4, closed: true, before: BEFORE}),
    forecast: (w, rows, width) => listen(w, {need: 4, closed: true, before: BEFORE, windows: masks(w, rows, 'forecast', width)}),
    forecastStrict: (w, rows, width) => listen(w, {need: 5, closed: true, before: BEFORE, windows: masks(w, rows, 'forecast', width)}),
    forecastOpen: (w, rows, width) => listen(w, {need: 4, windows: masks(w, rows, 'forecast', width)}),
    truth: w => listen(w, {need: 4, closed: true, before: BEFORE, gone: p => p.src === 'beat'}),
    shift: (w, rows, width) => listen(w, {need: 4, closed: true, before: BEFORE, windows: masks(w, rows, 'shift', width)}),
    // third designs: silence on both sides, longer than the shortest gap (350) or than the longest (1280)
    closed3: w => listen(w, {need: 4, closed: true, before: BEFORE, after: BEFORE}),
    forecast3: (w, rows, width) => listen(w, {need: 4, closed: true, before: BEFORE, after: BEFORE, windows: masks(w, rows, 'forecast', width)}),
    truth3: w => listen(w, {need: 4, closed: true, before: BEFORE, after: BEFORE, gone: p => p.src === 'beat'}),
    shift3: (w, rows, width) => listen(w, {need: 4, closed: true, before: BEFORE, after: BEFORE, windows: masks(w, rows, 'shift', width)}),
    forecastLong: (w, rows, width) => listen(w, {need: 4, closed: true, before: LONG, after: LONG, windows: masks(w, rows, 'forecast', width)}),
    truthLong: w => listen(w, {need: 4, closed: true, before: LONG, after: LONG, gone: p => p.src === 'beat'}),
    soft100: (w, rows) => listenSoft(w, rows, {half: 100}),
    soft150: (w, rows) => listenSoft(w, rows, {half: 150}),
    softSure: (w, rows) => listenSoft(w, rows, {half: 100, conf: 1}),
    hardGated: (w, rows) => gated(w, rows),
    softHit: (w, rows) => listenSoft(w, rows, {half: 100, gateVeto: true}),
    softHitSure: (w, rows) => listenSoft(w, rows, {half: 100, conf: 1, gateVeto: true}),
  };

  return {TICK, TOL, GUARD, rng, vocabulary, makeWorld, beatOf, follow, ringScore, masks, listen, supplied, silenceCut, score, animal, confidence, listenSoft, EARS, READERS, GapBrain, LagBrain};
})();
