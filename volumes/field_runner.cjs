'use strict';
const { Adder, Sparse } = require('../docs/fly/adder.js');

// Each call advances one tick. Slot history and recurrent cells belong to this runner.
class FieldRunner {
  constructor({ format, part, program }, makeCell) {
    if (format !== 'field-board-v1' || part.kernel !== 'fly_field_adder') throw Error('Unsupported field board');
    this.program = program;
    this.inputs = Object.entries(program.inputs);
    this.outputs = Object.entries(program.outputs);
    if (!makeCell) {
      const weights = part.weights;
      const sparse = new Sparse(weights.n, weights.W);
      makeCell = () => new Adder(weights, part.alpha, 1, sparse);
    }
    this.zero = Object.freeze([0, 0]);
    this.steps = program.steps.map(([dest, op, args]) => {
      if (op !== 'copy' && op !== part.kernel) throw Error('Unsupported field operation ' + op);
      const cell = op === 'copy' ? null : makeCell();
      return { dest, cell, args };
    });
    this.reset();
  }

  reset() {
    this.tick = 0;
    this.history = Array.from({ length: this.program.depth }, () => Array(this.program.names.length));
    for (const { cell } of this.steps) {
      if (cell?.reset) cell.reset();
      else if (cell) cell.h.fill(0);
    }
  }

  step(inputs) {
    const depth = this.history.length;
    const now = this.history[this.tick % depth];
    for (const [name, [slot]] of this.inputs) {
      const v = inputs[name];
      if (!v || v.length !== 2 || !Number.isFinite(v[0]) || !Number.isFinite(v[1])) {
        throw Error('Expected two finite numbers for ' + name);
      }
      now[slot] = [v[0], v[1]];
    }
    const read = ([slot, delay]) => slot < 0 || this.tick < delay
      ? this.zero : this.history[(this.tick - delay) % depth][slot];
    for (const { dest, cell, args } of this.steps) {
      now[dest] = cell ? cell.step(read(args[0]), read(args[1])) : read(args[0]);
    }
    this.tick++;
    return Object.fromEntries(this.outputs.map(([name, [slot]]) => [name, now[slot].slice()]));
  }
}

module.exports = { FieldRunner };
