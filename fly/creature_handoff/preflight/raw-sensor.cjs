'use strict';

module.exports = ({makeEye}) => {
  const eye = makeEye();
  return ring => {
    const [forward, left] = eye.step(ring);
    const length = Math.hypot(forward, left);
    return length > 0.02 ? [forward / length, left / length] : [0, 0];
  };
};
