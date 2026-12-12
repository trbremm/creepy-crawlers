// Browser runtime for compiled volume boards (volumes/TOYS.md).
// A toy loads a generated bundle (docs/<toy>/compiled/*.js, written by `python -m volumes.toys build`)
// and runs it with Volumes.board(bundle, variant). The bundle carries the compiler's flat schedule
// (field-board-v1 or mixed-board-v1 program) and the frozen weights; nothing here is trained or hand-tuned.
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

  // strip: any shelf part exported by volumes/strip.py. Each field point is written by one input
  // (fin = which input, fu = its direction); the readout sums the points on the selected out slice.
  class StripCell {
    constructor(part, sparse) {
      const w = part.weights;
      this.w = w; this.alpha = part.alpha; this.W = sparse || new Sparse(w.n, w.W);
      this.out_slice = part.out_slice;
      this.dip = part.output === 'dip64';
      this.h = new Float64Array(w.n); this.tmp = new Float64Array(w.n);
      this.out = [0, 0]; this.inp = [];
    }
    reset() { this.h.fill(0); this.out = [0, 0]; this.inp = []; }
    step(...xs) {
      const w = this.w, h = this.h, alpha = this.alpha;
      this.W.mul(h, this.tmp);
      this.inp = xs.map(x => x.slice());
      for (let k = 0; k < w.n; k++) {
        if (w.isf[k]) { const x = xs[w.fin[k]], u = w.fu[k]; h[k] = 0 + x[0] * u[0] + x[1] * u[1]; }
        else h[k] = (1 - alpha) * h[k] + alpha * Math.tanh(w.A[k] * h[k] + this.tmp[k] + w.base[k]);
      }
      let ox = 0, oy = 0;
      for (let k = 0; k < w.n; k++) if (w.sl[k] === this.out_slice) { ox += h[k] * w.rd[k][0]; oy += h[k] * w.rd[k][1]; }
      this.out = this.dip ? [ox, 0] : [ox, oy];
      return this.out;
    }
  }

  // A cell factory per part; cells of one part share its sparse weights.
  const KERNELS = {
    fly_field_adder(part) {
      const sparse = new Sparse(part.weights.n, part.weights.W);
      return () => new FieldAdder(part.weights, part.alpha, sparse);
    },
    strip(part) {
      const sparse = new Sparse(part.weights.n, part.weights.W);
      return () => new StripCell(part, sparse);
    },
  };

  function rational(text) {
    const [a, b = '1'] = String(text).split('/');
    const v = Number(a) / Number(b);
    if (!Number.isFinite(v)) throw Error('Bad constant ' + text);
    return v;
  }

  // Weightless geometry between parts (volumes/mixed_board.py geometry(): the same arithmetic in the same order).
  // Every value is an [x, y] pair; a dip is [d, 0]; a gain literal is a plain number.
  function geometry(op, a) {
    const k = a.length > 1 && typeof a[1] === 'number' ? a[1] : 0;
    switch (op) {
      case 'dip_x': case 'x_of': return [a[0][0], 0];
      case 'dip_y': return [0, a[0][0]];
      case 'y_of': return [a[0][1], 0];
      case 'mirror_y': return [a[0][0], -a[0][1]];
      case 'scale': case 'scale_dip': return [k * a[0][0], k * a[0][1]];
      case 'pack': return [a[0][0], a[1][0]];
      case 'shift': return [a[0][0] + k, a[0][1] + k];
      case 'shift_dip': return [a[0][0] + k, 0];
      case 'clip': return [Math.max(-k, Math.min(k, a[0][0])), Math.max(-k, Math.min(k, a[0][1]))];
      case 'clip_dip': return [Math.max(-k, Math.min(k, a[0][0])), 0];
      case 'scale_xy': { const ky = typeof a[2] === 'number' ? a[2] : 0; return [k * a[0][0], ky * a[0][1]]; }
      case 'plus': return [a[0][0] + a[1][0], a[0][1] + a[1][1]];
      case 'rotate': {
        const ph = Math.atan2(a[1][1], a[1][0]), c = Math.cos(ph), s = Math.sin(ph);
        return [c * a[0][0] - s * a[0][1], s * a[0][0] + c * a[0][1]];
      }
    }
    throw Error('Unknown geometry ' + op);
  }

  // One runner per board: each step() is one tick of the compiled schedule.
  // field-board-v1: one part, every operation is that part's kernel or a copy.
  // mixed-board-v1: several parts (units, keyed by operation name) and weightless geometry between them.
  // Slot history and every cell's recurrent state belong to the runner; reset() clears both.
  class Board {
    constructor(variant) {
      const program = variant.program;
      const units = variant.format === 'mixed-board-v1' ? variant.units
        : {[variant.part.kernel]: {part: variant.part}};
      const makers = {};
      for (const [op, unit] of Object.entries(units)) {
        const make = KERNELS[unit.part.kernel];
        if (!make) throw Error('No browser kernel for ' + unit.part.kernel);
        makers[op] = make(unit.part);
      }
      this.program = program;
      this.inputs = Object.entries(program.inputs);
      this.outputs = Object.entries(program.outputs);
      this.cells = {};
      this.steps = program.steps.map(([dest, op, args]) => {
        const cell = makers[op] ? makers[op]() : null;
        if (!cell && op !== 'copy') geometry(op, [[0, 0], [1, 0], 0]);   // unknown operations fail at load, not mid-flight
        if (cell) this.cells[program.names[dest].replace(/^root\//, '')] = cell;   // 'root/lean' -> cells.lean
        const reads = args.map(([slot, delay, init]) => [slot, delay, slot < 0 ? (init === '0' ? [0, 0] : rational(init)) : null]);
        return {dest, op, cell, reads};
      });
      this.reset();
    }
    reset() {
      this.tick = 0;
      this.history = Array.from({length: this.program.depth}, () => Array(this.program.names.length).fill(null));
      for (const {cell} of this.steps) if (cell) cell.reset();
    }
    step(inputs) {
      const depth = this.history.length, now = this.history[this.tick % depth], zero = [0, 0];
      for (const [name, [slot, kind]] of this.inputs) {
        const v = kind === 'dip64' ? [inputs[name], 0] : inputs[name];
        if (!v || v.length !== 2 || !Number.isFinite(v[0]) || !Number.isFinite(v[1])) throw Error('Bad input ' + name + ' ' + JSON.stringify(v) + ' ' + (v && v.constructor.name));
        now[slot] = [v[0], v[1]];
      }
      for (const {dest, op, cell, reads} of this.steps) {
        const a = reads.map(([slot, delay, k]) => slot < 0 ? k : this.tick < delay ? zero : this.history[(this.tick - delay) % depth][slot]);
        now[dest] = cell ? cell.step(...a).slice() : op === 'copy' ? a[0] : geometry(op, a);
      }
      this.tick++;
      const out = {};
      for (const [name, [slot, kind]] of this.outputs) out[name] = kind === 'dip64' ? now[slot][0] : now[slot].slice();
      return out;
    }
  }

  const Volumes = {
    Sparse, FieldAdder, StripCell, KERNELS, Board, geometry,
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
