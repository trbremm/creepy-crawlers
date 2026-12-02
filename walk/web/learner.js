// Practice in dreams: on deployment, the creature keeps a copy of its CURRENT body (leg count, missing legs) and improves its
// trained rule on that copy with evolution strategies, in small time slices while it walks. The "central nervous system" is
// the reward: metres gained towards a target in each imagined 6 s trial. Every few generations the improved rule is checked
// against the one in use on the same imagined trials and adopted only if better. What it learned is remembered per body,
// so restoring a leg brings back the rule for the whole body.
(function (root) {
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
class Dreamer {
  constructor(S, base, kind, n, alive, opt = {}) {
    Object.assign(this, { S, kind, n, alive: alive.slice(), base: base.slice() });
    this.th = (opt.start || base).slice(); this.pop = opt.pop || 16; this.sigma = opt.sigma || 0.1; this.lr = opt.lr || 0.05; this.steps = opt.steps || 300;
    this.m = this.th.map(() => 0); this.v = this.th.map(() => 0); this.gen = 0; this.queue = []; this.F = []; this.E = [];
    this.testB = [0, 1, 2, 3, 4, 5, 6, 7].map(k => k * Math.PI / 4); this.inUse = this.th.slice();
    this.score0 = null; this.scoreUse = null; this.history = []; this.adopted = 0; this.phase = 'baseline'; this.pending = null;
  }
  g() { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  roll(th, b) {
    const S = this.S, env = new S.Crawler(this.n); let o = env.reset(); this.alive.forEach((a, i) => env.alive[i] = a);
    const c = new S.LegRule(th, this.kind); c.reset(env); const T = [40 * Math.cos(b), 40 * Math.sin(b)];
    for (let t = 0; t < this.steps; t++) { const cmd = Math.max(-1, Math.min(1, wrap(Math.atan2(T[1] - env.pos[1], T[0] - env.pos[0]) - env.th) / (Math.PI / 2))); o = env.step(c.act(o, cmd)); }
    return 40 - Math.hypot(T[0] - env.pos[0], T[1] - env.pos[1]);
  }
  test(th) { return this.testB.reduce((s, b) => s + this.roll(th, b), 0) / this.testB.length; }
  work(ms) {                                        // run for about ms milliseconds; returns true if the rule in use changed
    const t0 = performance.now(); let changed = false;
    while (performance.now() - t0 < ms) {
      if (this.phase === 'baseline') { this.score0 = this.test(this.inUse); this.scoreUse = this.score0; this.history.push(this.score0); this.phase = 'train'; continue; }
      if (this.phase === 'check') { const s = this.test(this.th); if (s > this.scoreUse) { this.inUse = this.th.slice(); this.scoreUse = s; this.adopted++; changed = true; } this.history.push(this.scoreUse); this.phase = 'train'; continue; }
      if (!this.queue.length && !this.F.length) {     // new generation: antithetic pairs, 3 bearings shared by all candidates
        const r0 = Math.random() * 2 * Math.PI; this.bs = [0, 1, 2].map(k => r0 + k * 2 * Math.PI / 3); this.E = [];
        for (let p = 0; p < this.pop; p++) { const e = this.th.map(() => this.g()); this.E.push(e); this.queue.push([p, 1], [p, -1]); }
        this.F = new Array(2 * this.pop).fill(null);
      }
      const [p, s] = this.queue.shift(), cand = this.th.map((x, j) => x + s * this.sigma * this.E[p][j]);
      this.F[2 * p + (s > 0 ? 0 : 1)] = this.bs.reduce((a, b) => a + this.roll(cand, b), 0) / 3;
      if (!this.queue.length) {                       // all candidates done: rank-based gradient step (Adam)
        const F = this.F, N = F.length, ord = [...F.keys()].sort((a, b) => F[a] - F[b]), rk = []; ord.forEach((i, r) => rk[i] = r / (N - 1) - 0.5);
        this.gen++;
        for (let j = 0; j < this.th.length; j++) {
          let gr = 0; for (let q = 0; q < this.pop; q++) gr += (rk[2 * q] - rk[2 * q + 1]) * this.E[q][j]; gr /= N * this.sigma;
          this.m[j] = 0.9 * this.m[j] + 0.1 * gr; this.v[j] = 0.999 * this.v[j] + 0.001 * gr * gr;
          this.th[j] += this.lr * (this.m[j] / (1 - 0.9 ** this.gen)) / (Math.sqrt(this.v[j] / (1 - 0.999 ** this.gen)) + 1e-8);
        }
        this.F = []; if (this.gen % 5 === 0) this.phase = 'check';
      }
    }
    return changed;
  }
}
root.Dreamer = Dreamer; if (typeof module !== 'undefined') module.exports = Dreamer;
})(typeof window !== 'undefined' ? window : globalThis);
