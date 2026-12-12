import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { gunzipSync, gzipSync } from 'node:zlib';

const archive = new URL('../volumes/results/bolt-effort-velocity-2026-12-12.json.gz', import.meta.url);
const windowSeconds = 0.08;
const fullProgress = 0.06;
const dot = ([x, y], [a, b]) => x * a + y * b;
const bounded = value => Math.max(0, Math.min(1, value));

export class RollShortfall {
  constructor({ dt, aim, samples = 1, useMagnitude = false }) {
    this.dt = dt;
    this.aim = aim;
    this.samples = samples;
    this.useMagnitude = useMagnitude;
    this.positions = new Map();
    this.recent = [];
    this.latest = -1;
    this.evidence = 0;
    this.usedEstimatedAnchor = false;
  }

  rememberEstimatedPosition(sampleTick, positionMm) {
    // An estimate can start a later window. A current measurement advances the read.
    if (sampleTick <= this.latest || this.positions.has(sampleTick)) return false;
    this.positions.set(sampleTick, {positionMm, estimated: true});
    return true;
  }

  update({ sampleTick, positionMm, command }) {
    if (sampleTick === null || sampleTick <= this.latest) {
      return { evidence: this.evidence, fresh: false };
    }

    this.latest = sampleTick;
    const windowTicks = Math.round(windowSeconds / this.dt);
    const start = sampleTick - windowTicks;
    const prior = this.positions.get(start);
    this.positions.set(sampleTick, {positionMm, estimated: false});
    this.usedEstimatedAnchor = prior?.estimated ?? false;
    for (const tick of this.positions.keys()) {
      if (tick <= start) this.positions.delete(tick);
    }
    if (!prior) {
      this.recent = [];
      return { evidence: this.evidence, fresh: false };
    }

    const displacement = positionMm.map((value, axis) => (value - prior.positionMm[axis]) / 1000);
    const drive = (command[0] + command[1]) / 2;
    const distance = this.useMagnitude
      ? Math.hypot(...displacement)
      : Math.sign(drive) * dot(displacement, this.aim);
    const elapsed = windowTicks * this.dt;
    const grade = drive === 0 ? 0 : bounded(1 - distance / elapsed / fullProgress);
    this.recent.push(grade);
    if (this.recent.length > this.samples) this.recent.shift();
    this.evidence = this.recent.length === this.samples ? Math.min(...this.recent) : 0;
    return { evidence: this.evidence, fresh: true };
  }
}

function trial(run, dt, windows, onset) {
  // ShortRollComparison starts in the initial body frame; issued drive is straight.
  const aim = [1, 0];
  const plantAim = [Math.cos(run.heading), Math.sin(run.heading)];
  const arms = {
    shell: new RollShortfall({ dt, aim }),
    shellPersistent: new RollShortfall({ dt, aim, samples: 3 }),
    inertial: new RollShortfall({ dt, aim }),
    inertialPersistent: new RollShortfall({ dt, aim, samples: 3 }),
    inertialMagnitude: new RollShortfall({ dt, aim, useMagnitude: true }),
    inertialMagnitudePersistent: new RollShortfall({ dt, aim, samples: 3, useMagnitude: true }),
  };
  const path = { raw: [], exact: [] };
  for (const key of Object.keys(arms)) path[key] = [];
  const truthForwardSpeed = [];
  const inertialForwardSpeed = [];
  let count = 0;
  for (const frame of run.frames) {
    const { alignedTick, encoderMm, inertialMm, fresh } = frame;
    assert.equal(fresh, alignedTick !== null &&
      (frame.tick === 0 || run.frames[frame.tick - 1].alignedTick !== alignedTick));
    // Evaluator only: compare both estimates to plant displacement over the same acquired interval.
    const start = alignedTick - Math.round(windowSeconds / dt);
    if (alignedTick === null || start < 0) {
      truthForwardSpeed.push(null);
      inertialForwardSpeed.push(null);
    } else {
      const first = run.frames[start].position;
      const last = run.frames[alignedTick].position;
      truthForwardSpeed.push(dot(last.map((value, axis) => value - first[axis]), plantAim) / windowSeconds);
      // The archive delivers each aligned acquisition exactly three ticks later.
      const prior = run.frames[start + 3];
      assert.equal(prior.alignedTick, start);
      inertialForwardSpeed.push((inertialMm[0] - prior.inertialMm[0]) / 1000 / windowSeconds);
    }
    const gap = alignedTick === null ? 0 :
      Math.hypot(...encoderMm.map((value, axis) => value - inertialMm[axis]));
    if (fresh) count = gap >= 100 ? Math.min(count + 1, 3) : 0;
    path.raw.push({ evidence: Number(gap >= 100), fresh });
    path.exact.push({ evidence: Number(count === 3), fresh });

    for (const [key, cue] of Object.entries(arms)) {
      const row = cue.update({
        sampleTick: alignedTick,
        positionMm: key.startsWith('shell') ? encoderMm : inertialMm,
        command: alignedTick === null ? [0, 0] : run.frames[alignedTick].issued,
      });
      if (!fresh) assert.equal(row.fresh, false);
      if (!row.fresh && frame.tick > 0) {
        assert.equal(row.evidence, path[key].at(-1).evidence);
      }
      path[key].push(row);
    }
  }

  const metrics = {};
  for (const [key, rows] of Object.entries(path)) {
    const high = rows.map(row => row.evidence >= 0.5);
    const fraction = ticks => ticks.filter(tick => high[tick]).length / ticks.length;
    const first = high.slice(onset).indexOf(true);
    metrics[key] = {
      first: first < 0 ? null : first,
      approach: fraction([...windows.early, ...windows.late]),
      late: fraction(windows.late),
      recovery: fraction(windows.recovery),
    };
  }
  return {
    floor: run.floor, seed: run.seed, variant: run.variant, path, metrics, truthForwardSpeed, inertialForwardSpeed,
  };
}

