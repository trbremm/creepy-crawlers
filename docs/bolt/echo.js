// One instance per creature. Inputs at 50 Hz. No simulator or event schedule here.
(function(root) {
  'use strict';
  const node = typeof module !== 'undefined';
  const {Strip, Counter} = node ? require('../decide/brain.js') : root.DecideBrain;
  if (node) { require('./echo-weights.js'); require('./knock-weights.js'); }
  const parts = node ? JSON.parse(require('node:fs').readFileSync(
    require.resolve('../decide/decide_parts.js'), 'utf8').trim().slice('window.DECIDE_PARTS='.length,-1))
    : root.DECIDE_PARTS;
  const clip = x => Math.max(0, Math.min(1, x));

  class Memory {
    constructor(seed) {
      this.weights = root.BoltEcho[seed].weights;
      this.line = new Uint8Array(64);
    }
    step(pulse) {
      this.line.copyWithin(1,0,63);
      this.line[0] = Number(Boolean(pulse));
      return this.weights.map(w => {
        let z = w[64];
        for (let i=0; i<64; i++) z += w[i]*this.line[i];
        return Number(z > 0);
      });
    }
  }

  class Needs {
    constructor() {
      const t = parts.tape;
      this.counters = [new Counter(t,.5,t.FULL), new Counter(t,0,t.FULL)];
      this.debt = [0,0];
    }
    // Accelerated metabolism for short experiments. Meal and effort in [0,1].
    step(meal, effort) {
      this.debt[0] += .1 - 12*meal;
      this.debt[1] += .6*effort*effort - .04;
      return this.counters.map((c,i) => {
        if (Math.abs(this.debt[i]) >= 1) {
          const up = this.debt[i] > 0;
          c.tick(up);
          this.debt[i] -= up ? 1 : -1;
        }
        return c.level();
      });
    }
  }

  class Brain {
    constructor(seed, {history=true, settle=true, isolate=true, shareHunger=false, salience=root.KnockPorts[seed].salience, memory=new Memory(seed)}={}) {
      this.memory = memory;
      this.history = history;
      this.previous = this.prior = 0;
      this.gates = ['flee','rest'].map(job =>
        new Strip(root.BoltEcho[seed][job], parts.consts.ALPHA, false));
      this.queue = Array(settle ? 5 : 0).fill(0);
      this.isolate = isolate;
      this.shareHunger = shareHunger;
      this.salience = salience;
      this.out = [0,0];
      this.danger = 0;
    }
    step(pulse, [hunger,fatigue], side=1) {
      const [recent, older] = this.memory.step(pulse);
      // Sample old occupancy at onset so expiry cannot flip a pending choice.
      if (pulse) {
        this.prior = this.previous || older;
        this.queue.fill(0);
      }
      this.previous = recent;
      const [flee,rest] = this.out;
      const drive = (1-rest)*(1-2*flee);
      this.out = this.gates.map((g,i) => clip(g.step([[i && !this.shareHunger ? 0 : hunger,fatigue],[i && this.isolate ? 0 : this.danger,0]])[0][0]));
      this.danger = recent*(this.salience[1] + (this.history ? this.salience[0]*this.prior : 0));
      // Only current evidence energizes the motor socket. The gates have two ticks of latency.
      this.queue.push(recent);
      const motor = Math.round(100*side*drive*recent*this.queue.shift());
      return {pulse,recent,older,prior:this.prior,hunger,fatigue,flee,rest,drive,motor};
    }
  }
  const api = {Brain, Memory, Needs};
  if (node) module.exports = api;
  else root.BoltMind = api;
})(globalThis);
