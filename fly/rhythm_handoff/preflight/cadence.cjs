'use strict';

module.exports = () => {
  let age = 0, last = null, streak = 0, seen = false;
  return ({pulse, dt}) => {
    age += dt;
    if (age > 0.23) {
      streak = 0;
      last = null;
      seen = false;
    }
    if (pulse) {
      if (seen) {
        const short = age < 0.098;
        streak = last !== null && last !== short ? streak + 1 : 0;
        last = short;
      }
      seen = true;
      age = 0;
    }
    return Number(streak >= 2);
  };
};