function checkWiring() {
  const flags = [0, 1, 2];
  const connection = [0.6, 0.8];
  const reverseSide = ([x, y]) => [x, -y];
  const applied = (value, seams) => seams % 2 ? reverseSide(value) : value;
  const lateral = ([x, y], [a, b]) => a * y - b * x;
  const displacements = [[6, 8], [16, -12], [-6, -8], [11, -9]];
  const runs = flags.map(seams => {
    const aim = applied(connection, seams);
    return displacements.map(displacement => {
      const cue = new RollShortfall({ dt: .02, aim });
      const positionMm = applied(displacement, seams);
      assert.deepEqual(cue.update({ sampleTick: 0, positionMm: [0, 0], command: [150, 150] }),
        { evidence: 0, fresh: false });
      const available = cue.update({ sampleTick: 4, positionMm, command: [150, 150] });
      assert.equal(available.fresh, true);
      assert.deepEqual(cue.update({ sampleTick: 4, positionMm: [999, 999], command: [0, 0] }),
        { evidence: available.evidence, fresh: false });
      assert.equal(lateral(positionMm, aim), (-1) ** seams * lateral(displacement, connection));
      return available.evidence;
    });
  });
  assert.deepEqual(runs[0], runs[1]);
  assert.deepEqual(runs[0], runs[2]);
  assert.equal(runs[0][0], 0);
  assert.equal(runs[0][1], 1);
  assert.equal(runs[0][2], 1);

  // Swap the kick to the other physical side with the roll axis held fixed.
  const forward = 1.8;
  const sideways = 13;
  const displaced = sign => [forward * connection[0] - sign * sideways * connection[1],
    forward * connection[1] + sign * sideways * connection[0]];
  const evidence = [1, -1].map(sign => {
    const cue = new RollShortfall({ dt: .02, aim: connection });
    const positionMm = displaced(sign);
    assert.ok(Math.abs(lateral(positionMm, connection) - sign * sideways) < 1e-12);
    cue.update({ sampleTick: 0, positionMm: [0, 0], command: [150, 150] });
    return cue.update({ sampleTick: 4, positionMm, command: [150, 150] });
  });
  assert.equal(evidence[0].fresh, evidence[1].fresh);
  assert.ok(Math.abs(evidence[0].evidence - evidence[1].evidence) < 1e-12);
}

function main(out) {
  checkWiring();
  const data = JSON.parse(gunzipSync(readFileSync(archive)));
  const runs = data.runs.map(run => trial(run, data.dt, data.windows, data.onset));
  const worlds = new Map();
  for (const run of runs) {
    const id = run.floor + '/' + run.seed;
    if (!worlds.has(id)) worlds.set(id, {});
    worlds.get(id)[run.variant] = run.metrics;
  }
  const scores = {};
  for (const key of Object.keys(runs[0].metrics)) {
    scores[key] = Array.from(worlds, ([world, { sustained, free, brief, recovery }]) => {
      const first = sustained[key].first;
      const gates = {
        onset: first !== null && first <= 12,
        sustained: sustained[key].late >= 0.8,
        free: free[key].approach <= 0.1,
        brief: brief[key].approach <= 0.1,
        recovery: recovery[key].recovery <= 0.1,
      };
      return { world, gates, passed: Object.values(gates).every(Boolean) };
    });
  }
  for (const [key, matchedWorlds] of Object.entries(scores)) {
    const count = test => matchedWorlds.filter(test).length;
    const gates = Object.keys(matchedWorlds[0].gates).map(gate => gate + '=' + count(row => row.gates[gate]));
    console.log(key, count(row => row.passed) + '/' + matchedWorlds.length, gates.join(' '));
  }
  if (out) {
    const result = { dt: data.dt, onset: data.onset, release: data.release, windows: data.windows, scores, runs };
    writeFileSync(out, gzipSync(JSON.stringify(result)), { flag: 'wx' });
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv[2]);
}
