/** Run a trusted compiled schedule with JavaScript Number arithmetic. */

import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const ops = {
  copy: x => x,
  add: (a, b) => a + b,
  mul: (a, b) => a * b,
  half: x => -x,
  clip: (x, limit) => Math.max(-limit, Math.min(limit, x)),
  threshold: (x, limit, power) => x >= limit ? power : x <= -limit ? -power : 0,
  select: (flag, a, b) => flag ? a : b,
  nonzero: x => x !== 0,
  latch: (previous, set, reset) => !reset && (set || previous),
};

function number(value) {
  if (typeof value === 'boolean') return value;
  const [numerator, denominator = '1'] = value.split('/');
  const n = Number(numerator), d = Number(denominator);
  if (!Number.isFinite(n) || !Number.isFinite(d) || d === 0) {
    throw new Error(`Rational outside JavaScript Number range: ${value}`);
  }
  return n / d;
}

export function prepare(program, timeline) {
  if (program.version !== 1) throw new Error('Unsupported compiled schedule version');
  return {
    width: program.names.length,
    depth: program.depth,
    outputs: Object.values(program.outputs).map(([slot]) => slot),
    steps: program.steps.map(([dest, op, args]) => {
      if (!Object.hasOwn(ops, op)) throw new Error(`Unknown operation ${op}`);
      return [dest, ops[op], args.map(([slot, delay, initial]) => [slot, delay, number(initial)])];
    }),
    timeline: timeline.map(row => row.map(([slot, value]) => [slot, number(value)])),
  };
}

export function createStepper({ width, depth, outputs, steps }) {
  const states = Array.from({length: depth}, () => new Array(width));
  let tick = 0;
  let current;
  const read = ([slot, delay, initial]) => {
    if (slot < 0 || tick < delay) return initial;
    return delay ? states[(tick - delay) % depth][slot] : current[slot];
  };
  return row => {
    current = states[tick % depth];
    for (const [slot, value] of row) current[slot] = value;
    for (const [dest, invoke, args] of steps) {
      switch (args.length) {
        case 1: current[dest] = invoke(read(args[0])); break;
        case 2: current[dest] = invoke(read(args[0]), read(args[1])); break;
        case 3: current[dest] = invoke(read(args[0]), read(args[1]), read(args[2])); break;
        default: throw new Error('Unsupported operation arity in schedule');
      }
    }
    tick++;
    return outputs.map(slot => current[slot]);
  };
}

export function run(prepared) {
  return prepared.timeline.map(createStepper(prepared));
}

export function verify(data) {
  if (data.version !== 1 || !Array.isArray(data.runs)) throw new Error('Unsupported result bundle');
  return data.runs.map(({name, program, timeline, trace}) => {
    const observed = run(prepare(program, timeline));
    if (observed.length !== trace.length) throw new Error(`${name}: trace length mismatch`);
    let error = 0;
    for (const [tick, row] of observed.entries()) {
      if (row.length !== trace[tick].length) throw new Error(`${name}/${tick}: width mismatch`);
      for (const [i, actual] of row.entries()) {
        const expected = number(trace[tick][i]);
        const delta = Math.abs(actual - expected);
        if (typeof expected === 'boolean' || typeof actual === 'boolean') {
          if (actual !== expected) throw new Error(`${name}/${tick}: flag differs`);
        } else {
          if (!Number.isFinite(delta) || delta > 1e-10 * Math.max(1, Math.abs(expected))) {
            throw new Error(`${name}/${tick}: expected ${expected}, observed ${actual}`);
          }
          error = Math.max(error, delta);
        }
      }
    }
    return {name, ticks: observed.length, maxAbsoluteError: error};
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.length < 3) throw new Error('Usage: node volumes/engine.mjs COMPILED.json [...]');
  for (const path of process.argv.slice(2)) {
    const data = JSON.parse(readFileSync(path, 'utf8'));
    for (const result of verify(data)) console.log(JSON.stringify(result));
  }
}
