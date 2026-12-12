'use strict';
module.exports = () => {
  let age = Infinity, last = 0, run = 0;
  return ({pulse, dt}) => {
    age += dt;
    if (age > 0.18) { last = 0; run = 0; }
    if (pulse) {
      const gap = age < 0.04 || age > 0.17 ? 0 : age < 0.098 ? 1 : 2;
      run = gap === 0 ? 0 : gap === last ? 1 : Math.min(3, run + 1);
      last = gap;
      age = 0;
    }
    return Number(run === 3);
  };
};

