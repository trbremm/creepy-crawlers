'use strict';
module.exports = () => {
  const clip = x => Math.max(-1, Math.min(1, x));
  return ({cue, hunger, height, flow}) => [
    clip(0.96 * hunger * cue[0] - 0.45 * flow[0]),
    clip(0.47 * hunger * cue[1] - 0.45 * flow[1]),
    clip(10 * (0.20 - height))
  ];
};

