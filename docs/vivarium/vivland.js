/* vivland.js: shelf-part bugs living on a grown floating island (world.js + floors.js). No drawing: runs in the page and under node.
   Needs ../arena/parts.js, ../arena/arena.js, ../terrain/adders.js and ../terrain/terrain.js loaded first (the same bugs, brains and
   shore sense as the terrain arena; nothing new is trained).
   Food: o.food pellets; a share o.bloomShare grows on the BLOOM region, which moves to another region every o.bloom ticks, the rest
   anywhere by area. So a bug that stays on one floor starves part of the season: it pays to take the stairs and bridges. */
(function (root) {
  'use strict';
  const node = typeof module !== 'undefined';
  const WW = node ? require('./world.js') : root.VivWorld, FL = node ? require('./floors.js') : root.VivFloors, SM = node ? require('./smell.js') : root.VivSmell;
  const T = node ? require('../terrain/terrain.js') : root.TERRAIN, AR = root.ARENA, V = root.VBUG, SB = root.SEEBUG;
  const DEF = { food: 40, season: 3000, bloom: 750, bloomShare: 0.6, eat: 0.9, seeD: 4, drop: true, window: 0, smell: 0, smellL: 12, antA: 0.5, antL: 1.2, smellG: 5, smellW: 0.8, shore: null, wgain: 1.5, start: 'spread' };

  class Vivland {
    constructor(o = {}) {
      this.o = Object.assign({}, DEF, o); this.world = WW.grow(this.o.island ?? 1); this.F = FL.make(this.world, { drop: !!this.o.drop, slide: this.o.slide !== 0 });
      this.rnd = AR.rngOf(this.o.seed ?? 1); this.t = 0; this.gen = 0; this.history = [];
      this.areas = this.F.regs.map(r => this.F.area(r)); this.S = this.o.smell ? SM.make(this.F, { L: this.o.smellL, Lc: this.o.smellLc || 0, foot: this.o.smellFoot || 1, patch: this.o.smellPatch || 0 }) : null; this.order = this.F.regs.map(r => r.id).sort((a, b) => this.rnd() - 0.5);
      this.genomes = this.o.fixed; this.start();
    }
    bloomReg() { return this.order[Math.floor(this.t / this.o.bloom) % this.order.length]; }
    pickReg() { const tot = this.areas.reduce((a, b) => a + b, 0); let s = this.rnd() * tot, k = 0; while (k < this.areas.length - 1 && (s -= this.areas[k]) > 0) k++; return k; }
    placeFood() { const reg = this.rnd() < this.o.bloomShare ? this.bloomReg() : this.pickReg(), p = this.F.place(this.rnd, reg);
      return [p[0], p[1], reg, this.F.shadeAt(p[0], p[1], this.F.regs[reg].z) ? 1 : 0]; }
    start() {
      const regs = this.F.regs; this.t = 0;
      this.bugs = this.genomes.map((g, i) => {
        const reg = this.o.start === 'spread' ? i % regs.length : 0, A = this.F.spawn(this.rnd, reg);
        const e = new V.VMilli(g.ns); e.reset(); e.pos = A.pos; e.th = this.rnd() * 2 * Math.PI; const b = T.makeBrain(g, this.o.shore);
        A.st.visits[reg] = 1; return { g, e, b, A, food: 0, path: [] };
      });
      this.food = Array.from({ length: this.o.food }, () => this.placeFood());
    }
    step() {
      const o = this.o;
      for (const B of this.bugs) {
        const e = B.e, A = B.A, h = e.head(), seen = this.food.filter(f => this.F.sees(A, f[2])), N = B.b.seer ? B.b.seer.N : 12;
        if (o.window && !A.link && !A.fall) for (const L of this.F.links) {   // a link's foot shows food near its far end (a window up the stairs)
          const near = L.a === A.reg ? L.from : L.b === A.reg ? L.to : null; if (!near) continue; const far = near === L.from ? L.to : L.from, other = near === L.from ? L.b : L.a;
          if (this.food.some(f => f[2] === other && Math.hypot(f[0] - far[0], f[1] - far[1]) < o.window)) seen.push([near[0], near[1], A.reg]); }
        const eye = SB.ringEyes(h, e.th, seen, N);
        if (this.S) {   // two antennae smell left and right; the stronger side lights the eye ring at that antenna's bearing (log smell: Weber's law)
          const l = [1, -1].map(sd => { const a = e.th + sd * o.antA; return Math.log(this.S.at(A, h[0] + o.antL * Math.cos(a), h[1] + o.antL * Math.sin(a)) + 1e-3); });
          for (const sd of [0, 1]) { const v = Math.max(0, Math.min(1, o.smellG * (l[sd] - l[1 - sd]))) * o.smellW; if (v <= 0) continue; const ph = (sd ? -1 : 1) * o.antA, acc = Math.PI / N;
            for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ph; dd = Math.atan2(Math.sin(dd), Math.cos(dd)); eye[k] = Math.max(eye[k], v * Math.exp(-dd * dd / (2 * acc * acc))); } } }
        if (B.b.shoreOn) B.b.seer.danger = T.ringEyesR(h, e.th, this.F.dangerNear(A, h[0], h[1], o.seeD), N, o.seeD);
        const old = e.pos.slice(); e.step(B.b.step(eye.map(v => v * B.g.gain), e.a, e.h));
        e.pos = this.F.move(A, old, e.pos);
        if (A.fall) continue;
        const h2 = e.head();
        for (let i = 0; i < this.food.length; i++) { const f = this.food[i];
          if (this.F.sees(A, f[2]) && Math.hypot(f[0] - h2[0], f[1] - h2[1]) < o.eat) { B.food++; this.food[i] = this.placeFood(); } }
        if (this.t % 25 === 0) { B.path.push([e.pos[0], e.pos[1], A.z]); if (B.path.length > 24) B.path.shift(); }
      }
      if (this.S) this.S.step(this.food);
      this.t++;
      if (this.t >= o.season) { this.endSeason(); return true; }
      return false;
    }
    endSeason() {
      const bs = this.bugs, n = bs.length, sum = f => bs.reduce((a, B) => a + f(B), 0);
      this.history.push({ gen: this.gen, mean: sum(B => B.food) / n, links: sum(B => B.A.st.links), falls: sum(B => B.A.st.falls), blocked: sum(B => B.A.st.blocked), slid: sum(B => B.A.st.slid),
        regsVisited: sum(B => Object.keys(B.A.st.visits).length) / n, onLink: sum(B => B.A.link ? 1 : 0), regions: this.F.regs.length,
        perBug: bs.map(B => ({ food: B.food, links: B.A.st.links, falls: B.A.st.falls, blocked: B.A.st.blocked, visits: B.A.st.visits })) });
      this.gen++; this.start();
    }
  }
  const api = { Vivland, DEF };
  if (node) module.exports = api; else root.VIVLAND = api;
})(typeof window !== 'undefined' ? window : globalThis);
