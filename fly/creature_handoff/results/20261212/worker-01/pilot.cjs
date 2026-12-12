'use strict';

// Immediate hunger-conditioned reaction, separate from motor feedback.
function urge(hunger, cue) {
  return hunger && Math.hypot(...cue) > 1e-6 ? 1 : 0;
}

const clip = x => Math.max(-1, Math.min(1, x));

module.exports = () => {
  const offset = [0, 0];
  return ({cue, hunger, height, flow, dt}) => {
    const want = urge(hunger, cue);
    const scale = want ? 0.85 / Math.hypot(...cue) : 0;
    const drive = flow.map((v, i) => {
      // Leaky flow integration helps reject displacement during hover.
      offset[i] = want ? 0 : offset[i] * Math.exp(-dt / 0.55) + v * dt;
      return clip(scale * cue[i] - (want ? 0.25 : 1.1) * v - 4 * offset[i]);
    });
    return [...drive, clip(14 * (0.20 - height))];
  };
};

