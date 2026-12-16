import { freeRollVelocity } from './twin.mjs';

/**
 * Adapt the crawler's directional motion shortfall to rolling telemetry.
 * The reference follows commands on open floor. Contact truth is unavailable here.
 */
export function traceMotionShortfall(telemetry, config, effortCell) {
  if (!telemetry.length) return [];
  let expected = telemetry[0].velocity;
  let previousTime = telemetry[0].t;
  let aboveSince = null;
  return telemetry.map(sample => {
    const { command } = sample;
    const steps = Math.round((sample.t - previousTime) / config.dt);
    for (let i = 0; i < steps; i++) expected = freeRollVelocity(expected, command, config);
    previousTime = sample.t;
    const x = Math.cos(command.heading), y = Math.sin(command.heading);
    const expectedSpeed = expected[0] * x + expected[1] * y;
    const measuredSpeed = sample.velocity[0] * x + sample.velocity[1] * y;
    const input = command.speed > 0 && config.maxSpeed > 0
      ? Math.max(-0.5, Math.min(0.5, 0.5 * (expectedSpeed - measuredSpeed) / config.maxSpeed))
      : 0;
    const shortfall = Math.max(0, effortCell.step(input));
    aboveSince = shortfall >= 0.15 ? (aboveSince ?? sample.t) : null;
    return {
      t: sample.t, expectedSpeed, measuredSpeed, shortfall,
      sustained: aboveSince !== null && sample.t - aboveSince >= 0.10 - 1e-9,
      impact: Math.hypot(...sample.acceleration) > 8,
    };
  });
}
