import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {gunzipSync, gzipSync} from 'node:zlib';
import {RollShortfall} from './check-bolt-directional-shortfall.mjs';

const gravity = 9.80665;
const minAcceleration = 0.10;

function meanForwardAcceleration(packets, sampleTick, command) {
  const first = packets.get(sampleTick - 2);
  const middle = packets.get(sampleTick - 1);
  const last = packets.get(sampleTick);
  if (!first || !middle || !last) return null;
  const direction = Math.sign(command[0] + command[1]);
  return direction * gravity * (first.y + middle.y + last.y) / 3;
}

export function createReleaseConfirmation() {
  const packets = new Map();
  let evidence = 0;
  return (frame, base, command) => {
    const {accelerometer, alignedTick, tick} = frame;
    if (accelerometer && accelerometer.tick <= tick) {
      packets.set(accelerometer.tick, accelerometer.values);
    }
    if (!base.fresh) return {cue: {evidence, fresh: false}, meanAcceleration: null};

    const meanAcceleration = meanForwardAcceleration(packets, alignedTick, command);
    evidence = meanAcceleration !== null && meanAcceleration >= minAcceleration ? 0 : base.evidence;
    for (const acquiredTick of packets.keys()) {
      if (acquiredTick <= alignedTick - 2) packets.delete(acquiredTick);
    }
    return {cue: {evidence, fresh: true}, meanAcceleration};
  };
}

function checkDirectionAndFreshness() {
  const command = [150, 150];
  const base = {evidence: 1, fresh: true};
  const run = (side, forward, drive = command) => {
    const update = createReleaseConfirmation();
    for (let tick = 0; tick < 3; tick++) {
      const accelerometer = {tick, values: {x: side, y: forward}};
      const row = update({tick, accelerometer, alignedTick: tick}, base, drive);
      assert.equal(row.cue.fresh, true);
      if (tick < 2) assert.equal(row.cue.evidence, 1);
      else {
        const held = update({tick: 3, alignedTick: 2}, {...base, fresh: false}, drive);
        assert.deepEqual(held.cue, {evidence: row.cue.evidence, fresh: false});
        return row;
      }
    }
  };
  const mirror = lateral => -lateral;
  const straight = run(0.5, 0.02);
  const once = run(mirror(0.5), 0.02);
  const twice = run(mirror(mirror(0.5)), 0.02);
  assert.deepEqual(once, straight);
  assert.deepEqual(twice, straight);
  assert.equal(straight.cue.evidence, 0);
  assert.equal(run(0.5, -0.02).cue.evidence, 1);
  assert.deepEqual(run(0.5, -0.02, [-150, -150]), straight);
}

function replay(run, dt) {
  const detector = new RollShortfall({dt, aim: [1, 0], samples: 3});
  const update = createReleaseConfirmation();
  const issued = [];
  return run.frames.map(frame => {
    issued.push(frame.issued);
    const command = issued[frame.alignedTick];
    const baseline = detector.update({
      sampleTick: frame.alignedTick, positionMm: frame.inertialMm, command,
    });
    const {cue, meanAcceleration} = update(frame, baseline, command);
    assert.equal(cue.fresh, baseline.fresh);
    return {baseline, cue, meanAcceleration};
  });
}

function metrics(trace, field, windows, onset, dt) {
  const high = trace.map(row => row[field].evidence >= 0.5);
  const first = high.slice(onset).indexOf(true);
  const fraction = ticks => ticks.filter(tick => high[tick]).length / ticks.length;
  return {
    onsetMs: first < 0 ? null : Math.round(first * dt * 1000),
    approach: fraction([...windows.early, ...windows.late]),
    late: fraction(windows.late),
    recovery: fraction(windows.recovery),
  };
}

function count(runs, variant, field, accepts, floor) {
  return runs.filter(run => run.variant === variant && (!floor || run.floor === floor))
    .filter(run => accepts(run[field])).length;
}

function main(output) {
  checkDirectionAndFreshness();
  const archive = new URL('../volumes/results/bolt-effort-velocity-2026-12-12.json.gz', import.meta.url);
  const source = JSON.parse(gunzipSync(readFileSync(archive)));
  const previous = JSON.parse(gunzipSync(readFileSync(new URL(
    './results/bolt-directional-shortfall-2026-12-12.json.gz', import.meta.url))));
  const {dt, windows, onset} = source;
  const runs = source.runs.map((run, index) => {
    const {floor, seed, variant} = run;
    const trace = replay(run, dt);
    const same = previous.runs[index];
    assert.deepEqual([floor, seed, variant], [same.floor, same.seed, same.variant]);
    assert.deepEqual(trace.map(row => row.baseline), same.path.inertialPersistent);
    return {floor, seed, variant, trace,
      baseline: metrics(trace, 'baseline', windows, onset, dt),
      cue: metrics(trace, 'cue', windows, onset, dt)};
  });

  for (const field of ['baseline', 'cue']) {
    console.log(field, {
      sustained: count(runs, 'sustained', field,
        ({onsetMs, late}) => onsetMs !== null && onsetMs <= 240 && late >= 0.8),
      free: count(runs, 'free', field, ({approach}) => approach <= 0.1),
      brief: count(runs, 'brief', field, ({approach}) => approach <= 0.1),
      slickRecovery: count(runs, 'recovery', field, ({recovery}) => recovery <= 0.1, 'slick'),
      nominalRecovery: count(runs, 'recovery', field, ({recovery}) => recovery <= 0.1, 'nominal'),
    });
  }
  if (output) writeFileSync(output, gzipSync(JSON.stringify({dt, windows, onset, runs})), {flag: 'wx'});
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv[2]);
}
