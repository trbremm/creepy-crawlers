// Illustrative supply-side meter driven by the twin's applied PWM and rim state.
export const motorModel = Object.freeze({
  batteryVolts: 3.8,
  windingOhms: 4.5,
  backEmfVoltsPerMetrePerSecond: 2.4,
  idleWatts: 0.38,
  effectiveHalfTrack: 0.028,
});

export function electricSample(applied, ball, model = motorModel) {
  const rimForward = ball ? ball.rim[0] * Math.cos(ball.th) + ball.rim[1] * Math.sin(ball.th) : 0;
  const yawOffset = ball ? model.effectiveHalfTrack * ball.yawRate : 0;
  const wheelSpeeds = [rimForward + yawOffset, rimForward - yawOffset];
  const motorWatts = applied.map((raw, side) => {
    const duty = Math.min(1, Math.max(-1, raw / 255));
    const terminalVolts = model.batteryVolts * duty;
    const backEmf = model.backEmfVoltsPerMetrePerSecond * wheelSpeeds[side];
    const current = (terminalVolts - backEmf) / model.windingOhms;
    // The model dissipates braking energy locally, with no return to the battery.
    return Math.max(0, terminalVolts * current);
  });
  const driveWatts = motorWatts[0] + motorWatts[1];
  return { motorWatts, driveWatts, supplyAmps: (model.idleWatts + driveWatts) / model.batteryVolts };
}

export class MotorEnergy {
  constructor(model = motorModel) {
    this.model = model;
    this.driveJoules = 0;
    this.supplyJoules = 0;
    this.sample = electricSample([0, 0], null, model);
  }

  // Project the whole motor pair onto the affordable interval. Both
  // signs and their ratio survive the projection.
  affordableScale(applied, ball, dt, budget) {
    if (budget === Infinity) return 1;
    const available = Math.max(0, budget - this.driveJoules);
    const cost = scale => electricSample(applied.map(raw => raw * scale), ball, this.model).driveWatts * dt;
    if (available === 0) return 0;
    if (cost(1) <= available) return 1;
    let low = 0, high = 1;
    for (let i = 0; i < 28; i++) {
      const middle = (low + high) / 2;
      if (cost(middle) <= available) low = middle;
      else high = middle;
    }
    return low;
  }

  step(applied, ball, dt) {
    this.sample = electricSample(applied, ball, this.model);
    this.driveJoules += this.sample.driveWatts * dt;
    this.supplyJoules += this.sample.supplyAmps * this.model.batteryVolts * dt;
  }
}
