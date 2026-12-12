import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {gzipSync} from 'node:zlib';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import {RollShortfall} from './check-bolt-directional-shortfall.mjs';
import {createReleaseConfirmation} from './check-bolt-release-confirmation.mjs';

const {RollingBall, floors, dt} = twin;
const {SensorRig, ShortRollComparison} = sensors;
const onset = 26;
const release = 68;
const duration = 93;
const commandDelay = 4;
export const freshRollStarts = [
  {seed: 1319, power: 118, heading: -0.76, position: [0.61, 0.94], kick: 0.12},
  {seed: 2267, power: 167, heading: 0.44, position: [0.54, 0.50], kick: -0.21},
  {seed: 4421, power: 193, heading: 1.03, position: [0.63, 0.31], kick: 0.26},
];
const interruption = {free: 0, brief: 3, sustained: duration, recovery: release - onset};
const range = (start, count) => Array.from({length: count}, (_, i) => start + i);
const windows = {
  approach: [...range(onset + 8, 13), ...range(onset + 24, 17)],
  late: range(onset + 24, 17),
  recovery: range(release + 12, 13),
};
const dot = ([x, y], [a, b]) => x * a + y * b;
const summaryOf = numbers => [Math.min(...numbers), Math.max(...numbers)];

export function captureMotionTape({start, floor, variant, peakPitch = 0, timing}) {
  const ball = new RollingBall(floors[floor]);
  ball.pos = start.position.slice();
  ball.th = start.heading;
  const forward = [Math.cos(ball.th), Math.sin(ball.th)];
  const side = [-forward[1], forward[0]];
  const rig = new SensorRig({seed: start.seed, noisy: true, timing});
  const frames = [];
  const issued = [start.power, start.power];
  for (let tick = 0; tick < duration; tick++) {
    const pitch = peakPitch * Math.min(1, Math.max(0, (tick - onset - 4) / 3));
    const packets = rig.capture(ball, {pitch});
    const applied = tick < commandDelay ? [0, 0] : issued;
    frames.push({tick, packets, issued, applied, truth: {
      position: ball.pos, velocity: ball.velocity, pitch,
    }});
    if (tick === onset && interruption[variant]) {
      ball.velocity = ball.velocity.map((value, i) => value + start.kick * side[i]);
    }
    const before = ball.pos;
    ball.step(...applied);
    assert.ok(!ball.hitWall, 'arena wall cannot supply incidental opposition');
    if (tick >= onset && tick < onset + interruption[variant]) {
      const advance = dot(ball.pos.map((value, i) => value - before[i]), forward);
      const speed = dot(ball.velocity, forward);
      ball.pos = ball.pos.map((value, i) => value - advance * forward[i]);
      ball.velocity = ball.velocity.map((value, i) => value - speed * forward[i]);
    }
  }
  return frames;
}

function replay(frames) {
  const comparison = new ShortRollComparison();
  const baseline = new RollShortfall({dt, aim: [1, 0], samples: 3});
  const confirm = createReleaseConfirmation();
  return frames.map(({tick, packets}) => {
    const {aligned} = comparison.accept(packets);
    const alignedTick = aligned?.tick ?? null;
    const command = aligned ? frames[alignedTick].issued : [0, 0];
    const inertialMm = aligned?.inertial.map(value => Math.round(value * 1000));
    const exact = baseline.update({sampleTick: alignedTick, positionMm: inertialMm, command});
    const accelerometer = packets.find(packet => packet.sensor === 'accelerometer');
    assert.ok(!aligned || alignedTick <= tick);
    const {cue, meanAcceleration} = confirm({tick, alignedTick, accelerometer}, exact, command);
    assert.equal(cue.fresh, exact.fresh);
    return {tick, alignedTick, inertialMm, exact, cue, meanAcceleration};
  });
}

function measure(variant, trace, key) {
  const high = trace.map(row => row[key].evidence >= 0.5);
  const fraction = window => window.filter(tick => high[tick]).length / window.length;
  const first = high.slice(onset).indexOf(true);
  const latencyMs = first < 0 ? null : Math.round(first * dt * 1000);
  const approach = fraction(windows.approach);
  const late = fraction(windows.late);
  const recovery = fraction(windows.recovery);
  return {latencyMs, approach, late, recovery, passed: {
    free: approach <= 0.1,
    brief: approach <= 0.1,
    sustained: latencyMs !== null && latencyMs <= 240 && late >= 0.8,
    recovery: recovery <= 0.1,
  }[variant]};
}

function fixture(start, floor) {
  const worlds = {};
  for (const regime of ['level', 'pitched']) {
    const runs = {};
    for (const variant of Object.keys(interruption)) {
      const frames = captureMotionTape({start, floor, variant, peakPitch: regime === 'pitched' ? 0.035 : 0});
      const trace = replay(frames);
      if (variant !== 'free') assert.deepEqual(frames.slice(0, onset + 1), runs.free.frames.slice(0, onset + 1));
      if (regime === 'pitched') {
        // Only the simulated mounting pitch can change the input tape.
        const motion = tape => tape.map(({truth: {position, velocity}, applied}) => ({position, velocity, applied}));
        assert.deepEqual(motion(frames), motion(worlds.level[variant].frames));
      }
      runs[variant] = {frames, trace,
        exact: measure(variant, trace, 'exact'), cue: measure(variant, trace, 'cue')};
    }
    worlds[regime] = runs;
  }
  return {start, floor, worlds};
}

function report(fixtures) {
  return Object.fromEntries(['level', 'pitched'].map(regime => [regime,
    Object.fromEntries(['exact', 'cue'].map(key => {
      const trials = fixtures.map(({worlds}) => worlds[regime]);
      const accepted = variant => trials.filter(run => run[variant][key].passed).length;
      return [key, {
        free: accepted('free'),
        brief: accepted('brief'),
        sustained: accepted('sustained'),
        recovery: accepted('recovery'),
        joint: trials.filter(run => Object.values(run).every(variant => variant[key].passed)).length,
      }];
    })),
  ]));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const fixtures = Object.keys(floors).flatMap(floor => freshRollStarts.map(start => fixture(start, floor)));
  const agesMs = fixtures.flatMap(({worlds}) => Object.values(worlds)
    .flatMap(runs => Object.values(runs).flatMap(({trace}) => trace
      .filter(row => row.cue.fresh).map(row => Math.round((row.tick - row.alignedTick) * dt * 1000)))));
  const summary = report(fixtures);
  const result = {dt, onset, release, windows, alignedAgeMs: summaryOf(agesMs), summary, fixtures};
  if (process.argv[2]) writeFileSync(process.argv[2], gzipSync(JSON.stringify(result)), {flag: 'wx'});
  console.log(JSON.stringify({alignedAgeMs: result.alignedAgeMs, summary}, null, 2));
}
