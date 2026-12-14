// Replay: the page's rules (chain.js) must write the same lines as autobrain/causal/rules.py for every creature,
// both arms, and mark the same hand lines. node docs/autobrain/check_chain.cjs
globalThis.window = globalThis;
const Chain = require('./chain.js');
const D = require('./chain-data.js');
let bad = 0, n = 0;
for (const c of D.creatures) {
  for (const arm of ['chain', 'flat']) {
    const got = Chain.grow(c.card, c.overlay, arm === 'flat', served(c)).lines, want = c.python[arm].lines;
    n++;
    if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; console.log('MISMATCH', c.name, arm, '\n', JSON.stringify(got), '\n', JSON.stringify(want)); }
  }
}
function served(c) { return c.base_lines ? c.overlay.needs.filter(x => x.approach === true && x.sensed_by === 'eyes').map(x => x.what) : []; }
console.log(`${n - bad} of ${n} creature arms replay the Python lines exactly`);
process.exit(bad ? 1 : 0);
