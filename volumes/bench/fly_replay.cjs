// Replay the shipped controller's five trained cells with recorded external drives.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { performance } = require('node:perf_hooks');
const { FieldRunner } = require('../field_runner.cjs');

const board = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const dir = path.join(__dirname, '../../docs/fly');
const read = file => fs.readFileSync(path.join(dir, file), 'utf8');
const ctx = vm.createContext({ window: {}, seed: board.part.seed, density: board.part.density });
for (const asset of ['fly_parts', 'fly_field', 'fly_norm', 'fly_calib', 'adder']) {
  vm.runInContext(read(asset + '.js'), ctx);
}
const html = read('index.html');
const start = html.indexOf('<script>', html.indexOf('src="fly_field.js"')) + '<script>'.length;
const end = html.indexOf('// ---------------------------------------------------------------- drawing', start);
assert(end > start);
const headless = html.slice(start, end);
vm.runInContext(headless, ctx);
const runner = new FieldRunner(board);
const cases = [];
for (const brake of [false, true]) {
  ctx.brake = brake;
  const rows = vm.runInContext(`(() => {
    const body = new Fly([0.25, 0.25, 0.15], 0.4);
    const ref = new Brain(seed, 'field', density, brake, 'norm');
    return Array.from({length: 160}, (_, tick) => {
      const action = ref.call(body, [0.35, 0.22, 0.19]);
      const [[eye,flow],[,tilt],[,halt],[height,vz],[heading,yawRate]] = ref.A.map(a => a.inp);
      for (let j = 0; j < C.SUB; j++) body.step(action);
      return {inputs:{eye,flow,tilt,halt,height,vz,heading,yawRate},
              outputs:Object.fromEntries(NAMES.map((name,i) => [name,ref.o[i]]))};
    });
  })()`, ctx);
  const trace = structuredClone(rows);
  for (let pass = 0; pass < 2; pass++) {
    runner.reset();
    for (const row of trace) assert.deepEqual(runner.step(row.inputs), row.outputs);
  }
  cases.push(trace);
}
console.log('Exact replay passed for both brake settings, including reset.');
if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify(cases), {flag: 'wx'});

// Current serial CPU implementation, including named input/output interface.
for (const batch of [1, 8, 64, 256]) {
  const runners = Array.from({length:batch}, () => new FieldRunner(board));
  const times = [];
  for (let tick = 0; tick < 240; tick++) {
    const start = performance.now();
    for (let i = 0; i < batch; i++) runners[i].step(cases[i % 2][(tick+i) % 160].inputs);
    if (tick >= 40) times.push(performance.now() - start);
  }
  const total = times.reduce((a,b) => a+b, 0);
  times.sort((a,b) => a-b);
  console.log({batch, p99_ms:times[Math.ceil(times.length*0.99)-1], creature_ticks_s:batch*times.length*1000/total});
}
