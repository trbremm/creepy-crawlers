'use strict';
module.exports = () => {
  let age = Infinity, previous = 0, run = 0;
  return ({pulse, dt}) => {
    age += dt;
    if (age > 0.18) previous = run = 0;
    if (pulse) {
      const gap = age >= 0.045 && age <= 0.086 ? 1 : age >= 0.110 && age <= 0.161 ? 2 : 0;
      run = gap === 0 ? 0 : previous && previous !== gap ? Math.min(3, run + 1) : 1;
      previous = gap;
      age = 0;
    }
    return run >= 3 ? 1 : 0;
  };
};
