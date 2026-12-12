'use strict';
module.exports = ({makeEye}) => {
  const eye = makeEye();
  const step = Math.PI / 6;
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  let last, angle, age = Infinity, variance = 0.25;
  return (ring, dt) => {
    const learned = eye.step(ring);
    const b = ring.map(x => x - 0.05);
    age += dt;
    if (last) {
      // A pulse changes total light. Motion mostly redistributes it.
      const diff = b.map((x, i) => x - last[i]);
      const k = diff.reduce((j, x, i) => Math.abs(x) > Math.abs(diff[j]) ? i : j, 0);
      if (Math.abs(diff[k]) > 0.035 && Math.abs(diff.reduce((a, x) => a + x, 0)) > 0.05) {
        // Fit the log of the signed pulse in column units, on either edge.
        const logAt = i => Math.log(Math.max(1e-8, diff[(i + 12) % 12] * Math.sign(diff[k])));
        const l = logAt(k - 1), m = logAt(k), r = logAt(k + 1);
        variance = Math.max(0.25, Math.min(0.68, 1 / Math.max(1, 2 * m - l - r)));
        const dir = r > l ? 1 : -1;
        const offset = Math.max(0, 0.5 + variance * (Math.max(l, r) - m));
        angle = wrap((k + dir * offset) * step);
        age = 0;
      }
    }
    last = b;
    if (age > 0.25) return [0, 0];
    if (age > 0) {
      // Track the nearest peak using its stronger flank and last pulse width.
      let best = 0.48, next = angle;
      for (let i = 0; i < 12; i++) {
        const l = b[(i + 11) % 12], r = b[(i + 1) % 12];
        if (b[i] < 0.008 || b[i] < l || b[i] < r) continue;
        const offset = Math.max(0, 0.5 + variance * Math.log(Math.max(1e-10, l, r) / b[i]));
        const a = (i + (r > l ? offset : -offset)) * step;
        const d = Math.abs(wrap(a - angle));
        if (d < best) { best = d; next = a; }
      }
      if (best < 0.48) angle = wrap(angle + 0.22 * wrap(next - angle));
      else if (Math.hypot(...learned) > 0.001) {
        const delta = wrap(Math.atan2(learned[1], learned[0]) - angle);
        if (Math.abs(delta) < 0.35) angle = wrap(angle + 0.02 * delta);
      }
    }
    return [Math.cos(angle), Math.sin(angle)];
  };
};

