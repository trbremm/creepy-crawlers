// A pair of approaching axons per inherited port and two deeper sites.
// Each new cell can conduct on the following tick. Only occupancy changes.
(function(root) {
  class Arbor {
    constructor(g, origin, cut) {
      this.g = g;
      this.origin = origin;
      this.cut = cut;
      this.state = {tick:0, births:[], lanes:{}};
      for (const name of Object.keys(g.parent.ports)) {
        this.state.lanes[name] = {on:[1,0,0,1,0,0,1,0,0], v:Array(9).fill(0),
          pressure:[0,0,0], center:0};
      }
    }
    feed(name, input, active, trace, feedback) {
      const {g} = this, l = this.state.lanes[name], x = l.v, a = l.on;
      // The motor terminal receives a copy of the previous dispatch.
      x[0] = input;
      x[6] = active ? g.motor + (feedback ? trace : 0) : 0;
      const join = a[1] && a[2] && a[4] && a[5];
      const sensory = a[1] && a[2] ? x[2] : 0;
      const motor = a[4] && a[5] ? x[4] : 0;
      const mix = (old, value) => old*g.leak + value*(1-g.leak);
      const next = x.slice();
      for (const j of [1,2,4,5]) if (a[j]) {
        const d = j<3 ? -1 : 1;
        next[j] = mix(x[j], x[j+d] + g.spread*(x[j-d]-x[j]));
      }
      next[3] = mix(x[3], l.center + sensory - motor);
      if (a[7]) next[7] = mix(x[7], x[3]);
      if (a[8]) next[8] = mix(x[8], x[7]);
      // Resource competition depends only on activity at living tips.
      const outward = this.origin === 'center';
      for (const side of [0,1]) {
        const tip = outward ? 3 : side*6;
        const d = (side ? -1 : 1)*(outward ? -1 : 1);
        const here = a[tip+d] ? tip+d : tip;
        l.pressure[side] = g.decay*l.pressure[side] + Math.abs(x[here]);
      }
      if (join) l.pressure[2] = g.decay*l.pressure[2]+Math.abs(x[a[7]?7:3]);
      const flow = join && !this.cut ? x[3] + x[7] - x[8] : 0;
      if(this.adjust) for(const j of [1,2,4,5,7,8]) if(a[j]){
        const source = j===7?3:j===8?7:j+(j<3?-1:1);
        next[j]=this.adjust(name,j,next[j],x[source]);
      }
      l.v = next;
      return Math.max(0, Math.min(.5, input*(1 + g.gain*flow)));
    }
    advance() {
      const {g,state:s} = this;
      if (++s.tick % g.interval || s.births.length >= g.budget) return;
      let best = -1, winner;
      for (const [name,l] of Object.entries(s.lanes)) {
        const paths = this.origin==='center' ? [[2,1],[4,5],[7,8]] : [[1,2],[5,4],[7,8]];
        for (let k=0;k<3;k++) {
          if (k===2 && ![1,2,4,5].every(j=>l.on[j])) continue;
          const site = paths[k].find(j=>!l.on[j]);
          if (site && l.pressure[k]>best) {
            best = l.pressure[k];
            winner = {name,k,site};
          }
        }
      }
      if (!winner) return;
      const {name,k,site} = winner, lane=s.lanes[name];
      lane.on[site]=1;
      lane.pressure[k]=0;
      s.births.push([s.tick,name,site]);
    }
  }

  root.InwardArbor=Arbor;
})(globalThis);
