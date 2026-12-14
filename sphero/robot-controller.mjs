/** Existing direct BOLT worker interface. Select an artifact explicitly. */
import {loadRobot} from '../volumes/robot.mjs';

export function createController() {
  const file = process.env.BOLT_ROBOT_ARTIFACT;
  if (!file) throw new Error('Missing BOLT_ROBOT_ARTIFACT');
  return loadRobot(file, 'bolt_direct');
}
