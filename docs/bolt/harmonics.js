// Shared axial delay. Each channel has one sleeve over the same rail layout.
(function(root) {
  'use strict';
  const {circle,sleeve,Delay,Pickup,nesting}=typeof module!=='undefined'?require('./helix.js'):root.Helix;
  const N=50, bins=24;
  const rails=circle(N);
  const shapes=Array.from({length:bins},(_,j)=>sleeve(N/(j+1),N));
  class Bank {
    constructor() {
      this.delay=new Delay(N);
      const scratch=new Float64Array(N);
      this.pickups=shapes.map(pins=>new Pickup(rails,pins,scratch));
      this.dirty=true;
      this.channels={i:new Float64Array(bins+1),q:new Float64Array(bins+1)};
    }
    tick(value) {
      this.delay.tick(value);
      this.dirty=true;
    }
    // Preserve the old unnormalised i/q ports. Only evaluate a requested frame.
    read() {
      if (this.dirty) {
        this.pickups.forEach((pickup,j)=>{
          const {i,q}=pickup.read(this.delay);
          this.channels.i[j+1]=i*N/2;
          this.channels.q[j+1]=q*N/2;
        });
        this.dirty=false;
      }
      return this.channels;
    }
    get i() { return this.read().i; }
    get q() { return this.read().q; }
    magnitudes() {
      const {i,q}=this.read();
      return i.map((x,k)=>Math.hypot(x,q[k])*2/N);
    }
  }
  const joins=nesting(bins);
  function lattice(values,inverse=false) {
    const a=Float64Array.from(values);
    // In child order every lower ring is already resolved during inversion.
    for(const {parent,child,share} of joins)
      a[child]+=share*(inverse?-a[parent]:values[parent]);
    return a;
  }
  // Independent synthetic source. Two families overlap at 12 and 24 Hz.
  function example(mode) {
    const bank=new Bank();
    for(let n=0;n<N;n++) {
      let sample=0;
      for(const [f,a] of [[4,1],[6,.8]]) for(let m=1;f*m<=bins;m++) {
        if(mode==='missing' && f===4 && m===1) continue;
        const sign=mode==='opposed' && f===6 && f*m===12 ? -1 : 1;
        sample+=sign*a/m*Math.cos(2*Math.PI*n*f*m/N);
      }
      bank.tick(sample);
    }
    return bank.magnitudes();
  }
  const api={Bank,lattice,example};
  if(typeof module!=='undefined') module.exports=api;
  else root.Harmonics=api;
})(globalThis);
