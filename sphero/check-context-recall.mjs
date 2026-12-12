import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import { centerMotor } from '../docs/bolt/recall/center-motor.js';
import { approach, approachScene, randomStream } from '../docs/bolt/recall/experience.js';
import { fingerprint } from './first-entry-rollout.mjs';

const saved = new URL('./results/bolt-experience.json.gz', import.meta.url);
const { hash, rows: schools } = JSON.parse(gunzipSync(readFileSync(saved)));
const ports = {
  ...twin, ...sensors, ...motors,
  weights: centerMotor(models.find(model => model.recurrent && model.relief && model.seed === 11)),
};
const zero = [0, 0];
const other = bank => bank === 'ahead' ? 'behind' : 'ahead';
const address = forward => forward >= 0 ? 'ahead' : 'behind';
const mean = values => values.reduce((total, value) => total + value, 0) / values.length;
const routingArms = ['held', 'current', 'transplant', 'ahead', 'behind', 'pooled', 'erased', 'neutral'];
const timingArms = ['held', 'erased', 'beforeTurn', 'afterTurn', 'frontOnly'];

function checkSeams() {
  for (const bearing of [0.19, 1.55, 1.59, 2.92]) {
    const original = address(Math.cos(bearing));
    for (const side of [-1, 1]) {
      for (let seams = 0; seams <= 2; seams++) {
        const angle = side * bearing + seams * Math.PI;
        assert.equal(address(Math.cos(angle)), seams === 1 ? other(original) : original);
        assert.ok(Math.abs(Math.abs(Math.cos(angle)) - Math.abs(Math.cos(bearing))) < 1e-12);
        assert.ok(Math.abs(Math.abs(Math.sin(angle)) - Math.abs(Math.sin(bearing))) < 1e-12);
      }
    }
  }
}

function fixtures(seed, pairs) {
  const cases = [];
  for (const sector of ['ahead', 'behind']) {
    const random = randomStream(seed);
    for (let i = 0; i < pairs; i++) {
      const scene = approachScene(random, sector);
      const boundary = i >= 32;
      const [x, y] = scene.goal.map((value, k) => value - [1, .75][k]);
      const range = Math.hypot(x, y);
      const angle = Math.atan2(y, x) - scene.heading;
      const lateral = Math.sin(angle) < 0 ? -1 : 1;
      const originalOffset = Math.atan2(Math.sin(angle), Math.cos(angle));
      const boundaryOffset = Math.PI / 2 + (sector === 'ahead' ? -1 : 1) * (.02 + .12 * Math.abs(Math.sin(angle)));
      for (const mirror of [1, -1]) {
        const heading = mirror * scene.heading;
        const offset = boundary ? lateral * boundaryOffset : originalOffset;
        const bearing = heading + mirror * offset;
        const goal = [1 + range * Math.cos(bearing), .75 + range * Math.sin(bearing)];
        cases.push({ scene: { ...scene, heading, goal }, sector, pair: i, mirror, boundary });
      }
    }
  }
  return cases;
}

function exam({ scene, sector, ...fixture }, { school, memories }, arms, capture = false) {
  const pooled = memories.ahead.map((value, i) => (value + memories.behind[i]) / 2);
  const fixed = { ahead: memories.ahead, behind: memories.behind, pooled, erased: zero };

  function run(arm) {
    let first, previous, switches = 0, turned = false;
    const trajectory = [];
    const metrics = approach(ports, scene, zero, zero, school, trajectory, ({ forward, beacon }) => {
      const want = Number(arm !== 'neutral' && beacon);
      const sensed = address(forward);
      first ??= sensed;
      const selected = arm === 'current' ? sensed : first;
      if (previous !== undefined && selected !== previous) switches++;
      previous = selected;
      const donor = arm === 'transplant' ? other(selected) : selected;
      turned ||= sensed === 'ahead';
      const muteRear = first === 'behind' && (
        arm === 'frontOnly' || (arm === 'beforeTurn' && turned) || (arm === 'afterTurn' && !turned)
      );
      const writes = muteRear ? zero : fixed[arm] ?? memories[donor];
      return { want, writes };
    });
    return { metrics, first, switches, trajectory };
  }

  const runs = Object.fromEntries(arms.map(arm => [arm, run(arm)]));
  const baseline = [];
  assert.deepEqual(approach(ports, scene, memories[sector], zero, school, baseline), runs.held.metrics);
  assert.equal(runs.held.first, sector);
  assert.deepEqual(baseline, runs.held.trajectory);
  if (runs.transplant) {
    assert.deepEqual(runs.held.trajectory, runs[sector].trajectory);
    assert.deepEqual(runs.transplant.trajectory, runs[other(sector)].trajectory);
    assert.ok(runs.neutral.trajectory.every(([left, right, x, y]) =>
      left === 0 && right === 0 && x === 1 && y === .75));
  }
  if (runs.frontOnly) {
    assert.deepEqual(runs.frontOnly.trajectory, runs[sector === 'ahead' ? 'held' : 'erased'].trajectory);
  }

  return {
    ...fixture, scene, sector,
    runs: Object.fromEntries(arms.map(arm => {
      const { metrics, first, switches } = runs[arm];
      return [arm, { ...metrics, first, switches, ...(capture && { trajectory: runs[arm].trajectory }) }];
    })),
  };
}

