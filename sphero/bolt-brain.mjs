import sensors from '../docs/bolt/sensors.js';
import { createStepper, prepare } from '../volumes/engine.mjs';

const { ShortRollComparison } = sensors;
const maxSampleAge = 8; // simulation ticks, including known delivery delay
const zero = [0, 0];
const toMillimetres = v => Math.round(v * 1000);
const circuitInputs = {
  encoder_x: 'scalar', encoder_y: 'scalar', inertial_x: 'scalar', inertial_y: 'scalar',
  fresh: 'flag', reset: 'flag',
};
const circuitOutputs = { evidence: 'scalar', held: 'flag', gain: 'scalar' };

function tractionPort(program) {
  for (const [ports, types] of [[program.inputs, circuitInputs], [program.outputs, circuitOutputs]]) {
    if (Object.keys(ports).length !== Object.keys(types).length ||
        Object.entries(types).some(([port, type]) => ports[port]?.[1] !== type)) {
      throw new TypeError('Expected the compiled BOLT traction circuit.');
    }
  }
  const step = createStepper(prepare(program, []));
  const inputs = Object.entries(program.inputs);
  const outputs = Object.keys(program.outputs);
  return values => Object.fromEntries(step(inputs.map(([name, [slot]]) => [slot, values[name]]))
    .map((value, i) => [outputs[i], value]));
}

// One instance per stationary, aimed run. The controller receives packet time,
// sensor readings and a relative goal. It never receives a plant reference.
export function createBoltBrain({ tractionProgram, motor, useReflex = true }) {
  const observe = new ShortRollComparison();
  const traction = tractionPort(tractionProgram);
  let latestSample = -1;
  let previousCommand = zero;
  let tick = -1;
  let fault = null;

  return {
    step({ tick: arrivalTick, packets }, goal) {
      if (arrivalTick !== tick + 1) throw new RangeError('Expected the next BOLT control tick.');
      tick = arrivalTick;
      const { aligned } = observe.accept(packets);
      const sampleAge = aligned ? tick - aligned.tick : null;
      const current = sampleAge !== null && sampleAge >= 0 && sampleAge <= maxSampleAge;
      const fresh = current && aligned.tick > latestSample;
      if (fresh) latestSample = aligned.tick;
      if (!current && tick > maxSampleAge) fault ??= 'stale-sensors';
      const [encoder_x, encoder_y] = (aligned?.encoderVelocity ?? zero).map(toMillimetres);
      const [inertial_x, inertial_y] = (aligned?.velocity ?? zero).map(toMillimetres);
      const reflex = traction({ encoder_x, encoder_y, inertial_x, inertial_y, fresh, reset: !current });

      const pose = current ? {
        pos: aligned.inertial.slice(), velocity: aligned.velocity.slice(),
        th: aligned.heading * Math.PI / 180, yawRate: aligned.yawRate,
      } : null;
      let requested = zero;
      if (!fault && current && goal) {
        try {
          requested = motor.step(pose, goal, previousCommand);
          if (!Array.isArray(requested) || requested.length !== 2 ||
              ![requested[0], requested[1]].every(power => Number.isFinite(power) && Math.abs(power) <= 255) ||
              !Number.isFinite(reflex.gain) || reflex.gain < 0 || reflex.gain > 1) {
            fault = 'invalid-motor-request';
          }
        } catch {
          fault = 'motor-controller-error';
        }
      }

      const gain = useReflex ? reflex.gain : 1;
      const command = fault ? zero.slice() : requested.map(power => Math.round(power * gain));
      previousCommand = command.slice();
      return {
        command, requested: fault ? null : requested.slice(), goalActive: Boolean(goal),
        status: fault ?? (current ? 'ready' : 'waiting-for-sensors'),
        sensing: { sampleTick: aligned?.tick ?? null, sampleAge, fresh, pose },
        reflex: { ...reflex, appliedGain: fault ? 0 : gain },
      };
    },
  };
}
