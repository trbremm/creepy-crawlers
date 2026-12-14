'use strict';

function create(bits) {
  if (typeof bits !== 'string' || bits.length === 0 || !/^[01]+$/.test(bits)) {
    throw new TypeError('bits must be a nonempty string of 0s and 1s');
  }

  const tape = new Map();
  for (let i = 0; i < bits.length; i += 1) {
    tape.set(i, Number(bits[i]));
  }

  return { tape, head: bits.length - 1, state: 0, ticks: 0 };
}

function step(machine, controller) {
  const symbol = machine.tape.get(machine.head) ?? 2;
  const result = controller(machine.state, symbol);
  if (!Array.isArray(result) || result.length !== 3 ||
      !result.every(Number.isInteger) ||
      result[0] < 0 || result[0] > 2 ||
      result[1] < 0 || result[1] > 2 ||
      result[2] < 0 || result[2] > 2) {
    throw new TypeError('controller must return [write, move, next] integers from 0 to 2');
  }

  const [write, move, next] = result;
  if (write === 2) machine.tape.delete(machine.head);
  else machine.tape.set(machine.head, write);
  if (move === 0) machine.head -= 1;
  else if (move === 2) machine.head += 1;
  machine.state = next;
  machine.ticks += 1;
  return machine;
}

module.exports = { create, step };