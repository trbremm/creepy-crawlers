/** Run the shipped Feeding build and spawn functions in the spatial bench's WASM runtime.
 *  node walk/tentacle_toy/fish/feeding_grip.mjs [seconds=60] [seed=all] [arms=all] [collision|sensation]
 *  Redirect stdout to a JSON file for the ledger and selected paired traces.
 */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';
import TFISH from '../../../docs/tentacle/fishkit.js';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const read = name => readFileSync(new URL(name, assets), 'utf8');
const json = name => JSON.parse(read(name));
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return page.slice(a, b);
}
function instrument(source) {
  const before = (anchor, insert, count = 1) => {
    assert.equal(source.split(anchor).length, count + 1, anchor);
    source = source.replaceAll(anchor, () => insert + anchor);
  };
  before('const { segBall, touch, ballTouch, clash, selfClash, depthLoad, depthCurrent, contactParts, contactDetails } = sense();',
    'probe.begin(S, fb, fdof); ');
  before('if (clash) S.clash++;',
    'probe.sensors(segBall, touch, depthLoad, depthCurrent); ');
  before('if (capsuleShear && c.efc_address >= 0 && f)', 'probe.contact(d, c, s1, s2, b1, b2); ');
  before('if (A.held >= 0 && !S.ball[A.held].on) A.held = -1;',
    'if (A.held >= 0 && !S.ball[A.held].on) probe.end(A, "out-of-bounds"); ');
  before('A.held = hit; A.stageT = 0;', 'probe.catch(A, hit, kc); ');
  before('G.seg = Math.min(n - (opts.tipWrap || 2), G.seg);',
    'probe.skin(A, kc, sideT, G); ', 2);
  before('S.slipped = (S.slipped || 0) + 1;', 'probe.end(A, "slip"); ');
  before('b.noCatch = S.t + 3;', 'probe.end(A, "timeout"); ');
  before('(S.eatSegs || (S.eatSegs = new Array(n).fill(0)))', 'probe.end(A, "delivered"); ');
  before('for (let i = 0; i < TICK; i++) mj.mj_step(m, d);', 'probe.drive(); ');
  return source;
}

const library = extract('var CELL_NIN', '\nconst $ = id =>');
const tuner = extract('function makeTuner(', '\n// 3-D tentacle');
const setup = extract('let hSpatial =', '\ngroup($(\'prey\')')
  .replace(" $('kPun').textContent = PUN;", '');
function runtime(source) {
  return new Function('Spatial', 'window', 'probe', 'mjArg', 'body', 'feel', 'part', 'seed', 'count', `
    ${source}
    ${tuner}
    ${setup}
    mj = mjArg; R = body; FL = makeFeel(mj, feel); contactPart = part;
    rngS = seed; nArms = count;
    build();
    return { world: S, tick() {
      if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) spawn();
      S.step();
    } };
  `);
}
const native = runtime(library);
const startHoles = library.indexOf('function makeHoles');
const measured = runtime(library.slice(0, startHoles) + instrument(library.slice(startHoles)));
const mj = await loadMujoco();
const body = json('tent.json'), feel = json('feel.json'), part = json('contact-reflex.json').part;
const limit = Math.round(Number(process.argv[2] ?? 60) / 0.02);
const seeds = !process.argv[3] || process.argv[3] === 'all' ? [11, 29, 47] : [Number(process.argv[3])];
const counts = !process.argv[4] || process.argv[4] === 'all' ? [4, 1] : [Number(process.argv[4])];
const collisionOnly = process.argv[5] === 'collision';
const sensationOnly = process.argv[5] === 'sensation';
assert(Number.isInteger(limit) && limit > 0);
assert(seeds.every(Number.isSafeInteger) && counts.every(n => n === 1 || n === 4));

const vec = (array, start, size) => Array.from(array.subarray(start, start + size));
const r = x => Math.round(x * 1e5) / 1e5;
const distance = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));

function disableCarrierCollisions(m, arms, carrier) {
  const mask = A => 1 << (16 + A.i);
  if (arms.length === 1) {
    for (const id of carrier.gid) m.geom_conaffinity[id] &= ~mask(carrier);
    return;
  }
  // Both geoms can admit a contact. Preserve self and all non-arm contacts.
  for (const A of arms) {
    if (A === carrier) {
      const otherBits = arms.filter(B => B !== A).reduce((bits, B) => bits | mask(B), 0);
      for (const id of A.gid) m.geom_conaffinity[id] &= ~otherBits;
    } else {
      for (const id of A.gid) m.geom_conaffinity[id] &= ~mask(carrier);
    }
  }
}

