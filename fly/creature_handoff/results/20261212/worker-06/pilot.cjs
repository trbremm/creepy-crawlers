'use strict';

const clip = v => Math.max(-1, Math.min(1, v));

module.exports = () => {
  let forwardDrift = 0, leftDrift = 0;
  return ({cue, hunger, height, flow, dt}) => {
    // Integrate only during hover, when heading changes little.
    if (hunger) {
      forwardDrift = leftDrift = 0;
    } else {
      forwardDrift += flow[0] * dt;
      leftDrift += flow[1] * dt;
    }
    const damping = hunger ? 0.22 : 0.9;
    return [
      clip(hunger * cue[0] - damping * flow[0] - 5 * forwardDrift),
      clip(hunger * cue[1] - damping * flow[1] - 5 * leftDrift),
      clip(6 * (0.20 - height))
    ];
  };
};

