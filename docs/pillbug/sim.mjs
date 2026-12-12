import { C, Crawler } from './crawler.mjs';
import { createTwin, DEFAULT } from '../sphero/twin.mjs';

export const WIDTH = DEFAULT.width;
export const HEIGHT = DEFAULT.height;
export const DT = C.DT;
export const WALK_UNIT = 0.036;
export const ARRIVAL = 0.085;
const MARGIN = 0.12;
const TURN = 2 * Math.PI;
const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));
const wrap = angle => Math.atan2(Math.sin(angle), Math.cos(angle));
const norm = v => Math.hypot(...v);

export function course(kind = 'mixed', seed = 12) {
  const offset = (Math.sin(seed * 19.73) + 1) / 2;
  const stripe = kind === 'gravel' ? [0, WIDTH] : [0.98 + offset * 0.10, 1.65 + offset * 0.10];
  const roughness = ([x]) => kind !== 'smooth' && x >= stripe[0] && x <= stripe[1] ? 1 : 0;
  return { kind, stripe, roughness, start: [0.25, 0.68 + offset * 0.29], heading: (offset - 0.5) * 0.46 };
}

// All cues are dimensionless except distance (m) and speed (m/s).
// The independent wants leave choice, steering and transition timing to the body.
export function travelWants({ distance, ahead, speed, urgency, energy }) {
  const range = clamp((distance - 0.20) / 0.70);
  const close = clamp((0.52 - distance) / 0.36);
  const conserve = 1 - energy;
  return {
    walk: clamp(0.35 + 0.43 * ahead + 0.38 * close),
    roll: clamp((1 - ahead) * range *
      (0.25 + 0.45 * urgency + 0.30 * conserve + 0.10 * clamp(speed / 0.60))),
  };
}

export function previewRoughness(world, position, bearing, distance, speed) {
  const reach = Math.min(distance, 0.25 + 0.12 * speed);
  let rough = world.roughness(position);
  for (let i = 1; i <= 8; i++) {
    const d = reach * i / 8;
    rough = Math.max(rough, world.roughness([
      position[0] + d * Math.cos(bearing), position[1] + d * Math.sin(bearing),
    ]));
  }
  return rough;
}

