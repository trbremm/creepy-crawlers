import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { gunzipSync, gzipSync } from 'node:zlib';
import sensors from '../docs/bolt/sensors.js';
import { RollShortfall } from './check-bolt-directional-shortfall.mjs';
import { createReleaseConfirmation } from './check-bolt-release-confirmation.mjs';
import { captureMotionTape } from './check-bolt-fresh-motion-cues.mjs';

const fixtureSource = new URL('./results/bolt-fresh-motion-cues-2026-12-12.json.gz', import.meta.url);
const { dt, onset, windows } = JSON.parse(gunzipSync(readFileSync(fixtureSource)));
const gravity = 9.80665;
const ageLimitMs = 100;
const assumedAccelDelayTicks = 3;
const variants = ['free', 'brief', 'sustained', 'recovery'];
const roundMs = ticks => Math.round(ticks * dt * 1000);

const starts = [
  {seed: 5051, power: 137, heading: -.48, position: [.53, .72], kick: .16, gap: 31, pitch: .035},
  {seed: 6733, power: 151, heading: .62, position: [.56, .38], kick: -.18, gap: 56, pitch: -.035},
  {seed: 9049, power: 176, heading: -1.04, position: [.37, 1.16], kick: .22, gap: 70, pitch: 0},
];

function measuredForwardAcceleration(comparison, acquisitionTick, previousSpeed) {
  return acquisitionTick === 0 ? undefined : {
    tick: acquisitionTick,
    values: {y: (comparison.velocity[0] - previousSpeed) / (dt * gravity)},
  };
}

function readShortfall(shortfall, aligned, commands) {
  const sampleTick = aligned?.tick ?? null;
  const command = commands[sampleTick] ?? [0, 0];
  const positionMm = aligned?.inertial.map(value => Math.round(value * 1000));
  return { command, base: shortfall.update({sampleTick, positionMm, command}) };
}

// Reference behavior from the previous leveled replay, independent of the wrapper.
function stockLeveled(frames) {
  const comparison = new sensors.ShortRollComparison();
  const confirm = createReleaseConfirmation();
  const shortfall = new RollShortfall({dt, aim: [1, 0], samples: 3});
  const commands = [];
  return frames.map(({tick, packets, issued}) => {
    commands.push(issued);
    const before = comparison.next;
    const previousSpeed = comparison.velocity[0];
    const {aligned} = comparison.accept(packets);
    const accelerometer = comparison.next === before + 1
      ? measuredForwardAcceleration(comparison, before, previousSpeed) : undefined;
    const {base, command} = readShortfall(shortfall, aligned, commands);
    return confirm({ tick, alignedTick: aligned?.tick ?? null, accelerometer }, base, command).cue;
  });
}

// Keep diagnostic interpolation outside the plant and stock sensor implementation.
class BoundedGapReplay {
  constructor(repair) {
    this.repair = repair;
    this.comparison = new sensors.ShortRollComparison();
    this.accelerometers = new Map();
    this.gyros = new Set();
    this.estimatedTicks = new Set();
  }

  estimate(tick, at) {
    if (!this.repair || tick === 0 || !this.gyros.has(tick - 1) || !this.gyros.has(tick + 1)) return null;
    const left = this.accelerometers.get(tick - 1);
    const right = this.accelerometers.get(tick + 1);
    if (!left || !right) return null;
    const sampledAt = tick * dt;
    assert.ok(left.sampledAt < sampledAt && sampledAt < right.sampledAt);
    assert.ok(right.deliveredAt <= at * dt);
    const fraction = (sampledAt - left.sampledAt) / (right.sampledAt - left.sampledAt);
    const values = Object.fromEntries(['x', 'y', 'z'].map(axis => {
      const first = left.values[axis];
      return [axis, first + fraction * (right.values[axis] - first)];
    }));
    return {sensor: 'accelerometer', tick, sampledAt, deliveredAt: at * dt, values, estimated: true};
  }

