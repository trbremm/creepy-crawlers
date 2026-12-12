'use strict';
module.exports = () => {
  let ix = 0, iy = 0;
  const clip = x => Math.max(-1, Math.min(1, x));
  return ({cue, hunger, height, flow, dt}) => {
    const active = hunger && Math.hypot(...cue) > 0.5;
    if (active) {
      ix = iy = 0;
    } else {
      ix += dt * (flow[0] - 0.5 * ix);
      iy += dt * (flow[1] - 0.5 * iy);
    }
    const forward = active ? 0.88 * cue[0] : 0;
    const left = active ? 0.60 * cue[1] : 0;
    return [clip(forward - 10 * ix - 0.55 * flow[0]),
            clip(left - 10 * iy - 0.55 * flow[1]),
            clip(12 * (0.20 - height))];
  };
};
