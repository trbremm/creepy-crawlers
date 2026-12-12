import { course, createPillbug, DT, HEIGHT, WIDTH, WALK_UNIT } from './sim.mjs';

const $ = id => document.getElementById(id);
const canvas = $('garden');
const ctx = canvas.getContext('2d');
const P = Pyro.kit(ctx);
const W = canvas.width, H = canvas.height, scale = 320;
const left = (W - WIDTH * scale) / 2, top = (H - HEIGHT * scale) / 2;
const map = ([x, y]) => [left + scale * x, top + scale * y];
const far = [2.55, 0.82], near = [0.55, 0.82];
const colors = { ground: Pyro.tint('ochre', 0.13), shell: Pyro.tint('clay', 0.29) };
const label = { walk: 'Walking', curl: 'Curling', roll: 'Rolling', uncurl: 'Uncurling' };
const percent = value => Math.round(value * 100) + '%';
const texture = document.createElement('canvas');
texture.width = W;
texture.height = H;
const ground = Pyro.kit(texture.getContext('2d'));
let world, bug, paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
let last = performance.now(), budget = 0, startTime = 0, frame = 0;
let target = far, trail = [];

function drawGround() {
  const g = ground.ctx;
  ground.ground(W, H, 5);
  const x = WIDTH * scale, y = HEIGHT * scale;
  g.fillStyle = colors.ground;
  g.fillRect(left, top, x, y);
  ground.stippleRect(left, top, x, y, { n: 1500, even: true, side: 'even', a: 0.11, seed: 48, dot: 1.5 });
  if (world.kind !== 'smooth') {
    const [a, b] = world.stripe.map(v => left + v * scale);
    g.fillStyle = Pyro.tint('ash', 0.14);
    g.fillRect(a, top, b - a, y);
    ground.stippleRect(a, top, b - a, y, { n: 1400, side: 'even', a: 0.23, seed: 2 });
    for (let i = 0; i < (world.kind === 'mixed' ? 119 : 260); i++) {
      const px = a + 8 + (b - a - 16) * Pyro.hn(15 + i * 0.94);
      const py = top + 13 + (y - 26) * Pyro.hn(60 + i * 8.13);
      const r = 2 + 5.5 * Pyro.hn(i * 3.1);
      ground.ball(px, py, r, { ry: r * 0.66, n: 10, a: 0.42, sa: 0.27, seed: i, wash: Pyro.tint('ash', 0.24) });
    }
  }
  ground.thread([left, top], [left + x, top], { sag: 1, a: 0.35 });
  ground.thread([left, top + y], [left + x, top + y], { sag: 1, a: 0.35 });
  ground.seg(left, top, left, top + y, { w: 1, a: 0.35, ends: false });
  ground.seg(left + x, top, left + x, top + y, { w: 1, a: 0.35, ends: false });
  if (world.kind !== 'gravel') ground.label('smooth ground', left + 10, top - 12, { size: 18, a: 0.73 });
  if (world.kind !== 'smooth') {
    const middle = (world.stripe[0] + world.stripe[1]) / 2;
    ground.label('gravel', left + middle * scale, top - 12, { align: 'center', size: 18, a: 0.82 });
  }
}

function drawShelter(state) {
  const [x, y] = map(state.goal);
  P.smudge(x, y + 3, 42, 28, { tint: 'moss', a: state.arrived ? 0.48 : 0.26 });
  P.circle(x, y, 27, { w: 1, a: 0.38, seed: 77 });
  P.curve([[x - 18, y + 7], [x - 12, y - 10], [x + 3, y - 17], [x + 16, y - 11], [x + 16, y + 2], [x + 2, y + 12]],
    { close: true, a: 0.76, w: 1.5, fill: Pyro.tint('moss', 0.4) });
  P.seg(x - 20, y + 12, x + 12, y - 13, { a: 0.68, w: 1 });
  P.label('shelter', x, y + 52, { align: 'center', size: 18 });
}

