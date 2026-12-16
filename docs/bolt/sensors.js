/* BOLT-shaped observations for the planar rolling fixture. Plant truth never
   crosses the packet interface. Rates and noise are experimental settings. */
(function (root) {
  'use strict';
  const { RollingBall, floors, dt } = typeof module !== 'undefined' ? require('./twin.js') : root.BoltTwin;
  const g = 9.80665;
  const degrees = 180 / Math.PI;
  const names = ['gyro', 'accelerometer', 'encoder', 'light', 'compass'];
  const schedule = {
    gyro: { every: 1, delay: 2 },
    accelerometer: { every: 1, delay: 3 },
    encoder: { every: 2, delay: 2 },
    light: { every: 5, delay: 3 },
    compass: { every: 5, delay: 4 },
  };
  const fixtures = {
    normal: { floor: 'nominal', drive: [155, 155] },
    slick: { floor: 'slick', drive: [155, 155] },
    turn: { floor: 'nominal', drive: [100, -100] },
    magnet: { floor: 'nominal', drive: [155, 155], magnet: true },
    tilt: { floor: 'nominal', drive: [0, 0], tilt: true },
  };
  const clamp = (value, limit) => Math.max(-limit, Math.min(limit, value));
  const bearing = value => ((value % 360) + 360) % 360;
  const magnitude = v => Math.hypot(v[0], v[1]);

  function generator(seed) {
    let state = seed >>> 0;
    const uniform = () => {
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
      return (state + 0.5) / 2 ** 32;
    };
    return () => Math.sqrt(-2 * Math.log(uniform())) * Math.cos(2 * Math.PI * uniform());
  }

  // In the arena's screen coordinates yaw increases clockwise. BOLT-style
  // x points to the robot's right, y forward, and z up.
  function bodyAxes([x, y], heading) {
    const c = Math.cos(heading), s = Math.sin(heading);
    return { x: -s * x + c * y, y: c * x + s * y };
  }

  function worldAxes(x, y, heading) {
    const c = Math.cos(heading), s = Math.sin(heading);
    return [c * y - s * x, s * y + c * x];
  }

  function tiltAxes([x, y, z], pitch, roll) {
    const py = y * Math.cos(pitch) + z * Math.sin(pitch);
    const pz = -y * Math.sin(pitch) + z * Math.cos(pitch);
    return [x * Math.cos(roll) + pz * Math.sin(roll), py, -x * Math.sin(roll) + pz * Math.cos(roll)];
  }

  function levelAxes([x, y, z], pitch, roll) {
    const px = x * Math.cos(roll) - z * Math.sin(roll);
    const pz = x * Math.sin(roll) + z * Math.cos(roll);
    return [px, y * Math.cos(pitch) - pz * Math.sin(pitch)];
  }

  function scriptedTilt(tick) {
    const excursion = age => age >= 0 && age <= 28 ? Math.sin(Math.PI * age / 28) : 0;
    return { pitch: 0.41 * excursion(tick - 4), roll: 0.34 * excursion(tick - 42) };
  }

  class SensorRig {
    constructor({ seed = 11, noisy = false, timing = {}, magnet = false, lamp = [1.02, .64] } = {}) {
      this.lamp = lamp;
      this.magnet = magnet;
      this.noisy = noisy;
      this.next = 0;
      this.pending = new Map();
      this.previousVelocity = null;
      this.previousTilt = null;
      this.channels = Object.fromEntries(names.map((name, i) => {
        const config = { ...schedule[name], ...timing[name] };
        if (!Number.isInteger(config.every) || config.every < 1 ||
          !Number.isInteger(config.delay) || config.delay < 0 || config.delay > 60) {
          throw new RangeError('Sensor timing uses whole ticks, with a delay of up to 60.');
        }
        return [name, { ...config, noise: generator(seed + 769 * i) }];
      }));
    }

    capture(body, { pitch = 0, roll = 0 } = {}) {
      const tick = this.next++;
      const { th, yawRate, velocity, rim, pos } = body;
      const previous = this.previousVelocity ?? velocity;
      const previousTilt = this.previousTilt ?? { pitch, roll };
      this.previousVelocity = velocity.slice();
      this.previousTilt = { pitch, roll };
      const a = bodyAxes(velocity.map((v, i) => (v - previous[i]) / (g * dt)), th);
      const [ax, ay, az] = tiltAxes([a.x, a.y, 1], pitch, roll);
      const wheels = bodyAxes(rim, th);
      const lampR2 = (pos[0] - this.lamp[0]) ** 2 + (pos[1] - this.lamp[1]) ** 2 + 0.20 ** 2;
      const magneticOffset = this.magnet ? 46 * Math.exp(-(((pos[0] - 0.95) / 0.18) ** 2)) : 0;
      const signal = {
        gyro: n => ({
          pitch: clamp((pitch - previousTilt.pitch) * degrees / dt + n(0.7, 0.16), 2000),
          roll: clamp((roll - previousTilt.roll) * degrees / dt + n(0.7, -0.13), 2000),
          yaw: clamp(yawRate * degrees + n(0.9, 0.35), 2000),
        }),
        accelerometer: n => ({
          x: clamp(ax + n(0.004, 0.001), 8),
          y: clamp(ay + n(0.004, -0.001), 8),
          z: clamp(az + n(0.004, 0), 8),
        }),
        encoder: n => ({ x: 100 * wheels.x + n(0.22, 0), y: 100 * wheels.y + n(0.22, 0) }),
        light: n => ({ lux: Math.max(0, 100 + 26 / lampR2 + n(5, 2)) }),
        compass: n => ({ heading: bearing(th * degrees + magneticOffset + n(1.0, 1.7)) }),
      };
      for (const [sensor, { every, delay, noise }] of Object.entries(this.channels)) {
        if (tick % every) continue;
        const reading = signal[sensor]((spread, bias) => this.noisy ? noise() * spread + bias : 0);
        const due = tick + delay;
        const queued = this.pending.get(due) ?? [];
        queued.push(Object.freeze({
          sensor, tick, sampledAt: tick * dt, deliveredAt: due * dt, values: Object.freeze(reading),
        }));
        this.pending.set(due, queued);
      }
      const arrived = this.pending.get(tick) ?? [];
      this.pending.delete(tick);
      return Object.freeze(arrived);
    }
  }

  // A short-window exact reference, given the starting aim and a stationary
  // start. Integrate the gyro and acceleration at acquisition time. Compare
  // only with encoder readings from that same clock tick.
  class ShortRollComparison {
    constructor() {
      this.samples = new Map();
      this.next = 0;
      this.heading = 0;
      this.pitch = 0;
      this.roll = 0;
      this.velocity = [0, 0];
      this.inertial = [0, 0];
      this.levelAssumedVelocity = [0, 0];
      this.levelAssumedPosition = [0, 0];
      this.encoder = [0, 0];
      this.encoderSample = null;
      this.newestSample = -1;
      this.aligned = null;
      this.latest = {};
    }

    accept(packets) {
      for (const packet of packets) {
        const { sensor, tick, values } = packet;
        if (!this.latest[sensor] || this.latest[sensor].tick < tick) this.latest[sensor] = packet;
        this.newestSample = Math.max(this.newestSample, tick);
        if (sensor !== 'gyro' && sensor !== 'accelerometer' && sensor !== 'encoder') continue;
        if (tick < this.newestSample - 64 || (tick < this.next && sensor !== 'encoder')) continue;
        if (sensor === 'encoder' && this.encoderSample && tick <= this.encoderSample.tick) continue;
        const frame = this.samples.get(tick) ?? {};
        frame[sensor] = values;
        this.samples.set(tick, frame);
      }
      while (this.samples.has(this.next)) {
        const frame = this.samples.get(this.next);
        // The default encoder packet arrives before this pair. If a custom
        // route delivers it later, retain the pose at the sampled tick.
        if (!frame.gyro || !frame.accelerometer) break;
        if (this.next > 0) {
          this.heading += frame.gyro.yaw / degrees * dt;
          this.pitch += frame.gyro.pitch / degrees * dt;
          this.roll += frame.gyro.roll / degrees * dt;
          const a = frame.accelerometer;
          const [right, forward] = levelAxes([a.x, a.y, a.z], this.pitch, this.roll);
          const world = worldAxes(right * g, forward * g, this.heading);
          const flat = worldAxes(a.x * g, a.y * g, this.heading);
          this.velocity = this.velocity.map((v, i) => v + world[i] * dt);
          this.inertial = this.inertial.map((v, i) => v + this.velocity[i] * dt);
          this.levelAssumedVelocity = this.levelAssumedVelocity.map((v, i) => v + flat[i] * dt);
          this.levelAssumedPosition = this.levelAssumedPosition.map((p, i) => p + this.levelAssumedVelocity[i] * dt);
        }
        frame.settled = {
          heading: this.heading, inertial: this.inertial, levelAssumed: this.levelAssumedPosition,
          velocity: this.velocity, yawRate: frame.gyro.yaw / degrees,
        };
        this.next++;
      }
      for (const [tick, frame] of this.samples) {
        if (frame.encoder && frame.settled && (!this.encoderSample || tick > this.encoderSample.tick)) {
          const { heading, inertial, levelAssumed, velocity, yawRate } = frame.settled;
          const speed = worldAxes(frame.encoder.x / 100, frame.encoder.y / 100, heading);
          if (this.encoderSample) {
            const elapsed = (tick - this.encoderSample.tick) * dt;
            this.encoder = this.encoder.map((p, i) => p + elapsed * (speed[i] + this.encoderSample.speed[i]) / 2);
          }
          this.encoderSample = { tick, speed };
          this.aligned = {
            tick, inertial, levelAssumed, encoder: this.encoder, heading: bearing(heading * degrees),
            encoderVelocity: speed, velocity, yawRate,
          };
        }
        if ((frame.settled && frame.encoder) || tick < this.newestSample - 64) this.samples.delete(tick);
      }
      return {
        latest: { ...this.latest },
        aligned: this.aligned && {
          ...this.aligned, disagreement: magnitude(this.aligned.encoder.map((x, i) => x - this.aligned.inertial[i])),
        },
      };
    }
  }

  function runSensorTrial({ fixture = 'normal', noisy = false, seed = 11 } = {}, controller = null) {
    const scene = fixtures[fixture];
    if (!scene) throw new RangeError('Choose a sensor fixture.');
    const body = new RollingBall(floors[scene.floor]);
    body.pos = [0.42, 0.82];
    body.th = 0;
    const rig = new SensorRig({ noisy, seed, magnet: scene.magnet });
    const comparison = new ShortRollComparison();
    const frames = [];
    const truth = [];
    for (let tick = 0; tick <= 85; tick++) {
      const attitude = scene.tilt ? scriptedTilt(tick) : { pitch: 0, roll: 0 };
      const packets = rig.capture(body, attitude);
      const t = tick * dt;
      frames.push({ t, packets, ...comparison.accept(packets) });
      truth.push({ t, position: body.pos.slice(), heading: bearing(body.th * degrees), velocity: body.velocity.slice(), ...attitude });
      if (tick === 85) break;
      const command = controller ? controller(Object.freeze({ t, packets })) : tick < 65 ? scene.drive : [0, 0];
      body.step(...command);
    }
    return { fixture, noisy, seed, frames, truth };
  }

  const api = { SensorRig, ShortRollComparison, runSensorTrial, schedule, fixtures, dt };
  if (typeof module !== 'undefined') module.exports = api;
  else root.BoltSensors = api;
})(typeof window !== 'undefined' ? window : globalThis);
