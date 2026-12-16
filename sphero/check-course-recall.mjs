import assert from 'node:assert/strict';
import test from 'node:test';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import { centerMotor } from '../docs/bolt/recall/center-motor.js';
import { Runner } from '../docs/bolt/recall/course.js';
import experience from '../docs/bolt/recall/experience-school.js';

const ports = {
  ...twin, ...sensors, ...motors, anticipate: true,
  weights: centerMotor(models.find(model => model.recurrent && model.relief && model.seed === 11)),
};
const bank = experience.memories.ahead;
const front = [1.15, 1.10], rear = [.35, 1.42];

test('automatic recall follows the matching manual control on a live approach', () => {
  for (const [goal, side] of [[front, 'ahead'], [rear, 'behind']]) {
    const automatic = new Runner(ports, true);
    const control = new Runner(ports, true);
    automatic.frontHistory = bank;
    control.acquired = side === 'ahead' ? bank : [0, 0];
    const course = [goal];
    for (let tick = 0; tick < 350 && automatic.index === 0; tick++) {
      automatic.step(course);
      control.step(course);
      assert.equal(automatic.approachSide, side);
      assert.deepEqual(automatic.command, control.command);
      assert.deepEqual(automatic.ball.pos, control.ball.pos);
      assert.equal(automatic.index, control.index);
    }
    assert.ok(automatic.time > 0);
  }
});

test('turning keeps the original address until the next target', () => {
  const pilot = new Runner(ports, true);
  pilot.frontHistory = bank;
  pilot.step([rear]);
  assert.equal(pilot.approachSide, 'behind');
  for (const pose of pilot.observations) pose.th = Math.PI / 2;
  pilot.step([rear]);
  assert.deepEqual(pilot.recall.acquired, [0, 0]);
  pilot.step([rear.slice()]);
  assert.equal(pilot.approachSide, 'ahead');
  assert.deepEqual(pilot.recall.acquired, bank);
});