function observer(variant, target, schedule) {
  const active = new Map(), episodes = [], commands = [], firstTouches = new Map();
  let world, bodies, dofs, contacts, collisions, sensory, frame = -1, fork;
  const probe = {
    episodes,
    commands,
    get fork() { return fork; },
    begin(S, fb, fdof) {
      world = S; bodies = fb; dofs = fdof;
      frame++;
      contacts = []; collisions = []; sensory = [];
    },
    contact(d, c, a, b, i, j) {
      if (!world || c.efc_address < 0) return;
      if (a && b) collisions.push({ sites: [a, b], self: a[0] === b[0] });
      for (const [site, slot] of [[a, j], [b, i]]) {
        if (!site || slot < 0 || !world.ball[slot].on) continue;
        const [arm, section] = site;
        const record = {
          arm, section, slot, gap: r(c.dist), position: vec(c.pos, 0, 3).map(r),
          constraint: r(d.efc_force[c.efc_address]),
          suction: r(d.actuator_force[world.arms[arm].S[section]]),
        };
        contacts.push(record);
        if (!world.ball[slot].touched && !firstTouches.has(slot)) firstTouches.set(slot, frame);
      }
    },
    sensors(segBall, touch, depthLoad, depthCurrent) {
      sensory = { segBall, touch, depthLoad, depthCurrent };
    },
    catch(A, slot, section) {
      const { m, d } = world;
      const body = bodies[slot], joint = m.body_jntadr[body];
      const attempt = {
        caught: frame, firstTouch: firstTouches.get(slot) ?? frame, slot, arm: A.i, section,
        mass: m.body_mass[body], radius: world.ball[slot].r, halfLength: world.ball[slot].half,
        entryPose: vec(d.qpos, m.jnt_qposadr[joint], 7), entryVelocity: vec(d.qvel, dofs[slot], 6),
        secure: null, streaks: new Array(world.n).fill(0), lastContact: null, outcome: 'censored',
        rows: [],
      };
      active.set(A.i, attempt);
      episodes.push(attempt);
    },
    skin(A, contactSection, projectedSide, G) {
      active.get(A.i).skin = { contactSection, projectedSide, nativeSection: G.seg,
        nativeSide: G.side, usedFallback: !G.field };
    },
    end(A, reason) {
      const e = active.get(A.i);
      assert(e && e.slot === A.held);
      e.outcome = reason;
      e.ended = frame;
      e.finalGapTicks = A.grip;
      e.endDistance = distance([world.ball[e.slot].x, world.ball[e.slot].y, world.ball[e.slot].z],
        [world.MOUTH[0], world.mouthDepth, world.MOUTH[1]]);
      active.delete(A.i);
    },
    drive() {
      const { m, d, arms } = world;
      // Record the actual muscle and sucker schedule, including the adaptive root gains.
      if (variant === 'baseline') {
        commands.push({
          ctrl: Array.from(d.ctrl),
          roots: arms.map(A => [m.actuator_gainprm[10 * A.R[0]], m.actuator_gainprm[10 * A.Lm[0]],
            m.qpos_spring[A.qa[0]]]),
        });
      }
      for (const [arm, e] of active) {
        const A = arms[arm], b = world.ball[e.slot];
        const sectionContacts = contacts.filter(c => c.arm === arm && c.slot === e.slot);
        const sections = new Set(sectionContacts.filter(c => c.suction > 0).map(c => c.section));
        if (sectionContacts.length) e.lastContact = frame;
        e.streaks = e.streaks.map((streak, section) => sections.has(section) ? streak + 1 : 0);
        const secureSection = e.streaks.findIndex(streak => streak >= 5);
        if (e.secure === null && secureSection >= 0) {
          e.secure = frame;
          e.secureSection = secureSection;
        }
        const isTarget = target && e.caught === target.caught && e.slot === target.slot && arm === target.arm;
        const forceStart = variant === 'passive-at-catch' ? target?.caught : target?.secure;
        const forceOffset = 6 * bodies[e.slot];
        const fishForce = vec(d.xfrc_applied, forceOffset, 3);
        // Keep the fish and its capsule in the exact entry state, including its momentum.
        // Only the swim force applied to this fish becomes zero.
        if (isTarget && frame >= forceStart) {
          if (!fork) {
            fork = createHash('sha256').update(JSON.stringify([
              d.time, Array.from(d.qpos), Array.from(d.qvel), Array.from(d.ctrl), fishForce,
            ])).digest('hex');
            if (variant === 'collision') disableCarrierCollisions(m, arms, A);
          }
          if (variant !== 'witness' && variant !== 'collision') {
            d.xfrc_applied.fill(0, forceOffset, forceOffset + 6);
          }
          if (variant === 'fixed' && frame <= target.ended) {
            d.ctrl.set(schedule[frame].ctrl);
            for (const B of arms) {
              const [right, left, spring] = schedule[frame].roots[B.i];
              m.actuator_gainprm[10 * B.R[0]] = right;
              m.actuator_gainprm[10 * B.Lm[0]] = left;
              m.qpos_spring[B.qa[0]] = spring;
            }
          }
        }
        const section = e.secureSection ?? e.section;
        const pos = [b.x, b.y, b.z];
        const mouth = [world.MOUTH[0], world.mouthDepth, world.MOUTH[1]];
        const reflex = A.depth.reflex[section];
        // Triangle inequality for a retained capsule section. This deliberately
        // allows straight extension, any joint direction and the outermost contact.
        const patchBound = distance(A.P3[0], mouth) - (section + 1) * 1.6 / world.n
          - m.geom_size[3 * A.gid[section]] - e.halfLength;
        e.rows.push({
          frame, held: A.held, stage: A.stage, stageTick: A.stageT, gapTicks: A.grip,
          pos: pos.map(r), mouthDistance: r(distance(pos, mouth)), target: A.tgt.map(r),
          contact: sectionContacts, collisions: collisions.filter(c => c.sites.some(([a]) => a === arm)),
          fishForce: fishForce.map(r), appliedForce: vec(d.xfrc_applied, forceOffset, 3).map(r),
          fishVelocity: vec(d.qvel, dofs[e.slot], 3).map(r),
          section, adhesionCommand: A.S.map(i => d.ctrl[i]), patchBound: r(Math.max(0, patchBound)),
          sectionAngles: [d.qpos[A.qa[section]], d.qpos[A.depth.qa[section]]].map(r),
          sectionVelocity: [d.qvel[A.dof[section]], d.qvel[A.depth.dof[section]]].map(r),
          torque: sensationOnly ? A.dof.map((dof, k) =>
            [d.qfrc_actuator[dof], d.qfrc_actuator[A.depth.dof[k]]]) : null,
          sectionDrive: [A.R[section], A.Lm[section], A.depth.pos[section], A.depth.neg[section]]
            .map(i => r(d.ctrl[i])),
          tip: A.P3[world.n].map(r), sectionPoint: A.P3[section + 1].map(r),
          sensors: {
            sectionTouch: sensory.touch[arm].map(load => Math.tanh(load / 5)),
            assignedSlots: sensory.segBall[arm],
            skin: A.G ? { section: A.G.seg, side: A.G.side,
              field: A.G.field ? Array.from(A.G.field, r) : null } : null,
            depthLoad: r(sensory.depthLoad[arm][section]),
            depthCurrent: r(sensory.depthCurrent[arm][section]),
            depthAction: reflex.last, depthCharge: reflex.inputCharge.map(r),
          },
        });
      }
      for (const slot of firstTouches.keys()) if (!world.ball[slot].on) firstTouches.delete(slot);
    },
  };
  return probe;
}

