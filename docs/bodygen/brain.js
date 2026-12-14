// The fish brain built from the same genome as the body, and the birth probe.
// Brain: the shelf fish of water/fish.py (clock ring -> wave chain; eye ring -> bearing -> steer -> cord; hand glue
// bend = amp * y - gain * s at each joint), with the chains as long as the plan's spine and the eye as large as the
// card's eye port. The two numbers of the glue (amp, gain) are "numbers no rule derives" on the body card.
// Probe: before any food, the body swims with steer held at +1 and at -1; an outside observer reads how fast it turns
// and how much its path bends. That is the EFFECT of the steer port on this body, sign included.
(function (root) {
  'use strict';
  const need = n => root[n] || (typeof require !== 'undefined' ? null : null);
  function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function newFood(rnd, n, R) { return Array.from({ length: n }, () => { const r = R * Math.sqrt(rnd()), a = rnd() * 2 * Math.PI; return [r * Math.cos(a), r * Math.sin(a)]; }); }

  class GenomeBrain {
    // ports: the card's ports (what the brain is built for); mix: shelf part names; numbers: {amp, gain}
    constructor(card, mix, numbers) {
      const LB = root.LIBBUG, SB = root.SEEBUG, WA = root.WATER;
      this.ports = { senses: card.senses, actions: card.actions }; this.nj = card.actions.bends.size; this.neye = card.senses.eye.size;
      this.amp = numbers.amp; this.gain = numbers.gain; this.hold = null;       // hold: a steer value forced by the probe
      this.clock = new LB.Ring(mix.clock, WA.WC.CLOCK_N); this.wave = new LB.Chain([[mix.wave, this.nj]]); this.cord = new LB.Chain([[mix.cord, this.nj]]);
      this.seer = new SB.Seer(mix.bearing, mix.steer, this.neye); this.c_prev = [0, 0]; this.s_prev = [0, 0]; this.s0 = 0; this.s = new Array(this.nj).fill(0);
    }
    step(eye) {
      const s0 = this.hold != null ? this.hold : this.seer.step(eye), s = this.cord.step(this.s_prev); this.s_prev = [s0, 0];
      const c = this.clock.step(), y = this.wave.step(this.c_prev); this.c_prev = [c, 0]; this.y = y; this.s = s; this.s0 = s0;
      return y.map((v, j) => this.amp * v - this.gain * s[j]);
    }
  }

  // Swim `secs` with steer held at +1, then a fresh run at -1. Returns the turn per second and per metre for ONE unit of
  // steer (half the difference of the two runs), read over whole beats after a warm-up. make() returns a fresh [body, brain].
  function probe(make, secs = 10, warm = 4, dt = 0.02, beat = 16) {
    const run = hold => { const [body, brain] = make(); brain.hold = hold; body.reset(0, 0, 0); const eye = new Array(brain.neye).fill(0);
      const T0 = Math.round(warm / dt / beat) * beat, T1 = T0 + Math.round((secs - warm) / dt / beat) * beat; let th0 = 0, d0 = 0;
      for (let t = 0; t < T1; t++) { if (t === T0) { th0 = body.th; d0 = body.dist; } body.step([brain.step(eye)]); }
      return { turn: body.th - th0, dist: body.dist - d0, time: (T1 - T0) * dt }; };
    const a = run(1), b = run(-1), turn = (a.turn - b.turn) / 2, dist = (a.dist + b.dist) / 2;
    return { rate: turn / a.time, curve: turn / dist, speed: dist / a.time, bias: (a.turn + b.turn) / 2 / a.time };
  }

  // Find the gain at which one unit of steer has the wanted effect ('rate' rad/s or 'curve' rad/m): start from the typed
  // gain, assume the effect grows with the gain, correct up to `rounds` times. The sign comes out of the first probe.
  function calibrate(makeAt, typed, what, target, rounds = 4) {
    let g = typed, log = [];
    for (let r = 0; r < rounds; r++) {
      const e = probe(() => makeAt(g))[what]; log.push({ gain: g, effect: e });
      if (!isFinite(e) || Math.abs(e) < 1e-6) break;
      const next = g * target / e; if (Math.abs(next - g) < 1e-3 * Math.abs(g)) { g = next; break; }
      g = Math.max(-2, Math.min(2, next));
    }
    return { gain: g, log };
  }

  const api = { GenomeBrain, probe, calibrate, mulberry32, newFood };
  root.BodyBrain = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
