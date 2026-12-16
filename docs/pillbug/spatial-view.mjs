import { rotateBy, level } from '../sphero/spatial.mjs';
import { HEIGHT, WIDTH, WALK_UNIT } from './sim.mjs';
import { WHISKERS } from './terrain.mjs';

const TAU = Math.PI * 2;
const add = (a, b) => a.map((v, i) => v + b[i]);
const scale = (a, k) => a.map(v => v * k);
const average = values => values.reduce((a, b) => a + b, 0) / values.length;
const wrap = (index, n) => (index + n) % n;

export function spatialView(ctx, canvas, kit) {
  const bed = document.createElement('canvas');
  bed.width = canvas.width;
  bed.height = canvas.height;
  const ground = bed.getContext('2d');
  const P = kit(ctx);
  const size = 265, tilt = 0.63;
  let world, height, sin, cos;

  function depth([x, y]) {
    return (x - WIDTH / 2) * sin + (y - HEIGHT / 2) * cos;
  }

  function project([x, y, z]) {
    return [canvas.width / 2 + size * ((x - WIDTH / 2) * cos - (y - HEIGHT / 2) * sin),
      canvas.height / 2 + size * (tilt * depth([x, y]) - 0.86 * z)];
  }

  function polygon(g, points, fill, outline) {
    g.beginPath();
    points.forEach((point, i) => {
      const [x, y] = project(point);
      if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
    });
    g.closePath();
    g.fillStyle = fill;
    g.fill();
    if (outline) {
      g.strokeStyle = outline;
      g.lineWidth = 0.7;
      g.stroke();
    }
  }

  function setWorld(next, angle) {
    world = next;
    height = world.height ?? level;
    sin = Math.sin(angle);
    cos = Math.cos(angle);
    kit(ground).ground(bed.width, bed.height, 5);
    const faces = [], nx = 78, ny = 45;
    const point = (i, j) => {
      const xy = [WIDTH * i / nx, HEIGHT * j / ny];
      return [...xy, height(xy)];
    };
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const vertices = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)];
      const a = vertices[0], b = vertices[2];
      const texture = world.roughness(a);
      const shade = Math.min(20, Math.max(-18, (a[2] - b[2]) * 2300));
      const speckle = Math.sin(i * 35.17 + j * 57.1) * (2 + 5 * texture);
      const color = [211 - 44 * texture, 181 - 25 * texture, 137 - 10 * texture]
        .map(value => Math.round(value + shade + speckle));
      faces.push({ vertices, color: `rgb(${color.join(',')})` });
    }
    const slab = [point(0, 0), point(nx, 0), point(nx, ny), point(0, ny)];
    slab.forEach((point, i) => {
      const next = slab[(i + 1) % slab.length];
      polygon(ground, [point, next, add(next, [0, 0, -0.07]), add(point, [0, 0, -0.07])], '#806046');
    });
    for (const { vertices, color } of faces.sort((a, b) =>
      average(a.vertices.map(depth)) - average(b.vertices.map(depth)))) {
      polygon(ground, vertices, color, color);
    }
  }

  function stone({ position, radius, height: rise = 0.14 }) {
    const base = height(position) - 0.018;
    const n = 20;
    const ring = Array.from({ length: n }, (_, i) => {
      const t = TAU * i / n;
      return [position[0] + radius * Math.cos(t), position[1] + radius * Math.sin(t), base];
    });
    const rim = ring.map(point => add(point, [0, 0, rise]));
    const crown = rim.map(point => point.map((v, i) => i === 2 ? v + 0.027 : 0.82 * v + 0.18 * position[i]));
    const sides = ring.map((point, i) => {
      const j = (i + 1) % n;
      const light = 42 + Math.round(13 * Math.cos(TAU * i / n + 2.2));
      return { points: [point, ring[j], rim[j], rim[i]], top: [rim[i], rim[j], crown[j], crown[i]], light };
    });
    for (const side of sides.sort((a, b) => average(a.points.map(depth)) - average(b.points.map(depth)))) {
      polygon(ctx, side.points, `hsl(32 13% ${side.light}%)`, '#59483955');
      polygon(ctx, side.top, `hsl(37 14% ${side.light + 12}%)`);
    }
    polygon(ctx, crown, '#958673', '#69584a');
  }

  function bug(state) {
    const { pose, heading, curl } = state;
    const { center, normal } = pose;
    const tangent = [Math.cos(heading), Math.sin(heading),
      -(normal[0] * Math.cos(heading) + normal[1] * Math.sin(heading)) / normal[2]];
    const forward = scale(tangent, 1 / Math.hypot(...tangent));
    const [a, b, c] = normal, [x, y, z] = forward;
    const side = [b * z - c * y, c * x - a * z, a * y - b * x];
    const axes = (x, y, z) => add(add(scale(forward, x), scale(side, y)), scale(normal, z));
    if (curl < 0.97) {
      ctx.globalAlpha = 1 - curl;
      pose.feet.forEach((foot, i) => {
        const [x, y] = state.hips[i];
        const hip = add(center, axes(x * WALK_UNIT, y * WALK_UNIT, -0.014));
        const knee = add(scale(add(hip, foot), 0.5), [0, 0, 0.023]);
        P.leg([project(hip), project(knee), project(foot)], [1.2, 0.95, 0.4], { seed: i + 71, w: 1.1 });
      });
      ctx.globalAlpha = 1;
    }
    const n = 22, rows = 10;
    const sphere = world.spatial && state.posture === 'roll';
    function vertex(row, column) {
      const t = Math.PI * row / rows, a = TAU * wrap(column, n) / n;
      const point = [Math.sin(t) * Math.cos(a), Math.sin(t) * Math.sin(a), Math.cos(t)];
      if (sphere) return add(center, scale(rotateBy(pose.rotation, point), 0.036));
      return add(center, axes(point[0] * (0.105 - 0.068 * curl), point[1] * (0.044 - 0.008 * curl),
        point[2] * (0.030 + 0.006 * curl)));
    }
    const faces = [];
    for (let row = 0; row < rows; row++) for (let col = 0; col < n; col++) {
      const points = [vertex(row, col), vertex(row + 1, col), vertex(row + 1, col + 1), vertex(row, col + 1)];
      const z = average(points.map(v => v[2]));
      const shade = Math.round(36 + 340 * (z - center[2]) - (col % 3 === 0 ? 8 : 0));
      faces.push({ points, order: average(points.map(depth)) + z * 0.65, shade });
    }
    for (const { points, shade } of faces.sort((a, b) => a.order - b.order)) {
      polygon(ctx, points, `hsl(26 37% ${shade}%)`, '#492d2059');
    }
    WHISKERS.forEach(({ angle, reach }, i) => {
      const pressure = state.senses.whiskers[i];
      if (pressure <= 0.04) return;
      const d = reach * (1 - pressure);
      const tip = [center[0] + d * Math.cos(heading + angle), center[1] + d * Math.sin(heading + angle), center[2]];
      P.seg(...project(center), ...project(tip), { w: 1.1, a: 0.55, ends: false });
    });
  }

  function draw(state, trail) {
    ctx.drawImage(bed, 0, 0);
    P.trail(trail.map(xy => project([...xy, height(xy) + 0.003])), { a: 0.33, w: 1.8 });
    const [sx, sy] = project([...state.goal, height(state.goal) + 0.004]);
    P.smudge(sx, sy, 25, 16, { tint: 'moss', a: 0.63 });
    P.circle(sx, sy, 18, { w: 1.25, a: 0.56, seed: 33 });
    P.label('shelter', sx, sy - 24, { align: 'center', size: 15 });
    const objects = [...world.stones.map(rock => ({ position: rock.position, draw: () => stone(rock) })),
      { position: state.position, draw: () => bug(state) }];
    objects.sort((a, b) => depth(a.position) - depth(b.position)).forEach(item => item.draw());
  }

  function pick(px, py) {
    const u = (px - canvas.width / 2) / size;
    const v = (py - canvas.height / 2) / size;
    let x = WIDTH / 2, y = HEIGHT / 2, z = 0;
    for (let i = 0; i < 8; i++) {
      const depth = (v + 0.86 * z) / tilt;
      x = WIDTH / 2 + cos * u + sin * depth;
      y = HEIGHT / 2 - sin * u + cos * depth;
      z = height([x, y]);
    }
    return [x, y];
  }
  return { setWorld, draw, pick };
}
