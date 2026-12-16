'use strict';
module.exports = ({makeCadence}) => {
  const read = makeCadence();
  const axes = Array.from({length: 12}, (_, i) => [Math.cos(i * Math.PI / 6), Math.sin(i * Math.PI / 6)]);
  let prev = null, bearing = [0, 0], age = Infinity;
  return (ring, dt) => {
    // Temporal differences suppress steady light. Sum detects flashes even as the head turns.
    let sum = 0, x = 0, y = 0;
    if (prev) for (let i = 0; i < 12; i++) {
      const d = ring[i] - prev[i];
      sum += d;
      x += d * axes[i][0];
      y += d * axes[i][1];
    }
    prev = ring.slice();
    age += dt;
    const mag = Math.hypot(x, y);
    const edge = Math.abs(sum) > 0.065 && mag > 0.05;
    // Both transitions refresh direction, only rises mark intervals.
    if (edge) {
      const scale = Math.sign(sum) / mag;
      bearing = [scale * x, scale * y];
      age = 0;
    }
    const evidence = read({pulse: edge && sum > 0, dt});
    return age < 0.19 ? bearing.map(v => v * evidence) : [0, 0];
  };
};

