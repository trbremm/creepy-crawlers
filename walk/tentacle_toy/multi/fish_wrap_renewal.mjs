/** Live spatial Feeding probe. The game controller is loaded from the page. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import { gunzipSync } from 'node:zlib';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';

const read = name => readFileSync(new URL(name, new URL('../../../docs/tentacle/', import.meta.url)), 'utf8');
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return page.slice(a, b);
}

const controller = extract('var CELL_NIN', '\nconst $ = id =>');
function insert(source, before, replacement) {
  assert.equal(source.split(before).length, 2, 'Probe insertion must have one target');
  return source.replace(before, replacement);
}

const observed = insert(controller, '      let targetY = -0.22 - 0.35 * (A.i % 2);', `
      opts.scoreGrip(S, A, segBall[A.i]);
      let targetY = -0.22 - 0.35 * (A.i % 2);`);
const withResponsePort = insert(observed, 'const B = FLH.bendStep(own, A.G, A.bst);', `
          const wrap = opts.probeWrap?.(A.i, A.catches, A.stageT - 1, A.kc, touch[A.i],
            segment => feelIt(A, A.held, segment), A.G);
          const B = FLH.bendStep(own, wrap ?? A.G, A.bst);`);

function compile(source) {
  return new Function(`
    ${source}
    ${extract('const SQUISH_ATTR =', ';')};
    ${extract('const HOLES =', ', ARMS_MAX')};
    ${extract('const FISH_GAIN =', ';')};
    function squishXml(xml) {
      return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
    }
    return { makeHoles, makeFeel, CELL_STRETCH, HOLES, FISH_GAIN };`)();
}

const stock = compile(observed);
const instrumented = compile(withResponsePort);
const fish = runInNewContext(read('fishkit.js') + '\nTFISH;', {}, { filename: 'fishkit.js' });
const mj = await loadMujoco();
const body = JSON.parse(read('tent.json'));
const feel = stock.makeFeel(mj, JSON.parse(read('feel.json')));
const contactPart = JSON.parse(read('contact-reflex.json')).part;

function random(seed) {
  let state = seed;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

function migration() {
  let previous = -1, count = 0, fired = false;
  return (age, initial, pressure) => {
    if (fired || age < 4) return -1;
    const left = pressure[initial - 1] ?? -Infinity, right = pressure[initial + 1] ?? -Infinity;
    const next = left >= right ? initial - 1 : initial + 1;
    if (pressure[next] < Math.max(1, 1.5 * pressure[initial]) || !Number.isFinite(pressure[next])) {
      previous = -1;
      count = 0;
      return -1;
    }
    count = next === previous ? count + 1 : 1;
    previous = next;
    if (count < 3) return -1;
    fired = true;
    return next;
  };
}

function episodesFor(episodes) {
  const rows = [];
  for (const episode of episodes.values()) {
    const { contacts, gate, wrap, ...row } = episode;
    if (row.pressureFrames) row.sampledContacts = contacts;
    let streak = 0, absent = 0, longest = 0, firstLoss = null, initialStreak = 0;
    while (contacts[initialStreak]) initialStreak++;
    for (const [k, contact] of contacts.entries()) {
      streak = contact ? streak + 1 : 0;
      absent = contact ? 0 : absent + 1;
      longest = Math.max(longest, streak);
      if (absent === 3 && firstLoss === null) firstLoss = row.start + k - 2;
    }
    const beforeLoss = firstLoss === null ? null : firstLoss - (row.request?.tick ?? firstLoss);
    rows.push({ ...row, end: row.start + contacts.length - 1, firstLoss, initialStreak, longest,
      contactTicks: contacts.filter(Boolean).length, beforeLoss });
  }
  return rows;
}

function simulate({ seed, side, size, height, depth, goal, mix }, mode) {
  const { makeHoles, CELL_STRETCH, HOLES, FISH_GAIN } = mode === 'stock' ? stock : instrumented;
  const episodes = new Map(), hashes = createHash('sha256');
  let tick = 0, prey = -1, scored = null, firstRequest = null;
  const world = makeHoles(mj, body, 16, {
    armSpec: HOLES.slice(0, 4).map(([x, z]) => ({ x, z, brain: 'cell' })),
    water: true, fish, fishGain: FISH_GAIN, rnd: () => (size + 0.5) / fish.TF.SHAPES.length, shapes: true,
    policy: 'claim', mouth: [0, 1.33], cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, selfSolid: true, crossSolid: true, spatial: Spatial,
    contactPart, contactFilter: true, reachR: 1.6, tipGrip: 40, ops: { reflect: true, anchor: true },
    scoreGrip(sim, arm, contact) {
      if (arm.held !== prey || prey < 0) return;
      assert(!scored, 'Multiple carriers for one fish');
      const key = `${arm.i}:${arm.catches}`;
      scored = episodes.get(key);
      if (!scored) {
        scored = { arm: arm.i, acquisition: arm.catches, start: tick, initialSegment: arm.kc,
          contacts: [], gate: migration(), request: null, outcome: 'active' };
        episodes.set(key, scored);
      }
      assert.equal(tick, scored.start + scored.contacts.length);
      scored.contacts.push(contact.includes(prey));
    },
    probeWrap(arm, catches, age, initial, pressure, sample, previousWrap) {
      const row = episodes.get(`${arm}:${catches}`);
      if (mode === 'trace') {
        const local = pressure.slice(Math.max(0, initial - 1), initial + 2);
        assert(local.every(Number.isFinite));
        (row.pressureFrames ??= []).push([age, ...local]);
      }
      const next = row.gate(age, initial, pressure);
      if (next >= 0) {
        row.request = { tick, next, contact: row.contacts.at(-1), pressure: pressure[next],
          initialPressure: pressure[initial] };
        firstRequest ??= { tick, arm, next, prefix: hashes.copy().digest('hex') };
        if (mode === 'response') {
          row.wrap = sample(next);
          row.request.fieldDelta = Math.max(0, ...Array.from(row.wrap.field ?? [],
            (value, k) => Math.abs(value - (previousWrap.field?.[k] ?? 0))));
          row.request.fieldFormChanged = Boolean(row.wrap.field) !== Boolean(previousWrap.field);
          row.request.readoutChanged = row.wrap.seg !== previousWrap.seg || row.wrap.side !== previousWrap.side;
        }
      }
      return row.wrap;
    },
  });
  const result = () => ({ seed, side, size, caught: episodes.size, delivered: world.eaten,
    slipped: world.slipped ?? 0, timedOut: world.dropped ?? 0, escaped: world.escaped,
    episodes: episodesFor(episodes), firstRequest, physics: hashes.digest('hex') });
  try {
    prey = world.dropFish(side * 1.95, height, -side, goal, mix, true, depth);
    assert.equal(prey, size);
    for (; tick < 600; tick++) {
      const [eaten, dropped, slipped] = [world.eaten, world.dropped ?? 0, world.slipped ?? 0];
      scored = null;
      world.step();
      if (scored) {
        if (world.eaten > eaten) scored.outcome = 'delivered';
        else if (world.dropped > dropped) scored.outcome = 'timeout';
        else if ((world.slipped ?? 0) > slipped) scored.outcome = 'slipped';
        else if (!world.ball[prey].on) scored.outcome = 'parked';
      }
      for (const state of [world.d.qpos, world.d.qvel, world.d.ctrl]) {
        assert(state.every(Number.isFinite));
        hashes.update(new Uint8Array(state.buffer, state.byteOffset, state.byteLength));
      }
      if (!world.ball[prey].on) break;
    }
    return result();
  } finally {
    world.free();
  }
}

const withoutCue = ({ firstRequest, episodes, ...trial }) => ({ ...trial,
  episodes: episodes.map(({ request, beforeLoss, ...row }) => row) });

function schedules(seeds) {
  return seeds.flatMap(seed => {
    const rng = random(seed);
    return fish.TF.SHAPES.flatMap((_, size) => [-1, 1].map(side => ({
      seed, size, side, depth: -0.07 - rng() * 0.60, height: 0.7 + rng() * 1.3,
      goal: 0.7 + rng() * 1.3, mix: 1 + Math.floor(rng() * 3),
    })));
  });
}

function replayPressure(archive) {
  const traces = new Map(archive.pressure.map(({ fixture, trace }) => [JSON.stringify(fixture), trace]));
  const recorded = [];
  for (const { fixture, sham } of archive.live) {
    const trace = traces.get(JSON.stringify(fixture));
    assert(trace, 'Missing matched pressure trace');
    const episodes = trace.episodes.map(({ pressureFrames, sampledContacts, ...episode }) => episode);
    assert.deepEqual({ ...trace, episodes }, sham, 'Recording must reproduce live sham');
    for (const episode of trace.episodes) {
      const detect = migration(), pressure = new Map();
      let request = null;
      for (const [age, ...local] of episode.pressureFrames ?? []) {
        const input = [];
        const first = Math.max(0, episode.initialSegment - 1);
        for (const [k, force] of local.entries()) input[first + k] = force;
        const next = detect(age, episode.initialSegment, input);
        if (next >= 0) request = { tick: episode.start + age, next };
        pressure.set(age, local.reduce((sum, load) => sum + load, 0));
      }
      const expected = episode.request;
      assert.deepEqual(request, expected ? { tick: expected.tick, next: expected.next } : null);
      recorded.push({ fixture, episode, requestAge: request ? request.tick - episode.start : null, pressure });
    }
  }

  function window(record, end) {
    const start = end - 4, loads = [];
    if (start < 4) return null;
    for (let age = start; age <= end; age++) {
      const load = record.pressure.get(age);
      if (!record.episode.sampledContacts?.[age] || load === undefined) return null;
      loads.push(load);
    }
    const { fixture, episode, requestAge } = record;
    return {
      fixture: { seed: fixture.seed, side: fixture.side, size: fixture.size },
      arm: episode.arm, acquisition: episode.acquisition, startTick: episode.start, endAge: end,
      meanPressure: loads.reduce((sum, load) => sum + load, 0) / loads.length,
      requestAge, requested: requestAge !== null && requestAge >= start && requestAge <= end,
    };
  }

  const vulnerable = [], maintained = [];
  for (const record of recorded) {
    const { firstLoss, start, outcome, longest, sampledContacts } = record.episode;
    if (firstLoss === null && outcome === 'delivered' && longest >= 7) {
      for (const age of record.pressure.keys()) {
        const control = window(record, age);
        if (control) maintained.push(control);
      }
    }
    if (firstLoss !== null && sampledContacts) {
      const lossAge = firstLoss - start;
      if (lossAge < 7 || !sampledContacts.slice(lossAge - 7, lossAge).every(Boolean)) continue;
      const risk = window(record, lossAge - 1);
      if (risk) vulnerable.push(risk);
    }
  }

  const pairs = [];
  for (const risk of vulnerable) {
    const ageDelta = secure => Math.abs(secure.endAge - risk.endAge);
    const loadDelta = secure => Math.abs(secure.meanPressure - risk.meanPressure);
    const secure = maintained.filter(control =>
      (control.fixture.seed !== risk.fixture.seed || control.fixture.size !== risk.fixture.size ||
        control.fixture.side !== risk.fixture.side) &&
      ageDelta(control) <= 2 && loadDelta(control) <= Math.max(0.5, 0.2 * risk.meanPressure))
      .sort((a, b) => loadDelta(a) - loadDelta(b) || ageDelta(a) - ageDelta(b))[0];
    if (secure) pairs.push({ vulnerable: risk, maintained: secure });
  }

  const vulnerableRequests = pairs.filter(pair => pair.vulnerable.requested).length;
  const maintainedRequests = pairs.filter(pair => pair.maintained.requested).length;
  const matchedSeeds = new Set(pairs.map(pair => pair.vulnerable.fixture.seed)).size;
  const uniqueMaintained = new Set(pairs.map(({ maintained: row }) =>
    JSON.stringify([row.fixture, row.arm, row.acquisition]))).size;
  const status = pairs.length < 6 || matchedSeeds < 2 ? 'insufficient'
    : vulnerableRequests / pairs.length >= 2 / 3 && maintainedRequests / pairs.length <= 1 / 5 ? 'pass' : 'fail';
  return { status, recorded: recorded.length, eligible: vulnerable.length, matchedSeeds, uniqueMaintained,
    vulnerableRequests, maintainedRequests, pairs };
}

if (process.argv[2] === 'replay') {
  const [, , , archivePath, resultPath] = process.argv;
  assert(archivePath && resultPath, 'Usage: fish_wrap_renewal.mjs replay archive.json.gz result.json');
  const result = replayPressure(JSON.parse(gunzipSync(readFileSync(archivePath))));
  writeFileSync(resultPath, JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
  process.exit(0);
}

const [output, set = 'discovery', offset = '0', limit = '36', run = 'all'] = process.argv.slice(2);
assert(output && ['discovery', 'fresh'].includes(set) && ['all', 'trace'].includes(run),
  'Usage: fish_wrap_renewal.mjs output.json [discovery|fresh] [offset] [limit] [all|trace]');
const seeds = set === 'discovery' ? [181, 367, 593] : [809, 1019, 1297];
const trials = [];
const fixtures = schedules(seeds).slice(Number(offset), Number(offset) + Number(limit));
assert(fixtures.length > 0);
for (const fixture of fixtures) {
  if (run === 'trace') {
    trials.push({ fixture, trace: simulate(fixture, 'trace') });
    continue;
  }
  const baseline = simulate(fixture, 'stock');
  const sham = simulate(fixture, 'sham');
  assert.deepEqual(withoutCue(sham), withoutCue(baseline));
  const response = simulate(fixture, 'response');
  assert.deepEqual(response.firstRequest, sham.firstRequest, 'Physics must match through first request input');
  if (!sham.firstRequest) assert.deepEqual(withoutCue(response), withoutCue(baseline));
  trials.push({ fixture, stock: baseline, sham, response });
  if (trials.length % 4 === 0 || trials.length === fixtures.length) process.stderr.write(`Completed ${trials.length} matched fish fixtures\n`);
}
writeFileSync(output, JSON.stringify({ dt: 0.02, seconds: 12, trials }, null, 2) + '\n', { flag: 'wx' });
