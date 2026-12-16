'use strict';
module.exports = ({makeCadence}) => {
  const read = makeCadence();
  let prev = null, age = Infinity, theta = 0, sinceFix = Infinity;
  return (ring, dt) => {
    age += dt;
    sinceFix += dt;
    let total = 0, x = 0, y = 0;
    if (prev) for (let i = 0; i < 12; i++) {
      const d = ring[i] - prev[i];
      total += d;
      x += d * Math.cos(i * Math.PI / 6);
      y += d * Math.sin(i * Math.PI / 6);
    }
    prev = ring.slice();
    const r = Math.hypot(x, y);
    const pulse = age > 0.030 && total > 0.045 && r > 0.035;
    const fall = age > 0.010 && age < 0.018 && total < -0.045 && r > 0.035;
    if (pulse) age = 0;
    if (pulse || fall) {
      const sign = pulse ? 1 : -1;
      theta = Math.atan2(sign * y, sign * x);
      sinceFix = 0;
    }
    const evidence = read({pulse, dt});
    if (age >= 0.19 || !evidence) return [0, 0];
    // Approximate heading alignment while the flash is absent.
    const angle = 2 * Math.atan(Math.tan(theta / 2) * Math.exp(-13 * sinceFix));
    return [evidence * Math.cos(angle), evidence * Math.sin(angle)];
  };
};

