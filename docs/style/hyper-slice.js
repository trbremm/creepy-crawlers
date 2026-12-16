// Browser port of hyper_shelf/material.py. One independent volume per physical slice.
// Positions are the toy's sampled sites. Ten packets cover the full 100 ms support.
(function (root) {
'use strict';
const clamp = (x, bound) => Math.min(bound, Math.max(-bound, x));
const relax = -Math.expm1(-.01/.08), write = -Math.expm1(-.01/.4);
class Slice {
  constructor(points, offset = 0) {
    this.offset = offset;
    this.n = points.length;
    this.d2 = points.map(a => Float64Array.from(points, b =>
      (a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2));
    this.bend = new Float64Array(this.n);
    this.rest = new Float64Array(this.n);
    this.sum = new Float64Array(this.n);
    this.mass = new Float64Array(this.n);
    this.packets = Array.from({length:10}, () => ({
      wave:new Float64Array(this.n), shape:new Float64Array(this.n)
    }));
  }
  tick(h) {
    const {n, offset, bend, rest, sum, mass, packets, d2} = this;
    sum.fill(0);
    mass.fill(.25);
    for (let k=0; k<10; k++) {
      const {wave,shape} = packets[k];
      for (let j=0; j<n; j++) {
        const s = shape[j], width = .02 + .01*s;
        const section = 1 - ((.01*(k+1)-.04-.03*s)/width)**2;
        if (section <= 0) continue;
        for (let i=0; i<n; i++) {
          const reach = .65 + .25*(s + Math.abs(bend[i]));
          const overlap = section - d2[j][i]/(reach*reach);
          if (overlap <= 0) continue;
          const weight = .01/width * overlap*overlap;
          sum[i] += weight*wave[j];
          mass[i] += weight;
        }
      }
    }
    const next = packets.pop();
    for (let i=0; i<n; i++) {
      const x = h[offset+i];
      const target = clamp(rest[i]+.75*x+.25*sum[i]/mass[i], 1);
      bend[i] += relax*(target-bend[i]);
      const strain = bend[i]-rest[i];
      const excess = Math.sign(strain)*Math.max(0, Math.abs(strain)-.3);
      rest[i] = clamp(rest[i]+write*Math.abs(x)*excess, .35);
      next.shape[i] = Math.abs(bend[i]);
      next.wave[i] = x;
    }
    packets.unshift(next);
  }
  advance(h, drive) {
    this.tick(h);
    this.tick(h);
    for (let i=0; i<this.n; i++) drive[this.offset+i] = .05*this.bend[i];
  }
  peak() {
    let v = 0;
    for (const x of this.rest) v = Math.max(v, Math.abs(x));
    return v/.35;
  }
}
root.HyperSlice = Slice;
if (typeof module !== 'undefined') module.exports = Slice;
})(globalThis);
