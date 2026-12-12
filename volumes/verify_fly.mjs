import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import field from './field_runner.cjs';

const arrow = value => Array.isArray(value) && value.length === 2 && value.every(Number.isFinite);

function verify({case: replay, atol}, {make, inputs}) {
  const {name, program, timeline, checks} = replay;
  const runner = new field.FieldRunner({format: 'field-board-v1', part: {kernel: 'fly_field_adder'}, program}, () => {
    let step = make();
    return {
      step(a, b) { return step(inputs.map((slot, index) => [slot, index < 2 ? a[index] : b[index - 2]])); },
      reset() { step = make(); },
    };
  });

  const fail = message => { throw Error(`case ${name}: ${message}`); };
  if (!Array.isArray(timeline) || !Array.isArray(checks) || !timeline.length) {
    fail('expected a nonempty timeline and an array of checks');
  }
  if (!timeline.slice(1).some(row => row.reset === true)) fail('expected an explicit reset after tick 0');
  const expected = timeline.map(() => new Map());
  const ports = Object.keys(program.outputs);
  if (!ports.length) fail('expected output ports');
  for (const {tick, port, equals} of checks) {
    if (!Number.isInteger(tick) || !expected[tick] || !ports.includes(port)
        || expected[tick].has(port) || !arrow(equals)) {
      fail(`tick ${tick}, port ${port}: invalid or duplicate arrow check`);
    }
    expected[tick].set(port, equals);
  }

  let maxError = 0;
  let resets = 0;
  for (const [tick, row] of timeline.entries()) {
    if (typeof row.reset !== 'boolean') fail(`tick ${tick}: expected a boolean reset marker`);
    if (row.reset) {
      runner.reset();
      resets++;
    }
    const observed = runner.step(row.inputs);
    for (const port of ports) {
      const target = expected[tick].get(port);
      if (!target) fail(`tick ${tick}, port ${port}: missing arrow check`);
      const result = observed[port];
      const error = Math.max(...target.map((value, axis) => Math.abs(result[axis] - value)));
      if (!(error <= atol)) {
        fail(`tick ${tick}, port ${port}: expected ${JSON.stringify(target)}, observed ${JSON.stringify(result)} (absolute tolerance ${atol})`);
      }
      maxError = Math.max(maxError, error);
    }
  }
  return `${name}, ${timeline.length} ticks, ${checks.length} arrow checks, ${resets} explicit reset, max absolute error ${maxError} (tolerance ${atol})`;
}

try {
  const payload = JSON.parse(readFileSync(0, 'utf8'));
  const module = await import(pathToFileURL(process.argv[2]));
  console.log(verify(payload, module));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
