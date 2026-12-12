'use strict';
const dirs = Array.from({length: 12}, (_, i) => [Math.cos(i * Math.PI / 6), Math.sin(i * Math.PI / 6)]);
module.exports = ({makeCadence}) => {
  const read = makeCadence();
  let prev = null, older = null, bearing = [0, 0], age = Infinity;
  return (ring, dt) => {
    age += dt;
    let pulse = false;
    if (prev) {
      let sum = 0, x = 0, y = 0;
      for (let i = 0; i < 12; i++) {
        const change = ring[i] - prev[i];
        sum += change;
        const residual = change - (older ? prev[i] - older[i] : 0);
        x += residual * dirs[i][0];
        y += residual * dirs[i][1];
      }
      const norm = Math.hypot(x, y);
      if (Math.abs(sum) > 0.06 && norm > 0.6 * Math.abs(sum)) {
        pulse = sum > 0;
        const s = Math.sign(sum) / norm;
        bearing = [s * x, s * y];
        age = 0;
      }
    }
    older = prev;
    prev = ring.slice();
    const evidence = read({pulse, dt});
    return age < 0.18 ? bearing.map(v => v * evidence) : [0, 0];
  };
};
