/** A hidden BOLT body behind the port and JSON Lines format of sphero/hardware.py
 * (used by the toy docs/bolt/bodycard.html and, through sphero/fake_ball.mjs, by the headless runs).
 *
 * The planar twin (docs/sphero/twin.mjs) plays the floor. Around it sit the
 * numbers nobody has measured on a real ball yet: how fast a motor unit rolls
 * it, the smallest command that moves it, how late commands and readings are,
 * how wrong its odometry ruler is and what its own push does to the
 * accelerometer. Every range in drawBody is a guess; the point of the body
 * card (sphero/bodycard.py) is that the ball's own pushes replace them.
 */
import { createTwin } from '../../sphero/twin.mjs';

export const G = 9.81;
export const HOST_GAIN = 200;   // hardware.py pulse: motor units per m/s it assumes
export const MAX_MOTOR = 30;    // hardware.py cap

/** What the twin and the host assume today (docs/sphero/twin.mjs, hardware.py, whole.js). */
export const GUESS = Object.freeze({
  unitsPerMps: 200, floor: 0, tau: 0.21, drag: 0.24, commandDelay: 0.08, sensorDelay: 0.06,
  period: 0.1, jitter: 0.004, ruler: 1, headingOffset: 0, noise: 0.008, selfGain: 2,
  rumble: 0.03, noseAxis: 'y', noseSign: 1,
});

export function random(seed) {
  let s = (seed >>> 0) + 0x9e3779b9;
  const u = () => {   // mulberry32
    s = (s + 0x6d2b79f5) >>> 0;
    let z = Math.imul(s ^ (s >>> 15), 1 | s);
    z = (z + Math.imul(z ^ (z >>> 7), 61 | z)) ^ z;
    return (((z ^ (z >>> 14)) >>> 0) + 0.5) / 4294967296;
  };
  const uniform = (a, b) => a + (b - a) * u();
  const normal = (m = 0, sd = 1) => m + sd * Math.sqrt(-2 * Math.log(u())) * Math.cos(2 * Math.PI * u());
  return { u, uniform, normal, log: (a, b) => Math.exp(uniform(Math.log(a), Math.log(b))) };
}

/** One never-seen body. ASSUMED ranges, wide on purpose. */
export function drawBody(seed) {
  const R = random(seed * 7919 + 13);
  return {
    unitsPerMps: R.log(90, 320), floor: R.uniform(0, 16), tau: R.log(0.08, 0.45), drag: 0.24,
    commandDelay: R.uniform(0.03, 0.18), sensorDelay: R.uniform(0.02, 0.15),
    period: 0.1, jitter: R.uniform(0.002, 0.012), ruler: R.uniform(0.88, 1.12),
    headingOffset: R.normal(0, 6), noise: R.log(0.004, 0.03), selfGain: R.uniform(1, 3),
    rumble: R.uniform(0.01, 0.05), noseAxis: R.u() < 0.5 ? 'x' : 'y', noseSign: R.u() < 0.5 ? -1 : 1,
  };
}

// hardware.py's planar(), observation() and encode(), ported line for line.
const planar = d => [d.y / 100, -d.x / 100];
function observation(t, raw, origin, previous, command) {
  const position = planar(raw.locator).map((v, i) => v - origin[i]);
  const velocity = planar(raw.velocity);
  let acceleration = [0, 0];
  if (previous) acceleration = velocity.map((v, i) => (v - previous.velocity[i]) / (t - previous.t));
  return { t, position, velocity, acceleration, command };
}
function encode(command, gain, headingZero, lastHeading) {
  const tau = 2 * Math.PI, mod = (a, n) => ((a % n) + n) % n;
  const motor = Math.round(Math.min(MAX_MOTOR, Math.max(0, command.speed) * gain));
  const angle = motor ? mod(Math.round(headingZero - mod(command.heading, tau) * 180 / Math.PI), 360) : lastHeading;
  return { motor, angle, applied: { speed: motor / gain, heading: mod((headingZero - angle) * Math.PI / 180, tau) } };
}

export class FakeBall {
  constructor(body, seed = 1) {
    this.body = { ...GUESS, ...body };
    this.R = random(seed * 104729 + 71);
  }

