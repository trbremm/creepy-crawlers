// Reproduce the lead's toy numbers (check_flight.py modes) with the Node harness.
const {fly} = require('./world.cjs');
const lamps = [[.115,.167,.2],[.115,-.167,.2]];
const toy = (gap) => k => (k % 2 ? 200 - gap : gap);
const modes = {A: () => 0, B: () => 1, dark: () => -1, split: (t, k) => k % 2,
  swap: (t) => t < 650 ? 0 : 1};
for (const [m, plan] of Object.entries(modes)) {
  const o = fly({lamps, gaps: toy(65), plan});
  console.log(m, o.end || 'none', o.ms, o.final[1]);
}
const o = fly({lamps, gaps: toy(100), plan: () => 0});
console.log('even', o.end, o.ms);
