// Practice in dreams: on deployment, the creature keeps a copy of its CURRENT body (any kind, size, missing legs) and improves its
// trained rule on that copy with evolution strategies, in small time slices while it walks. The "central nervous system" is
// the reward: metres gained towards a target in each imagined 6 s trial. Every few generations the improved rule is checked
// against the one in use on the same imagined trials and adopted only if better. What it learned is remembered per body,
// so restoring a leg brings back the rule for the whole body.
(function (root) {
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
class Dreamer {
  constructor(roll, base, opt = {}) {           // roll(theta, bearing, k) -> score of one imagined 6-8 s trial
    this.rollFn = roll; this.base = base.slice();
    this.th = (opt.start || base).slice(); this.pop = opt.pop || 16; this.sigma = opt.sigma || 0.1; this.lr = opt.lr || 0.05; this.steps = opt.steps || 300;
    this.m = this.th.map(() => 0); this.v = this.th.map(() => 0); this.gen = 0; this.queue = []; this.F = []; this.E = [];
    this.testB = [0, 1, 2, 3, 4, 5, 6, 7].map(k => k * Math.PI / 4); this.inUse = this.th.slice();
    this.score0 = null; this.scoreUse = null; this.history = []; this.adopted = 0; this.phase = 'baseline'; this.pending = null;
    // Kept shallow (owner, 2026-12-04): changes stay within `radius` (a fraction of the trained rule's own size) of the trained rule;
    // a change is adopted only if it beats the rule in use by `margin` on FRESH trials (both scored on the same new trials, so a lucky
    // set of dreams cannot carry it); after `patience` checks without an adoption the creature stops practising this (rests).
    this.radius = opt.radius ?? 0.12; this.margin = opt.margin ?? 0.03; this.patience = opt.patience ?? 4; this.misses = 0; this.resting = false; this.checks = 0;
    this.norm = Math.sqrt(base.reduce((a, x) => a + x * x, 0)) || 1;
  }
  g() { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  roll(th, b, k = 0) { return this.rollFn(th, b, k); }
  test(th, off = 0) { return this.testB.reduce((s, b, k) => s + this.roll(th, b + off * 0.37, k + 1000 * off), 0) / this.testB.length; }
  work(ms) {                                        // run for about ms milliseconds; returns true if the rule in use changed
    const t0 = performance.now(); let changed = false;
    while (!this.resting && performance.now() - t0 < ms) {
      if (this.phase === 'baseline') { this.score0 = this.test(this.inUse); this.scoreUse = this.score0; this.history.push(this.score0); this.phase = 'train'; continue; }
      if (this.phase === 'check') {
        this.checks++; const sc = this.test(this.th, this.checks), su = this.test(this.inUse, this.checks);       // same fresh trials for both
        if (sc > su + this.margin * Math.max(1, Math.abs(su))) { this.inUse = this.th.slice(); this.scoreUse = sc; this.adopted++; changed = true; this.misses = 0; }
        else { this.scoreUse = su; this.misses++; this.th = this.inUse.slice(); this.m = this.th.map(() => 0); this.v = this.th.map(() => 0); }
        this.history.push(this.scoreUse); this.phase = 'train'; if (this.misses >= this.patience) this.resting = true; continue; }
      if (!this.queue.length && !this.F.length) {     // new generation: antithetic pairs, 3 bearings shared by all candidates
        const r0 = Math.random() * 2 * Math.PI; this.bs = [0, 1, 2].map(k => r0 + k * 2 * Math.PI / 3); this.E = [];
        for (let p = 0; p < this.pop; p++) { const e = this.th.map(() => this.g()); this.E.push(e); this.queue.push([p, 1], [p, -1]); }
        this.F = new Array(2 * this.pop).fill(null);
      }
      const [p, s] = this.queue.shift(), cand = this.th.map((x, j) => x + s * this.sigma * this.E[p][j]);
      this.F[2 * p + (s > 0 ? 0 : 1)] = this.bs.reduce((a, b, k) => a + this.roll(cand, b, 100 + this.gen * 3 + k), 0) / 3;
      if (!this.queue.length) {                       // all candidates done: rank-based gradient step (Adam)
        const F = this.F, N = F.length, ord = [...F.keys()].sort((a, b) => F[a] - F[b]), rk = []; ord.forEach((i, r) => rk[i] = r / (N - 1) - 0.5);
        this.gen++;
        for (let j = 0; j < this.th.length; j++) {
          let gr = 0; for (let q = 0; q < this.pop; q++) gr += (rk[2 * q] - rk[2 * q + 1]) * this.E[q][j]; gr /= N * this.sigma;
          this.m[j] = 0.9 * this.m[j] + 0.1 * gr; this.v[j] = 0.999 * this.v[j] + 0.001 * gr * gr;
          this.th[j] += this.lr * (this.m[j] / (1 - 0.9 ** this.gen)) / (Math.sqrt(this.v[j] / (1 - 0.999 ** this.gen)) + 1e-8);
        }
        let d2 = 0; for (let j = 0; j < this.th.length; j++) d2 += (this.th[j] - this.base[j]) ** 2;                    // stay near the trained rule
        const lim = this.radius * this.norm, d = Math.sqrt(d2); if (d > lim) for (let j = 0; j < this.th.length; j++) this.th[j] = this.base[j] + (this.th[j] - this.base[j]) * lim / d;
        this.F = []; if (this.gen % 5 === 0) this.phase = 'check';
      }
    }
    return changed;
  }
}
Dreamer.prototype.drift = function () { let d2 = 0; for (let j = 0; j < this.inUse.length; j++) d2 += (this.inUse[j] - this.base[j]) ** 2; return Math.sqrt(d2) / this.norm; };
root.Dreamer = Dreamer; if (typeof module !== 'undefined') module.exports = Dreamer;
})(typeof window !== 'undefined' ? window : globalThis);
