/** Score regrasp request timing on the frozen spatial grip trajectories. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { trial } from './grip_probe.mjs';

const archive = JSON.parse(readFileSync(new URL(
  '../../results/tentacle_another_way_live_20261211T212722839Z.json', import.meta.url,
)));
const prior = JSON.parse(execFileSync('git', [
  'show', '5fc893a8:decide/results/grip_touch_replay_20261212.json',
], { maxBuffer: 8 * 1024 ** 2 }));
const DT = 0.02, GAP = 0.02, WINDOW = 3, REVISIT = 0.5;
const sub = (a, b) => a.map((v, k) => v - b[k]);
const dot = (a, b) => a.reduce((sum, v, k) => sum + v * b[k], 0);
const norm = v => Math.hypot(...v);
const range = (array, start, count) => Array.from(array.subarray(start, start + count));

function geometry({ m, d }, arm, prey) {
  const first = arm.G.seg + 1;
  const anchor = range(d.xanchor, 3 * arm.jid[first], 3);
  const point = [prey.x, prey.y, prey.z];
  let maxExtent = 0, chain = 0, gap = Infinity;
  for (let k = first; k < arm.gid.length; k++) {
    const id = arm.gid[k];
    const center = range(d.geom_xpos, 3 * id, 3);
    const axis = [2, 5, 8].map(i => d.geom_xmat[9 * id + i]);
    const [radius, halfLength] = range(m.geom_size, 3 * id, 2);
    assert.equal(m.geom_type[id], 3, 'Expected a rigid capsule');
    const hinge = range(d.xanchor, 3 * arm.jid[k], 3);
    if (k > first) chain += norm(sub(hinge, range(d.xanchor, 3 * arm.jid[k - 1], 3)));
    maxExtent = Math.max(maxExtent, chain + norm(sub(center, hinge)) + halfLength + radius);
    const offset = sub(point, center);
    const along = Math.max(-halfLength, Math.min(halfLength, dot(offset, axis)));
    gap = Math.min(gap, norm(offset.map((v, i) => v - along * axis[i])) - radius - prey.r);
  }
  const outside = norm(sub(point, anchor)) - maxExtent - prey.r;
  assert(Number.isFinite(outside) && Number.isFinite(gap) && outside <= gap + 1e-8);
  return { outside, gap };
}

function capture(row) {
  const poses = [];
  let previousGrasp;
  let grasp = 0;
  const input = {
    trigger: row.trigger, samples: [],
    observe(world, arm, prey, contacts, tick) {
      assert.equal(tick, poses.length);
      if (arm.held !== prey || !world.ball[prey].on || !arm.G) {
        poses.push(null);
        previousGrasp = undefined;
        return;
      }
      if (arm.G !== previousGrasp) {
        grasp++;
        previousGrasp = arm.G;
      }
      const { seg } = arm.G;
      assert.equal(world.ball[prey].kind, 'ball');
      poses.push({
        grasp, seg, q: arm.qa.map(index => world.d.qpos[index]),
        distal: contacts.some((hit, k) => hit === prey && k >= seg),
        ...geometry(world, arm, world.ball[prey]),
      });
    },
  };
  const actual = trial(row.segment, row.degrees, 'learned', row.farther, input);
  for (const key of ['contactTicks', 'longest', 'last', 'tick', 'delivered', 'slipped', 'timedOut']) {
    assert.equal(actual[key], row[key], JSON.stringify([row.segment, row.degrees, row.partSeed, row.active, key]));
  }
  for (const sample of row.trace) {
    const replay = input.samples[sample.tick];
    assert.equal(replay.contact, sample.contact);
    assert(Math.abs(replay.distance - sample.distance) < 1e-10);
  }
  return input.samples.map((sample, tick) => ({ ...sample, pose: poses[tick] }));
}

function ports(samples) {
  let start, previousGrasp, nativeAsked, scaffoldAsked;
  let touch = 0, missing = 0, quiet = 0, present = 0;
  let armed = false, cue = false, completed = false;
  return samples.map(({ tick, touch: magnitude, pose, contact }) => {
    assert(Number.isFinite(magnitude) && magnitude >= 0);
    present = magnitude > 0 ? present + 1 : 0;
    quiet = magnitude === 0 ? quiet + 1 : 0;
    armed ||= present >= 2;
    const newCue = armed && quiet >= 2;
    const rising = newCue && !cue;
    cue = newCue;
    if (!pose) {
      previousGrasp = undefined;
      return { tick, cue, contact };
    }
    const { grasp, q, seg, distal, outside, gap } = pose;
    if (grasp !== previousGrasp) {
      previousGrasp = grasp;
      start = q;
      touch = missing = 0;
      completed = nativeAsked = scaffoldAsked = false;
    }
    touch = distal ? touch + 1 : 0;
    missing = distal ? 0 : missing + 1;
    const native = completed && rising && !nativeAsked;
    const scaffold = completed && missing === 3 && !scaffoldAsked;
    nativeAsked ||= native;
    scaffoldAsked ||= scaffold;
    completed ||= touch >= 3 && q.some((angle, k) => k > seg && Math.abs(angle - start[k]) >= 0.02);
    return { tick, contact, distal, magnitude, grasp, seg, cue, completed, native, scaffold, outside, gap };
  });
}

function score(row, frames, original) {
  const onset = row.slipped ? row.last + 1 : null;
  const first = field => frames.find(frame => frame[field])?.tick ?? null;
  const inBound = frame => frame?.completed && frame.outside <= 0;
  function near(tick) {
    if (tick === null || onset === null || tick < onset) return false;
    const window = frames.slice(tick, tick + WINDOW);
    return window.length === WINDOW && window.every(
      frame => inBound(frame) && frame.grasp === window[0].grasp && frame.gap <= GAP,
    );
  }
  function remaining(tick) {
    if (tick === null || onset === null || tick < onset || !inBound(frames[tick])) return null;
    let end = tick;
    while (inBound(frames[end]) && frames[end].grasp === frames[tick].grasp) end++;
    const expires = frames[end]?.grasp === frames[tick].grasp && frames[end].outside > 0;
    return { ticks: end - tick, censored: !expires };
  }
  function reading(tick) {
    return { tick, near: near(tick), bound: remaining(tick), gap: frames[tick]?.gap ?? null };
  }
  const native = reading(first('native')), scaffold = reading(first('scaffold'));
  const oracleNear = onset === null ? null : frames.slice(onset).find(frame => near(frame.tick))?.tick ?? null;
  return {
    geometry: [row.segment, row.degrees], shelfSeed: row.partSeed, active: row.active,
    archivedTrigger: row.trigger, terminalTick: row.tick, evaluatedThrough: frames.at(-1).tick,
    onset, completion: first('completed'), cue: first('cue'),
    pinnedHeldRequest: null, native, scaffold, oracleAtLoss: reading(onset), oracleNear,
    revisitAt: original.tick.find((_, i) => (
      (row.active ? original.active_touch : original.hold_touch)[i] >= REVISIT
    )) ?? null,
    postLossFrames: onset === null ? undefined : frames.slice(onset),
  };
}

const key = row => JSON.stringify([row.segment, row.degrees, row.partSeed]);
const active = new Map(archive.filter(row => row.active).map(row => [key(row), row]));
const data = archive.map(row => {
  const past = prior.spatial.find(item => JSON.stringify([...item.geometry, item.shelf_seed]) === key(row));
  assert(past);
  assert(active.has(key(row)));
  const frames = ports(capture(row)).slice(0, active.get(key(row)).tick + 1);
  const result = score(row, frames, past);
  if (row.active) {
    assert.equal(result.onset, past.physical_loss_tick);
    assert.equal(result.cue, past.first_active_cue_tick);
    assert.equal(result.revisitAt, past.active_touch_gate_tick);
  } else {
    assert.equal(result.revisitAt, past.hold_touch_gate_tick);
  }
  return result;
});
const slips = data.filter(row => row.onset !== null);
const retained = data.filter(row => row.onset === null);
assert.equal(slips.length, 12);
assert.equal(retained.length, 36);
const summary = {
  nativeBound: slips.filter(row => row.native.bound).length,
  scaffoldBound: slips.filter(row => row.scaffold.bound).length,
  oracleAtLossBound: slips.filter(row => row.oracleAtLoss.bound).length,
  nativeNear: slips.filter(row => row.native.near).length,
  nativeNearGeometries: new Set(slips.filter(row => row.native.near).map(row => row.geometry.join())).size,
  scaffoldNear: slips.filter(row => row.scaffold.near).length,
  oracleNear: slips.filter(row => row.oracleNear !== null).length,
  nativeOnlyNear: slips.filter(row => row.native.near && !row.scaffold.near).length,
  nativeRetainedRequests: retained.filter(row => row.native.tick !== null).length,
  scaffoldRetainedRequests: retained.filter(row => row.scaffold.tick !== null).length,
};
const advance = summary.nativeNear >= 3 && summary.nativeNearGeometries >= 2
  && summary.nativeOnlyNear >= 1 && summary.nativeRetainedRequests === 0;
const output = process.argv[2];
assert(output, 'Pass a new JSON result path');
writeFileSync(output, JSON.stringify({ tickSeconds: DT, summary, advance, data }, null, 2) + '\n', { flag: 'wx' });
console.log({ ...summary, advance });