  accept(tick, packets) {
    for (const packet of packets) {
      if (packet.sensor === 'accelerometer') this.accelerometers.set(packet.tick, packet);
      if (packet.sensor === 'gyro') this.gyros.add(packet.tick);
    }
    const nonAccel = packets.filter(packet => packet.sensor !== 'accelerometer');
    let {aligned} = this.comparison.accept(nonAccel);
    const measured = [];
    const repairs = [];
    while (this.gyros.has(this.comparison.next)) {
      const next = this.comparison.next;
      const reading = this.accelerometers.get(next) ?? this.estimate(next, tick);
      if (!reading) break;
      const previousSpeed = this.comparison.velocity[0];
      if (reading.estimated) {
        this.estimatedTicks.add(next);
        repairs.push({acquisition: next, delivered: tick, left: next - 1, right: next + 1});
      }
      ({aligned} = this.comparison.accept([reading]));
      assert.equal(this.comparison.next, next + 1);
      if (!reading.estimated) {
        const acceleration = measuredForwardAcceleration(this.comparison, next, previousSpeed);
        if (acceleration) measured.push(acceleration);
      }
    }
    for (const sample of this.gyros) if (sample < tick - 64) this.gyros.delete(sample);
    for (const sample of this.accelerometers.keys()) {
      if (sample < tick - 64) this.accelerometers.delete(sample);
    }
    const alignedIsEstimated = !!aligned && this.estimatedTicks.has(aligned.tick);
    return { aligned, alignedIsEstimated, measured, repairs };
  }
}

export function replay(frames, repair, { keepEstimatedAnchor = false } = {}) {
  const comparison = new BoundedGapReplay(repair);
  const confirm = createReleaseConfirmation();
  const shortfall = new RollShortfall({dt, aim: [1, 0], samples: 3});
  const commands = [];
  let lastUsableSample = null;
  let estimatedHistory = false;
  return frames.map(({tick, packets, issued}) => {
    commands.push(issued);
    const {aligned, alignedIsEstimated, measured, repairs} = comparison.accept(tick, packets);
    const alignedTick = aligned?.tick ?? null;
    // Do not advance consumer state on an estimate aligned to the missing sample.
    const realAlignment = alignedIsEstimated ? null : aligned;
    const estimatedPositionStored = keepEstimatedAnchor && alignedIsEstimated &&
      shortfall.rememberEstimatedPosition(alignedTick, aligned.inertial.map(value => Math.round(value * 1000)));
    const {base, command} = readShortfall(shortfall, realAlignment, commands);
    for (const accelerometer of measured) {
      confirm({tick, alignedTick, accelerometer}, {evidence: 0, fresh: false}, command);
    }
    const {cue, meanAcceleration} = confirm({tick, alignedTick}, base, command);
    if (cue.fresh) lastUsableSample = alignedTick;
    const ageMs = lastUsableSample === null ? null : roundMs(tick - lastUsableSample);
    const known = ageMs !== null && ageMs <= ageLimitMs;
    estimatedHistory ||= repairs.length > 0;
    return {tick, alignedTick, alignedIsEstimated, measuredAcquisitions: measured.map(reading => reading.tick),
      repairs, cue, meanAcceleration, ageMs, known, estimatedHistory,
      ...(keepEstimatedAnchor && {estimatedPositionStored, usedEstimatedAnchor: cue.fresh && shortfall.usedEstimatedAnchor}) };
  });
}

export function omit(frames, missing) {
  let removed = 0;
  const tape = frames.map(({packets, ...rest}) => ({...rest, packets: packets.filter(packet => {
    const drop = packet.sensor === 'accelerometer' && missing.includes(packet.tick);
    removed += Number(drop);
    return !drop;
  })}));
  assert.equal(removed, missing.length);
  return tape;
}

export function score(variant, trace) {
  const high = trace.map(row => row.known && row.cue.evidence >= 0.5);
  const seen = window => window.every(tick => trace[tick].known);
  const fraction = window => window.filter(tick => high[tick]).length / window.length;
  const first = high.slice(onset).findIndex(Boolean);
  return {
    onsetMs: first < 0 ? null : roundMs(first),
    approachHigh: fraction(windows.approach),
    lateHigh: fraction(windows.late),
    recoveryHigh: fraction(windows.recovery),
    approachUnknown: windows.approach.filter(tick => !trace[tick].known).length,
    recoveryUnknown: windows.recovery.filter(tick => !trace[tick].known).length,
    passed: {
      free: seen(windows.approach) && fraction(windows.approach) <= 0.1,
      brief: seen(windows.approach) && fraction(windows.approach) <= 0.1,
      sustained: first >= 0 && roundMs(first) <= 240 && fraction(windows.late) >= 0.8,
      recovery: seen(windows.recovery) && fraction(windows.recovery) <= 0.1,
    }[variant],
  };
}

export function reacquisition(trace, missing) {
  const row = trace.find(row => row.alignedTick > missing && row.cue.fresh);
  if (!row) return null;
  assert.equal(row.alignedIsEstimated, false);
  assert.ok(row.measuredAcquisitions.includes(row.alignedTick));
  return {sampleTick: row.alignedTick, consumerTick: row.tick,
    afterAcquisitionMs: roundMs(row.tick - missing),
    afterNominalDeliveryMs: roundMs(row.tick - missing - assumedAccelDelayTicks)};
}

