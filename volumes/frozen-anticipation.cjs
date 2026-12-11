'use strict';

const { readFileSync, writeFileSync } = require('node:fs');
const { join } = require('node:path');
const { NAngle, turn } = require('../docs/catalog/twist.js');
const { Adder } = require('../docs/fly/adder.js');

const fly = name => readFileSync(join(__dirname, '../docs/fly', name), 'utf8');
const readExport = (name, binding) => JSON.parse(fly(name).replace(binding, '').replace(/;\s*$/, ''));
const adders = readExport('fly_field.js', /^window\.FLY_FIELD=/).seeds;
const alpha = readExport('fly_parts.js', /^window\.FLY_PARTS=/).consts.ALPHA;
const angleParts = ['nangle_s1', 'nangle_s2', 'nangle_s4'];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const delta = sample => sample.v.map(x => x * sample.horizon);
const expected = sample => add(sample.p, delta(sample));
const initialSeed = 61841;

function scenarios() {
  let state = initialSeed;
  const draw = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
  return Array.from({ length: 32 }, () => {
    const p = [draw() * 0.62 - 0.31, draw() * 0.62 - 0.31];
    const angle = draw() * 2 * Math.PI;
    const magnitude = 0.22 + draw() * 0.23;
    const v = [Math.cos(angle) * magnitude, Math.sin(angle) * magnitude];
    return [
      { p, v, horizon: 0.2 + draw() * 0.65 },
      { p: [p[0] + 0.1 * v[0], p[1] + 0.1 * v[1]], v: v.map(x => -x), horizon: 0.2 + draw() * 0.65 },
    ];
  });
}

function run(samples, angleName, adderSeed) {
  const { angle, makeAdder } = instruments(angleName, adderSeed);
  const composed = makeAdder();
  const exactProduct = makeAdder();
  const trace = [];
  let previous = samples[0];
  let twoBack = previous;
  for (let tick = 0; tick < 64; tick++) {
    const current = samples[Number(tick >= 32)];
    const direction = angle.step(current.horizon);
    const product = previous.v.map(x => turn([x, 0], direction)[0]);
    const currentTarget = expected(current);
    const values = {
      stale: current.p, exactTwoTick: expected(twoBack),
      exactAdder: add(previous.p, product),
      exactProduct: exactProduct.step(previous.p, delta(previous)),
      composed: composed.step(previous.p, product),
    };
    const errors = Object.fromEntries(Object.entries(values).map(([name, v]) => [
      name, Math.hypot(v[0] - currentTarget[0], v[1] - currentTarget[1])
    ]));
    trace.push(errors);
    twoBack = previous;
    previous = current;
  }
  return trace;
}

function instruments(angleName, adderSeed) {
  return { angle: new NAngle(angleName), makeAdder: () => new Adder(adders[adderSeed][1], alpha), turn };
}

function bench() {
  return scenarios().flatMap((inputs, caseIndex) => angleParts.flatMap(angle =>
    [1, 2, 3].map(adder => ({ caseIndex, inputs, angle, adder, trace: run(inputs, angle, adder) }))));
}

function summarize(rows) {
  const windows = { held: [24, 32], switchEarly: [32, 36], switchLater: [36, 44], settled: [56, 64] };
  const modes = Object.keys(rows[0].trace[0]);
  return Object.fromEntries(Object.entries(windows).map(([window, [first, last]]) => {
    const ticks = rows.flatMap(row => row.trace.slice(first, last));
    return [window, Object.fromEntries(modes.map(name => [
      name, Math.sqrt(ticks.reduce((sum, tick) => sum + tick[name] ** 2, 0) / ticks.length),
    ]))];
  }));
}

if (require.main === module) {
  const rows = bench();
  console.table(summarize(rows));
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify({ initialSeed, rows }) + '\n', { flag: 'wx' });
}

module.exports = { bench, summarize, initialSeed, scenarios, angleParts, instruments };
