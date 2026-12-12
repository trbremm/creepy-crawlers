'use strict';
const clip = x => Math.max(-1, Math.min(1, x));

// The pursuit urge is a separate, immediately reversible output.
function reaction(cue, hunger) {
  const n = Math.hypot(...cue);
  const urge = hunger && n > 0.01 ? 1 : 0;
  return {urge, direction: urge ? cue.map(x => x / n) : [0, 0]};
}

module.exports = () => {
  let offset = [0, 0];
  return ({cue, hunger, height, flow, dt}) => {
    const {urge, direction} = reaction(cue, hunger);
    const drive = flow.map((v, i) => {
      // Integrate local flow during hover and release the anchor in pursuit.
      offset[i] = urge ? 0 : offset[i] + v * dt;
      return clip(0.94 * direction[i] - 14 * offset[i] - (urge ? 0 : 0.6) * v);
    });
    return [...drive, clip(14 * (0.20 - height))];
  };
};

