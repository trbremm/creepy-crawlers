'use strict';
module.exports = () => ({cue,hunger,height,flow}) => {
  const clip = x => Math.max(-1,Math.min(1,x));
  const go = hunger && Math.hypot(...cue) > 0.1;
  const drive = i => clip(go ? 0.93*cue[i] : -1.3*flow[i]);
  return [drive(0),drive(1),clip(12*(0.20-height))];
};

