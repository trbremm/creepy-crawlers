/** Example adapter. One controller instance per trial, with no simulator truth. */
export function createController() {
  let stoppedUntil = -Infinity;
  return sample => {
    const [ax, ay] = sample.acceleration;
    if (Math.hypot(ax, ay) > 8) stoppedUntil = sample.t + 0.4;
    return { speed: sample.t < stoppedUntil ? 0 : 0.62, heading: 0 };
  };
}
