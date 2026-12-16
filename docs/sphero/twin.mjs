/** Planar rolling-ball bench. Distances are metres, angles radians and time seconds. */
export const DEFAULT = Object.freeze({
  radius: 0.036, mass: 0.19, maxSpeed: 0.9, traction: 2.4,
  motorTau: 0.21, rollingDrag: 0.24, restitution: 0.48,
  width: 2.8, height: 1.65, dt: 0.005, observeEvery: 4,
  positionNoise: 0, velocityNoise: 0, accelerationNoise: 0,
});
const EPS = 1e-10;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const scale = (v, s) => [s * v[0], s * v[1]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const length = v => Math.hypot(...v);
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const direction = heading => [Math.cos(heading), Math.sin(heading)];
const finitePair = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);

function random(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return (state + 0.5) / 4294967296;
  };
}

export function sweptCircle(p, v, radius, limit) {
  const b = dot(p, v), a = dot(v, v);
  if (b >= -EPS || a <= EPS) return Infinity;
  const c = dot(p, p) - radius * radius;
  if (c <= EPS) return 0;
  const discriminant = b * b - a * c;
  if (discriminant < 0) return Infinity;
  const time = c / (-b + Math.sqrt(discriminant));
  return time <= limit ? time : Infinity;
}

function earliestHit(robot, target, stones, arena, limit) {
  let best = null;
  if (target) {
    const time = sweptCircle(sub(robot.position, target.position), sub(robot.velocity, target.velocity),
                             robot.radius + target.radius, limit);
    if (Number.isFinite(time)) best = { time, kind: 'target' };
  }

  for (const stone of stones) {
    const time = sweptCircle(sub(robot.position, stone.position), robot.velocity,
                             robot.radius + stone.radius, limit);
    if (Number.isFinite(time) && (!best || time < best.time)) best = { time, kind: 'stone', stone };
  }

  for (let axis = 0; axis < 2; axis++) {
    const v = robot.velocity[axis];
    if (Math.abs(v) <= EPS) continue;
    const edge = v > 0 ? arena[axis] - robot.radius : robot.radius;
    const time = Math.max(0, (edge - robot.position[axis]) / v);
    if (time <= limit && (!best || time < best.time)) {
      const normal = [0, 0];
      normal[axis] = -Math.sign(v);
      best = { time, kind: 'wall', normal };
    }
  }
  return best;
}

// Frictionless resting contacts project onto the common tangent cone.
function fixedContactVelocity(velocity, normals) {
  const feasible = v => normals.every(n => dot(v, n) >= -EPS);
  if (feasible(velocity)) return velocity;
  const choices = [[0, 0], ...normals.map(n => sub(velocity, scale(n, dot(velocity, n))))];
  return choices.filter(feasible).reduce((a, b) =>
    length(sub(a, velocity)) <= length(sub(b, velocity)) ? a : b);
}

function advance(body, dt) {
  if (body) body.position = add(body.position, scale(body.velocity, dt));
}

function validate(settings, start, velocity, target) {
  for (const [key, value] of Object.entries(settings)) {
    if (!Object.hasOwn(DEFAULT, key) || !Number.isFinite(value) || value < 0) {
      throw new RangeError(`Invalid simulator parameter: ${key}`);
    }
  }
  const { radius, mass, dt, motorTau, restitution, width, height, observeEvery } = settings;
  if (!radius || !mass || !dt || !motorTau || restitution > 1 || width <= 2 * radius ||
      height <= 2 * radius || !Number.isSafeInteger(observeEvery) || observeEvery < 1) {
    throw new RangeError('Check the body, arena and clock parameters');
  }
  if (!finitePair(start) || !finitePair(velocity) ||
      start[0] < radius || start[0] > width - radius ||
      start[1] < radius || start[1] > height - radius) {
    throw new RangeError('The robot needs a finite position and velocity inside the arena');
  }
  if (target && (!finitePair(target.position) || !finitePair(target.velocity) ||
      !(target.radius > 0) || !Number.isFinite(target.radius) ||
      (target.mass != null && (!(target.mass > 0) || !Number.isFinite(target.mass))) ||
      length(sub(start, target.position)) < radius + target.radius - EPS)) {
    throw new RangeError('The target needs valid dimensions and a non-overlapping start');
  }
}