function drawBug(state) {
  const [x, y] = map(state.position), tuck = state.curl;
  const rx = 34 - 16 * tuck, ry = 13 + 5 * tuck;
  P.smudge(x + 4, y + 5, rx + 11, ry + 9, { rot: state.heading, a: 0.44 });
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(state.heading);
  if (tuck < 0.95) {
    ctx.globalAlpha = 1 - tuck;
    state.hips.forEach(([hx, hy], i) => {
      const [fx, fy] = state.feet[i], side = Math.sign(hy);
      const unit = WALK_UNIT * scale;
      const hip = [hx * unit, hy * unit];
      const foot = [fx * unit, (fy - side * state.lift[i] * 0.25) * unit];
      const knee = [(hx + fx) * unit / 2 + 1.8, (hy + fy) * unit / 2 + side * 4.5];
      P.leg([hip, knee, foot], [1.05, 0.92, 0.32], { seed: i + 71, w: 1 });
    });
    for (const side of [-1, 1]) {
      P.line([[rx - 7, side * 6], [rx + 4, side * 11], [rx + 11, side * 14]], { w: 1.07, seed: side + 55 });
    }
    ctx.globalAlpha = 1;
  }
  P.ball(0, 0, rx, { ry, n: 410, a: 0.95, sa: 0.7, wash: colors.shell, seed: 92 });
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(0, 0, rx - 1, ry - 0.5, 0, 0, Math.PI * 2);
  ctx.clip();
  if (tuck > 0) ctx.rotate(tuck * state.spin);
  for (let i = -3; i <= 3; i++) {
    const offset = i * rx * 0.23;
    P.curve([[offset - 4, -ry], [offset + 2, -ry * 0.51], [offset + 3, 0],
      [offset + 2, ry * 0.58], [offset - 5, ry]], { w: 1.6, a: 0.68, seed: i + 86 });
  }
  ctx.restore();
  if (tuck < 0.65) for (const side of [-1, 1]) P.knot(rx * 0.80, side * 5, 1.65, 1 - tuck);
  ctx.restore();
}

function draw(state) {
  ctx.drawImage(texture, 0, 0);
  P.trail(trail, { a: 0.32, w: 2, every: 2 });
  drawShelter(state);
  drawBug(state);
  P.seg(left + 3, H - 19, left + 0.25 * scale, H - 19, { w: 1, a: 0.55, ends: false });
  P.label('25 cm', left + 0.25 * scale + 8, H - 14, { size: 16, a: 0.68 });
}

function show(state) {
  const posture = state.arrived ? 'Sheltered' : label[state.posture];
  if ($('posture').textContent !== posture) $('posture').textContent = posture;
  for (const [id, value, text] of [
    ['walkWant', state.wants.walk, 'walkValue'], ['rollWant', state.wants.roll, 'rollValue'],
    ['energy', state.energy, 'energyValue'],
  ]) {
    $(id).value = value;
    $(text).value = percent(value);
  }
  $('speed').textContent = state.speed.toFixed(2) + ' m/s';
  $('distance').textContent = state.distance.toFixed(2) + ' m';
  $('ahead').textContent = state.ahead ? 'Gravel' : 'Smooth';
  $('time').textContent = ((state.arrivedAt ?? state.time) - startTime).toFixed(1) + ' s';
}

function restart() {
  const mode = $('gait').value;
  world = course($('ground').value);
  bug = createPillbug({ world, goal: target, mode: mode === 'contact' ? 'auto' : mode,
    lookAhead: mode !== 'contact', urgency: $('urgency').valueAsNumber / 100 });
  trail = [];
  budget = startTime = 0;
  drawGround();
  refresh();
}

function refresh() {
  const state = bug.snapshot();
  show(state);
  draw(state);
}

function place(point) {
  bug.setGoal(point);
  const state = bug.snapshot();
  target = state.goal;
  startTime = state.time;
  refresh();
}

function updatePause() {
  $('pause').textContent = paused ? 'Play' : 'Pause';
}
$('pause').addEventListener('click', () => { paused = !paused; updatePause(); });
$('reset').addEventListener('click', restart);
$('ground').addEventListener('change', restart);
$('gait').addEventListener('change', restart);
$('near').addEventListener('click', () => { target = near; restart(); });
$('far').addEventListener('click', () => { target = far; restart(); });
$('urgency').addEventListener('input', () => {
  const value = $('urgency').valueAsNumber / 100;
  $('urgencyValue').value = percent(value);
  bug.setUrgency(value);
  refresh();
});
canvas.addEventListener('click', event => {
  const rect = canvas.getBoundingClientRect();
  const x = ((event.clientX - rect.left) * W / rect.width - left) / scale;
  const y = ((event.clientY - rect.top) * H / rect.height - top) / scale;
  if (x >= 0 && x <= WIDTH && y >= 0 && y <= HEIGHT) place([x, y]);
});

function animate(now) {
  if (!paused) {
    budget += Math.min(0.10, (now - last) / 1000);
    while (budget >= DT) {
      bug.step();
      budget -= DT;
      if (++frame % 5 === 0) {
        const state = bug.snapshot();
        if (state.arrived) trail.shift();
        else {
          trail.push(map(state.position));
          if (trail.length > 35) trail.shift();
        }
      }
    }
    refresh();
  }
  last = now;
  requestAnimationFrame(animate);
}
restart();
updatePause();
requestAnimationFrame(animate);
