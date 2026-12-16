'use strict';

class Sparse {
  constructor(n, W) {
    this.n = n;
    this.i = Int32Array.from(W.i);
    this.j = Int32Array.from(W.j);
    this.w = Float64Array.from(W.w);
  }

  mul(h, out) {
    out.fill(0);
    const I = this.i, J = this.j, w = this.w;
    for (let k = 0; k < w.length; k++) out[I[k]] += w[k] * h[J[k]];
    return out;
  }
}

// library/density.DenseStrip [field a, sum part, field b], averaged links.
class Adder {
  constructor(a, alpha, gain = 1, sparseWeights = new Sparse(a.n, a.W)) {
    this.a = a;
    this.alpha = alpha;
    this.gain = gain;
    this.W = sparseWeights;
    this.h = new Float64Array(a.n);
    this.tmp = new Float64Array(a.n);
    this.out = [0, 0];
    this.inp = [[0, 0], [0, 0]];
  }

  step(x, y) {
    const {a, h, alpha} = this;
    this.W.mul(h, this.tmp);
    if (this.materialSlots) globalThis.HyperBench?.strip(h,this.tmp,this.materialSlots);
    this.inp = [x.slice(), y.slice()];
    for (let k = 0; k < a.n; k++) {
      if (a.isf[k]) {
        h[k] = x[0] * a.fa[k][0] + x[1] * a.fa[k][1] + y[0] * a.fb[k][0] + y[1] * a.fb[k][1];
      } else {
        h[k] = (1 - alpha) * h[k] + alpha * Math.tanh(a.A[k] * h[k] + this.tmp[k] + a.base[k]);
      }
    }
    let ox = 0, oy = 0;
    for (let k = 0; k < a.n; k++) {
      if (a.sl[k] === 1) {
        ox += h[k] * a.rd[k][0];
        oy += h[k] * a.rd[k][1];
      }
    }
    this.out = [this.gain * ox, this.gain * oy];
    return this.out;
  }
}

if (typeof module !== 'undefined') module.exports = {Adder, Sparse};
