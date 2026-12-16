'use strict';

function makeTwistUrge(Adder, model, alpha) {
  const angleCell = new Adder(model, alpha);
  return (cue, need) => {
    const [x, y] = angleCell.step([cue, 0], [0, 0]);
    const length = Math.hypot(x, y);
    return length > 1e-8 ? need * Math.max(0, x / length) : 0;
  };
}

module.exports = makeTwistUrge;
