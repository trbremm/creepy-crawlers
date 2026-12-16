'use strict';

const { writeFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { Twin, reach } = require('../docs/bolt/twin.js');
const { MotorVolume } = require('../docs/bolt/motor-volume.js');
const { options, scenarios } = require('./school-motor-data.cjs');

function run(scene, model, density) {
  const motor = model && new MotorVolume(model, { delay: scene.delay, density, jitter: density === 1 ? 0 : 0.05 });
  const controller = motor
    ? { motorController: motor.step.bind(motor) }
    : { predict: true, trialShelfCount: 1, energyWeight: 0.5 };
  const m = new Twin({ ...options(scene), ...controller });
  const path = [];
  let finalGoal = scene.goal;
  let nearSlowTicks = 0;
  let longestQuiet = 0;
  while (m.status === 'running') {
    const pending = scene.switchedGoal && m.time < scene.switchAt;
    finalGoal = scene.switchedGoal && !pending ? scene.switchedGoal : scene.goal;
    m.step(finalGoal);
    if (pending && m.status === 'reached') m.status = 'running';
    const { pos, speed, yawRate } = m.ball;
    const error = Math.hypot(pos[0] - finalGoal[0], pos[1] - finalGoal[1]);
    nearSlowTicks = !pending && error <= reach && speed <= 0.025 && Math.abs(yawRate) < 0.12 ? nearSlowTicks + 1 : 0;
    longestQuiet = Math.max(longestQuiet, nearSlowTicks);
    path.push([m.time, ...pos, error, speed, yawRate, ...m.command]);
  }
  return {
    seed: model?.seed ?? null, recurrent: model?.recurrent ?? null, relief: !!model?.relief, density, scene,
    status: m.status, time: m.time, quietInsideSeconds: longestQuiet * 0.02,
    finalError: path.at(-1)[3], effort: m.ball.effort, driveWork: m.ball.driveWork, path,
  };
}

function evaluate(models, count = 18, split = 'held-out', densities = [0.5, 1, 2]) {
  const rows = [];
  for (const scene of scenarios(count, split)) {
    rows.push(run(scene, null, 1));
    for (const model of models) {
      for (const density of densities) rows.push(run(scene, model, density));
    }
  }
  return rows;
}

function summarize(rows) {
  const groups = new Map();
  for (const row of rows) {
    const key = [row.recurrent, row.seed, row.density, row.scene.floor, row.relief ? 'relief' : 'plain'].join('/');
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row);
  }
  return Array.from(groups, ([key, group]) => ({
    key, n: group.length, reached: group.filter(r => r.status === 'reached').length,
    quiet: group.filter(r => r.quietInsideSeconds >= 0.3 || r.status === 'reached').length,
    wall: group.filter(r => r.status === 'wall').length,
    meanError: Number((group.reduce((sum, r) => sum + r.finalError, 0) / group.length).toFixed(3)),
  }));
}

if (require.main === module) {
  if (!process.argv[2] || !process.argv[3]) throw new Error('Provide the weight module and a fresh results path.');
  const weights = require(resolve(process.argv[2]));
  const paired = process.argv[5] ? require(resolve(process.argv[5])) : null;
  const rows = paired
    ? evaluate([...paired, ...weights], 18, process.argv[4] ?? 'held-out', [1])
    : evaluate(weights, 18, process.argv[4] ?? 'held-out');
  console.table(summarize(rows));
  writeFileSync(process.argv[3], JSON.stringify(rows) + '\n', { flag: 'wx' });
}

module.exports = { evaluate, summarize };
