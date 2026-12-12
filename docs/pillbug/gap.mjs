import { BODY_RADIUS } from './terrain.mjs';

export const GAP_TRIALS = [23, 71, 121];
export const GAP_GOAL = [2.41, 0.825];

export function gapCourse(ratio = 1.05, seed = 12) {
  const aperture = ratio * 2 * BODY_RADIUS;
  const centre = [1.32, 0.825], radius = 0.16;
  const side = Math.sin(23.61 * seed);
  return {
    kind: 'gap', aperture, centre,
    start: [0.44, centre[1] + 0.055 * side], heading: 0.085 * side,
    stones: [-1, 1].map(sign => ({
      position: [centre[0], centre[1] + sign * (radius + aperture / 2)], radius, height: 0.19,
    })),
    // A transverse crown raises the corridor 4 cm with a gentle approach.
    height: ([x]) => 0.04 * Math.exp(-((x - centre[0]) ** 2) / 0.38),
    roughness: () => 0,
    spatial: true,
  };
}

// Read-only observer. Passage and withdrawal are measured in the arena frame;
// the board receives the same scent and contact values in every gap width.
export function gapObserver(world) {
  const [x, y] = world.centre;
  const radius = world.stones[0].radius;
  const mouth = x - radius - BODY_RADIUS;
  let entered = false, bilateral = false, crossed, withdrew = false, forward = mouth;
  let previous, backing = 0, longestBacking = 0;
  return {
    update(state) {
      const [px, py] = state.position;
      const centered = Math.abs(py - y) <= world.aperture / 2 + BODY_RADIUS;
      if (centered && px >= mouth - 0.03 && px <= x) entered = true;
      if (entered && px < x && !crossed) {
        if (previous && state.heading !== undefined && px < previous[0]) {
          const alongBody = (px - previous[0]) * Math.cos(state.heading) + (py - previous[1]) * Math.sin(state.heading);
          backing = alongBody < 0 ? backing - alongBody : 0;
          longestBacking = Math.max(longestBacking, backing);
        } else backing = 0;
        forward = Math.max(forward, px);
        withdrew ||= forward - px >= 0.08 && px < mouth - 0.02;
      }
      previous = [px, py];
      if (!crossed && px >= x) crossed = Math.abs(py - y) < world.aperture / 2 ? 'through' : 'flank';
      const [left, right, sideLeft, sideRight] = state.senses?.whiskers ?? [];
      if (centered && px < x && px > mouth - 0.14 &&
          Math.min(Math.max(left, sideLeft), Math.max(right, sideRight)) > 0.1) bilateral = true;
    },
    result() { return { entered, bilateral, crossed: crossed ?? null, withdrew, backed: longestBacking >= 0.06 }; },
  };
}