function summarize(trials, arms) {
  return Object.fromEntries(arms.map(arm => {
    const metrics = trials.map(trial => trial.runs[arm]);
    return [arm, {
      score: mean(metrics.map(run => run.score)),
      misses: metrics.filter(run => run.miss).length,
      seconds: mean(metrics.map(run => run.seconds)),
      switched: metrics.filter(run => run.switches > 0).length,
      addressChanges: metrics.reduce((total, run) => total + run.switches, 0),
    }];
  }));
}

assert.equal(fingerprint(), hash);
checkSeams();
function checkArchive({ trials, memories, school }) {
  for (const trial of trials) {
    const run = writes => JSON.parse(JSON.stringify(approach(ports, trial.scene, writes, zero, school)));
    assert.deepEqual(run(zero), trial.naive);
    assert.deepEqual(run(memories[trial.side]), trial.native);
    assert.deepEqual(run(memories[other(trial.side)]), trial.foreign);
  }
  return Object.fromEntries(['ahead', 'behind'].map(sector => [sector,
    Object.fromEntries(['native', 'naive', 'foreign'].map(arm => {
      const rows = trials.filter(trial => trial.side === sector).map(trial => trial[arm]);
      return [arm, { score: mean(rows.map(row => row.score)), misses: rows.filter(row => row.miss).length }];
    })),
  ]));
}

const timing = process.argv.includes('--timing');
const arms = timing ? timingArms : routingArms;
const cases = timing ? fixtures(741253, 32) : fixtures(482963, 48);
const groups = timing ? ['core'] : ['core', 'boundary'];
const results = schools.map(school => {
  const archive = timing ? undefined : checkArchive(school);
  const trials = cases.map(fixture => exam(fixture, school, arms));
  const summary = Object.fromEntries(groups.map(group => [
    group, Object.fromEntries(['ahead', 'behind'].map(sector => [sector, summarize(trials.filter(trial =>
      trial.sector === sector && trial.boundary === (group === 'boundary')), arms)])),
  ]));
  console.log(school.seed, JSON.stringify(summary));
  return { seed: school.seed, memories: school.memories, summary, archive, trials };
});
assert.equal(fingerprint(), hash);
const output = process.argv.slice(2).find(arg => !arg.startsWith('--'));
if (output) {
  writeFileSync(output, gzipSync(JSON.stringify({ hash, results }) + '\n'), { flag: 'wx' });
}
if (process.argv.includes('--replay')) {
  assert.ok(timing, 'Use --timing to export the published comparison');
  const school = schools[0];
  const roles = ['held', 'erased', 'beforeTurn', 'afterTurn', 'frontOnly'];
  const sample = Object.fromEntries(['ahead', 'behind'].map(sector => {
    const example = results[0].trials.find(trial => {
      const { held, erased } = trial.runs;
      return trial.sector === sector && !held.miss && !erased.miss &&
        (sector === 'ahead' ? erased.seconds - held.seconds : held.seconds - erased.seconds) >= 1;
    });
    const traced = exam(example, school, roles, true);
    const runs = Object.fromEntries(roles.map(role => {
      const { trajectory, score, seconds, miss } = traced.runs[role];
      assert.deepEqual({ score, seconds, miss }, {
        score: example.runs[role].score, seconds: example.runs[role].seconds, miss: example.runs[role].miss,
      });
      const poses = [[1, .75, example.scene.heading], ...trajectory.map(row => row.slice(2))];
      return [role, { score, seconds, miss, poses: poses.map(pose => pose.map(value => +value.toFixed(5))) }];
    }));
    return [sector, { goal: traced.scene.goal, slick: traced.scene.slick, runs }];
  }));
  const replay = { dt: ports.dt, seed: school.seed, sample };
  writeFileSync(new URL('../docs/bolt/recall/context-replay.json', import.meta.url), JSON.stringify(replay) + '\n');
}