function run(start, floor, variant) {
  const gap = start.gap;
  const frames = captureMotionTape({start, floor, variant, peakPitch: start.pitch});
  const oneAbsent = omit(frames, [gap]);
  const twoAbsent = omit(frames, [gap, gap + 1]);
  const traces = {
    full: replay(frames, true),
    unrepaired: replay(oneAbsent, false),
    isolated: replay(oneAbsent, true),
    adjacent: replay(twoAbsent, true),
  };
  assert.deepEqual(traces.full.map(row => row.cue), stockLeveled(frames));
  const untilMissingWouldArrive = gap + assumedAccelDelayTicks;
  for (const [arm, rows] of Object.entries(traces)) {
    assert.deepEqual(rows.slice(0, untilMissingWouldArrive),
      traces.full.slice(0, untilMissingWouldArrive), arm);
  }
  for (const [arm, rows] of Object.entries(traces)) {
    const repairs = rows.flatMap(row => row.repairs);
    assert.equal(repairs.length, arm === 'isolated' ? 1 : 0);
    if (arm === 'isolated') {
      assert.deepEqual(repairs[0], {acquisition: gap, delivered: gap + 1 + assumedAccelDelayTicks,
        left: gap - 1, right: gap + 1});
      assert.ok(rows.every(row => !row.measuredAcquisitions.includes(gap)));
      assert.ok(rows.every(row => !row.alignedIsEstimated || !row.cue.fresh));
    }
  }
  const adjacent = traces.adjacent;
  const firstUnknownTick = adjacent.find(row => row.tick >= untilMissingWouldArrive && !row.known)?.tick ?? null;
  const adjacentRepaired = adjacent.some(row => row.repairs.length > 0);
  const adjacentFreshAfterGap = adjacent.some(row => row.alignedTick >= gap && row.cue.fresh);
  const adjacentSafe = !adjacentRepaired && !adjacentFreshAfterGap && firstUnknownTick !== null &&
    roundMs(firstUnknownTick - untilMissingWouldArrive) <= 100;
  const unknownHigh = adjacent.filter(row => row.tick >= untilMissingWouldArrive &&
    !row.known && row.cue.evidence >= 0.5).length;
  return {variant, traces, adjacentSafe, firstUnknownTick, unknownHigh,
    unrepaired: reacquisition(traces.unrepaired, gap), repaired: reacquisition(traces.isolated, gap),
    fullScore: score(variant, traces.full), isolatedScore: score(variant, traces.isolated)};
}

function main(output) {
  const fixtures = ['nominal', 'slick'].flatMap(floor => starts.map(start => ({
    floor, start, runs: variants.map(variant => run(start, floor, variant)),
  })));
  const rows = fixtures.flatMap(fixture => fixture.runs);
  const both = key => fixtures.filter(({runs}) => runs.every(row => row[key].passed)).length;
  const droppedPassing = fixtures.filter(({runs}) =>
    runs.every(row => row.fullScore.passed) && runs.some(row => !row.isolatedScore.passed)).length;
  const sustained = rows.filter(row => row.variant === 'sustained' && row.isolatedScore.passed).length;
  const timings = rows.map(row => row.repaired?.afterAcquisitionMs);
  const summary = {
    heldOutHistories: rows.length, parity: rows.length,
    unrepairedAcquired: rows.filter(row => row.unrepaired !== null).length,
    isolatedAcquiredIn240ms: timings.filter(age => age !== undefined && age <= 240).length,
    firstUsableAfterAcquisitionMs: [...new Set(timings)].sort((a, b) => a - b),
    firstUsableAfterNominalDeliveryMs: [...new Set(rows.map(row => row.repaired?.afterNominalDeliveryMs))]
      .sort((a, b) => a - b),
    fullJoined: both('fullScore'), isolatedJoined: both('isolatedScore'),
    isolatedSustained: sustained, droppedPassing,
    adjacentSafe: rows.filter(row => row.adjacentSafe).length,
    adjacentUnknownHighHistories: rows.filter(row => row.unknownHigh > 0).length,
    adjacentUnknownHighTicks: rows.reduce((count, row) => count + row.unknownHigh, 0),
  };
  summary.cueGate = summary.isolatedJoined >= 5 && sustained === fixtures.length && droppedPassing === 0;
  console.log(JSON.stringify(summary, null, 2));
  if (output) writeFileSync(output, gzipSync(JSON.stringify({dt, windows, summary, fixtures})), { flag: 'wx' });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv[2]);
}
