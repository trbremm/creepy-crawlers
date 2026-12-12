import { VelocitySockets } from './velocity-motor-sockets.js';
import data from './data.js';
import { makeSockets, sigmoid, step } from './core.js';
import { arena } from './arena.js';

// Pose is the twin's delayed tracking observation; only delivered acceleration
// reaches the recall sockets. Memory writes along the sphere's forward axis.
export class LiveRecall {
  constructor(motor, seed = 11, anticipate = false) {
    this.motor = motor;
    this.anticipate = anticipate;
    this.motorStep = motor.step.bind(motor);
    this.school = data[seed];
    this.sockets = makeSockets(this.school.router);
    this.state = [0, 0];
    this.activity = [0, 0];
    this.outcomes = this.school.records.map(record => record[1]);
    this.acquired = [0, 0];
    this.swapped = false;
  }

  receive(packets, reverse = false) {
    const packet = packets.find(p => p.sensor === 'accelerometer');
    this.packet = packet;
    this.cue = packet ? packet.values.y * 9.80665 * (reverse ? -1 : 1) : null;
    this.activity = this.sockets(this.school.records.map(([key], i) => {
      this.state[i] = step(this.school.temporal, key, this.cue, this.state[i]).state;
      return sigmoid(this.state[i]);
    }));
  }

  step(pose, goal, previous, reverse = false) {
    const c = Math.cos(pose.th), s = Math.sin(pose.th);
    const dx = goal[0] - pose.pos[0], dy = goal[1] - pose.pos[1];
    const target = [dx*c + dy*s, -dx*s + dy*c];
    const outcomes = this.outcomes.map((v,i)=>v+this.acquired[i]);
    if(this.swapped)outcomes.reverse();
    // Scale the longitudinal recall write with remaining beacon distance so a
    // stored displacement does not leave a permanent offset at a checkpoint.
    const reach = Math.min(1, Math.hypot(dx,dy));
    const field = arena(this.activity, outcomes.map(v=>v*reach*(reverse ? -1 : 1)), [true, true], target);
    const [x,y] = field.goal;
    this.motorGoal = [pose.pos[0] + x*c - y*s, pose.pos[1] + x*s + y*c];
    this.write = field.contributions[0] + field.contributions[1];
    // Velocity integration uses the original packet in the physical frame.
    // Reversing the virtual chassis flips thrust and preserves yaw.
    const orient = pair => reverse ? [-pair[1], -pair[0]] : pair;
    const frame = reverse ? {...pose, th:pose.th+Math.PI} : pose;
    if (this.anticipate) {
      if (this.target !== goal) {
        this.target = goal;
        this.velocitySockets = null;
      }
      if (!this.velocitySockets && Math.hypot(dx, dy) <= 0.18) {
        this.velocitySockets = new VelocitySockets(this.motor.centerField, 'sparseDirection', 0.28,
          {slowTime: 0.28, fastTime: 0.28, slowGain: 2, fastGain: 2});
      }
      if (this.velocitySockets) {
        this.velocitySockets.sense(pose, this.packet);
        return orient(this.velocitySockets.step(this.motor, this.motorStep, frame, this.motorGoal, orient(previous)));
      }
    }
    return orient(this.motor.step(frame, this.motorGoal, orient(previous)));
  }
}
