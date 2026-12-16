const { writeFileSync } = require('node:fs');
const { RollingBall, floors, dt } = require('../docs/bolt/twin.js');
const { SensorRig, ShortRollComparison } = require('../docs/bolt/sensors.js');

const lag = 6;
const stride = 2;
const still = 12;
const length = 116;
const window = 3;
const channels = ['gyro', 'accelerometer', 'encoder'];
const degrees = Math.PI / 180;
const zero = [0, 0];

function random(seed) {
  let state = seed;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let value = Math.imul(state ^ state >>> 15, state | 1);
    value ^= value + Math.imul(value ^ value >>> 7, value | 61);
    return ((value ^ value >>> 14) >>> 0) / 2 ** 32;
  };
}

function rotate(x, y, angle) {
  const c = Math.cos(angle), s = Math.sin(angle);
  return [c * y - s * x, s * y + c * x];
}

function mean(values, keys) {
  return keys.map(key => values.reduce((sum, row) => sum + row[key], 0) / Math.max(1, values.length));
}

// Exact front end for the school. Holds a missing gyro for at most two
// acquisition ticks and advances the clock even if a packet never arrives.
class MotionFieldInput {
  constructor({ stationaryCalibration = true, gyroLeveling = true } = {}) {
    this.stationaryCalibration = stationaryCalibration;
    this.gyroLeveling = gyroLeveling;
    this.pending = new Map();
    this.tick = 0;
    this.angles = [0, 0, 0];
    this.calibration = { gyro: [], accelerometer: [] };
    this.gyroBias = [0, 0, 0];
    this.accelBias = zero;
    this.lastRate = { tick: -Infinity, value: [0, 0, 0] };
  }

  accept(arrival, packets) {
    for (const { sensor, tick, values } of packets) {
      if (!channels.includes(sensor) || tick < this.tick || tick > arrival) continue;
      const sample = this.pending.get(tick) ?? {};
      sample[sensor] = values;
      this.pending.set(tick, sample);
    }
    if (arrival < lag) return null;
    const tick = this.tick++;
    const { gyro, accelerometer, encoder } = this.pending.get(tick) ?? {};
    this.pending.delete(tick);
    const gyroKeys = ['yaw', 'pitch', 'roll'];
    if (this.stationaryCalibration && tick < still) {
      if (gyro) this.calibration.gyro.push(gyro);
      if (accelerometer) this.calibration.accelerometer.push(accelerometer);
    }
    if (this.stationaryCalibration && tick === still) {
      this.gyroBias = mean(this.calibration.gyro, gyroKeys);
      this.accelBias = mean(this.calibration.accelerometer, ['x', 'y']);
    }
    if (tick >= still && gyro) {
      this.lastRate = { tick, value: gyroKeys.map((key, i) => (gyro[key] - this.gyroBias[i]) * degrees) };
    }
    if (tick - this.lastRate.tick <= 2) {
      this.angles = this.angles.map((angle, i) => angle + dt * this.lastRate.value[i]);
    }
    if (tick % stride) return null;
    const [yaw, measuredPitch, measuredRoll] = this.angles;
    const pitch = this.gyroLeveling ? measuredPitch : 0;
    const roll = this.gyroLeveling ? measuredRoll : 0;
    let accel = zero;
    if (accelerometer) {
      const x = accelerometer.x - this.accelBias[0];
      const y = accelerometer.y - this.accelBias[1];
      const z = accelerometer.z;
      const right = x * Math.cos(roll) - z * Math.sin(roll);
      const vertical = x * Math.sin(roll) + z * Math.cos(roll);
      const forward = y * Math.cos(pitch) - vertical * Math.sin(pitch);
      accel = rotate(right, forward, yaw).map(v => 9.80665 * v);
    }
    const shell = encoder ? rotate(encoder.x / 100, encoder.y / 100, yaw) : zero;
    return { tick, values: [...shell, ...accel, Number(Boolean(encoder)), Number(Boolean(accelerometer))] };
  }
}

