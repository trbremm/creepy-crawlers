import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {gunzipSync, gzipSync} from 'node:zlib';
import sensors from '../docs/bolt/sensors.js';
import {RollShortfall} from './check-bolt-directional-shortfall.mjs';
import {createReleaseConfirmation} from './check-bolt-release-confirmation.mjs';
import {captureMotionTape} from './check-bolt-fresh-motion-cues.mjs';

const gravity = 9.80665;
const shared = new URL('./results/bolt-fresh-motion-cues-2026-12-12.json.gz', import.meta.url);
const {dt, onset, windows, fixtures} = JSON.parse(gunzipSync(readFileSync(shared)));
const missingSample = onset + 5;

function replay(frames) {
  const comparison = new sensors.ShortRollComparison();
  const shortfall = new RollShortfall({dt, aim: [1, 0], samples: 3});
  const rawConfirmation = createReleaseConfirmation();
  const leveledConfirmation = createReleaseConfirmation();
  const issued = [];

  return frames.map(({tick, packets, issued: command}) => {
    issued.push(command);
    const previousTick = comparison.next;
    const previousVx = comparison.velocity[0];
    const {aligned} = comparison.accept(packets);
    const alignedTick = aligned?.tick ?? null;
    const atSample = issued[alignedTick] ?? [0, 0];
    const positionMm = aligned?.inertial.map(value => Math.round(value * 1000));
    const exact = shortfall.update({sampleTick: alignedTick, positionMm, command: atSample});

    const raw = packets.find(packet => packet.sensor === 'accelerometer');
    // The aligned estimate already integrated the attitude-corrected initial-forward
    // acceleration. Recover a packet only when exactly one new sample was consumed.
    const leveled = previousTick > 0 && comparison.next === previousTick + 1
      ? {tick: previousTick, values: {y: (comparison.velocity[0] - previousVx) / (dt * gravity)}}
      : undefined;
    const body = rawConfirmation({tick, alignedTick, accelerometer: raw}, exact, atSample);
    const corrected = leveledConfirmation({tick, alignedTick, accelerometer: leveled}, exact, atSample);
    assert.equal(body.cue.fresh, exact.fresh);
    assert.equal(corrected.cue.fresh, exact.fresh);
    assert.ok(!leveled || leveled.tick <= tick);

    return {tick, alignedTick, exact, raw: body.cue, leveled: corrected.cue,
      acceleration: {raw: body.meanAcceleration, leveled: corrected.meanAcceleration}};
  });
}

function pass(variant, trace, arm) {
  const high = trace.map(row => row[arm].evidence >= 0.5);
  const fraction = ticks => ticks.filter(tick => high[tick]).length / ticks.length;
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

const regimes = ['level', 'pitched', 'opposite', 'missing'];
const arms = ['exact', 'raw', 'leveled'];
const variants = ['free', 'brief', 'sustained', 'recovery'];

function run({start, floor, worlds}) {
  const regimesByVariant = Object.fromEntries(regimes.map(name => [name, {}]));
  for (const variant of variants) {
    const pitchPlus = worlds.pitched[variant].frames;
    const pitchMinus = captureMotionTape({start, floor, variant, peakPitch: -0.035});
    const motion = tape => tape.map(({applied, truth}) => [applied, truth.position, truth.velocity]);
    assert.deepEqual(motion(pitchMinus), motion(pitchPlus));
    assert.deepEqual(pitchMinus.map(frame => frame.truth.pitch), pitchPlus.map(frame => -frame.truth.pitch));
    let removed = 0;
    const intermittent = pitchPlus.map(({packets, ...rest}) => ({...rest, packets: packets.filter(packet => {
      const drop = packet.sensor === 'accelerometer' && packet.tick === missingSample;
      removed += Number(drop);
      return !drop;
    })}));
    assert.equal(removed, 1);
    const tapes = {level: worlds.level[variant].frames,
      pitched: pitchPlus, opposite: pitchMinus, missing: intermittent};
    for (const regime of regimes) {
      const trace = replay(tapes[regime]);
      const original = worlds[regime]?.[variant].trace;
      if (original) {
        assert.deepEqual(trace.map(row => row.exact), original.map(row => row.exact));
        assert.deepEqual(trace.map(row => row.raw), original.map(row => row.cue));
      }
      const score = Object.fromEntries(arms.map(arm => [arm, pass(variant, trace, arm)]));
      const reacquired = trace.find(row => row.alignedTick > missingSample && row.leveled.fresh);
      const reacquiredMs = reacquired ? Math.round((reacquired.tick - missingSample) * dt * 1000) : null;
      regimesByVariant[regime][variant] = {score, reacquiredMs, trace};
    }
  }
  return {start, floor, regimesByVariant};
}

const runs = fixtures.map(run);
const summary = Object.fromEntries(regimes.map(regime => [regime, Object.fromEntries(arms.map(arm => {
  const conditions = runs.map(run => run.regimesByVariant[regime]);
  const scores = Object.fromEntries(variants.map(variant => [variant,
    conditions.filter(rows => rows[variant].score[arm].passed).length]));
  const joint = conditions.filter(rows => variants.every(variant => rows[variant].score[arm].passed)).length;
  const reacquired = conditions.filter(rows => variants.every(variant => {
    const {reacquiredMs} = rows[variant];
    return reacquiredMs !== null && reacquiredMs <= 240;
  })).length;
  return [arm, {...scores, joint, reacquired}];
}))]));

console.log(JSON.stringify({summary}, null, 2));
if (process.argv[2]) writeFileSync(process.argv[2], gzipSync(JSON.stringify({dt, onset, windows,
  missingSample, summary, runs})), {flag: 'wx'});
