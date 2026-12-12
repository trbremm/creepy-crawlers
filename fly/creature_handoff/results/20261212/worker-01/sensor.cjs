'use strict';

// Circular harmonics of the twelve head-plane columns.
const basis = Array.from({length: 4}, (_, k) => Array.from({length: 12}, (_, i) => {
  const a = (k + 1) * i * Math.PI / 6;
  return [Math.cos(a), Math.sin(a)];
}));

function spectrum(ring) {
  return basis.map(row => {
    let x = 0, y = 0;
    for (let i = 0; i < 12; i++) {
      x += (ring[i] - 0.05) * row[i][0];
      y += (ring[i] - 0.05) * row[i][1];
    }
    return [x, y];
  });
}

module.exports = () => {
  let previous, total = 0, angle = 0, age = Infinity;
  return (ring, dt) => {
    const m = spectrum(ring);
    const light = ring.reduce((s, b) => s + b - 0.05, 0);
    const change = light - total;
    age += dt;
    if (previous && Math.abs(change) > Math.max(0.008, 0.035 * Math.max(light, total))) {
      // Orient both rising and falling pulse differences toward the food.
      const sign = Math.sign(change);
      const x = sign * (m[0][0] - previous[0][0]);
      const y = sign * (m[0][1] - previous[0][1]);
      angle = Math.atan2(y, x);
      age = 0;
    } else if (age < 0.22) {
      // Estimate common image rotation from small harmonic phase changes.
      let cross = 0, power = 0;
      for (let j = 0; j < m.length; j++) {
        const [x,y] = previous[j], [u,v] = m[j], k = j + 1;
        cross += k * (x*v - y*u);
        power += k*k * (x*x + y*y);
      }
      angle += cross / (power + 1e-9);
    }
    previous = m;
    total = light;
    return age < 0.22 && light > 0.001 ? [Math.cos(angle), Math.sin(angle)] : [0,0];
  };
};

