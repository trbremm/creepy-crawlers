'use strict';

const { writeFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { Twin, TrialController, LagPredictor, reach, dt } = require('../docs/bolt/twin.js');
const { MotorVolume, localFields } = require('../docs/bolt/motor-volume.js');

function scenarios(count, split) {
  const relief = split === 'relief';
  const fresh = split === 'fresh' || relief;
  const heldOut = split === 'held-out' || fresh;
  const phase = relief ? 1.41 : fresh ? 1.07 : heldOut ? 0.71 : split === 'correction' ? 0.49 : 0.22;
  return Array.from({ length: count }, (_, i) => {
    const angle = (i * 2.39996323 + phase) % (2 * Math.PI);
    const range = (i % 7 === 0 ? 0.03 : 0.27 + (i % 5) * 0.105) + (fresh ? 0.034 : heldOut ? 0.021 : 0);
    const point = [1 + Math.cos(angle) * range, Math.max(0.13, Math.min(1.38, 0.9 + Math.sin(angle) * range))];
    return {
      goal: point,
      switchedGoal: i % 4 === 3 ? [2 - point[0], Math.max(0.16, 1.49 - point[1])] : null,
      switchAt: (heldOut ? 1.24 : 0.78) + (i % 3) * 0.2,
      floor: i % 3 === 1 ? 'slick' : 'nominal',
      delay: (relief ? [[120, 100], [100, 180], [80, 140]] : fresh ? [[100, 40], [140, 180], [40, 120]]
        : heldOut ? [[60, 140], [180, 100], [100, 160]]
          : [[40, 40], [80, 80], [160, 160], [120, 60]])[i % (heldOut ? 3 : 4)],
    };
  });
}

function options(scene) {
  const [observationDelayMs, commandDelayMs] = scene.delay;
  return { floor: scene.floor, observationDelayMs, commandDelayMs };
}

function teach(scene) {
  const m = new Twin({ ...options(scene), predict: true, trialShelfCount: 1, energyWeight: 0.5 });
  const frames = [];
  let goal;
  while (m.status === 'running') {
    goal = scene.switchedGoal && m.time >= scene.switchAt ? scene.switchedGoal : scene.goal;
    const previous = m.command;
    m.step(goal);
    frames.push([...localFields(m.lastObservation, goal, previous, scene.delay), ...m.command.map(v => v / 255)]);
  }
  if (m.status === 'reached') {
    // Include a quiet interval after relief so the learner sees that state.
    const rest = { pos: m.ball.pos, th: m.ball.th, velocity: [0, 0], yawRate: 0 };
    const quiet = [...localFields(rest, goal, [0, 0], scene.delay), 0, 0];
    for (let tick = 0; tick < 30; tick++) frames.push(quiet);
  }
  return { scene, status: m.status, frames };
}

function collect(count = 72) {
  return scenarios(count, 'train').map(teach);
}

function collectCorrections(models, count = 12) {
  const episodes = [];
  for (const model of models) {
    for (const scene of scenarios(count, 'correction')) {
      const student = new MotorVolume(model, { delay: scene.delay });
      const horizon = scene.delay.reduce((sum, delay) => sum + Math.round(delay / (1000 * dt)), 0);
      const predictor = new LagPredictor(horizon);
      const teacher = new TrialController(1, 0.5);
      const frames = [];
      const motorController = (observation, goal, previous) => {
        const estimate = predictor.forecast(observation);
        const distance = Math.hypot(goal[0] - estimate.pos[0], goal[1] - estimate.pos[1]);
        const target = distance <= reach && estimate.speed < 0.03 ? [0, 0] : teacher.step(estimate, goal);
        const issued = student.step(observation, goal, previous);
        frames.push([...localFields(observation, goal, previous, scene.delay), ...target.map(v => v / 255)]);
        predictor.record(issued);
        return issued;
      };
      const run = new Twin({ ...options(scene), motorController });
      while (run.status === 'running') {
        const changing = scene.switchedGoal && run.time >= scene.switchAt;
        run.step(changing ? scene.switchedGoal : scene.goal);
      }
      episodes.push({ scene, seed: model.seed, recurrent: model.recurrent, status: run.status, frames });
    }
  }
  return episodes;
}

if (require.main === module) {
  if (!process.argv[2]) throw new Error('Provide a fresh output JSON path.');
  const data = collect(Number(process.argv[3] ?? 72));
  if (process.argv[4]) data.push(...collectCorrections(require(resolve(process.argv[4]))));
  writeFileSync(process.argv[2], JSON.stringify(data) + '\n', { flag: 'wx' });
  console.log(data.length + ' teacher trajectories');
}

module.exports = { collect, collectCorrections, scenarios, options };
