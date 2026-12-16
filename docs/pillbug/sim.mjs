import '../bodygen/cards.js';
import '../bodygen/grow.js';
import '../bodygen/davinci.js';
import { C, Crawler } from './crawler.mjs';
import { scentEye } from './lamina.mjs';
import { frozenBoard } from './board.mjs';
import { createTwin, DEFAULT } from '../sphero/twin.mjs';
import { createSpatialTwin, level } from '../sphero/spatial.mjs';
import { motorModel } from '../bolt/recall/motor-energy.js';
import { gapCourse } from './gap.mjs';
import { slidePastStones, stonesFor, unevenGround, whiskerPressure } from './terrain.mjs';

export const WIDTH = DEFAULT.width;
export const HEIGHT = DEFAULT.height;
export const DT = C.DT;
export const shellPlan = globalThis.DaVinci.build(globalThis.DaVinciCards.pillbug);
export const WALK_UNIT = shellPlan.unit_m;
export const ARRIVAL = 0.085;
// Rates use fractions of a full reserve, per metre or per full shell closure.
// Rolling pays BOLT's motor bill (owner 12-13: "a second order, and inertia"): electrical work
// of the two drive motors pushing the shell's mass, from BOLT's own motor model
// (docs/bolt/recall/motor-energy.js). rollJoule converts joules to reserve; it is calibrated so
// steady rolling on smooth flat ground costs what the old flat rate (0.095 per metre) did.
// roll and rough are the old flat rates, kept for the 'flat' cost model only.
export const ENERGY = Object.freeze({ curl: 0.045, walk: 0.19, roll: 0.095, rough: 0.075, rollJoule: 1.54, recharge: 0.16 });

// Drive power of the shell's two motors for one twin tick. The twin's motor term is the
// acceleration the motors ask of the ball (before gravity); force = mass x that. Each motor
// carries half: current = force / (2k), electrical power = I^2 R + F.v / 2, no regeneration.
export function motorForce(config, velocity, command, surfaceDrag = 0) {
  const speed = Math.min(Math.max(command.speed, 0), config.maxSpeed);
  const desired = [speed * Math.cos(command.heading), speed * Math.sin(command.heading)];
  const drag = config.rollingDrag + surfaceDrag;
  const want = [(desired[0] - velocity[0]) / config.motorTau, (desired[1] - velocity[1]) / config.motorTau];
  let net = [want[0] - drag * velocity[0], want[1] - drag * velocity[1]];
  const size = Math.hypot(...net);
  if (size > config.traction) net = net.map(v => v * config.traction / size);
  return [config.mass * (net[0] + drag * velocity[0]), config.mass * (net[1] + drag * velocity[1])];
}

export function rollWatts(config, velocity, command, surfaceDrag = 0, model = motorModel) {
  const force = motorForce(config, velocity, command, surfaceDrag);
  const k = model.backEmfVoltsPerMetrePerSecond;
  const each = Math.hypot(...force) / 2 / k;
  const mechanical = (force[0] * velocity[0] + force[1] * velocity[1]) / 2;
  return 2 * Math.max(0, each * each * model.windingOhms + mechanical);
}
// Local budgets used by pillbug/budget-probe.mjs and the toy's "Load sense" (log 2026-12-13 15:08).
// Hand-set: refill is about 1.5x each part's flat cruise draw (drive .11/s, legs .025/s).
export const LOCAL_BUDGET = Object.freeze({
  capacity: Object.freeze({ legs: 0.06, drive: 0.2 }), refill: Object.freeze({ legs: 0.04, drive: 0.15 }),
  floor: 0.1, loadTau: 1.0,
});
// Toy modes: 'off' one body reserve; 'shell' the drive passes up its load; 'shared' legs too.
export function loadSense(mode) {
  if (mode !== 'shell' && mode !== 'shared') return {};
  return { legClimb: true, budgets: { ...LOCAL_BUDGET, cascade: 'load', legLoad: mode === 'shared' } };
}
const MARGIN = 0.12;
const TURN = 2 * Math.PI;
const SCENT_ARM = 0.045;
const FULL_POWER_RESERVE = 0.05;
export const FEELER_ARM = 0.24;
export const FEELER_SPREAD = 0.046;
const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));
const norm = v => Math.hypot(...v);

