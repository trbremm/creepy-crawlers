/* The whole animal. Knocks shake a sensor, the frozen ear turns the shaking
   into pulses, the pulses reshape the ring, the ring pushes the ball and
   the pushes shake the same sensor. Nothing ideal is handed to the brain
   except in the 'ideal' arm. Twin assumptions are marked ASSUMED. */
globalThis.FrankenWhole = (() => {
  const {Brain, Lamp} = globalThis.Franken, {createTwin} = globalThis.FrankenParts;
  const Ear = globalThis.TapEar;
  const TICK = .2, STEP = .005, GRID = .001, G = 9.81;
  const ARMS = ['ideal', 'deaf', 'naive', 'blank', 'believe', 'subtract', 'soft', 'offbeat', 'blanksub', 'offsub'];
  // What each arm adds: shut = the forecast shuts the ear over its own push, memory = a remembered push is
  // subtracted, late = the motor contact sits one cell after the listening contact, assume = a shut tick counts as heard.
  const RECIPE = {blank: {shut: 1}, believe: {shut: 1, assume: 1}, subtract: {memory: 1}, soft: {soft: 1},
    offbeat: {shut: 1, late: 1}, blanksub: {shut: 1, memory: 1}, offsub: {shut: 1, late: 1, memory: 1}};
  const SOFT = .6;   // seconds of a soft push
  const norm = v => Math.hypot(...v);
  const median = xs => { const s = xs.slice().sort((a, b) => a - b), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };

  // The tap twin's stationary recipe (docs/bolt/tapear.js record) as one long
  // stream. Sensor draws never depend on what the body does, so every arm
  // of one seed meets the same knocks, noise, sample times and drops.
  class Skin {
    constructor(d, seed, {self = 2, rumble = .03, lift = 0} = {}) {
      const R = this.R = Ear.rng(seed);
      this.p = Ear.params(d, R);
      this.base = Math.exp(R.uniform(Math.log(this.p.amp_lo), Math.log(this.p.amp_hi)));
      this.M = Ear.rotation(R, this.p.tilt);
      // Drift keeps the recipe's slope but turns round every 4.2 s, so a
      // long run wanders as far as one original recording did.
      this.slope = [0, 1, 2].map(() => R.normal(0, this.p.drift) / 4.2);
      this.swayA = this.p.drift * R.uniform(.3, 1); this.swayF = R.uniform(.3, 1);
      this.swayP = [0, 1, 2].map(() => R.uniform(0, 6.3));
      this.next = R.uniform(0, this.p.dt); this.last = -Infinity; this.k = 0;
      this.Q = Ear.rng(seed ^ 0x5eed);      // rumble only
      this.self = self; this.rumble = rumble; this.lift = lift;
      this.i = 0; this.taps = []; this.count = 0; this.y = null;
      this.alpha = GRID / (this.p.dt / 3 + GRID);
    }
    get t() { return this.i * GRID; }
    knock(T) {
      const R = this.R, p = this.p, A = this.base * (this.count++ ? Math.exp(R.uniform(Math.log(.6), Math.log(1.6))) : 1);
      const n = [.3 * R.normal(), .3 * R.normal(), 1 + .3 * R.normal()], nn = norm(n);
      const fr = R.uniform(25, 60), tr = R.uniform(.008, .03), ang = R.uniform(0, 2 * Math.PI);
      const fk = R.uniform(2.5, 6), tk = p.rock_tau * Math.exp(R.normal(0, .15)), Ak = A * p.rock * R.uniform(.5, 1.5);
      this.taps.push({T, A, ring: n.map(x => x / nn), fr, tr, rock: [Math.cos(ang), Math.sin(ang), 0], fk, tk, Ak});
    }
    // Advance by seconds. forward = the cart's own acceleration in g along
    // its nose, speed in m/s. ASSUMED: gain `self` (1 linear, +1 cart
    // pitch), rumble (g per m/s, white at 1 ms) and `lift` (the share of
    // that own acceleration that also shows on the up axis; 0 here, varied
    // by the rolling-ear school). Returns sensor rows.
    advance(seconds, forward = 0, speed = 0) {
      const rows = [], p = this.p, M = this.M, end = this.i + Math.round(seconds / GRID);
      while (this.taps.length && this.t - this.taps[0].T > 3) this.taps.shift();
      for (; this.i < end; this.i++) {
        const t = this.i * GRID, w = [0, 0, 1];
        for (const k of this.taps) {
          const s = t - k.T;
          if (s < 0) continue;
          const er = k.A * Math.exp(-s / k.tr) * Math.sin(2 * Math.PI * k.fr * s), ek = k.Ak * Math.exp(-s / k.tk) * Math.sin(2 * Math.PI * k.fk * s);
          for (let j = 0; j < 3; j++) w[j] += er * k.ring[j] + ek * k.rock[j];
        }
        const v = [0, 1, 2].map(j => w[0] * M[0][j] + w[1] * M[1][j] + w[2] * M[2][j]);
        v[0] += this.self * forward; v[2] += this.lift * this.self * forward;
        if (speed && this.rumble) for (let j = 0; j < 3; j++) v[j] += this.rumble * speed * this.Q.normal();
        if (!this.y) this.y = v.slice();
        for (let j = 0; j < 3; j++) this.y[j] += this.alpha * (v[j] - this.y[j]);
        if (t >= this.next) {
          const tt = this.next, tri = 4.2 / Math.PI * Math.asin(Math.sin(Math.PI * tt / 4.2 - Math.PI / 2)) + 2.1;
          const a = this.y.map((c, j) => c + this.slope[j] * tri + this.swayA * Math.sin(2 * Math.PI * this.swayF * tt + this.swayP[j]) + this.R.normal(0, p.noise));
          let host = tt + Math.abs(this.R.normal(0, p.jitter * p.dt)); host = Math.max(host, this.last + .1 * p.dt); this.last = host;
          const drop = this.k >= 3 && this.R.uniform() < p.drop;
          this.k++; this.next += p.dt;
          if (!drop) rows.push({t: host, tt, v: a});
        }
      }
      return rows;
    }
  }

  // Hand gap rule of live.js with one tick of slack: a gap counts as the
  // nearest multiple of four. `exact` keeps the original rule.
  class HearingBrain extends Brain {
    constructor(mode, exact = false) { super(mode); this.exact = exact; }
    sense(beat) {
      const surprise = beat !== this.pred;
      if (surprise) this.error = true;
      if (beat) {
        if (this.last !== null) {
          const raw = this.t - this.last, gap = this.exact ? raw : 4 * Math.round(raw / 4);
          this.repeat = gap === this.gap ? this.repeat + 1 : 1;
          this.gap = gap;
          if (this.repeat >= 2 && this.error && !this.plan && gap >= 8 && gap <= 16 && gap % 4 === 0) {
            if (gap !== this.ring.body.length * 2 || !this.pred) this.plan = {target: gap, at: this.t};
            this.error = false;
          }
        }
        this.last = this.t;
      }
      return surprise;
    }
  }

  class Whole {
    constructor({arm = 'subtract', d = 0, seed = 31001, self = 2, rumble = .03, weights, exact = false, babble = 12, box = false, lift = 0, ear = null, points = 16, wake = 'quiet', across = 'off', brain = null} = {}) {
      if (!ARMS.includes(arm)) throw Error('Unknown arm');
      Object.assign(this, {arm, d, box});
      this.is = RECIPE[arm] || {};
      this.soft = this.is.soft ? .72 : 0;
      const own = arm !== 'deaf' && arm !== 'ideal';   // does its own motion reach the sensor?
      this.skin = new Skin(d, seed, own ? {self, rumble, lift} : {self: 0, rumble: 0});
      // `brain`: another beat reader with the same port (forecast, sense), e.g. OneStream.READERS.lagOct().
      this.brain = brain || (arm === 'ideal' ? new Brain('position') : new HearingBrain('position', exact));
      this.memory = [];              // own-push lessons: {age, v}
      this.dir = 1; this.pushAt = -1e9; this.shut = 0;
      // The ear's port: (v in own-noise units, dt in s, cmd) -> p(a knock just arrived). cmd is the efference
      // copy, the commanded speed over .72 m/s on this row (1 during a push tick). The frozen ear ignores it;
      // an ear schooled with the copy (sphero/rollear.py) has two more inputs per point for it.
      // `ear` replaces the stream by any function of that shape (controls: copy cut or shifted).
      this.step = ear || (s => (v, dt, cmd) => s(v, dt, null, cmd))(Ear.stream(weights, Ear.sphere(points, 700 + points)));
      // Motor babbling in silence, then a quiet second for the ear's units.
      // Every arm lives through the same preface so the sensor stays matched.
      this.twin = createTwin({start: [.32, .825]});
      const quiet = this.run(5, false), lessons = [];
      this.zero = [0, 1, 2].map(j => median(quiet.map(r => r.v[j])));
      const felt = [];               // the last two silent pushes, for an ear that wakes on its own babbling
      for (let n = 0; n < babble; n++) for (let k = 0; k < 8; k++) {
        if (!k) this.pushAt = this.skin.t;
        for (const r of this.run(1, !k)) {
          lessons.push({age: r.t - this.pushAt, v: r.v.map((c, j) => c - this.zero[j])});
          if (n >= babble - 2) felt.push({t: r.t, v: r.v, cmd: k ? 0 : 1});
        }
      }
      this.memory = lessons.filter(l => l.age < 1.4).sort((a, b) => a.age - b.age);
      // `across`: the one direction of the sensor its own push shakes, found from the same silent pushes (the main
      // axis of what they did to the sensor, by power iteration). The ear is then given the sensor with that
      // direction taken out: 'always', or 'push' = only while the remembered push is still louder than rest.
      this.across = across; this.axis = null;
      if (across !== 'off' && own) {
        const C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
        for (const l of this.memory) for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) C[i][j] += l.v[i] * l.v[j];
        let a = [1, 1, 1];
        for (let n = 0; n < 50; n++) { a = C.map(row => row[0] * a[0] + row[1] * a[1] + row[2] * a[2]); const k = norm(a) || 1; a = a.map(c => c / k); }
        this.axis = a;
        this.tail = 1.4;      // seconds a push is remembered (the span of the babbling lessons)
      }
      this.twin = createTwin({start: [.32, .825]});
      this.dir = 1; this.pushAt = -1e9;
      const rows = this.run(5, false), rest = rows.map(r => this.clean(r));
      const m = [0, 1, 2].map(j => median(rest.map(v => v[j])));
      this.zero = this.zero.map((c, j) => c + m[j]);
      this.unit = Math.max(1e-4, median(rest.map(v => norm(v.map((c, j) => c - m[j])))));
      // The ear wakes on the same quiet second, as in its school.
      this.prev = null; this.above = false; this.lastPulse = -1e9;
      const still = () => rows.forEach((r, k) => {
        this.step(rest[k].map((c, j) => (c - m[j]) / this.unit), k ? r.t - rows[k - 1].t : this.skin.p.dt, 0);
        this.prev = r.t;
      });
      still();
      // wake 'babble': the ear is also given its memory of the last two silent pushes (same units, with
      // the command), then the quiet second again. Nothing new is drawn from the sensor, so worlds stay matched.
      if (wake === 'babble') {
        felt.forEach((r, k) => this.step(r.v.map((c, j) => (c - this.zero[j]) / this.unit), k ? r.t - felt[k - 1].t : this.skin.p.dt, r.cmd));
        still();
      }
    }
    // One or more ticks of body and sensor.
    // A hard push asks for .72 m/s during one tick. A soft push (after the
    // run found the edge) swells and fades over three ticks, no edge.
    run(ticks, push) {
      const rows = [], cmd = {speed: push && !this.soft ? .72 : 0, heading: this.dir > 0 ? 0 : Math.PI};
      for (let j = 0; j < ticks * 40; j++) {
        if (this.soft) {
          const age = this.skin.t - this.pushAt;
          cmd.speed = age >= 0 && age < SOFT ? this.soft * Math.sin(Math.PI * age / SOFT) ** 2 : 0;
        }
        const v0 = this.twin.snapshot().robot.velocity[0];
        this.twin.step(cmd);
        const v1 = this.twin.snapshot().robot.velocity[0];
        rows.push(...this.skin.advance(STEP, this.dir * (v1 - v0) / STEP / G, Math.abs(v1)));
      }
      return rows;
    }
    // What the ear is given: the sensor minus its resting value and, in the
    // subtract arm, minus what the last own push did at this age before.
    clean(r) {
      let v = r.v.map((c, j) => c - this.zero[j]);
      if (this.axis && (this.across === 'always' || r.t - this.pushAt < this.tail)) {
        const a = this.axis, k = v[0] * a[0] + v[1] * a[1] + v[2] * a[2];
        v = v.map((c, j) => c - k * a[j]);
      }
      if (!this.is.memory) return v;
      const age = r.t - this.pushAt, m = this.memory;
      if (age < 0 || age > 1.4 || !m.length) return v;
      // Remembered pushes, read between the two lessons nearest in age.
      // (`box` = the first try: the mean of lessons within half a sample.)
      let lo = 0, hi = m.length - 1;
      while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (m[mid].age <= age) lo = mid; else hi = mid; }
      if (this.box) {
        const h = this.skin.p.dt / 2, s = [0, 0, 0]; let n = 0;
        for (const l of m) if (Math.abs(l.age - age) <= h) { n++; for (let j = 0; j < 3; j++) s[j] += l.v[j]; }
        return v.map((c, j) => c - (n ? s[j] / n : 0));
      }
      const a = m[lo], b = m[hi], f = b.age > a.age ? Math.min(1, Math.max(0, (age - a.age) / (b.age - a.age))) : 0;
      return v.map((c, j) => c - (a.v[j] + f * (b.v[j] - a.v[j])));
    }
    // beat: a knock 20 ms into this tick. knocks: more knocks, in seconds after the tick's start (words).
    // this.parked: the ring keeps running but the ball does not push.
    tick(beat, knocks = []) {
      const b = this.brain, pred = b.forecast(), x = this.twin.observe().position[0], t0 = this.skin.t;
      this.start ??= t0;
      for (const k of knocks) this.skin.knock(t0 + k);
      if (x > 2.42) this.dir = -1;
      if (x < .38) this.dir = 1;
      if (beat) this.skin.knock(this.skin.t + .02);
      // 'offbeat' moves the motor contact one cell on: listen on the
      // forecast tick, push on the next, shutter over the push only.
      const push = (this.is.late ? !!this.owed : pred) && !this.parked;
      this.owed = pred;
      if (push) { this.pushAt = this.skin.t; this.shut = 2; }
      const rows = this.run(1, push);
      let pulses = 0, peak = 0; const trace = [], times = [];
      for (const r of rows) {
        const v = this.clean(r).map(c => c / this.unit), dt = this.prev === null ? this.skin.p.dt : r.t - this.prev;
        this.prev = r.t;
        const p = this.step(v, dt, push ? 1 : 0); peak = Math.max(peak, p);
        if (p > .5 && !this.above && r.t - this.lastPulse >= Ear.REFRACTORY) { pulses++; this.lastPulse = r.t; times.push(1000 * (r.t - this.start)); }
        this.above = p > .5;
        trace.push({t: r.t, p, v: r.v, fed: v});
      }
      const shut = this.shut-- > 0 && !!this.is.shut;
      const ear = pulses > 0;
      const heard = this.arm === 'ideal' ? beat : shut ? (!!this.is.assume && pred) : ear;
      const surprise = b.sense(heard);
      const obs = this.twin.observe();
      return {t: b.t, beat, pred, push, ear, heard, shut, peak, pulses: times, surprise, edit: b.edit, gap: b.gap, repeat: b.repeat, plan: b.plan,
        n: b.ring.body.length, packet: b.ring.packet(), x: obs.position[0], velocity: obs.velocity[0],
        drive: this.dir * (push ? .72 : 0), trace};
    }
  }
  return {Whole, Skin, HearingBrain, Lamp, ARMS, RECIPE, TICK};
})();
