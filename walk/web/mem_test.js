// Check the place memory's ring bit (libbug.js MemMap) against Python (docs/memory/ref.json: memory/bitschool.py run on bit_ring_b4_s2, n 6,
// a fixed write sequence). node walk/web/mem_test.js
const V = require('./vbug.js'); V.load(require('./vbug_parts.json'));
const SB = require('./seebug.js'); SB.load(require('./seebug_parts.json'));
const B = require('./libbug.js'); B.load(require('./libbug_parts.json'));
const ref = require('../../docs/memory/ref.json').bit;
const M = new B.MemMap(ref.part, 4, ref.n); let worst = 0;
M.write(0, 0, 0, 0); const r = M.at(0, 0);
ref.x.forEach((row, t) => { r.w = ref.c[t] !== 0 ? 1 : 0; r.v = ref.c[t]; r.quiet = 0; M.step();
  const a = row.reduce((p, q) => p + q, 0) / row.length; worst = Math.max(worst, Math.abs(a - r.x)); });
console.log(`MemMap ring bit (${ref.part}, n ${ref.n}): ${ref.x.length} ticks, worst |JS - Python| of the ring mean ${worst.toExponential(2)}`);
