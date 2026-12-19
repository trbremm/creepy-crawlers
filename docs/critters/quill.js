// Each port owns two trained field strips. Only the winning strip receives
// the next change in sensation. The second strip forgets during inactivity.
(function (root) {
  const unit = n => Math.max(0, Math.min(1, n));
  class Quill {
    constructor(g = root.QUILL_GENOME) {
      this.g = g;
      this.channels = Object.entries(g.ports).map(([name, gain]) => ({
        name, gain, drive: new root.EffortCell(g.seed), result: new root.EffortCell(g.seed)
      }));
      this.last = 'none';
      this.previous = null;
      this.scores = [];
    }
    step(x, body, skills, feedback = true) {
      const {hunger, cold, pace, detour, back, curious, listen, feel} = body;
      const wall = Math.max(...x.slice(6, 11));
      const stimulus = {
        seek: .58 + .32*hunger + .1*x[2], flee: (x[5]-.16)*4,
        avoid: (wall-.32)*1.8, warm: cold*cold,
        trail: Math.max(x[11], x[12])*3, listen: (1-hunger)*Math.max(x[16], x[17])*35,
        feel: 1-hunger, curious: 1-hunger, pace: 1, detour: 1, back: 1
      };
      const available = {pace, detour, back, curious, listen, feel};
      const now = [x[2], x[5], wall, hunger, cold];
      const p = this.previous || now;
      // Reward approaching a meal, leaving danger or relieving a need.
      const relief = (p[3]-hunger) + (p[4]-cold);
      const change = {seek: x[2]-p[0], flee: p[1]-x[5], avoid: p[2]-wall, back: p[2]-wall};
      this.scores.length = 0;
      let best = 0, winner = 'none';
      for (const {name, gain, drive, result} of this.channels) {
        const on = (name in available ? available[name] : true) &&
          (['pace','detour','back'].includes(name) || skills.has(name));
        const outcome = this.last === name ? relief + (change[name] || 0) : 0;
        const trace = result.step(Math.max(-.5, Math.min(.5, outcome*8)));
        const input = on ? unit(stimulus[name]) * gain : 0;
        let signal = Math.min(.5, input * (1 + (feedback ? this.g.feedback*trace*2 : 0)));
        if (this.extension) signal = this.extension.feed(name, signal, this.last === name, trace, feedback);
        // A strip needs one propagation step before the read plane responds.
        if (!this.previous) drive.step(signal);
        const score = drive.step(signal);
        if (!on) continue;
        this.scores.push({name, score, trace});
        if (score > best) { best = score; winner = name; }
      }
      if (this.extension) this.extension.advance();
      this.previous = now;
      return this.last = winner;
    }
    save() {
      return {last:this.last, previous:this.previous,
        fields:this.channels.map(c => [[...c.drive.h], [...c.result.h]])};
    }
    restore(state) {
      this.last = state.last;
      this.previous = state.previous;
      this.channels.forEach((c,i) => {
        c.drive.h.set(state.fields[i][0]);
        c.result.h.set(state.fields[i][1]);
      });
      return this;
    }
  }
  root.Quill = Quill;
})(window);
