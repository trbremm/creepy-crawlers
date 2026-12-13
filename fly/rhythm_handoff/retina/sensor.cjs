'use strict';
module.exports = detect => ({makeCadence}) => {
  const read = makeCadence();
  const axes = Array.from({length: 12}, (_, i) => [Math.cos(i * Math.PI / 6), Math.sin(i * Math.PI / 6)]);
  let previous = null, bearing = [0, 0];
  return (ring, dt) => {
    const pulse = previous !== null && detect(previous, ring);
    if (previous) {
      const delta = ring.map((v, i) => v - previous[i]);
      const sum = delta.reduce((a, b) => a + b, 0);
      if (Math.abs(sum) > 0.055) {
        const sign = Math.sign(sum);
        let x = 0, y = 0;
        delta.forEach((v, i) => {
          const w = Math.max(0, sign * v);
          x += w * axes[i][0]; y += w * axes[i][1];
        });
        const norm = Math.hypot(x, y);
        if (norm > 0.04) {
          bearing = [x / norm, y / norm];
        }
      }
    }
    previous = ring.slice();
    const level = read({pulse, dt});
    return bearing.map(v => level * v);
  };
};