export function course(kind = 'mixed', seed = 12, aperture) {
  if (kind === 'gap') return gapCourse(aperture, seed);
  const offset = (Math.sin(seed * 19.73) + 1) / 2;
  const start = [0.25, 0.68 + offset * 0.29], heading = (offset - 0.5) * 0.46;
  if (kind === 'uneven' || kind === 'stones' || kind === 'spatial') {
    const stones = kind !== 'uneven' ? stonesFor(seed, start, [2.55, 0.82]) : [];
    const ground = unevenGround(seed);
    if (kind === 'spatial') {
      return { kind, start, heading, stones, roughness: ground.roughness, spatial: true,
        height: ([x, y]) => 0.08 * Math.exp(-((x - 1.50) ** 2) / 0.53) + 0.25 * ground.height([x, y]) };
    }
    return { kind, start, heading, stones, ...ground };
  }
  if (kind === 'hills') {
    // Smooth rolling hills on bare ground: two mounds and a hollow, no gravel.
    // Same frozen parts as the hillside; only the ground shape is new.
    const bump = ([x, y], cx, cy, h, r) => h * Math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r);
    const height = point => bump(point, 1.15, 0.72, 0.10, 0.14) + bump(point, 2.00, 1.10, 0.12, 0.18)
      - bump(point, 1.70, 0.50, 0.06, 0.10);
    return { kind, start, heading, stones: [], roughness: () => 0, spatial: true, height };
  }
  if (kind === 'ramp') {
    // One long smooth climb up to a plateau that holds the shelter (energy line, 12-13).
    // The seed sets the rise (0.10 to 0.22 m over 1.1 m), so worlds differ in steepness.
    const rise = 0.10 + 0.12 * ((Math.sin(seed * 7.31) + 1) / 2);
    const height = ([x]) => { const u = clamp((x - 0.95) / 1.1); return rise * u * u * (3 - 2 * u); };
    return { kind, rise, start, heading, stones: [], roughness: () => 0, spatial: true, height };
  }
  const stripe = kind === 'gravel' ? [0, WIDTH] : [0.98 + offset * 0.10, 1.65 + offset * 0.10];
  const roughness = ([x]) => kind !== 'smooth' && x >= stripe[0] && x <= stripe[1] ? 1 : 0;
  return { kind, stripe, roughness, start, heading, stones: [] };
}

function mount([x, y], heading, forward, lateral) {
  const c = Math.cos(heading), s = Math.sin(heading);
  return [x + c * forward - s * lateral, y + s * forward + c * lateral];
}

function shelterField([x, y], [sx, sy]) {
  const radius = Math.hypot(x - sx, y - sy);
  return { scent: Math.exp(-radius), cover: radius <= ARRIVAL ? 1 : 0 };
}

export function receptors(world, field, position, heading, feelers) {
  const scent = (forward, lateral) => field(mount(position, heading, forward, lateral)).scent;
  const texture = (forward, lateral) => world.roughness(mount(position, heading, forward, lateral));
  const contact = texture(0, 0);
  const nose = field(position);
  return {
    scent: nose.scent,
    cover: nose.cover,
    gradient: [scent(SCENT_ARM, 0) - scent(-SCENT_ARM, 0),
      scent(0, SCENT_ARM) - scent(0, -SCENT_ARM)],
    contact,
    whiskers: whiskerPressure(world.stones ?? [], position, heading),
    tips: feelers ? [texture(FEELER_ARM, FEELER_SPREAD), texture(FEELER_ARM, -FEELER_SPREAD)]
      : [contact, contact],
  };
}

