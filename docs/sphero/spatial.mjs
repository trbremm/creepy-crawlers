import { createTwin, DEFAULT } from './twin.mjs';

const norm = v => Math.hypot(...v);
const scale = (v, s) => v.map(x => x * s);
const add = (a, b) => a.map((x, i) => x + b[i]);
const cross = ([x, y, z], [a, b, c]) => [y * c - z * b, z * a - x * c, x * b - y * a];
export const level = () => 0;

export function slopeAt(height, [x, y]) {
  const d = 0.003;
  return [(height([x + d, y]) - height([x - d, y])) / (2 * d),
    (height([x, y + d]) - height([x, y - d])) / (2 * d)];
}

function multiply([w, x, y, z], [a, b, c, d]) {
  return [w*a-x*b-y*c-z*d, w*b+x*a+y*d-z*c, w*c-x*d+y*a+z*b, w*d+x*c-y*b+z*a];
}

export function rotateBy(q, point) {
  return multiply(multiply(q, [0, ...point]), [q[0], -q[1], -q[2], -q[3]]).slice(1);
}

export function createSpatialTwin({ height = level, roughness = level, spin = [1, 0, 0, 0], ...options } = {}) {
  const twin = createTwin(options);
  let rotation = [...spin];
  let robot = twin.snapshot().robot;
  const radius = twin.config.radius ?? DEFAULT.radius;

  function step(command) {
    const start = robot.position;
    const grade = slopeAt(height, start);
    // Effective solid-sphere inertia. Project the downhill tangent into XY.
    const gravity = -(5 / 7) * 9.81 / (1 + grade[0] ** 2 + grade[1] ** 2);
    twin.step(command, { surfaceDrag: 50 * roughness(start), surfaceAcceleration: scale(grade, gravity) });
    robot = twin.snapshot().robot;
    const movement = robot.position.map((x, i) => x - start[i]);
    const rise = height(robot.position) - height(start);
    const arc = cross([...scale(grade, -1), 1], [...movement, rise]);
    const length = norm(arc);
    if (length > 1e-10) {
      const half = length / (2 * radius * Math.hypot(...grade, 1));
      rotation = multiply([Math.cos(half), ...scale(arc, Math.sin(half) / length)], rotation);
      rotation = scale(rotation, 1 / norm(rotation));
    }
  }

  function pose() {
    const grade = slopeAt(height, robot.position);
    const n = [...scale(grade, -1), 1];
    const normal = scale(n, 1 / norm(n));
    const [vx, vy] = robot.velocity;
    return {
      center: add([...robot.position, height(robot.position)], scale(normal, radius)),
      velocity: [vx, vy, vx * grade[0] + vy * grade[1]], normal,
      rotation: [...rotation],
    };
  }
  return { config: twin.config, step, pose, observe: twin.observe, snapshot: twin.snapshot, events: twin.events, contactCount: twin.contactCount };
}