export function createPillbug({ world = course(), goal = [2.55, 0.82],
  mode = 'auto', lookAhead = true, urgency = 0.8, energy = 0.84 } = {}) {
  const walker = new Crawler(14, 0.95);
  let position = [...world.start], heading = world.heading, velocity = [0, 0];
  let phase = 0, spin = 0, curl = 0, posture = 'walk', desired = 'walk', twin;
  let time = 0, arrived = false, arrivedAt = null;
  let distanceWalked = 0, distanceRolled = 0, gravelRolled = 0, switches = 0;
  let destination, wants, sensed;
  setGoal(goal);

  function setGoal(point) {
    destination = [clamp(point[0], MARGIN, WIDTH - MARGIN), clamp(point[1], MARGIN, HEIGHT - MARGIN)];
    arrived = false;
    arrivedAt = null;
    sample();
  }

  function sample() {
    const dx = destination[0] - position[0], dy = destination[1] - position[1];
    const distance = Math.hypot(dx, dy), bearing = Math.atan2(dy, dx), speed = norm(velocity);
    const rough = world.roughness(position);
    const ahead = lookAhead ? previewRoughness(world, position, bearing, distance, speed) : rough;
    sensed = { distance, bearing, speed, rough, ahead, urgency, energy };
    wants = travelWants(sensed);
  }

  function walk() {
    const error = wrap(sensed.bearing - heading);
    const steer = clamp(error * 0.85, -0.95, 0.95);
    const stride = clamp((sensed.distance - ARRIVAL * 0.50) / 0.18, 0.25, 1);
    phase = (phase + TURN * 2.8 * (1 - 0.22 * sensed.rough) * DT) % TURN;
    const actions = walker.side.map((side, leg) => {
      // The alternating phases reverse across the body. Travel and step height are shared.
      const angle = phase - Math.floor(leg / 2) * Math.PI * 0.66 + (side < 0 ? Math.PI : 0);
      const forward = Math.max(0, Math.cos(error)) * stride;
      const swing = 0.49 * clamp(forward - side * steer, -1, 1) * Math.cos(angle);
      const lift = Math.sin(angle + 0.8) < 0 ? 0.72 : 0.08;
      return [(swing - walker.a[leg]) / (C.VA * DT), (lift - walker.h[leg]) / (C.VH * DT)];
    });
    walker.pos = position.map(x => x / WALK_UNIT);
    walker.th = heading;
    walker.step(actions);
    heading = wrap(walker.th);
    position = [
      clamp(walker.pos[0] * WALK_UNIT, DEFAULT.radius, WIDTH - DEFAULT.radius),
      clamp(walker.pos[1] * WALK_UNIT, DEFAULT.radius, HEIGHT - DEFAULT.radius),
    ];
  }

  function roll(speed) {
    const command = { speed, heading: sensed.bearing };
    const { observeEvery, dt } = twin.config;
    for (let tick = 0; tick < observeEvery; tick++) {
      const current = twin.snapshot().robot.position;
      twin.step(command, { surfaceDrag: 50 * world.roughness(current) });
    }
    const next = twin.observe();
    position = next.position;
    velocity = next.velocity;
    if (norm(velocity) > 0.015) heading = Math.atan2(velocity[1], velocity[0]);
    spin = (spin + norm(velocity) * observeEvery * dt / DEFAULT.radius) % TURN;
  }

  function step() {
    time += DT;
    sample();
    const within = sensed.distance <= ARRIVAL;
    const atRest = within && sensed.speed <= 0.12 && posture === 'walk';
    if (atRest && !arrived) {
      arrived = true;
      arrivedAt = time;
    }
    if (arrived || within) desired = 'walk';
    else if (mode !== 'auto') desired = mode;
    else if (wants.roll - wants.walk > 0.08 && sensed.ahead < 0.75) desired = 'roll';
    else if (wants.walk - wants.roll > 0.03 || sensed.ahead >= 0.75) desired = 'walk';

    const old = position;
    const usedRoll = posture === 'roll';
    if (usedRoll) {
      const speed = desired === 'roll' ? Math.min(0.69, 2.4 * (sensed.distance - ARRIVAL * 0.55)) : 0;
      roll(speed);
      if (desired === 'walk' && norm(velocity) <= 0.105) {
        posture = 'uncurl';
        twin = undefined;
      }
    } else {
      curl = clamp(curl + DT * (desired === 'roll' ? 4.5 : -5.5));
      posture = curl > 0 ? (desired === 'roll' ? 'curl' : 'uncurl') : 'walk';
      if (curl === 1) {
        twin = createTwin({ start: position, velocity });
        posture = 'roll';
        switches++;
      } else if (curl === 0 && !within && !arrived) {
        walk();
      }
    }
    const move = position.map((x, i) => x - old[i]);
    if (!usedRoll) velocity = move.map(x => x / DT);
    const travelled = norm(move);
    if (usedRoll) {
      distanceRolled += travelled;
      gravelRolled += travelled * sensed.rough;
    } else distanceWalked += travelled;
    const cost = usedRoll ? 0.095 + 0.22 * sensed.rough : 0.19;
    energy = clamp(energy - cost * travelled + (arrived ? 0.16 * DT : 0));
    sample();
  }

  function snapshot() {
    return {
      time, position: [...position], heading, spin, curl, posture, desired, arrived, arrivedAt,
      goal: [...destination], ...sensed, wants: { ...wants },
      feet: walker.feet(), hips: walker.hip.map(p => [...p]), lift: [...walker.h],
      distanceWalked, distanceRolled, gravelRolled, switches,
    };
  }
  return {
    step, snapshot, setGoal,
    setUrgency(value) { urgency = clamp(value); sample(); },
  };
}
