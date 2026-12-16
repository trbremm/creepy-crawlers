import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import { centerMotor } from '../docs/bolt/recall/center-motor.js';
import { Runner } from '../docs/bolt/recall/course.js';
import { arenaDriveBudget } from '../docs/bolt/recall/energy-pace.js';
import experience from '../docs/bolt/recall/experience-school.js';

const ports = {
  anticipate: true, ...twin, ...sensors, ...motors,
  weights: centerMotor(models.find(model => model.recurrent && model.relief && model.seed === 11)),
};
export const development = [
  { course: [[0.51, 0.91]], seed: 11 },
  { course: [[0.76, 0.64]], seed: 11 },
  { course: [[0.55, 1.36]], seed: 11 },
  { course: [[0.93, 0.84], [1.23, 0.69]], seed: 11 },
  { course: [[0.58, 0.81], [0.80, 0.62], [1.04, 0.50]], seed: 11 },
  { course: [[0.29, 0.87], [0.90, 0.82]], seed: 11 },
  { course: [[0.56, 0.89], [0.34, 0.71]], seed: 29, body: [0.80, 1] },
  { course: [[0.63, 0.92], [0.75, 0.69]], seed: 29, body: [1, 0.80] },
];

export const heldOut = [
  { course: [[0.43, 0.93]], seed: 71 },
  { course: [[0.81, 0.71]], seed: 93 },
  { course: [[0.45, 1.35]], seed: 127 },
  { course: [[0.64, 0.86], [0.96, 0.67]], seed: 71 },
  { course: [[0.52, 0.80], [0.83, 0.59], [1.08, 0.54]], seed: 93 },
  { course: [[0.34, 0.93], [0.79, 0.80]], seed: 127 },
  { course: [[0.55, 0.88], [0.70, 0.67]], seed: 71, body: [0.65, 1] },
  { course: [[0.66, 0.93], [0.73, 0.68]], seed: 93, body: [1, 0.65] },
  { course: [[1.23, 0.91]], seed: 127 },
];

export function run({ course, seed, body, speed = 0, stones = [], rememberContact = true, reflex = true, terrain = null, balance = true, observe = null, selfMemory = null }, learned, pace = null, budget = arenaDriveBudget, axis = null) {
  class Rig extends sensors.SensorRig {
    constructor(options) { super({ ...options, seed }); }
  }
  const runner = new Runner({ ...ports, SensorRig: Rig }, learned);
  runner.driveBudget = budget;
  runner.pace = pace;
  runner.axis = axis;
  runner.stones = stones;
  runner.terrain = learned && rememberContact ? terrain : null;
  runner.rememberContact = rememberContact;
  runner.reflex = reflex;
  runner.balance = balance;
  runner.selfMemory = learned ? selfMemory : null;
  if (speed) {
    runner.ball.velocity = [0,-speed];
    runner.ball.rim = [0,-speed];
    for (const pose of runner.observations) pose.velocity = [0,-speed];
  }
  let yaw = 0, maxStep=0, stalledTicks=0;
  const {ball,rig,recall,queue}=runner;
  runner.bodyResponse = body ?? [1, 1];
  if (learned) {
    runner.frontHistory = experience.memories.ahead;
    runner.calibrate = true;
  }
  for (let tick = 0; tick < 1100 && !runner.finished(course.length); tick++) {
    observe?.(runner,tick);
    const previous=runner.ball.pos;
    runner.step(course);
    if(ball!==runner.ball || rig!==runner.rig || recall!==runner.recall || queue!==runner.queue)
      throw new Error('Pilot state replaced during a run');
    maxStep=Math.max(maxStep,Math.hypot(...ball.pos.map((v,i)=>v-previous[i])));
    if(runner.contact)stalledTicks++;
    yaw += Math.abs(runner.ball.yawRate) * twin.dt;
  }
  return {
    retries:runner.retries, maxStep, stalledTicks, predicted: Boolean(runner.predicted), contacts: runner.contacts, yaw, targets: runner.index, total: course.length, seconds: runner.time,
    hits: runner.hits, drive: runner.energy.driveJoules,
    supply: runner.energy.supplyJoules, reserve: runner.reserve, exhausted: runner.outOfEnergy,
  };
}
