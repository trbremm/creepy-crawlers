'use strict';
// Replay a toy-board-v1 bundle (docs/<toy>/compiled/*.js) with the browser runtime the page loads
// (docs/style/volumes.js) against the compiler's Python runner (volumes/portable.py FieldRunner or
// volumes/mixed_board.py MixedRunner): 400 ticks of held random inputs per variant, reset at tick 200,
// written by volumes/toys.py. Every output component must agree within 1e-9 (Python's and JavaScript's
// tanh, atan2, cos and sin may differ in the last bit; the arithmetic is the same in the same order).
// Usage: node volumes/toys_verify.cjs docs/fly/compiled/flight.js TRACE.json
const fs = require('fs');
const Volumes = require('../docs/style/volumes.js');

const [file, traceFile] = process.argv.slice(2);
const window = {};
new Function('window', fs.readFileSync(file, 'utf8'))(window);
const bundles = Object.values(window.VOLUME_BOARDS || {});
if (bundles.length !== 1) throw Error('Expected one bundle in ' + file);
const bundle = bundles[0];
const traces = JSON.parse(fs.readFileSync(traceFile, 'utf8'));
const TOL = 1e-9;

for (const key of Object.keys(bundle.variants)) {
  const trace = traces[key];
  if (!trace) throw Error(`${key}: no Python trace`);
  const board = Volumes.board(bundle, key);
  let worst = 0, checked = 0;
  trace.ins.forEach((row, t) => {
    if (t === trace.reset) board.reset();
    const got = board.step(row), want = trace.outs[t];
    for (const port of Object.keys(want)) {
      const a = [].concat(got[port]), b = [].concat(want[port]);
      if (a.length !== b.length) throw Error(`${key}: port ${port} shape differs`);
      for (let i = 0; i < b.length; i++) {
        const d = Math.abs(a[i] - b[i]);
        if (!(d <= TOL)) throw Error(`${key}: tick ${t} ${port}[${i}] browser ${a[i]} vs Python ${b[i]}`);
        worst = Math.max(worst, d); checked++;
      }
    }
  });
  console.log(`${bundle.board} ${key}: browser runtime = Python runner on ${checked} components (max |d| ${worst.toExponential(2)})`);
}
console.log(Volumes.provenance(bundle));
