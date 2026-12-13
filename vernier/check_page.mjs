// node vernier/check_page.mjs : the toy's stepper replays every Python trace
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const V = require('../docs/volume/vernier.js'), cases = require('../docs/volume/vernier_data.js');
let ok = 0;
for (const c of cases) {
  const w = V.make(c.p, c.q, c.k, { s: c.s, A: c.A, B: c.B, world: c.world, mover: c.mover, scramble: c.scramble });
  let ev = '';
  for (let t = 0; t < c.ev.length; t++) ev += V.step(w).ev;
  if (ev === c.ev && w.s === c.s2 && w.A.join('') === c.A2.join('') && w.B.join('') === c.B2.join('')) ok++;
}
console.log(`${ok} of ${cases.length} Python traces replayed`);
process.exit(ok === cases.length ? 0 : 1);