export function createPillbug({ world = course(), goal = [2.55, 0.82],
  feelers = true, need = 0.8, energy = 0.84, rollCost = 'flat', seed = 1, density = 16, clockAngle = 0,
  board = frozenBoard(seed, density), avoid = true, scentMode = 'off', mind = null,
  budgets = null, legClimb = false, brain = null } = {}) {
  // brain: an alternative want layer (docs/pillbug/designed.mjs). It writes the seek and roll wants and the
  // steer; the frozen shell, drive and leg reflexes follow them as they follow the board's own wants.
  const walker = globalThis.BodyGen.walker(shellPlan, Crawler);
  const stones = world.stones ?? [];
  if (world.height) {
    walker.grip = () => {
      const centre = walker.pos.map(x => x * WALK_UNIT);
      const middle = world.height(centre);
      return walker.feet().map(([forward, lateral], leg) => {
        const foot = mount(centre, walker.th, forward * WALK_UNIT, lateral * WALK_UNIT);
        const rise = (world.height(foot) - middle) / WALK_UNIT;
        return clamp((0.5 + rise - walker.h[leg]) / 0.2) * (1 - 0.23 * world.roughness(foot));
      });
    };
  }
  let position = [...world.start], heading = world.heading, velocity = [0, 0];
  let phase = clockAngle, spin = 0, curl = 0, turnAway = 0, twin;
  let rotation = [1, 0, 0, 0], acceleration = [0, 0];
  let time = 0, arrivedAt = null, destination;
  let distanceWalked = 0, distanceRolled = 0, gravelRolled = 0, switches = 0, stoneContacts = 0, heightClimbed = 0, rollJoules = 0;
  const energySpent = { curl: 0, walk: 0, roll: 0 };
  energy = clamp(energy);
  let sensed, wants, reflexes, echo = null, effort = 0, designed = null, moved = 0, lastMove = [0, 0], accel = [0, 0], lastHeading = null, turned = 0;
  let eye, lastScent, ticks = 0, change = 0, influence = 0;
  const local = budgets ? { legs: 1, drive: 1 } : null;
  const strain = part => local ? 1 - local[part] : 0;
  let load = 0, lastLoad = 0, walkLoad = 0;
  const partPower = part => local ? clamp(local[part] / budgets.floor) * clamp(energy / FULL_POWER_RESERVE)
    : clamp(energy / FULL_POWER_RESERVE);
  setGoal(goal);

  // Pitch as the shell's own inertial unit feels it: the ground's slope along the heading (+ = uphill).
  function tilt() {
    if (!world.height) return 0;
    const ahead = mount(position, heading, 0.02, 0), behind = mount(position, heading, -0.02, 0);
    return (world.height(ahead) - world.height(behind)) / 0.04;
  }

  function spend(kind, requested) {
    const paid = Math.min(energy, requested);
    energy -= paid;
    energySpent[kind] += paid;
    return paid;
  }

  // Low reserve limits actuator power in either gait.
  const motorPower = () => clamp(energy / FULL_POWER_RESERVE);

  // Local budgets (owner 12-13: "Energy budget should be local too (to each part) and cascade
  // to the decision"). Opt-in; null keeps the single body reserve. Each actuator group works
  // from its own small store (capacity in reserve units), which refills from the body reserve
  // at a fixed rate. A part whose store runs low loses power (as the body does near empty), and
  // its strain (1 - store) can be passed up to the roll want: budgets.cascade is
  //   'none'    stores limit power only; the want sees the body reserve as before;
  //   'fatigue' every strain joins the want's tiredness port (max with 1 - reserve);
  //   'resist'  leg strain joins tiredness, drive strain joins the ground-texture port
  //             (the frozen want's trained meaning: "the ground fights the shell");
  //   'load'    like 'resist', but what the drive passes up is its LOAD, a second-order sense:
  //             the push its motors make minus the push spent on the shell's own inertia
  //             (mass x measured acceleration) and on rolling drag, as a fraction of full
  //             traction. Slowing down does not relieve it, unlike store strain. The drive
  //             keeps it as a leaky trace (time constant budgets.loadTau s), also while idle.
  //             With budgets.legLoad the walking legs feed the same trace with their own lift.
  // Both joins are hand wiring into ports the frozen want already has: declared scaffolds.
  function draw(part, kind, requested) {
    if (!local) return spend(kind, requested);
    const capacity = budgets.capacity[part];
    const paid = Math.min(local[part] * capacity, requested);
    local[part] -= paid / capacity;
    energySpent[kind] += paid;
    return paid;
  }
  function refill() {
    for (const part of Object.keys(local)) {
      const capacity = budgets.capacity[part];
      const flow = Math.min(budgets.refill[part] * DT, (1 - local[part]) * capacity, energy);
      energy -= flow;
      local[part] += flow / capacity;
    }
  }

  function setGoal(point) {
    destination = [clamp(point[0], MARGIN, WIDTH - MARGIN), clamp(point[1], MARGIN, HEIGHT - MARGIN)];
    arrivedAt = null;
    eye = undefined;
    brain?.reset();
    ticks = change = influence = 0;
    sample();
  }

  function sample() {
    sensed = receptors(world, point => shelterField(point, destination), position, heading, feelers);
    const { scent, cover, contact, tips } = sensed;
    const [seek] = board.seek(scent, need, cover);
    let tired = 1 - energy, ground = (tips[0] + tips[1]) / 2;
    if (local && budgets.cascade === 'fatigue') tired = Math.max(tired, strain('legs'), strain('drive'));
    if (local && budgets.cascade === 'resist') {
      tired = Math.max(tired, strain('legs'));
      ground = Math.max(ground, strain('drive'));
    }
    if (local && budgets.cascade === 'load') {
      tired = Math.max(tired, strain('legs'));
      ground = Math.max(ground, load);
    }
    const [roll] = board.roll(scent, need, tired, ground, contact);
    if (scentMode !== 'off') {
      if (!eye) {
        eye = scentEye(scent);
        lastScent = scent;
      } else if (++ticks === Math.round(.5 / DT)) {
        ticks = 0;
        const signal = eye(scent);
        change = scentMode === 'exact' ? clamp(2.4 * (scent - lastScent), -1, 1) : signal;
        lastScent = scent;
      }
    }
    // Experimental join at the want port. Leave decisive roll and walk choices alone.
    const p = clamp(roll);
    const sign = scentMode === 'reverse' ? -1 : scentMode === 'silent' ? 0 : 1;
    influence = sign * .65 * change * 4 * p * (1 - p);
    wants = { seek: clamp(seek), roll: clamp(p + influence) };
    if (brain) {
      designed = brain.step(sensed, { energy, need, curl, rolling: Boolean(twin), moved, speed: norm(velocity), tilt: tilt(), accel, turned });
      wants = { seek: clamp(designed.seek), roll: clamp(designed.roll) };
    }
    sensed.scentChange = change;
    sensed.rollShift = wants.roll - p;
    const [shell] = board.shell(wants.roll, curl, norm(velocity) / DEFAULT.maxSpeed);
    const [drive] = board.drive(wants.roll, wants.seek);
    reflexes = { shell: clamp(shell, -1, 1), drive: clamp(drive) };
  }

  function walk(steer, power) {
    const actions = walker.side.map((side, leg) => {
      // The half turn joins opposite sides to the same phase ring. Reflection
      // changes the steering sign and preserves the swing/lift readout axes.
      const angle = (brain?.phase ? brain.phase() : phase) - Math.floor(leg / 2) * Math.PI * 0.66 + (side < 0 ? Math.PI : 0);
      const [swing, lift] = board.leg(Math.cos(angle), Math.sin(angle), side * steer / Math.PI);
      return [power * (swing - walker.a[leg]) / (C.VA * DT),
        power * (lift - walker.h[leg]) / (C.VH * DT)];
    });
    walker.pos = position.map(x => x / WALK_UNIT);
    walker.th = heading;
    walker.step(actions);
    heading = Math.atan2(Math.sin(walker.th), Math.cos(walker.th));
    const proposed = [
      clamp(walker.pos[0] * WALK_UNIT, DEFAULT.radius, WIDTH - DEFAULT.radius),
      clamp(walker.pos[1] * WALK_UNIT, DEFAULT.radius, HEIGHT - DEFAULT.radius),
    ];
    const contact = slidePastStones(position, proposed, stones);
    position = contact.position;
    stoneContacts += contact.contacts;
  }

  function roll(steer) {
    const command = { speed: DEFAULT.maxSpeed * reflexes.drive * partPower('drive') * Math.abs(echo?.gainNow ?? 1), heading: heading + steer };
    const { observeEvery, dt } = twin.config;
    let travelled = 0, roughTravel = 0, climbed = 0, joules = 0, pushedBack = 0;
    for (let tick = 0; tick < observeEvery; tick++) {
      const { position: current, velocity: before } = twin.snapshot().robot;
      const surfaceDrag = 50 * world.roughness(current);
      joules += rollWatts(twin.config, before, command, surfaceDrag) * dt;
      if (world.spatial) twin.step(command);
      else twin.step(command, { surfaceDrag });
      const { position: next, velocity: after } = twin.snapshot().robot;
      if (local) {
        // Second-order load: motor push - inertia - drag, along the way the shell is going.
        const { mass, rollingDrag, traction } = twin.config;
        const push = motorForce(twin.config, before, command, surfaceDrag);
        const residual = push.map((f, i) => f - mass * (after[i] - before[i]) / dt
          - mass * (rollingDrag + surfaceDrag) * before[i]);
        const way = norm(before) > 0.02 ? before.map(v => v / norm(before)) : [Math.cos(command.heading), Math.sin(command.heading)];
        pushedBack += Math.max(0, residual[0] * way[0] + residual[1] * way[1]) / (mass * traction) / observeEvery;
      }
      const middle = next.map((value, i) => (value + current[i]) / 2);
      const distance = Math.hypot(next[0] - current[0], next[1] - current[1]);
      travelled += distance;
      roughTravel += distance * world.roughness(middle);
      if (world.height) climbed += Math.max(0, world.height(next) - world.height(current));
    }
    const next = twin.observe();
    position = next.position;
    velocity = next.velocity;
    acceleration = next.acceleration;
    if (world.spatial) rotation = twin.pose().rotation;
    if (norm(velocity) > 0.015) heading = Math.atan2(velocity[1], velocity[0]);
    lastLoad = pushedBack;
    spin = (spin + norm(velocity) * observeEvery * dt / DEFAULT.radius) % TURN;
    distanceRolled += travelled;
    gravelRolled += roughTravel;
    draw('drive', 'roll', rollCost === 'flat' ? ENERGY.roll * travelled + ENERGY.rough * roughTravel : joules * ENERGY.rollJoule);
    heightClimbed += climbed;
    rollJoules += joules;
  }

  function step() {
    time += DT;
    const old = position;
    if (avoid) {
      const [frontLeft, frontRight, sideLeft, sideRight] = sensed.whiskers;
      const left = Math.max(frontLeft, sideLeft), right = Math.max(frontRight, sideRight);
      const clock = Math.sin(phase);
      const [direct] = board.avoid(left, right, turnAway, clock);
      const [mirror] = board.avoid(right, left, -turnAway, -clock);
      const [rest] = board.avoid(0, 0, turnAway, clock);
      const [restMirror] = board.avoid(0, 0, -turnAway, -clock);
      // The paired receivers cancel their unloaded response. A passive
      // leaky state carries the remaining signal between touch samples.
      turnAway = clamp(0.972 * turnAway + (direct - rest - mirror + restMirror) / 12, -1, 1);
    }
    if (mind) echo = mind(sensed.scent, sensed.cover, effort);
    const direction = Math.atan2(sensed.gradient[1], sensed.gradient[0]) + 2.05 * turnAway + (echo?.gainNow < 0 ? Math.PI : 0);
    const steer = brain ? designed.steer : Math.atan2(Math.sin(direction), Math.cos(direction));
    const usedRoll = Boolean(twin);
    if (usedRoll) roll(steer);

    // Closing the shell spends energy before the sphere can roll.
    const nextCurl = clamp(curl + DT * 5 * reflexes.shell);
    if (nextCurl > curl) {
      const cost = ENERGY.curl * (nextCurl - curl);
      const paid = spend('curl', cost);
      curl = paid === cost ? nextCurl : curl + paid / ENERGY.curl;
    } else curl = nextCurl;
    if (usedRoll && curl < 1) {
      stoneContacts += twin.contactCount('stone');
      twin = undefined;
    }
    if (!usedRoll && curl === 1) {
      twin = world.spatial ? createSpatialTwin({ start: position, velocity, stones,
        height: world.height, roughness: world.roughness, spin: rotation }) : createTwin({ start: position, velocity, stones });
      switches++;
    }

    // Static muscle friction gives small commands a physical dead band.
    const power = clamp((wants.seek - 0.065) / 0.45) * partPower('legs') * Math.abs(echo?.gainNow ?? 1);
    if (mind) effort = usedRoll ? reflexes.drive * motorPower() * Math.abs(echo.gainNow)
      : curl === 0 ? power : 0;
    phase = (phase + TURN * 2.8 * DT * power) % TURN;
    if (!usedRoll && curl === 0 && power > 0) walk(steer, power);

    const move = position.map((x, i) => x - old[i]);
    moved = norm(move);
    // Accelerometer: the body's own change of velocity over the tick, in the body frame [forward, lateral].
    const kick = move.map((x, i) => (x - lastMove[i]) / (DT * DT));
    accel = [kick[0] * Math.cos(heading) + kick[1] * Math.sin(heading), -kick[0] * Math.sin(heading) + kick[1] * Math.cos(heading)];
    lastMove = move;
    // Gyro: how far the body turned this tick.
    turned = lastHeading === null ? 0 : Math.atan2(Math.sin(heading - lastHeading), Math.cos(heading - lastHeading));
    lastHeading = heading;
    if (!usedRoll) {
      velocity = move.map(x => x / DT);
      const travelled = norm(move);
      distanceWalked += travelled;
      // legClimb: legs pay the lift too (m g h at the same joule rate as the drive motors,
      // efficiency 1: a lower bound), so neither gait climbs for free.
      const rise = world.height ? Math.max(0, world.height(position) - world.height(old)) : 0;
      if (legClimb) heightClimbed += rise;
      draw('legs', 'walk', ENERGY.walk * travelled + (legClimb ? ENERGY.rollJoule * DEFAULT.mass * 9.81 * rise : 0));
      // budgets.legLoad: the legs report the lift they make, in the drive's unit (the
      // uphill pull of gravity as a fraction of the shell's full push).
      if (local && budgets.legLoad && travelled > 1e-6) walkLoad = 9.81 * rise / travelled / DEFAULT.traction;
    }

    // Body reservoirs exchange with exposure and shelter contact.
    need = clamp(need + DT * (0.024 * (1 - sensed.cover) - 0.55 * sensed.cover));
    energy = Math.min(1, energy + ENERGY.recharge * DT * sensed.cover);
    if (local) {
      refill();
      // The drive's load trace: follows the felt load while rolling, fades while idle.
      load += (DT / budgets.loadTau) * ((usedRoll ? lastLoad : walkLoad) - load);
      walkLoad = 0;
    }
    sample();

    // Observer only. Arrival never feeds a sense, desire or motor port.
    if (arrivedAt === null && sensed.cover && !twin && curl === 0 && norm(velocity) <= 0.12) arrivedAt = time;
  }

  function pose() {
    const ground = world.height ?? level;
    const contacts = walker.feet().map(([x, y], i) => {
      const point = mount(position, heading, x * WALK_UNIT, y * WALK_UNIT);
      return [...point, ground(point) + Math.max(0, walker.h[i] - 0.45) * WALK_UNIT];
    });
    if (twin && world.spatial) return { ...twin.pose(), feet: contacts };
    const weight = walker.grip();
    const [front, back, left, right] = [[0, 1, 2, 3], [10, 11, 12, 13],
      [0, 2, 4, 6, 8, 10, 12], [1, 3, 5, 7, 9, 11, 13]].map(group => {
      const total = group.reduce((sum, i) => sum + weight[i], 0);
      return total ? group.reduce((sum, i) => sum + weight[i] * ground(contacts[i]), 0) / total : ground(position);
    });
    const up = [-(front - back) / 0.15, -(left - right) / 0.09, 1];
    const horizontal = mount([0, 0], heading, up[0], up[1]);
    return { center: [...position, ground(position) + 0.05 - 0.014 * curl],
      normal: [...horizontal, 1].map(value => value / Math.hypot(...up)), feet: contacts, rotation };
  }

  function snapshot() {
    const posture = twin ? 'roll' : curl === 0 ? 'walk' : reflexes.shell > 0 ? 'curl' : 'uncurl';
    return {
      time, position: [...position], pose: pose(), acceleration: [...acceleration], heading, spin, curl, posture, arrivedAt,
      goal: [...destination], distance: Math.hypot(position[0] - destination[0], position[1] - destination[1]),
      speed: norm(velocity), need, energy, energySpent: { ...energySpent },
      senses: { ...sensed, gradient: [...sensed.gradient], tips: [...sensed.tips], whiskers: [...sensed.whiskers] },
      echo: echo && { ...echo },
      wants: { ...wants }, reflexes: { ...reflexes, turnAway },
      feet: walker.feet(), hips: walker.hip.map(p => [...p]), lift: [...walker.h],
      grown: brain?.report ? brain.report() : null,
      local: local && { ...local, load }, distanceWalked, distanceRolled, gravelRolled, switches, heightClimbed, rollJoules,
      stoneContacts: stoneContacts + (stones.length && twin ? twin.contactCount('stone') : 0),
    };
  }
  return { step, snapshot, setGoal };
}
