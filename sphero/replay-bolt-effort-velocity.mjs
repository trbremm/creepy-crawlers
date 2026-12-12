import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {VelocitySockets} from '../docs/bolt/recall/velocity-motor-sockets.js';

const {RollingBall, floors, dt} = twin;
const {SensorRig, ShortRollComparison} = sensors;
const base = models.find(model => model.seed === 11 && model.recurrent && model.relief);
const model = centerMotor(base);
const onset = 26;
const release = onset + 42;
const horizonTicks = 14;
const range = 0.12;
const observationDelay = 3;
const commandDelay = 4;
const variants = {free: 0, brief: 3, sustained: Infinity, recovery: release - onset};
const worlds = [
  {seed: 103, power: 130, heading: -.22},
  {seed: 257, power: 155, heading: 0},
  {seed: 499, power: 180, heading: .24},
];
const dot = (a, b) => a[0]*b[0] + a[1]*b[1];
const poseOf = ({pos, th, velocity, yawRate}) => ({pos, th, velocity, yawRate});

function recordWorld({floor, seed, power, heading}, arrestTicks) {
  const ball = new RollingBall(floors[floor]);
  ball.pos = [.42, .65];
  ball.th = heading;
  const forward = [Math.cos(heading), Math.sin(heading)];
  const side = [-forward[1], forward[0]];
  const rig = new SensorRig({seed, noisy: true});
  const comparison = new ShortRollComparison();
  const sockets = new VelocitySockets(model.centerField, 'sparseDirection', horizonTicks * dt,
    {slowTime: .28, fastTime: .28, slowGain: 2, fastGain: 2});
  const socketMotor = new motors.MotorVolume(model, {delay: [60, 80]});
  const mutedMotor = new motors.MotorVolume(model, {delay: [60, 80]});
  const poses = [];
  const frames = [];
  let latestAligned = -1;
  let previous = [0, 0];
  for (let tick = 0; tick <= release + 24 + horizonTicks; tick++) {
    poses.push(poseOf(ball));
    const trackingTick = Math.max(0, tick - observationDelay);
    const pose = poses[trackingTick];
    const packets = rig.capture(ball);
    const packet = packets.find(reading => reading.sensor === 'accelerometer');
    const {aligned} = comparison.accept(packets);
    const fresh = aligned !== null && aligned.tick > latestAligned;
    if (fresh) latestAligned = aligned.tick;
    const encoderMm = aligned?.encoder.map(value => Math.round(value * 1000));
    const inertialMm = aligned?.inertial.map(value => Math.round(value * 1000));
    const goal = pose.pos.map((value, axis) => value + range * forward[axis]);
    assert.ok(Math.abs(Math.hypot(goal[0] - pose.pos[0], goal[1] - pose.pos[1]) - range) < 1e-12);
    const mutedCommand = mutedMotor.step(pose, goal, previous);
    let forecast = null;
    let socketCommand;
    let directionShift;
    if (tick >= onset - 8) {
      sockets.sense(pose, packet);
      const {x, y, m} = sockets.face.read(sockets.field);
      assert.ok(Math.abs(m - 1) < 1e-9, 'velocity patch lost mass');
      forecast = [x, y].map(speed => speed * horizonTicks * dt);
      socketCommand = sockets.step(socketMotor, (obs, target, prev, field) => {
        const ports = socketMotor.ports.slice(0, socketMotor.count);
        const x = ports.reduce((sum, port, i) => sum + port.c * field.arrow[i], 0);
        const y = ports.reduce((sum, port, i) => sum + port.s * field.arrow[i], 0);
        directionShift = Math.atan2(y, x) + obs.th - heading;
        assert.ok(Math.abs(field.range - range * (1 + (model.centerField.sensitivity - 1) /
          (1 + (range / model.centerField.reach)**2))) < 1e-12);
        return socketMotor.step(obs, target, prev, field);
      }, pose, goal, previous);
    } else {
      socketCommand = socketMotor.step(pose, goal, previous);
      assert.deepEqual(socketCommand, mutedCommand);
    }

    const issued = [power, power];
    const applied = tick < commandDelay ? [0, 0] : issued;
    frames.push({tick, trackingTick, accelerometer: packet ?? null, alignedTick: aligned?.tick ?? null,
      fresh, encoderMm, inertialMm, forecast, directionShift, socketCommand, mutedCommand, issued, applied,
      position: ball.pos, velocity: ball.velocity});
    previous = issued;

    if (tick === onset && arrestTicks) {
      ball.velocity = ball.velocity.map((value, axis) => value + .18 * side[axis]);
    }
    const start = ball.pos;
    ball.step(...applied);
    assert.equal(ball.hitWall, false, 'arena wall would confound the opposition');
    if (tick >= onset && tick < onset + arrestTicks) {
      const forwardTravel = dot(ball.pos.map((value, axis) => value - start[axis]), forward);
      const forwardSpeed = dot(ball.velocity, forward);
      ball.pos = ball.pos.map((value, axis) => value - forwardTravel * forward[axis]);
      ball.velocity = ball.velocity.map((value, axis) => value - forwardSpeed * forward[axis]);
    }
  }
  return frames;
}

const out = process.argv[2];
if (!out) throw Error('Usage: node sphero/replay-bolt-effort-velocity.mjs OUTPUT.json');
const runs = [];
for (const floor of ['nominal', 'slick']) {
  for (const world of worlds) {
    const histories = Object.fromEntries(Object.entries(variants).map(([name, arrestTicks]) =>
      [name, recordWorld({...world, floor}, arrestTicks)]));
    for (const frames of Object.values(histories)) {
      assert.deepEqual(histories.free.slice(0, onset + 1), frames.slice(0, onset + 1));
      assert.deepEqual(histories.free.map(row => row.applied), frames.map(row => row.applied));
    }
    assert.deepEqual(histories.brief.slice(0, onset + 4), histories.sustained.slice(0, onset + 4));
    assert.deepEqual(histories.recovery.slice(0, release + 1), histories.sustained.slice(0, release + 1));
    for (const [variant, frames] of Object.entries(histories)) {
      runs.push({...world, floor, variant, frames});
    }
  }
}
writeFileSync(out, JSON.stringify({dt, onset, release, horizonTicks, range, observationDelay, runs}), {flag: 'wx'});
