'use strict';
module.exports = () => {
  const clip = x => Math.max(-1, Math.min(1, x));
  const bias = [0, 0];
  return ({cue, hunger, height, flow, dt}) => {
    const go = hunger && Math.hypot(...cue) > 0.1;
    if (!go) for (let i = 0; i < 2; i++) bias[i] = Math.max(-0.2, Math.min(0.2, bias[i] - 12 * flow[i] * dt));
    const drive = go ? [0.98 * cue[0], 0.46 * cue[1]] : [-1.6 * flow[0], -1.6 * flow[1]];
    return [clip(drive[0] + bias[0]), clip(drive[1] + bias[1]), clip(10 * (0.20 - height))];
  };
};
