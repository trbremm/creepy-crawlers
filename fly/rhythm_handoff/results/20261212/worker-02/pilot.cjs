'use strict';
module.exports = () => {
  const bias = [0, 0];
  const clip = x => Math.max(-1, Math.min(1, x));
  return ({cue, hunger, height, flow, dt}) => {
    const go = hunger && Math.hypot(...cue) > 0.5;
    const drive = flow.map((v, i) => {
      if (!go) bias[i] = Math.max(-0.3, Math.min(0.3, bias[i] - 12 * dt * v));
      return clip(bias[i] + (go ? 0.79 * cue[i] : -1.2 * v));
    });
    return [...drive, clip(12 * (0.20 - height))];
  };
};

