'use strict';

module.exports = ({makeEye}) => {
  const eye = makeEye();
  const columns = Array.from({length: 12}, (_, i) => {
    const angle = i * Math.PI / 6;
    return [Math.cos(angle), Math.sin(angle)];
  });
  let previous = null, bearing = [0, 0], age = 0;
  return (ring, dt) => {
    // Run the stock reader alongside the geometric pulse reader.
    eye.step(ring);
    age += dt;
    if (previous) {
      let x = 0, y = 0, sum = 0, change = 0;
      for (let i = 0; i < columns.length; ++i) {
        const d = ring[i] - previous[i];
        x += columns[i][0] * d;
        y += columns[i][1] * d;
        sum += d;
        change += Math.abs(d);
      }
      // Motion tends to brighten and darken different columns together.
      // A pulse edge has one dominant sign, even on the falling edge.
      const length = Math.hypot(x, y);
      if (length > 0.02 && Math.abs(sum) > 0.65 * change) {
        const sign = Math.sign(sum);
        bearing = [sign * x / length, sign * y / length];
        age = 0;
      }
    }
    previous = ring;
    return age > 0.3 ? [0, 0] : bearing;
  };
};

