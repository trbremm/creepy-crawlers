'use strict';
module.exports = () => {
  let ix = 0, iy = 0;
  const limit = x => Math.max(-1, Math.min(1, x));
  return ({cue, hunger, height, flow, dt}) => {
    const [vx, vy] = flow;
    // Integrate local flow only during hover. Reset the reference on pursuit.
    if (hunger) ix = iy = 0;
    else {
      ix += vx * dt;
      iy += vy * dt;
    }
    const gain = hunger ? 0.98 : 0;
    const damp = hunger ? 0.06 : 0.65;
    return [
      limit(gain * cue[0] - damp * vx - 4 * ix),
      limit(gain * cue[1] - damp * vy - 4 * iy),
      limit(6 * (0.20 - height))
    ];
  };
};

