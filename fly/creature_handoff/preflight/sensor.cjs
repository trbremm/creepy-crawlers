'use strict';

module.exports = ({makeEye}) => {
  const eye = makeEye();
  let previous = null;
  let food = Array(12).fill(0.05);
  return ring => {
    if (previous) {
      const rising = ring.map((level, i) => Math.max(0, level - previous[i]));
      if (Math.max(...rising) > 0.06) food = rising.map(level => 0.05 + level);
    }
    previous = ring;
    const [forward, left] = eye.step(food);
    const length = Math.hypot(forward, left);
    return length > 0.02 ? [forward / length, left / length] : [0, 0];
  };
};
