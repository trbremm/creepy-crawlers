'use strict';
// One event at a time. Only real ticks commit. Delay counts the proposed edge.
module.exports = function prospective(make) {
  const real = make();
  let gaps = [], age = 0, seen = false;
  function tick(pulse) {
    age = Math.min(1000, age + 1);
    if (pulse) {
      if (seen) gaps = [...gaps.slice(-1), age];
      seen = true;
      age = 0;
    }
    return real({pulse, dt: .001});
  }
  function ask(delay) {
    if (!Number.isSafeInteger(delay) || delay < 1) throw RangeError('positive integer ms required');
    const copy = make();
    const edge = ms => copy({pulse: true, dt: ms / 1000});
    const first = edge(0);
    if (!seen) return first;
    for (const gap of gaps) edge(gap);
    return edge(Math.min(1000, age + delay));
  }
  return {tick, ask};
};
