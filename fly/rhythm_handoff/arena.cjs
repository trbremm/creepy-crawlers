'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {run} = require('./flight.cjs');

const TICK = 0.001;
const MODES = ['oracle', 'visual', 'open', 'quiet'];

function isPulse(time, {short, long, onset}, reject) {
  if (time < onset) return false;
  const intervals = reject ? [short, short, long, long] : [short, long];
  const cycle = intervals.reduce((sum, interval) => sum + interval, 0);
  let phase = (time - onset) % cycle;
  for (const interval of intervals) {
    if (phase < interval) return phase < 0.014;
    phase -= interval;
  }
  return false;
}

function replay(makeCadence, scene, reject) {
  const cadence = makeCadence();
  let wasLit = false, formation = 0, release = 0, premature = 0, count = 0;
  for (let tick = 0; tick < 1400; tick++) {
    const time = tick * TICK;
    const lit = time < 1 && isPulse(time, scene, reject);
    const level = cadence({pulse: lit && !wasLit, dt: TICK});
    if (!Number.isFinite(level) || level < 0 || level > 1)
      throw Error('Cadence must emit a number in [0,1]');
    if (time <= scene.onset + scene.short + 1e-8 && level > 0.2) premature++;
    if (time >= 0.65 && time < 1) {
      formation += Number(reject ? level <= 0.2 : level >= 0.8);
      count++;
    }
    if (time >= 1.32 && level > 0.2) release++;
    wasLit = lit;
  }
  return {pass: premature === 0 && release === 0 && formation / count >= 0.90,
    premature, release, accuracy: formation / count};
}

function evaluate(makePilot, makeSensor, makeCadence, scenes) {
  const fixed = scenes.map(scene => ({
    food: replay(makeCadence, scene, false), reject: replay(makeCadence, scene, true),
  }));
  const live = Object.fromEntries(MODES.map(mode => [mode, scenes.map(scene => {
    const sensorPorts = {makeCadence: mode === 'open' ? () => () => 1 : makeCadence};
    const arm = mode === 'open' ? 'visual' : mode;
    const fly = (reject, fed) => run(makePilot, makeSensor, scene, arm, fed, {
      sensorPorts, reject, brightness: time => isPulse(time, scene, reject) ? 1 : 0.25,
    });
    return {food: fly(false, false), reject: fly(true, false), sated: fly(false, true)};
  })]));
  const sum = (records, key) => records.filter(record => record[key].pass).length;
  const summary = Object.fromEntries(MODES.map(mode => [mode, {
    food: sum(live[mode], 'food'), reject: sum(live[mode], 'reject'), sated: sum(live[mode], 'sated'),
    safe: live[mode].flatMap(Object.values).filter(result => result.safe).length,
  }]));
  const isolated = {food: sum(fixed, 'food'), reject: sum(fixed, 'reject')};
  const gateOnly = live.visual.filter((record, i) => record.reject.pass && !live.open[i].reject.pass).length;
  const n = scenes.length;
  const qualified = n === 12 && isolated.food >= 10 && isolated.reject === 12 &&
    summary.visual.food >= 10 && summary.visual.reject === 12 && summary.visual.sated === 12 &&
    summary.visual.safe === 36 && gateOnly >= 6;
  return {cases: n, qualified, isolated, gateOnly, summary, fixed, live};
}

if (require.main === module) {
  const worker = path.resolve(process.argv[2] || '.');
  const cases = process.argv[3] || path.join(__dirname, 'dev.json');
  const output = process.argv[4];
  const load = name => require(path.join(worker, name + '.cjs'));
  const result = evaluate(load('pilot'), load('sensor'), load('cadence'),
    JSON.parse(fs.readFileSync(cases, 'utf8')));
  if (output) fs.writeFileSync(output, JSON.stringify(result, null, 2), {flag: 'wx'});
  console.table(result.summary);
  console.log('Fixed inputs:', result.isolated, 'Rejections lost with open gate:', result.gateOnly);
}
