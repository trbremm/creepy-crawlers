// Fixed-input timing variant of the live browser probe from f4fd87c2.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync} from 'node:fs';
import {cpus, platform, release} from 'node:os';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const docs = new URL('../docs/fly/', import.meta.url);
const read = name => readFileSync(new URL(name, docs), 'utf8');
const sha256 = value => createHash('sha256').update(value).digest('hex');
const assetNames = ['fly_parts.js', 'fly_norm.js', 'fly_calib.js', 'fly_field.js'];
const assets = {};
for (const name of assetNames) new Function('window', read(name))(assets);
const html = read('index.html');
const start = html.indexOf('<script>', html.indexOf('src="fly_field.js"')) + '<script>'.length;
const end = html.indexOf('// ---------------------------------------------------------------- drawing', start);
assert(end > start);
const toy = new Function('window', read('adder.js') + html.slice(start, end) + `
  return {
    dt: DT, step: tick, names: NAMES,
    begin(seed, world, frames) {
      rngS = world;
      for (let i = 0; i < 3; i++) rnd();
      opt.seed = String(seed);
      reset();
      brain.A = brain.A.map((adder, i) => ({
        step(a, b) {
          if (i === 0) frames.push([]);
          const out = adder.step(a, b);
          frames.at(-1).push({a: a.slice(), b: b.slice(), out: out.slice()});
          return out;
        },
      }));
    },
    scores() { return {eaten, crashes, soft}; },
  };
`)(assets);
assert.deepEqual(toy.names, ['lean', 'level', 'steady', 'climb', 'turn']);
const taskAxes = [2, 2, 2, 1, 1];
const seconds = 20;
const pairs = 15;
const worlds = [751, 787];
const timedTicks = 1024;

function capture(seed, world) {
  const frames = [];
  toy.begin(seed, world, frames);
  const physicsTicks = Math.round(seconds / toy.dt);
  for (let i = 0; i < physicsTicks; i++) toy.step();
  assert(frames.length > 0 && frames.every(frame => frame.length === taskAxes.length));
  const inputSha256 = sha256(JSON.stringify(frames.map(frame => frame.map(({a, b}) => [a, b]))));
  return {world, frames, physicsTicks, inputSha256, scores: toy.scores()};
}

function pack(inputs, a, b) {
  return inputs.map((slot, i) => [slot, i < 2 ? a[i] : b[i - 2]]);
}

function prepareReplay({frames, ...capture}, modules) {
  assert(frames.length >= timedTicks);
  const full = modules.full.map(({make}) => make());
  const cut = modules.cut.map(({make}) => make());
  const fullShelfError = taskAxes.map(() => 0);
  const cutShelfError = taskAxes.map(() => 0);
  const packed = {full: [], cut: []};
  const checksums = {full: 0, cut: 0};
  let maxFullCutTaskError = 0;
  for (const [tick, frame] of frames.entries()) {
    const fullInputs = frame.map(({a, b}, i) => pack(modules.full[i].inputs, a, b));
    const cutInputs = frame.map(({a, b}, i) => pack(modules.cut[i].inputs, a, b));
    if (tick < timedTicks) {
      packed.full.push(fullInputs);
      packed.cut.push(cutInputs);
    }
    for (const [i, {out}] of frame.entries()) {
      const a = full[i](fullInputs[i]);
      const b = cut[i](cutInputs[i]);
      assert.equal(a.length, 2);
      assert.equal(b.length, taskAxes[i]);
      for (const [axis, expected] of out.entries()) {
        const refError = Math.abs(a[axis] - expected);
        if (!(refError < 1e-12)) {
          throw Error(`Full/shelf mismatch at world ${capture.world}, tick ${tick}, ${toy.names[i]}, axis ${axis}`);
        }
        fullShelfError[i] = Math.max(fullShelfError[i], refError);
        if (axis >= taskAxes[i]) continue;
        const cutError = Math.abs(b[axis] - expected);
        const pairError = Math.abs(a[axis] - b[axis]);
        if (!(cutError < 1e-12 && pairError < 1e-12)) {
          throw Error(`Cut mismatch at world ${capture.world}, tick ${tick}, ${toy.names[i]}, axis ${axis}`);
        }
        cutShelfError[i] = Math.max(cutShelfError[i], cutError);
        maxFullCutTaskError = Math.max(maxFullCutTaskError, pairError);
        if (tick < timedTicks) {
          checksums.full += a[axis];
          checksums.cut += b[axis];
        }
      }
    }
  }
  return {
    frames: frames.slice(0, timedTicks), packed, checksums,
    report: {...capture, boardTicks: frames.length, maxFullCutTaskError, fullShelfError, cutShelfError},
  };
}

function runPacked(steps, packed) {
  let checksum = 0;
  for (const frame of packed) {
    for (let i = 0; i < steps.length; i++) {
      const out = steps[i](frame[i]);
      checksum += out[0];
      if (taskAxes[i] === 2) checksum += out[1];
    }
  }
  return checksum;
}