export function freeRollVelocity(velocity, command, config, surfaceDrag = 0, surfaceAcceleration = [0, 0]) {
  const desired = scale(direction(command.heading), clamp(command.speed, 0, config.maxSpeed));
  const drive = sub(scale(sub(desired, velocity), 1 / config.motorTau), scale(velocity, config.rollingDrag + surfaceDrag));
  const magnitude = length(drive);
  const applied = magnitude > config.traction ? scale(drive, config.traction / magnitude) : drive;
  return add(velocity, scale(add(applied, surfaceAcceleration), config.dt));
}

export function createTwin({ parameters = {}, seed = 11, start = [0.42, 0.825],
                             velocity = [0, 0], target = null, stones = [] } = {}) {
  const config = { ...DEFAULT, ...parameters };
  if (!Number.isSafeInteger(seed)) throw new RangeError('The seed must be an integer');
  validate(config, start, velocity, target);
  const robot = { position: [...start], velocity: [...velocity], radius: config.radius };
  const obstacle = target && { ...target, position: [...target.position], velocity: [...target.velocity] };
  const staticStones = stones.map(({ position, radius }) => {
    if (!finitePair(position) || !(radius > 0) || !Number.isFinite(radius) ||
        length(sub(start, position)) < config.radius + radius - EPS) {
      throw new RangeError('A fixed stone needs a valid radius and a non-overlapping start');
    }
    return { position: [...position], radius, velocity: [0, 0] };
  });
  const arena = [config.width, config.height];
  const rand = random(seed);
  const events = [];
  const counts = new Map();
  let tick = 0, command = { speed: 0, heading: 0 };
  let sensorVelocity = [...velocity], sensorTick = 0;
  let observation = observe();

  function noisy(pair, sigma) {
    if (!sigma) return [...pair];
    const radius = sigma * Math.sqrt(-2 * Math.log(rand()));
    const angle = 2 * Math.PI * rand();
    return add(pair, scale(direction(angle), radius));
  }

  function observe() {
    const elapsed = (tick - sensorTick) * config.dt;
    const acceleration = elapsed ? scale(sub(robot.velocity, sensorVelocity), 1 / elapsed) : [0, 0];
    sensorVelocity = [...robot.velocity];
    sensorTick = tick;
    return {
      t: tick * config.dt,
      position: noisy(robot.position, config.positionNoise),
      velocity: noisy(robot.velocity, config.velocityNoise),
      acceleration: noisy(acceleration, config.accelerationNoise),
      command: { ...command },
    };
  }

  function step(next = command, { surfaceDrag = 0, surfaceAcceleration = [0, 0], restrained = false } = {}, sample = true) {
    if (!Number.isFinite(next?.speed) || !Number.isFinite(next?.heading)) {
      throw new TypeError('Expected a command with finite speed and heading');
    }
    if (!Number.isFinite(surfaceDrag) || surfaceDrag < 0) {
      throw new RangeError('Surface drag must be finite and nonnegative');
    }
    if (!finitePair(surfaceAcceleration)) throw new TypeError('Expected finite surface acceleration');
    command = { speed: clamp(next.speed, 0, config.maxSpeed), heading: next.heading };
    robot.velocity = freeRollVelocity(robot.velocity, command, config, surfaceDrag, surfaceAcceleration);
    if (restrained) robot.velocity = [0, 0];
    let remaining = config.dt;
    let impacts = 0;
    while (remaining > EPS) {
      const hit = earliestHit(robot, obstacle, staticStones, arena, remaining);
      const duration = hit ? hit.time : remaining;
      advance(robot, duration);
      advance(obstacle, duration);
      remaining -= duration;
      if (!hit) break;
      if (++impacts > 16) throw new RangeError('The robot is trapped between simultaneous contacts');

      const other = hit.stone ?? (hit.kind === 'target' ? obstacle : null);
      const separation = other && sub(robot.position, other.position);
      const normal = other ? scale(separation, 1 / length(separation)) : hit.normal;
      const old = robot.velocity;
      const otherPre = other ? [...other.velocity] : [0, 0];
      const inverseMass = other?.mass == null ? 0 : 1 / other.mass;
      const closingSpeed = -dot(sub(old, otherPre), normal);
      if (closingSpeed <= EPS) continue;
      const simultaneous = hit.stone && staticStones.filter(stone =>
        length(sub(robot.position, stone.position)) <= robot.radius + stone.radius + 1e-7);
      const impulse = (1 + config.restitution) * closingSpeed / (1 / config.mass + inverseMass);
      if (simultaneous && simultaneous.length > 1) {
        const normals = simultaneous.map(stone => {
          const offset = sub(robot.position, stone.position);
          return scale(offset, 1 / length(offset));
        });
        robot.velocity = fixedContactVelocity(old, normals);
      } else {
        robot.velocity = add(old, scale(normal, impulse / config.mass));
      }
      if (inverseMass) other.velocity = sub(other.velocity, scale(normal, impulse * inverseMass));
      counts.set(hit.kind, (counts.get(hit.kind) ?? 0) + 1);
      events.push({
        kind: hit.kind, t: (tick + 1) * config.dt - remaining,
        position: [...robot.position], normal, preVelocity: [...old], postVelocity: [...robot.velocity],
        targetPreVelocity: otherPre, targetPostVelocity: other ? [...other.velocity] : [0, 0],
        closingSpeed, impulse: simultaneous && simultaneous.length > 1
          ? config.mass * length(sub(robot.velocity, old)) : impulse,
      });
    }
    tick++;
    if (tick % config.observeEvery === 0) observation = observe();
    if (sample) return latest();
  }

  function latest() {
    return structuredClone(observation);
  }

  function snapshot() {
    return {
      t: tick * config.dt,
      robot: { ...robot, position: [...robot.position], velocity: [...robot.velocity] },
      target: obstacle && { ...obstacle, position: [...obstacle.position], velocity: [...obstacle.velocity] },
    };
  }

  function interval(next, surface, ticks) {
    if (!Number.isSafeInteger(ticks) || ticks < 1) throw Error('Invalid interval');
    for (let k=0; k<ticks; k++) step(next, surface, false);
    return latest();
  }
  return { config: Object.freeze(config), observe: latest, step, interval, snapshot,
    contactCount: kind => counts.get(kind) ?? 0, events: () => structuredClone(events) };
}

