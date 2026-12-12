'use strict';
module.exports = () => {
  let age = Infinity, last = 0, run = 0;
  return ({pulse, dt}) => {
    age += dt;
    if (age > 0.18) {
      run = 0;
      last = 0;
    }
    if (pulse) {
      const gap = age >= 0.043 && age <= 0.090 ? 1 :
                  age >= 0.105 && age <= 0.165 ? 2 : 0;
      // Count the longest alternating suffix, saturating at three gaps.
      if (!gap) run = 0;
      else if (last && gap !== last) run = Math.min(3, run + 1);
      else run = 1;
      last = gap;
      age = 0;
    }
    return run >= 3 ? 1 : 0;
  };
};

