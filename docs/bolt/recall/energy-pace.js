// A pace readout on the common and differential motor coordinates.
// A reflected join preserves propulsion and negates steering.
const clip = (value, limit = 1) => Math.max(-limit, Math.min(limit, value));

export const arenaDriveBudget = 12;

export function makePace([propulsion, steering, drawSensitivity, closeRange]) {
  const maxWatts = 3;
  return ([left, right], pose, goal, lastWatts) => {
    const range = Math.hypot(goal[0] - pose.pos[0], goal[1] - pose.pos[1]);
    const weight = Math.min(1, range / closeRange);
    const load = Math.max(0, Math.min(1, lastWatts / maxWatts));
    const forward = (left + right) * 0.5 * (1 + weight * (propulsion - 1 - drawSensitivity * load));
    const turn = (left - right) * 0.5 * (1 + weight * (steering - 1));
    return [clip(forward + turn, 255), clip(forward - turn, 255)];
  };
}

// The handwritten ghost eases forward drive with rising load and keeps
// its original differential steering authority. Both changes fade near the target.
export const ghostPace = makePace([0.95, 1, 0.10, 0.08]);
