// Compare the complete local transition, including the link-cut control.
// This is an offline evaluator. Neither player receives the other's answer.
const assert = require('node:assert/strict');
const {brain} = require('./super.cjs');
require('../../docs/argiope/highlife-player.js');
const pupil = HighBrain.create(11, ErasurePlayer);
for (const cut of [false, true]) {
  let wrongOld = 0, wrongNew = 0, disagree = 0;
  for (let mask = 0; mask < 512; mask++) {
    const bits = Array.from({length: 9}, (_, i) => (mask >> i) & 1);
    const n = bits.reduce((a,b) => a+b) - bits[4];
    const expected = Number(n === 3 || (bits[4] ? n === 2 : n === 6));
    const a = brain.predict(bits, cut), b = pupil.predict(bits, cut);
    wrongOld += a !== expected;
    wrongNew += b !== expected;
    disagree += a !== b;
  }
  console.log({cut, wrongOld, wrongNew, disagree});
  if (!cut) assert.deepEqual([wrongOld,wrongNew,disagree], [0,0,0]);
}