function simulate(seed, count, ticks, variant, target, schedule) {
  const probe = observer(variant, target, schedule);
  const make = variant === 'native' ? native : measured;
  const { world, tick } = make(Spatial, { TFISH }, probe, mj, body, feel, part, seed, count);
  const hash = createHash('sha256');
  try {
    for (let frame = 0; frame < ticks; frame++) {
      tick();
      assert(Math.abs(world.t - world.d.time) < 1e-6, 'The physics clock reset');
      for (const state of [world.d.qpos, world.d.qvel, world.d.ctrl]) {
        hash.update(new Uint8Array(state.buffer, state.byteOffset, state.byteLength));
      }
      hash.update(JSON.stringify([world.eaten, world.dropped, world.slipped, world.fishTouched,
        world.arms.map(A => [A.held, A.stage, A.grip, A.kc])]));
    }
    return {
      hash: hash.digest('hex'), fork: probe.fork, episodes: probe.episodes, commands: probe.commands,
      stats: {
        fishTouched: world.fishTouched, escaped: world.escaped, passed: world.passed,
        eaten: world.eaten, dropped: world.dropped, slips: world.slipped ?? 0,
        catches: world.arms.reduce((sum, A) => sum + A.catches, 0),
        skin: world.touchStat, depth: world.depthStats,
      },
    };
  } finally { world.free(); }
}

