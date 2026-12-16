'use strict';
const step = Math.PI / 6;
const axes = Array.from({length: 12}, (_, i) => [Math.cos(i * step), Math.sin(i * step)]);
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

// Fit the vertex of a local quadratic in log brightness, in column units.
function vertex(ring, j) {
  const log = k => Math.log(Math.max(1e-8, ring[(j + k + 12) % 12] - 0.05));
  const l = log(-1), c = log(0), r = log(1);
  const bend = 2*c - l - r;
  if (bend < 0.8 || c < -4.8) return null;
  const shift = (r - l) / (2 * bend);
  return Math.abs(shift) <= 0.85 ? shift : null;
}

module.exports = () => {
  let previous, angle = 0, age = Infinity;
  return (ring, dt) => {
    age += dt;
    if (previous) {
      const diff = ring.map((b, i) => b - previous[i]);
      const jump = diff.reduce((a, b) => a + b, 0);
      if (Math.abs(jump) > 0.04) {
        // Both edges point to the same light after correcting polarity.
        const arrow = [0, 1].map(k => diff.reduce((s, d, i) => s + Math.max(0, d * Math.sign(jump)) * axes[i][k], 0));
        if (Math.hypot(...arrow) > 0.01) {
          angle = Math.atan2(arrow[1], arrow[0]);
          age = 0;
        }
      } else if (age < 0.22) {
        // Transport the last pulse bearing by local motion only.
        const j = Math.round(angle / step);
        const a = vertex(previous, j), b = vertex(ring, j);
        if (a !== null && b !== null) {
          const delta = (b - a) * step;
          angle = wrap(angle + Math.max(-24*dt, Math.min(24*dt, delta)));
        }
      }
    }
    previous = ring.slice();
    return age < 0.22 ? [Math.cos(angle), Math.sin(angle)] : [0, 0];
  };
};

