'use strict';
const clip = x => Math.max(-1, Math.min(1,x));
function urge(cue,hunger) {
  const n = Math.hypot(...cue);
  return hunger && n > 1e-6 ? cue.map(x => x/n) : [0,0];
}
module.exports = () => {
  const offset = [0,0];
  return ({cue,hunger,height,flow,dt}) => {
    const want = urge(cue,hunger);
    const pursuing = Math.hypot(...want) > 0;
    const drive = want.map((x,i) => {
      offset[i] = pursuing ? 0 : clip(offset[i]+flow[i]*dt);
      return clip(0.94*x - 0.65*flow[i] - 12*offset[i]);
    });
    return [...drive,clip(22*(0.20-height))];
  };
};

