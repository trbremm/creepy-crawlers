'use strict';
module.exports = () => {
  let age = Infinity, last = 0, run = 0;
  return ({pulse, dt}) => {
    age += dt;
    if (age > 0.19) { last = 0; run = 0; }
    if (pulse) {
      const gap = age >= 0.040 && age <= 0.092 ? 1 : age >= 0.104 && age <= 0.174 ? 2 : 0;
      run = gap === 0 ? 0 : gap === last ? 1 : Math.min(3, run + 1);
      last = gap;
      age = 0;
    }
    return Number(run === 3);
  };
};
