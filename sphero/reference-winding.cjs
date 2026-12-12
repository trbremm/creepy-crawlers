// Open chain of vector cells with an oriented join. One sample fans out
// to every cell, and all other information travels one neighbour per tick.
(function(root) {
  'use strict';
  class Winding {
    constructor(hz, length=50, rate=50) {
      const angle=2*Math.PI*hz/rate;
      this.c=Math.cos(angle);
      this.s=Math.sin(angle);
      this.x=new Float64Array(length);
      this.y=new Float64Array(length);
    }
    tick(value) {
      const {x,y,c,s}=this;
      // Sweeping backwards reads every upstream cell before it changes.
      for (let j=x.length-1;j>0;j--) {
        x[j]=value+c*x[j-1]-s*y[j-1];
        y[j]=s*x[j-1]+c*y[j-1];
      }
      x[0]=value;
      y[0]=0;
    }
    read(length=this.x.length) {
      // A real sinusoid away from DC and Nyquist has two spectral halves.
      return {i:2*this.x[length-1]/length,q:2*this.y[length-1]/length};
    }
  }
  if(typeof module!=='undefined') module.exports=Winding;
  else root.Winding=Winding;
})(globalThis);
