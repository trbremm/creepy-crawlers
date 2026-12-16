import assert from 'node:assert/strict';
import {musclePairFeedback} from '../../../docs/tentacle/spatial.mjs';

for (const sign of [-1, 1]) {
  const data = {ctrl:sign > 0 ? [0.8, 0.2] : [0.2, 0.8],
    actuator_force:sign > 0 ? [6, 2] : [2, 6], qfrc_constraint:[-3 * sign],
    qfrc_applied:[-2 * sign], qpos:[.3 * sign], qvel:[.4 * sign]};
  const result = musclePairFeedback(data, 0, 0, 0, 1);
  assert.equal(result.signedLoad, -5 * sign);
  assert.equal(result.opposition, 5);
  assert.equal(result.actuatorTorque, 4 * sign);
  data.actuator_force = [2, 2];
  assert.equal(musclePairFeedback(data, 0, 0, 0, 1).opposition, null);
}
console.log('opposed loads, mirrored torques and zero torque passed');
