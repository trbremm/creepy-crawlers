// The joint between the hive's bud genome and the compiler's body card, as the page runs it.
// card(bits): the translation of joint/translate.py. OrganBrain: one seeing head per need (the frozen parts of the
// compiled fish head: bearing_s2 ring, steer_s2), a need to avoid through a sign seam, the steers added. Pond: the
// world of joint/life.py. joint/check.cjs replays the heads against the compiled board.
(function (root) {
  'use strict';
  const ORGANS = [['food', 'eye'], ['hunter', 'hunter_eye']];
  const TISSUE = [['bud.stride', 1.332, 1.488], ['copy.distance', 1.82, 2.18], ['dock.reach', 2.12, 2.48], ['fire.gain', 3.88, 5.32]];
  const MIX = { clock: 'wave_invert_s3', wave: 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: 'bearing_s2', steer: 'steer_s2' };

  function card(bits, stock) {
    const c = JSON.parse(JSON.stringify(stock)), eye = c.senses.eye; c.senses = {}; c.needs = [];
    ORGANS.forEach(([what, port], k) => {
      c.senses[port] = Object.assign({}, eye, { reports: what });
      c.needs.push({ what, sensed_by: port, approach: bits[k] === '0', arousal: 'while sensed' });
    });
    c.name = 'forager_' + bits;
    const lost = TISSUE.map(([f, lo, hi], k) => ({ field: f, value: bits[2 + k] === '1' ? hi : lo }));
    return { card: c, lost };
  }

  class OrganBrain {
    // seam: one gain per need on its steer (+1 toward, -1 away, 0 muted); default from the card's needs
    constructor(c, numbers, seam) {
      const LB = root.LIBBUG, SB = root.SEEBUG, WA = root.WATER;
      this.ports = { senses: c.senses, actions: c.actions }; this.nj = c.actions.bends.size; this.eyes = c.needs.map(n => n.sensed_by);
      this.neye = c.senses[this.eyes[0]].size; this.seam = seam || c.needs.map(n => n.approach ? 1 : -1);
      this.amp = numbers.amp; this.gain = numbers.gain; this.vig = numbers.vigour; this.seen = 0.05;
      this.organs = this.eyes.map(() => new SB.Seer(MIX.bearing, MIX.steer, this.neye));
      this.clock = new LB.Ring(MIX.clock, WA.WC.CLOCK_N); this.wave = new LB.Chain([[MIX.wave, this.nj]]); this.cord = new LB.Chain([[MIX.cord, this.nj]]);
      this.c_prev = [0, 0]; this.s_prev = [0, 0]; this.so = this.eyes.map(() => 0); this.s0 = 0; this.v = this.vig.cruise;
    }
    step(senses) {
      this.so = this.organs.map((o, k) => o.step(senses[this.eyes[k]]));
      const sum = this.so.reduce((a, s, k) => a + this.seam[k] * s, 0), s0 = Math.max(-1.5, Math.min(1.5, sum));
      const peak = Math.max(...this.eyes.map(e => Math.max(...senses[e]))); this.v = peak > this.seen ? this.vig.full : this.vig.cruise;
      const s = this.cord.step(this.s_prev); this.s_prev = [s0, 0]; const c = this.clock.step(), y = this.wave.step(this.c_prev); this.c_prev = [c, 0]; this.s0 = s0;
      return y.map((w, j) => this.amp * this.v * w - this.gain * s[j]);
    }
  }

  // the pond of joint/life.py: no wall, food redrawn round the fish, one pursuer at 0.76 of the fish's full speed
  const POND = { SECS: 30, HUNTER_SPEED: 4.9, CATCH: 1.5, FAR: 30 };
  class Pond {
    constructor(body, brain, seed, hunted = true) {
      const BB = root.BodyBrain, WC = root.WATER.WC; this.body = body; this.brain = brain; this.rnd = BB.mulberry32(seed); this.hunted = hunted;
      body.reset(0, 0, this.rnd() * 2 * Math.PI); this.food = this.near([0, 0], WC.NFOOD);
      const a = this.rnd() * 2 * Math.PI, d = 8 + 6 * this.rnd(); this.hunter = [d * Math.cos(a), d * Math.sin(a)];
      this.meals = 0; this.alive = true; this.t = 0; this.closest = 99;
    }
    near(at, n) { const R = root.WATER.WC.R_ARENA; return Array.from({ length: n }, () => { const r = R * Math.sqrt(this.rnd()), a = this.rnd() * 2 * Math.PI; return [at[0] + r * Math.cos(a), at[1] + r * Math.sin(a)]; }); }
    step() {
      if (!this.alive) return; const SB = root.SEEBUG, WC = root.WATER.WC, b = this.body; let n = b.noseWorld();
      const senses = { eye: SB.ringEyes(n, b.th, this.food, this.brain.neye), hunter_eye: this.hunted ? SB.ringEyes(n, b.th, [this.hunter], this.brain.neye) : new Array(this.brain.neye).fill(0) };
      this.senses = senses; b.step([this.brain.step(senses)]); n = b.noseWorld(); this.t++;
      if (this.hunted) { const dx = n[0] - this.hunter[0], dy = n[1] - this.hunter[1], d = Math.max(Math.hypot(dx, dy), 1e-9);
        this.hunter = [this.hunter[0] + dx / d * POND.HUNTER_SPEED * WC.DT, this.hunter[1] + dy / d * POND.HUNTER_SPEED * WC.DT];
        const left = Math.hypot(n[0] - this.hunter[0], n[1] - this.hunter[1]); this.closest = Math.min(this.closest, left); if (left < POND.CATCH) { this.alive = false; return; } }
      for (let i = 0; i < this.food.length; i++) { const d = Math.hypot(this.food[i][0] - n[0], this.food[i][1] - n[1]);
        if (d < WC.EAT) this.meals++; if (d < WC.EAT || d > POND.FAR) this.food[i] = this.near(n, 1)[0]; }
    }
  }

  const api = { card, OrganBrain, Pond, POND, MIX, TISSUE };
  root.Joint = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