const identifies = (a, b) => a.caught === b.caught && a.arm === b.arm && a.slot === b.slot;
function summary(e) {
  const { rows, streaks, entryPose, entryVelocity, ...info } = e;
  const first = rows[0], last = rows.at(-1);
  const mouthDistances = rows.map(row => row.mouthDistance);
  return { ...info, initialDistance: first?.mouthDistance, finalRecordedDistance: last?.mouthDistance,
    closestDistance: rows.length ? Math.min(...mouthDistances) : null,
    peakThrust: rows.length ? Math.max(...rows.map(row => Math.hypot(...row.appliedForce))) : null,
    collidingFrames: rows.filter(row => row.collisions.length).length,
    firstCollision: rows.find(row => row.collisions.length)?.frame,
    firstGap: rows.find(row => row.gapTicks > 0)?.frame,
    lastAdheringContact: rows.findLast(row => row.contact.some(c => c.suction > 0))?.frame,
    patchLowerBound: last?.patchBound,
    peakSkinSection: first?.sensors.skin?.section,
  };
}
function replaySensations(e) {
  if (e.secure === null) return { ...summary(e), assessed: false };
  const rows = e.rows.filter(row => row.frame >= e.secure);
  const pressure = (row, neighbours) => {
    const center = e.secureSection;
    return row.sensors.sectionTouch.some((load, k) => Math.abs(k - center) <= neighbours && load > 0);
  };
  const loss = e.outcome === 'slip' ? e.lastContact + 1 : null;
  const assess = alerts => ({
    first: alerts[0] ?? null,
    early: alerts.filter(tick => loss !== null && tick < loss).length,
    duringLoss: alerts.find(tick => loss !== null && tick >= loss) ?? null,
    duringFishContact: alerts.filter(tick => rows[tick - e.secure].contact.length > 0).length,
  });
  const pressureAlerts = neighbours => rows.slice(1).filter((row, i) =>
    !pressure(rows[i], neighbours) && !pressure(row, neighbours)).map(row => row.frame);
  const torque = e.rows.map(row => Math.hypot(...row.torque[e.secureSection]));
  const torqueAlerts = rows.filter(row => {
    const i = row.frame - e.caught;
    if (i < 3) return false;
    const median = torque.slice(i - 3, i).sort((a, b) => a - b)[1];
    return torque[i] < median * 0.5;
  }).map(row => row.frame);
  const end = loss ?? rows.at(-1)?.frame;
  const evidence = rows.filter(row => Math.abs(row.frame - end) <= 3).map(row => ({
    frame: row.frame, pressure: row.sensors.sectionTouch.slice(Math.max(0, e.secureSection - 1),
      e.secureSection + 2), torque: row.torque[e.secureSection].map(r), angle: row.sectionAngles,
    velocity: row.sectionVelocity, contactSections: row.contact.map(c => c.section),
    grip: row.gapTicks, mouthDistance: row.mouthDistance,
  }));
  return {
    ...summary(e), assessed: true, loss,
    local: assess(pressureAlerts(0)), nearby: assess(pressureAlerts(1)),
    torque: assess(torqueAlerts),
    torqueJustBeforeLoss: loss === null ? null : torqueAlerts.filter(t => t >= loss - 3 && t < loss),
    evidence,
  };
}
function compare(seed, count, baseline, target) {
  // Verify a same-state fork using live inputs before removing just the selected fish's force.
  const early = target.secure === null;
  const variants = collisionOnly ? ['collision'] : early ? ['passive-at-catch'] : ['feedback', 'fixed'];
  const start = early ? target.caught : target.secure;
  const witness = simulate(seed, count, start + 1, 'witness',
    { ...target, secure: start }, baseline.commands);
  assert(witness.fork);
  const paired = variants.map(variant => {
    const ticks = variant === 'fixed' ? target.ended + 1 : Math.min(limit, target.caught + 303);
    const control = simulate(seed, count, ticks, variant, target, baseline.commands);
    assert.equal(control.fork, witness.fork, 'Intervention did not start in the matched physics state');
    const episode = control.episodes.find(e => identifies(e, target));
    return { variant, description: summary(episode), rows: episode.rows };
  });
  return { start, fork: witness.fork, baseline: summary(target), entryPose: target.entryPose,
    entryVelocity: target.entryVelocity, rows: target.rows, paired };
}

const result = [];
for (const count of counts) for (const seed of seeds) {
  const baseline = simulate(seed, count, limit, 'baseline');
  const reference = simulate(seed, count, limit, 'native');
  assert.equal(reference.hash, baseline.hash, 'Measurement changed the shipped game');
  assert.equal(baseline.episodes.length, baseline.stats.catches);
  const completed = baseline.episodes.filter(e => e.ended < limit);
  const secureLoss = completed.find(e => e.secure !== null && e.outcome === 'slip');
  const weakLoss = completed.find(e => e.secure === null && e.outcome === 'slip');
  const timeout = completed.find(e => e.secure !== null && e.outcome === 'timeout');
  const cases = sensationOnly ? [] : collisionOnly ? [timeout] : [secureLoss, weakLoss, timeout];
  const comparisons = cases.filter(Boolean)
    .map(e => compare(seed, count, baseline, e));
  result.push({ count, seed, seconds: limit * 0.02, hash: baseline.hash,
    stats: baseline.stats, ledger: baseline.episodes.map(sensationOnly ? replaySensations : summary), comparisons });
  console.error(`${count} arms, seed ${seed}: ${baseline.stats.catches} catches, ${baseline.stats.eaten} deliveries`);
}
console.log(JSON.stringify(result));
