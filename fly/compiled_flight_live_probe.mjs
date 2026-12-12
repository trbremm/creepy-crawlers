import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import shelf from '../docs/fly/adder.js';

const docs = new URL('../docs/fly/', import.meta.url);
const read = name => readFileSync(new URL(name, docs), 'utf8');
const assets = {};
for (const name of ['fly_parts.js', 'fly_norm.js', 'fly_calib.js', 'fly_field.js']) {
  new Function('window', read(name))(assets);
}
const html = read('index.html');
const start = html.indexOf('<script>', html.indexOf('src="fly_field.js"')) + '<script>'.length;
const end = html.indexOf('// ---------------------------------------------------------------- drawing', start);
assert(end > start);
const toy = new Function('window', read('adder.js') + html.slice(start, end) + `
  return {
    dt: DT, step: tick,
    begin(seed, world, adapters) {
      rngS = world;
      for (let i = 0; i < 3; i++) rnd();
      opt.seed = String(seed);
      reset();
      if (adapters) brain.A = adapters;
    },
    state() { return [...fly.p, ...fly.v, ...fly.w, ...fly.R.flat(), ...fruit]; },
    scores() { return {eaten, crashes, soft}; },
  };`)(assets);

function adapter({make, inputs}) {
  const step = make();
  return {step(a, b) { return step(inputs.map((slot, i) => [slot, i < 2 ? a[i] : b[i - 2]])); }};
}
const maxDiff = (a, b) => Math.max(...a.map((value, i) => Math.abs(value - b[i])));
const folder = resolve(process.argv[2]);
const refs = [], runs = [];
for (const [seed, byDensity] of Object.entries(assets.FLY_FIELD.seeds)) {
  for (const [density, data] of Object.entries(byDensity)) {
    const get = mode => import(pathToFileURL(resolve(folder, `${seed}-${density}-${mode}.mjs`)));
    const [full, cut] = await Promise.all([get('full'), get('cut')]);
    const compiled = adapter(full), trimmed = adapter(cut);
    const original = new shelf.Adder(data, assets.FLY_PARTS.consts.ALPHA);
    let js = 0, python = 0, cutX = 0;
    for (const [i, [a, b]] of data.check.ins.entries()) {
      const observed = compiled.step(a, b);
      js = Math.max(js, maxDiff(observed, original.step(a, b)));
      python = Math.max(python, maxDiff(observed, data.check.outs[i]));
      cutX = Math.max(cutX, Math.abs(observed[0] - trimmed.step(a, b)[0]));
    }
    refs.push({seed, density, ticks: data.check.ins.length, js, python, cutX});
    assert(js < 1e-12 && python < 1e-4 && cutX < 1e-12);
    if (density !== '1') continue;
    const seconds = Number(process.argv[4] ?? 4);
    for (const world of [751, 787]) {
      toy.begin(seed, world);
      const steps = Math.round(seconds / toy.dt);
      const baseline = [];
      for (let t = 0; t < steps; t++) {
        toy.step();
        baseline.push(toy.state());
      }
      const scores = toy.scores();
      for (const mode of ['full', 'cut']) {
        toy.begin(seed, world, Array.from({length: 5}, (_, i) => adapter(mode === 'cut' && i >= 3 ? cut : full)));
        let error = 0;
        for (const state of baseline) {
          toy.step();
          error = Math.max(error, maxDiff(state, toy.state()));
        }
        runs.push({seed, world, seconds, mode, ticks: steps, error, scores, observed: toy.scores()});
        console.log(JSON.stringify(runs.at(-1)));
      }
    }
  }
}
writeFileSync(process.argv[3], JSON.stringify({refs, runs}, null, 2) + '\n', {flag: 'wx'});
