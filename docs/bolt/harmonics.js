// One delay ring feeds a bank of rotating arrows. On the 50-sample grid
// each arrow makes a whole number of turns before the oldest sample leaves.
(function(root) {
  'use strict';
  const N=50, bins=24;
  const vector=()=>new Float64Array(bins+1);
  const cos=vector(),sin=vector();
  for(let k=1;k<=bins;k++) {
    cos[k]=Math.cos(2*Math.PI*k/N);
    sin[k]=Math.sin(2*Math.PI*k/N);
  }
  class Bank {
    constructor() {
      this.ring=new Float64Array(N);
      this.cursor=0;
      this.i=vector();
      this.q=vector();
    }
    tick(value) {
      const {ring,cursor,i,q}=this;
      const change=value-ring[cursor];
      ring[cursor]=value;
      this.cursor=(cursor+1)%N;
      for(let k=1;k<=bins;k++) {
        const x=i[k],y=q[k];
        i[k]=cos[k]*x-sin[k]*y+change;
        q[k]=sin[k]*x+cos[k]*y;
      }
    }
    magnitudes() {
      return this.i.map((x,k)=>Math.hypot(x,this.q[k])*2/N);
    }
  }
  // Divisibility graph. One pass per prime avoids counting both 2*3 and
  // 3*2. Descending order on the inverse reads each parent before undoing it.
  const primes=[2,3,5,7,11,13,17,19,23];
  function lattice(values,inverse=false) {
    const a=Float64Array.from(values);
    for (const p of inverse?primes.slice().reverse():primes) {
      if (inverse) {
        for(let k=Math.floor(bins/p);k>=1;k--) a[p*k]-=a[k]/p;
      } else {
        for(let k=1;p*k<=bins;k++) a[p*k]+=a[k]/p;
      }
    }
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