export const TARGET_MODES = Object.freeze({ still: 0, approaching: -0.24, receding: 0.24 });

export function makeBumpTrial({ mode = 'still', speed = 0.62, heading = 0,
                                parameters = {}, seed = 11, targetSpeed = 0.24, floor = null } = {}) {
  if (!Object.hasOwn(TARGET_MODES, mode) || !Number.isFinite(targetSpeed) || targetSpeed < 0 ||
      !Number.isFinite(speed) || speed < 0 || !Number.isFinite(heading)) {
    throw new RangeError('Choose a target mode, valid speed and heading');
  }
  const settings = { ...DEFAULT, ...parameters };
  const start = [0.15 * settings.width, settings.height / 2];
  const radius = 0.095;
  const station = [0.59 * settings.width, settings.height / 2];
  const contactX = station[0] - settings.radius - radius;
  const command = { speed, heading };
  const straight = createTwin({ parameters, start });
  const surface = floor?.(straight);
  const steps = Math.ceil(8 / settings.dt);
  let impactTime = 0;
  for (let i = 0; i < steps; i++) {
    const previous = straight.snapshot().robot.position[0];
    straight.step({ speed, heading: 0 }, surface?.());
    const next = straight.snapshot().robot.position[0];
    if (next >= contactX && previous < contactX) {
      impactTime = (i + (contactX - previous) / (next - previous)) * settings.dt;
      break;
    }
  }
  const vx = Math.sign(TARGET_MODES[mode]) * targetSpeed;
  const position = [station[0] - vx * impactTime, station[1]];
  // A slow launch can require a target to start outside the station's usable approach.
  // Keep the starting disk separated in that case and report the resulting trajectory.
  if (position[0] < start[0] + radius + settings.radius + EPS) {
    position[0] = start[0] + radius + settings.radius + 0.15;
  }
  return { mode, command, options: { parameters, seed, start, target: { position, velocity: [vx, 0], radius } } };
}

export function record(trial, controller = () => trial.command, seconds = 4, floor = null) {
  if (typeof controller !== 'function' || !(seconds > 0) || !Number.isFinite(seconds)) {
    throw new TypeError('Expected a controller function and a positive duration');
  }
  const world = createTwin(trial.options);
  const surface = floor?.(world);
  const { dt, observeEvery } = world.config;
  const observationCount = Math.round(seconds / (dt * observeEvery));
  const telemetry = [world.observe()];
  const poses = [world.snapshot()];
  for (let frame = 0; frame < observationCount; frame++) {
    const command = controller(world.observe(), frame);
    for (let tick = 0; tick < observeEvery; tick++) world.step(command, surface?.());
    telemetry.push(world.observe());
    poses.push(world.snapshot());
  }
  return { mode: trial.mode, parameters: world.config, telemetry, truth: { poses, impacts: world.events() } };
}
