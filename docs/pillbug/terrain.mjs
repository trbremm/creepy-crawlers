import { DEFAULT, sweptCircle } from '../sphero/twin.mjs';

export const BODY_RADIUS = DEFAULT.radius;
const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));
const length = ([x, y]) => Math.hypot(x, y);

export function unevenGround(seed) {
  const shape = Math.sin(seed * 19.73);
  const patches = [
    [0.78, 0.39 + 0.11 * shape, 0.23, 0.22],
    [1.71, 1.19 - 0.11 * shape, 0.27, 0.23],
    [2.05, 0.55 + 0.11 * shape, 0.17, 0.22],
  ];
  function roughness([x, y]) {
    const center = 1.30 + (0.53 + 0.13 * shape) * (y - 0.825) + 0.12 * Math.sin(7 * y + shape);
    const band = clamp((0.24 + 0.05 * Math.sin(12 * y) - Math.abs(x - center)) / 0.075);
    const pieces = patches.map(([px, py, rx, ry]) =>
      clamp(3 * (1 - Math.hypot((x - px) / rx, (y - py) / ry))));
    return Math.max(band, ...pieces);
  }
  function height([x, y]) {
    return roughness([x, y]) * (0.007 * Math.sin(27 * x + 17 * y) + 0.006 * Math.cos(30 * y - 10 * x));
  }
  return { roughness, height };
}

export function stonesFor(seed, start, goal) {
  const offset = Math.sin(seed * 14.19);
  const line = x => start[1] + (goal[1] - start[1]) * (x - start[0]) / (goal[0] - start[0]);
  return [
    { position: [1.02, line(1.02) + 0.035 * offset], radius: 0.125 },
    { position: [1.74, line(1.74) + 0.18 * Math.sign(offset)], radius: 0.138 },
    { position: [2.10, line(2.10) - 0.21 * Math.sign(offset)], radius: 0.108 },
  ];
}

export const WHISKERS = Object.freeze([
  { angle: 0.23, reach: 0.26 }, { angle: -0.23, reach: 0.26 },
  { angle: 1.18, reach: 0.19 }, { angle: -1.18, reach: 0.19 },
]);

export function whiskerPressure(stones, position, heading) {
  return WHISKERS.map(({ angle, reach }) => {
    const direction = [Math.cos(heading + angle), Math.sin(heading + angle)];
    let distance = reach;
    for (const stone of stones) {
      const offset = position.map((value, i) => value - stone.position[i]);
      distance = Math.min(distance, sweptCircle(offset, direction, stone.radius, distance));
    }
    return 1 - distance / reach;
  });
}

// The walker proposes a displacement. Resolve normal contact and keep the
// tangent displacement, repeating at corners where another stone intervenes.
export function slidePastStones(start, end, stones) {
  let position = start;
  let motion = end.map((value, i) => value - start[i]);
  let contacts = 0;
  for (let pass = 0; pass <= stones.length; pass++) {
    let fraction = 1, struck;
    for (const stone of stones) {
      const offset = position.map((value, i) => value - stone.position[i]);
      const time = sweptCircle(offset, motion, stone.radius + BODY_RADIUS, fraction);
      if (time < fraction) {
        fraction = time;
        struck = stone;
      }
    }
    position = position.map((value, i) => value + fraction * motion[i]);
    if (!struck) break;
    contacts++;
    const separation = position.map((value, i) => value - struck.position[i]);
    const normal = separation.map(value => value / length(separation));
    const inward = motion[0] * normal[0] + motion[1] * normal[1];
    motion = motion.map((value, i) => (1 - fraction) * (value - inward * normal[i]));
  }
  return { position, contacts };
}