  /** Run one bounded session like hardware.run_body. step(sample, frame) returns {speed, heading}
   *  in the host's units (speed x gain = motor units). Returns {lines, truth}. */
  run({ seconds = 4, step = null, gain = HOST_GAIN, session = {}, knocks = [] } = {}) {
    const b = this.body, R = this.R, dt = 0.005, clock = 100 + R.uniform(0, 50);
    const twin = createTwin({ start: [4, 4], parameters: {
      width: 8, height: 8, motorTau: b.tau, rollingDrag: b.drag, maxSpeed: 3, traction: 6 } });
    const lines = [{ event: 'session', format: 1, mode: 'pulse', name: 'SB-FAKE', address: 'FA:KE', model: 'Fake BOLT',
      sensors: ['locator', 'velocity', 'accelerometer', 'attitude'], period_ms: Math.round(b.period * 1000),
      heading_zero: 0, motor_limit: null, gain, controller: null, bearing: null, ...session }];
    const history = [], queue = [], path = [];
    let motor = { units: 0, deg: 0 }, nextSample = 0.02, frame = 0, previous = null, origin = null, start = 0;
    let command = { speed: 0, heading: 0 }, heading = 0, appliedMotor = 0, lastRoll = -Infinity;
    const tilt = [R.normal(0, 0.01), R.normal(0, 0.01)];
    let prevV = [0, 0], smooth = [0, 0];
    const turn = [Math.cos(b.headingOffset * Math.PI / 180), Math.sin(b.headingOffset * Math.PI / 180)];
    const end = Math.round(seconds / dt);
    for (let k = 0; k <= end; k++) {
      const t = k * dt;
      while (queue.length && queue[0].at <= t) motor = queue.shift().motor;
      // Device degrees are clockwise; the body's own zero is off by headingOffset.
      const rad = -(motor.deg + b.headingOffset) * Math.PI / 180;
      const speed = motor.units >= b.floor && motor.units > 0 ? motor.units / b.unitsPerMps : 0;
      twin.step({ speed, heading: rad });
      const s = twin.snapshot().robot;
      const acc = s.velocity.map((v, i) => (v - prevV[i]) / dt);
      prevV = [...s.velocity];
      for (let i = 0; i < 2; i++) smooth[i] += 0.25 * (acc[i] - smooth[i]);   // ~20 ms board filter, ASSUMED
      history.push({ p: [s.position[0] - 4, s.position[1] - 4], v: [...s.velocity], a: [...smooth], rad });
      if (k % 4 === 0) path.push({ t, x: s.position[0] - 4, y: s.position[1] - 4, v: Math.hypot(...s.velocity) });
      if (t < nextSample) continue;
      nextSample += b.period;
      const host = t + Math.abs(R.normal(0, b.jitter));
      const h = history[Math.max(0, history.length - 1 - Math.round(b.sensorDelay / dt))];
      const nose = [Math.cos(h.rad), Math.sin(h.rad)];
      const forward = (h.a[0] * nose[0] + h.a[1] * nose[1]) / G, sideways = (-h.a[0] * nose[1] + h.a[1] * nose[0]) / G;
      const v = Math.hypot(...h.v), shake = () => R.normal(0, b.noise) + b.rumble * v * R.normal();
      const along = b.noseSign * b.selfGain * forward, across = 0.5 * sideways;
      const accelerometer = { x: tilt[0] + shake(), y: tilt[1] + shake(), z: 1 + shake() };
      accelerometer[b.noseAxis] += along;
      accelerometer[b.noseAxis === 'x' ? 'y' : 'x'] += across;
      for (const kn of knocks) {
        const age = t - kn.t;
        if (age >= 0 && age < 0.3) accelerometer.z += kn.g * Math.exp(-age / 0.02) * Math.cos(2 * Math.PI * 40 * age);
      }
      // Odometry lives in the body's own frame: it cannot see its heading offset, and its ruler is its own.
      const own = p => [(p[0] * turn[0] - p[1] * turn[1]) * b.ruler, (p[0] * turn[1] + p[1] * turn[0]) * b.ruler];
      const op = own(h.p), ov = own(h.v).map(c => c + R.normal(0, 0.003));
      const raw = {
        locator: { x: -op[1] * 100, y: op[0] * 100 },
        velocity: { x: -ov[1] * 100, y: ov[0] * 100 },
        accelerometer, attitude: { pitch: R.normal(0, 0.3), roll: R.normal(0, 0.3), yaw: -motor.deg },
      };
      if (!previous) { start = host; origin = planar(raw.locator); }
      const sample = observation(host - start, raw, origin, previous, command);
      previous = sample;
      lines.push({ event: 'sample', frame, host_t: clock + host, sample, raw });
      if (step && t < seconds - 0.05) {
        const requested = step(sample, frame);
        const e = encode(requested, gain, 0, heading);
        let sent = false;
        if (e.motor && (e.motor !== appliedMotor || e.angle !== heading || host - lastRoll >= 0.4)) {
          queue.push({ at: host + b.commandDelay, motor: { units: e.motor, deg: e.angle } });
          lastRoll = host; appliedMotor = e.motor; heading = e.angle; sent = true;
        } else if (!e.motor && appliedMotor) {
          queue.push({ at: host + b.commandDelay, motor: { units: 0, deg: e.angle } });
          appliedMotor = 0; heading = e.angle; sent = true;
        }
        command = e.applied;
        lines.push({ event: 'command', frame, requested, applied: e.applied, sent, motor: e.motor,
          heading_degrees: e.angle, send_t: sent ? clock + host + 0.002 : null,
          return_t: sent ? clock + host + 0.006 : null, elapsed: 0.006 });
      }
      frame++;
    }
    lines.push({ event: 'stop', heading_degrees: heading, host_t: clock + seconds });
    const last = twin.snapshot().robot;
    return { lines, path, truth: { position: [last.position[0] - 4, last.position[1] - 4], speed: Math.hypot(...last.velocity) } };
  }

  /** hardware.py `pulse`: a push of `units` toward `bearing` degrees (positive left) from 0.3 s. */
  pulse({ units = 20, bearing = 0, pulseSeconds = 0.3, seconds = 3 } = {}) {
    const speed = units / HOST_GAIN, heading = bearing * Math.PI / 180;
    return this.run({ seconds, session: { bearing, units, pulse_seconds: pulseSeconds },
      step: s => ({ speed: s.t >= 0.3 && s.t < 0.3 + pulseSeconds ? speed : 0, heading }) });
  }

  /** hardware.py `listen`: accelerometer only, no motor. knocks = [{t, g}]. */
  listen({ seconds = 10, knocks = [], period = 0.02 } = {}) {
    const keep = this.body.period;
    this.body.period = period;
    const { lines } = this.run({ seconds, knocks });
    this.body.period = keep;
    return [{ event: 'session', format: 1, mode: 'listen', model: 'Fake BOLT', sensors: ['accelerometer'],
      period_ms: period * 1000, seconds },
      ...lines.filter(l => l.event === 'sample').map(l => ({ event: 'sample', frame: l.frame, host_t: l.host_t,
        raw: { accelerometer: l.raw.accelerometer } }))];
  }
}

export const jsonl = lines => lines.map(l => JSON.stringify(l)).join('\n') + '\n';
