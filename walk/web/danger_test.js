// node walk/web/danger_test.js: the critters toy's danger eye (libbug.js DangerSeer) against the terrain page's addShore (docs/terrain/terrain.js),
// same spec, same random eye and danger inputs, 600 ticks per adder seed. Prints the largest difference in the leg commands.
const path = require('path'), fs = require('fs'), vm = require('vm');
const D = p => path.join(__dirname, '..', '..', 'docs', p);
require(D('arena/parts.js')); globalThis.VBUG.load(globalThis.VBUG.parts);
require(D('arena/arena.js')); require(D('terrain/adders.js'));
const T = require(D('terrain/terrain.js')); const oldLB = globalThis.LIBBUG;
const src = fs.readFileSync(path.join(__dirname, 'libbug.js'), 'utf8'), ctx = { globalThis: {}, Math, Int32Array, Float64Array, Array, Object, Set };
ctx.globalThis.SEEBUG = globalThis.SEEBUG; ctx.globalThis.VBUG = globalThis.VBUG; ctx.globalThis.ADDERS = globalThis.ADDERS; ctx.window = undefined;
vm.runInNewContext(src.replace("typeof window !== 'undefined' ? window : globalThis", 'globalThis'), ctx); const NL = ctx.globalThis.LIBBUG; NL.load(oldLB.parts);
let rs = 7; const rnd = () => (rs = (rs * 16807) % 2147483647) / 2147483647;
let worst = 0;
for (const seed of ['1', '2', '3']) {
  const spec = Object.assign({}, oldLB.parts.bugs.A, { seek: undefined, seer: { bearing: 'bearing_s3', steer: 'steer_s1', N: 12 } }); delete spec.seek;
  const a = new oldLB.Brain(spec, 6), b = new NL.Brain(spec, 6); T.addShore(a, seed, 1.5); b.setDanger(seed, 1.5);
  const ns = 6, ang = new Array(2 * ns).fill(0), hh = new Array(2 * ns).fill(0.5);
  for (let t = 0; t < 600; t++) { const eye = Array.from({ length: 12 }, () => rnd() < 0.2 ? rnd() : 0), dz = Array.from({ length: 12 }, () => rnd() < 0.3 ? rnd() : 0);
    a.seer.danger = dz.slice(); b.danger.danger = dz.slice();
    const x = a.step(eye, ang, hh), y = b.step(eye, ang, hh);
    for (let i = 0; i < x.length; i++) worst = Math.max(worst, Math.abs(x[i][0] - y[i][0]), Math.abs(x[i][1] - y[i][1])); }
  console.log('adder seed', seed, 'steer', a.s0.toFixed(5), b.s0.toFixed(5));
}
console.log('largest difference in leg commands:', worst.toExponential(2), worst < 1e-9 ? 'OK' : 'DIFFERENT');
