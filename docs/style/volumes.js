// Browser runtime for compiled volume boards (volumes/TOYS.md).
// A toy loads a generated bundle (docs/<toy>/compiled/*.js, written by `python -m volumes.toys build`)
// and runs it with Volumes.board(bundle, variant). The bundle carries the compiler's flat schedule
// (field-board-v1 program) and the frozen weights; nothing here is trained or hand-tuned.
// Also loadable in Node (module.exports) so the build can verify the bundle with this very file.
(function (root) {
  'use strict';

  class Sparse {
    constructor(n, W) { this.n = n; this.i = Int32Array.from(W.i); this.j = Int32Array.from(W.j); this.w = Float64Array.from(W.w); }
    mul(h, out) {
      out.fill(0);
      const I = this.i, J = this.j, w = this.w;
      for (let k = 0; k < w.length; k++) out[I[k]] += w[k] * h[J[k]];
      return out;
    }
  }

  // fly_field_adder: library/density.DenseStrip [field a, sum part, field b] with averaged links.
  // Same arithmetic, in the same order, as docs/fly/adder.js (the toys' shelf adder).
  class FieldAdder {
    constructor(a, alpha, sparse) {
      this.a = a; this.alpha = alpha; this.W = sparse || new Sparse(a.n, a.W);
      this.h = new Float64Array(a.n); this.tmp = new Float64Array(a.n);
      this.out = [0, 0]; this.inp = [[0, 0], [0, 0]];
    }
    reset() { this.h.fill(0); this.out = [0, 0]; this.inp = [[0, 0], [0, 0]]; }
    step(x, y) {
      const a = this.a, h = this.h, alpha = this.alpha;
      this.W.mul(h, this.tmp);
      this.inp = [x.slice(), y.slice()];
      for (let k = 0; k < a.n; k++) {
        if (a.isf[k]) h[k] = x[0] * a.fa[k][0] + x[1] * a.fa[k][1] + y[0] * a.fb[k][0] + y[1] * a.fb[k][1];
        else h[k] = (1 - alpha) * h[k] + alpha * Math.tanh(a.A[k] * h[k] + this.tmp[k] + a.base[k]);
      }
      let ox = 0, oy = 0;
      for (let k = 0; k < a.n; k++) if (a.sl[k] === 1) { ox += h[k] * a.rd[k][0]; oy += h[k] * a.rd[k][1]; }
      this.out = [ox, oy];
      return this.out;
    }
  }

  const KERNELS = {
    fly_field_adder(part) {
      const sparse = new Sparse(part.weights.n, part.weights.W);
      return () => new FieldAdder(part.weights, part.alpha, sparse);
    },
  };

  // One runner per board: each step() is one tick of the compiled schedule.
  // Slot history and every cell's recurrent state belong to the runner; reset() clears both.
  class Board {
    constructor(variant) {
      const {program, part} = variant;
      const make = KERNELS[part.kernel];
      if (!make) throw Error('No browser kernel for ' + part.kernel);
      const newCell = make(part);
      this.program = program; this.part = part;
      this.inputs = Object.entries(program.inputs);
      this.outputs = Object.entries(program.outputs);
      this.zero = Object.freeze([0, 0]);
      this.cells = {};
      this.steps = program.steps.map(([dest, op, args]) => {
        if (op !== 'copy' && op !== part.kernel) throw Error('Unsupported operation ' + op);
        const cell = op === 'copy' ? null : newCell();
        if (cell) this.cells[program.names[dest].replace(/^root\//, '')] = cell;   // 'root/lean' -> cells.lean
        return {dest, cell, args};
      });
      this.reset();
    }
    reset() {
      this.tick = 0;
      this.history = Array.from({length: this.program.depth}, () => Array(this.program.names.length));
      for (const {cell} of this.steps) if (cell) cell.reset();
    }
    step(inputs) {
      const depth = this.history.length, now = this.history[this.tick % depth];
      for (const [name, [slot]] of this.inputs) {
        const v = inputs[name];
        if (!v || v.length !== 2 || !Number.isFinite(v[0]) || !Number.isFinite(v[1])) throw Error('Expected two finite numbers for ' + name);
        now[slot] = [v[0], v[1]];
      }
      const read = ([slot, delay]) => slot < 0 || this.tick < delay ? this.zero : this.history[(this.tick - delay) % depth][slot];
      for (const {dest, cell, args} of this.steps) now[dest] = cell ? cell.step(read(args[0]), read(args[1])) : read(args[0]);
      this.tick++;
      const out = {};
      for (const [name, [slot]] of this.outputs) out[name] = now[slot].slice();
      return out;
    }
  }

  const Volumes = {
    Sparse, FieldAdder, KERNELS, Board,
    // bundle: window.VOLUME_BOARDS[key]; variant: one of bundle.variants' keys (e.g. '1/2' = seed 1, density 2).
    board(bundle, variant) {
      if (!bundle || bundle.format !== 'toy-board-v1') throw Error('Not a toy-board-v1 bundle');
      const v = bundle.variants[variant];
      if (!v) throw Error('No variant ' + variant + ' in ' + bundle.board);
      return new Board(v);
    },
    // A one-line provenance string for the page: which shelf files the board was compiled from.
    provenance(bundle) {
      const src = bundle.sources.map(s => s.path.split('/').pop() + ' ' + s.sha256.slice(0, 8)).join(', ');
      return `${bundle.board}: compiled by ${bundle.compiler} from ${src}`;
    },
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = Volumes;
  else root.Volumes = Volumes;
})(typeof window !== 'undefined' ? window : globalThis);