function trial({ id, profile, seed, power, turn, stress, nuisance = null, target = null }) {
  const rand = random(seed);
  const body = new RollingBall(profile === 'slick' || profile === 'mixed' ? floors.slick : floors.nominal);
  body.pos = [0.83, 0.79];
  body.th = 0;
  const rig = new SensorRig({ seed, noisy: nuisance !== 0 && profile !== 'clean' });
  const legacy = new ShortRollComparison();
  const field = new MotionFieldInput();
  const queue = new Map();
  const truth = [];
  const old = new Map();
  const frames = [];
  const tilted = ['tilt', 'mixed'].includes(profile) || [2, 4].includes(nuisance);
  const gaps = ['gaps', 'mixed'].includes(profile) || [3, 4].includes(nuisance);
  const bias = ['bias', 'mixed'].includes(profile) || [1, 4].includes(nuisance);
  const missingTicks = stress
    ? [46, 47, 48, 49, 50, 51, 52, 53, 54, 80, 81, 82, 83, 84]
    : [38, 39, 40, 41, 42, 43, 74, 75, 76];
  const biasSign = stress ? -1.65 : 1;
  for (let tick = 0; tick < length + lag; tick++) {
    const time = Math.max(0, tick - still) * dt;
    const tilt = tilted ? (stress ? 0.59 : profile === 'mixed' ? 0.48 : 0.3) : 0;
    const captured = rig.capture(body, { pitch: tilt * Math.sin(4 * time), roll: tilt * Math.sin(2.7 * time) });
    for (const packet of captured) {
      if (!channels.includes(packet.sensor)) continue;
      const affected = packet.tick >= still + 8;
      if (gaps && affected && ((missingTicks.includes(packet.tick) &&
          (profile === 'mixed' || packet.sensor === 'encoder')) || rand() < 0.08)) continue;
      const due = tick + (gaps && affected ? Math.floor(rand() * (stress ? 6 : window)) : 0);
      let values = packet.values;
      if (bias && affected && packet.sensor === 'accelerometer') {
        values = { ...values, x: values.x + biasSign * 0.016, y: values.y - biasSign * 0.019 };
      }
      if (bias && affected && packet.sensor === 'gyro') {
        values = { ...values, pitch: values.pitch + biasSign * 0.7, yaw: values.yaw + biasSign };
      }
      const arrivals = queue.get(due) ?? [];
      arrivals.push({ ...packet, deliveredAt: due * dt, values });
      queue.set(due, arrivals);
    }
    truth.push(body.velocity.slice());
    const ready = queue.get(tick) ?? [];
    queue.delete(tick);
    const previous = legacy.accept(ready).aligned;
    if (previous && !old.has(previous.tick)) old.set(previous.tick, { available: tick, velocity: previous.velocity });
    const input = field.accept(tick, ready);
    if (input) {
      const oldSample = old.get(input.tick);
      frames.push({
        ...input, target: truth[input.tick], legacy: oldSample ? oldSample.velocity : null,
      });
    }
    if (tick < still || tick >= 94) body.step(0, 0);
    else {
      const direction = tick >= 65 && target === null ? -0.5 : 1;
      const yaw = tick < 60 ? turn : -0.6 * turn;
      body.step(direction * power + yaw, direction * power - yaw);
    }
  }
  return { id, profile, seed, target, nuisance, frames };
}

function dataset(stress = false) {
  const profiles = ['clean', 'noise', 'bias', 'tilt', 'gaps', 'slick', 'mixed'];
  const data = { format: 1, stress, interval: stride * dt, lag: lag * dt, still, samples: [], selection: [], validation: [] };
  const splits = stress ? [['exam', 10, 18000]] : [['train', 20, 2000], ['exam', 10, 8000]];
  for (const [split, count, offset] of splits) {
    for (const [i, profile] of profiles.entries()) {
      for (let j = 0; j < count; j++) {
        const seed = offset + 103 * i + j;
        const rand = random(seed);
        const power = (rand() > 0.35 ? 1 : -1) * (65 + 100 * rand());
        const turn = 45 * (2 * rand() - 1);
        data.samples.push({ split, ...trial({ id: seed, profile, seed, power, turn, stress }) });
      }
    }
  }
  for (const [fold, powers, start] of [
    ['selection', stress ? [-140, -70, 0, 70, 140] : [-150, -75, 0, 75, 150], stress ? 23000 : 12000],
    ['validation', stress ? [-176, -88, 0, 88, 176] : [-164, -82, 0, 82, 164], stress ? 25000 : 15000],
  ]) {
    powers.forEach((power, target) => {
      for (let nuisance = 0; nuisance < 5; nuisance++) {
        const seed = start + nuisance;
        data[fold].push(trial({ id: fold + target + nuisance, profile: 'noise', seed,
          power, turn: 28, nuisance, target, stress }));
      }
    });
  }
  return data;
}

module.exports = { dataset, MotionFieldInput };
if (require.main === module) {
  if (!process.argv[2]) throw new Error('Usage: node sphero/school-motion-data.cjs NEW_DATASET.json [--stress]');
  writeFileSync(process.argv[2], JSON.stringify(dataset(process.argv.includes('--stress'))), { flag: 'wx' });
}
