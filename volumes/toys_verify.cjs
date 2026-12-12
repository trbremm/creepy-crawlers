'use strict';
// Replay a toy-board-v1 bundle (docs/<toy>/compiled/*.js) with the browser runtime the page loads
// (docs/style/volumes.js) and check it two ways for every variant:
//   1. one cell against the Python shelf trace stored with the weights (float32 torch vs float64 JS: |d| < 1e-4);
//   2. the whole board against the compiler's own Node runner (volumes/field_runner.cjs) on 400 ticks of
//      held random arrows with a reset at tick 200: every output component must be identical.
// Usage: node volumes/toys_verify.cjs docs/fly/compiled/flight.js
const fs = require('fs');
const path = require('path');
const Volumes = require('../docs/style/volumes.js');
const {FieldRunner} = require('./field_runner.cjs');

const file = process.argv[2];
const window = {};
new Function('window', fs.readFileSync(file, 'utf8'))(window);
const bundles = Object.values(window.VOLUME_BOARDS || {});
if (bundles.length !== 1) throw Error('Expected one bundle in ' + file);
const bundle = bundles[0];

let seed = 12345;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5;
for (const [key, variant] of Object.entries(bundle.variants)) {
  // 1. a single cell against the stored Python trace
  const cell = new Volumes.FieldAdder(variant.part.weights, variant.part.alpha);
  let py = 0;
  variant.check.ins.forEach(([a, b], t) => {
    const o = cell.step(a, b);
    py = Math.max(py, Math.abs(o[0] - variant.check.outs[t][0]), Math.abs(o[1] - variant.check.outs[t][1]));
  });
  if (!(py < 1e-4)) throw Error(`${key}: cell differs from the Python shelf trace by ${py}`);
  // 2. the board against the compiler's runner
  const board = Volumes.board(bundle, key), ref = new FieldRunner({format: 'field-board-v1', ...variant});
  const names = Object.keys(variant.program.inputs);
  let held = {}, checked = 0;
  for (let t = 0; t < 400; t++) {
    if (t === 200) { board.reset(); ref.reset(); }
    if (t % 7 === 0) held = Object.fromEntries(names.map(n => [n, [rnd(), rnd()]]));
    const a = board.step(held), b = ref.step(held);
    for (const port of Object.keys(b)) for (const i of [0, 1]) {
      if (a[port][i] !== b[port][i]) throw Error(`${key}: tick ${t} ${port}[${i}] ${a[port][i]} != ${b[port][i]}`);
      checked++;
    }
  }
  console.log(`${bundle.board} ${key}: cell vs Python max |d| ${py.toExponential(2)}; board = compiler runner on ${checked} components`);
}
console.log(Volumes.provenance(bundle));