function runAdapter(adapters, frames) {
  let checksum = 0;
  for (const frame of frames) {
    for (let i = 0; i < adapters.length; i++) {
      const {a, b} = frame[i];
      const out = adapters[i].step(a, b);
      checksum += out[0];
      if (taskAxes[i] === 2) checksum += out[1];
    }
  }
  return checksum;
}

function measure(replays, modules, mode, path) {
  let elapsedNs = 0;
  for (const {frames, packed, checksums} of replays) {
    const steps = modules.map(({make}) => make());
    const adapters = path === 'adapter' ? modules.map(({inputs}, j) => ({
      step(a, b) { return steps[j](pack(inputs, a, b)); },
    })) : null;
    const start = process.hrtime.bigint();
    const observed = path === 'adapter' ? runAdapter(adapters, frames) : runPacked(steps, packed[mode]);
    elapsedNs += Number(process.hrtime.bigint() - start);
    assert.equal(observed, checksums[mode], 'Fresh runner did not reproduce the checked replay');
  }
  return elapsedNs;
}

function quantile(values, q) {
  const sorted = values.slice().sort((a, b) => a - b);
  const i = (sorted.length - 1) * q;
  return sorted[Math.floor(i)] + (i % 1) * (sorted[Math.ceil(i)] - sorted[Math.floor(i)]);
}

const distribution = values => ({q1: quantile(values, 0.25), median: quantile(values, 0.5), q3: quantile(values, 0.75)});
function compare(replays, modules, path) {
  for (const mode of ['full', 'cut']) measure(replays, modules[mode], mode, path);
  const samples = [];
  const boardTicks = timedTicks * replays.length;
  for (let pair = 0; pair < pairs; pair++) {
    const order = pair % 2 ? ['cut', 'full'] : ['full', 'cut'];
    const elapsedNs = Object.fromEntries(order.map(mode => [mode, measure(replays, modules[mode], mode, path)]));
    samples.push({order, elapsedNs});
  }
  const pairedSavings = samples.map(({elapsedNs: {full, cut}}) => 100 * (full - cut) / full);
  return {
    samples,
    fullUsPerBoardTick: distribution(samples.map(({elapsedNs}) => elapsedNs.full / boardTicks / 1000)),
    cutUsPerBoardTick: distribution(samples.map(({elapsedNs}) => elapsedNs.cut / boardTicks / 1000)),
    pairedSavingsPercent: distribution(pairedSavings),
    pairsFaster: pairedSavings.filter(speedup => speedup > 0).length,
  };
}

function boardSchedule(schedules, cutCount) {
  const totals = {};
  const operations = {};
  for (const [mode, n] of [['full', taskAxes.length - cutCount], ['cut', cutCount]]) {
    const schedule = schedules[mode];
    for (const key of ['slotReads', 'delayedReads', 'rollingArraySlots']) {
      totals[key] = (totals[key] ?? 0) + n * schedule[key];
    }
    totals.delayedSources = (totals.delayedSources ?? 0) + n * schedule.delayedSources.length;
    for (const [op, count] of Object.entries(schedule.operations)) {
      operations[op] = (operations[op] ?? 0) + n * count;
    }
  }
  return {...totals, operations, totalOperations: Object.values(operations).reduce((a, b) => a + b, 0)};
}

const [folder, output] = process.argv.slice(2);
assert(folder && output, 'Usage: node fly/compiled_flight_probe.mjs <generated-runners> <new-results.json>');
const schedules = JSON.parse(readFileSync(resolve(folder, 'schedules.json'), 'utf8'));
const runs = [];
for (const [seed, schedule] of Object.entries(schedules)) {
  const load = mode => import(pathToFileURL(resolve(folder, `${seed}-1-${mode}.mjs`)));
  const fullModule = await load('full');
  const cutModule = await load('cut');
  assert.deepEqual(schedule.full.delayedSources, schedule.cut.delayedSources);
  const modules = {
    full: taskAxes.map(() => fullModule),
    cut: taskAxes.map(n => n === 1 ? cutModule : fullModule),
  };
  const replays = worlds.map(world => prepareReplay(capture(seed, world), modules));
  const replay = replays.map(({report}) => report);
  console.log(`Seed ${seed} passed parity for ${replay.map(r => r.boardTicks).join(' + ')} recorded board ticks`);
  const timing = {};
  for (const path of ['packed', 'adapter']) {
    const {samples, ...summary} = timing[path] = compare(replays, modules, path);
    console.log(JSON.stringify({seed, path, ...summary}));
  }
  runs.push({seed, replay, timing, board: {full: boardSchedule(schedule, 0), cut: boardSchedule(schedule, 2)}});
}
const result = {
  host: {cpu: cpus()[0]?.model, platform: platform(), release: release(), node: process.version, v8: process.versions.v8},
  fixtureSha256: Object.fromEntries([...assetNames, 'adder.js', 'index.html'].map(name => [name, sha256(read(name))])),
  seconds, timedTicksPerWorld: timedTicks, pairs, adders: toy.names, taskAxes, schedules, runs,
};
writeFileSync(output, JSON.stringify(result, null, 2) + '\n', {flag: 'wx'});
