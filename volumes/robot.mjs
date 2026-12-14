/** Stream a compiler-produced robot board. No transport or device access. */
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {createStepper, prepare, verify} from './engine.mjs';

export function loadRobot(path, body) {
  const {format, version, payload, sha256} = JSON.parse(readFileSync(path, 'utf8'));
  if (format !== 'drfrankenstein-volume' || version !== 1 ||
      createHash('sha256').update(JSON.stringify(payload)).digest('hex') !== sha256 ||
      payload.kind !== 'scalar' || payload.robot?.body !== body) {
    throw new Error('Invalid robot artifact or body mismatch');
  }
  const {program} = payload.cases[0];
  const direct = body === 'bolt_direct';
  if ((!direct && body !== 'frankenbolt') ||
      Object.keys(program.inputs).join() !== (direct ? 'x_m' : 'x_m,park') ||
      Object.keys(program.outputs).join() !== (direct ? 'left,right' : 'drive_mps')) {
    throw new Error('Robot port mismatch');
  }
  let step, next;
  function reset() {
    verify({version:1, runs:payload.cases});
    step = createStepper(prepare(program, []));
    next = 0;
  }
  reset();
  function controller(sample, frame) {
    const x = sample?.position?.[0];
    if (frame !== next || !Number.isFinite(x) || (!direct && typeof sample.park !== 'boolean')) {
      throw new Error('Expected consecutive frames and a complete robot observation');
    }
    const row = [[program.inputs.x_m[0], x]];
    if (!direct) row.push([program.inputs.park[0], sample.park]);
    const [a, b] = step(row);
    next++;
    if (!Number.isFinite(a) || (direct && !Number.isFinite(b))) throw new Error('Invalid intent');
    return direct ? {left:a, right:b} : {speed:Math.abs(a), heading:a < 0 ? Math.PI : 0};
  }
  controller.reset = reset;
  return controller;
}
