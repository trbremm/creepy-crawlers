import { MotorEnergy } from './motor-energy.js';

const length = 1.2;
const duty = 120;

export function compareEnergy({ RollingBall, floors, dt }) {
  const settleTicks = Math.ceil(1.7 / dt);
  const initial = [0.35, 0.75];
  const newBall = () => {
    const ball = new RollingBall(floors.nominal);
    ball.pos = initial.slice();
    ball.th = 0;
    return ball;
  };

  function stroke(ball, targetX) {
    // Match travel after coasting by trimming only the final drive tick.
    const end = (ticks, last = 0) => {
      const copy = ball.copy();
      for (let i = 0; i < ticks; i++) copy.step(duty, duty);
      copy.step(last, last);
      for (let i = 0; i < settleTicks; i++) copy.step(0, 0);
      return copy.pos[0];
    };
    let low = 0, high = Math.ceil(10 / dt);
    if (end(low) > targetX || end(high) < targetX) throw new RangeError('Stroke target is outside the calibration range');
    while (high - low > 1) {
      const mid = Math.floor((high + low) / 2);
      if (end(mid) <= targetX) low = mid;
      else high = mid;
    }
    let a = 0, b = duty;
    for (let i = 0; i < 15; i++) {
      const trim = (a + b) / 2;
      if (end(low, trim) < targetX) a = trim;
      else b = trim;
    }
    return [...Array(low).fill(duty), (a + b) / 2, ...Array(settleTicks).fill(0)];
  }

  function run(starts) {
    const ball = newBall(), meter = new MotorEnergy();
    const frames = [{ x: ball.pos[0], driveJoules: 0, supplyJoules: 0, supplyAmps: meter.sample.supplyAmps }];
    const tick = raw => {
      meter.step([raw, raw], ball, dt);
      ball.step(raw, raw);
      if (ball.hitWall) throw new Error('Calibration stroke hit a wall');
      frames.push({ x: ball.pos[0], driveJoules: meter.driveJoules,
        supplyJoules: meter.supplyJoules, supplyAmps: meter.sample.supplyAmps });
    };
    for (let i = 0; i < Math.ceil(0.25 / dt); i++) tick(0);
    for (let i = 1; i <= starts; i++) {
      for (const raw of stroke(ball, initial[0] + length * i / starts)) tick(raw);
      if (ball.speed > 0.005 || Math.hypot(...ball.rim) > 0.005) {
        throw new Error('BOLT did not settle between strokes');
      }
    }
    return { starts, tick, frames };
  }

  const workloads = [run(0), run(1), run(3)];
  const count = Math.max(...workloads.map(row => row.frames.length));
  const rows = workloads.map(({ starts, frames, tick }) => {
    while (frames.length < count) tick(0);
    const final = frames.at(-1);
    return { starts, frames, distance: final.x - initial[0],
      driveJoules: final.driveJoules, supplyJoules: final.supplyJoules };
  });
  return { rows, dt, start: initial[0], distance: length, duration: (count - 1) * dt };
}
