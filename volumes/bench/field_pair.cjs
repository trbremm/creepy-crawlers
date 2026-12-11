// Compare two independent fly-board field adders with one persistent worker.
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { cpus } = require('node:os');
const { Worker, isMainThread, workerData } = require('node:worker_threads');
const { performance } = require('node:perf_hooks');
const assert = require('node:assert/strict');
const { Adder } = require('../../docs/fly/adder.js');

function views(buffer) {
  return { flag: new Int32Array(buffer, 0, 1), io: new Float64Array(buffer, 8, 6) };
}

function waitWhile(flag, value) {
  while (Atomics.load(flag, 0) === value) {
    if (Atomics.wait(flag, 0, value, 10000) === 'timed-out') throw Error('Worker handshake timed out');
  }
}

function signal(flag, value) {
  Atomics.store(flag, 0, value);
  Atomics.notify(flag, 0);
}

function runWorker() {
  const { field, alpha, buffer } = workerData;
  const adder = new Adder(field, alpha);
  const { flag, io } = views(buffer);
  const x = io.subarray(0, 2), y = io.subarray(2, 4);
  signal(flag, 0);
  for (;;) {
    waitWhile(flag, 0);
    if (Atomics.load(flag, 0) === -1) return;
    io.set(adder.step(x, y), 4);
    signal(flag, 0);
  }
}

async function benchmark(field, alpha, seed) {
  const buffer = new SharedArrayBuffer(56);
  const { flag, io } = views(buffer);
  Atomics.store(flag, 0, 2);
  const worker = new Worker(__filename, { workerData: { field, alpha, buffer } });
  try {
    waitWhile(flag, 2);
    const ticks = field.check.ins;
    const blocks = 20, blockSize = 300;
    const serial = [new Adder(field, alpha), new Adder(field, alpha)];
    const local = new Adder(field, alpha);
    const samples = [[], []];
    const traces = [new Float64Array(blockSize * 4), new Float64Array(blockSize * 4)];
    for (let block = -4; block < blocks; block++) {
      for (const parallel of (block % 2 ? [1, 0] : [0, 1])) {
        const trace = traces[parallel];
        for (let t = 0; t < blockSize; t++) {
          const [a, b] = ticks[t % ticks.length];
          const [c, d] = ticks[(t + 17) % ticks.length];
          const start = performance.now();
          if (parallel) {
            io.set(c, 0);
            io.set(d, 2);
            signal(flag, 1);
            trace.set(local.step(a, b), 4 * t);
            waitWhile(flag, 1);
            trace[4 * t + 2] = io[4];
            trace[4 * t + 3] = io[5];
          } else {
            trace.set(serial[0].step(a, b), 4 * t);
            trace.set(serial[1].step(c, d), 4 * t + 2);
          }
          const elapsed = (performance.now() - start) * 1000;
          if (block >= 0) samples[parallel].push(elapsed);
        }
      }
      assert.deepEqual(traces[0], traces[1]);
    }
    const p99 = samples.map(times => times.sort((a, b) => a - b)[Math.ceil(times.length * 0.99) - 1]);
    console.log(JSON.stringify({ seed, neurons: field.n, ticks: blocks * blockSize,
      serial_p99_us: p99[0], worker_p99_us: p99[1], cpu: cpus()[0].model, node: process.version }));
  } finally {
    signal(flag, -1);
    await worker.terminate();
  }
}

async function main() {
  const root = path.join(__dirname, '../../docs/fly');
  const read = file => readFileSync(path.join(root, file), 'utf8');
  const bundle = {};
  new Function('window', read('fly_field.js'))(bundle);
  const parts = JSON.parse(read('fly_parts.js').replace(/^window.FLY_PARTS=/, '').replace(/;\s*$/, ''));
  for (const [seed, densities] of Object.entries(bundle.FLY_FIELD.seeds)) {
    await benchmark(densities[2], parts.consts.ALPHA, seed);
  }
}

if (isMainThread) main().catch(err => { console.error(err); process.exitCode = 1; });
else runWorker();
