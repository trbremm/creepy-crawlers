import { toyBoard } from './board.mjs';
import { spatialView } from './spatial-view.mjs';
import { course, createPillbug, loadSense, DT, FEELER_ARM, FEELER_SPREAD, HEIGHT, WIDTH, WALK_UNIT, shellPlan } from './sim.mjs?v=grown1';
import '../bodygen/leonardo.js';
import '../bodygen/facets.js';
import { checkEye } from './lamina.mjs';
import { reference } from './lamina-weights.mjs';
import { implant } from './implant.mjs';
import { designedHead } from './designed.mjs';
import { grownHead } from './grown.mjs';
import { designedBoard } from './designed-cells.mjs';
import { DESIGNS } from './designed-numbers.mjs';
import { shelterMove } from './shelter-demo.mjs';
import { gapObserver, GAP_GOAL, GAP_TRIALS } from './gap.mjs';
import { WHISKERS } from './terrain.mjs';

const $ = id => document.getElementById(id);
const canvas = $('garden');
const ctx = canvas.getContext('2d');
const P = Pyro.kit(ctx);
const relief = spatialView(ctx, canvas, Pyro.kit);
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
let grownBrain = null, grownMemory = null;
let world, bug, paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
let last = performance.now(), budget = 0, startTime = 0, frame = 0;
let target = far, trail = [], gap;
let readings = [], sampleTicks = 0;
const params = new URLSearchParams(location.search);
const demo = params.get('scent');
const lab = params.has('lab') || demo === 'smooth' || demo === 'gap';
$('mind').value = demo ? 'original' : lab ? 'intact' : 'extended';
for (const field of document.querySelectorAll('.labOnly')) field.hidden = !lab;
$('labLink').href = lab ? './index.html' : '?lab=1';
$('labLink').textContent = lab ? 'Play the toy' : 'Compare brains in the lab';
if (lab && !demo) $('demo').value = 'short';
if (demo === 'smooth' || demo === 'gap') {
  $('ground').value = demo;
  $('scentMode').value = 'eye';
  if (demo === 'gap') {
    $('gapWidth').value = '0.85';
    $('gapTrial').value = '3';
    target = GAP_GOAL;
  }
}

function resetNose() {
  readings = [];
  sampleTicks = 0;
  $('nose').hidden = $('scentMode').value === 'off';
  for (const id of ['warmer', 'colder']) $(id).setAttribute('d', '');
}

function chartScent(state) {
  if (state.arrivedAt !== null) return;
  readings.push(state.senses.scentChange);
  if (readings.length > 20) readings.shift();
  for (const [id, sign] of [['warmer', 1], ['colder', -1]]) {
    $(id).setAttribute('d', readings.map((v, i) => sign * v > 0 ?
      'M' + (246 - 12 * (readings.length - i)) + ' 22v' + (-sign * Math.min(21, 48 * Math.abs(v))) : '').join(' '));
  }
}

function drawGround() {
  const g = ground.ctx;
  ground.ground(W, H, 5);
  const x = WIDTH * scale, y = HEIGHT * scale;
  g.fillStyle = colors.ground;
  g.fillRect(left, top, x, y);
  ground.stippleRect(left, top, x, y, { n: 1500, even: true, side: 'even', a: 0.11, seed: 48, dot: 1.5 });
  if (world.stripe && world.kind !== 'smooth') {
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
  if (world.height) drawSlopes(g, x, y);
  if (world.height) {
    for (let py = 2; py < y; py += 4) {
      for (let px = 2; px < x; px += 4) {
        const point = [px / scale, py / scale];
        const rough = world.roughness(point);
        if (!rough) continue;
        g.fillStyle = Pyro.tint('ash', 0.19 + 10 * world.height(point));
        g.globalAlpha = rough * 0.77;
        g.fillRect(left + px - 2, top + py - 2, 4, 4);
      }
    }
    g.globalAlpha = 1;
    for (let i = 0; i < 1450; i++) {
      const point = [WIDTH * Pyro.hn(4 + 0.29 * i), HEIGHT * Pyro.hn(18 + 0.38 * i)];
      if (world.roughness(point) < 0.45) continue;
      const [px, py] = map(point);
      const r = 0.8 + 3.2 * Pyro.hn(7.7 * i);
      ground.ball(px, py, r, { ry: r * 0.67, a: 0.47, n: 9, seed: i, wash: Pyro.tint('ash', 0.24) });
    }
  }
  world.stones.forEach(({ position, radius }, i) => {
    const [px, py] = map(position), r = radius * scale;
    ground.smudge(px + 7, py + 7, r + 5, r + 2, { a: 0.51 });
    ground.ball(px, py, r, { n: 650, a: 0.90, sa: 0.77, seed: i + 39, wash: Pyro.tint('ash', 0.55) });
    ground.curve([[px - r * 0.68, py + r * 0.14], [px - r * 0.19, py - r * 0.22],
      [px + r * 0.46, py - r * 0.28]], { w: 1.2, a: 0.20, seed: i + 26 });
  });
  ground.thread([left, top], [left + x, top], { sag: 1, a: 0.35 });
  ground.thread([left, top + y], [left + x, top + y], { sag: 1, a: 0.35 });
  ground.seg(left, top, left, top + y, { w: 1, a: 0.35, ends: false });
  ground.seg(left + x, top, left + x, top + y, { w: 1, a: 0.35, ends: false });
  if (world.stripe && world.kind !== 'gravel') ground.label('smooth ground', left + 10, top - 12, { size: 18, a: 0.73 });
  if (world.stripe && world.kind !== 'smooth') {
    const middle = (world.stripe[0] + world.stripe[1]) / 2;
    ground.label('gravel', left + middle * scale, top - 12, { align: 'center', size: 18, a: 0.82 });
  }
}

// Slopes seen from above: burnt shading on the sides turned away from the light
// (upper left), a pale glow on the sides facing it, and dotted contour threads
// every 2 cm of height, like a burner tracing the hills.
function drawSlopes(g, w, h) {
  const step = 3, d = step / scale, levels = 0.02;
  const cols = Math.ceil(w / step) + 1, rows = Math.ceil(h / step) + 1;
  const z = new Float32Array(cols * rows);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) z[j * cols + i] = world.height([i * d, j * d]);
  for (let j = 1; j < rows - 1; j++) for (let i = 1; i < cols - 1; i++) {
    const gx = (z[j * cols + i + 1] - z[j * cols + i - 1]) / (2 * d);
    const gy = (z[(j + 1) * cols + i] - z[(j - 1) * cols + i]) / (2 * d);
    const lit = -(gx * -0.7 + gy * -0.7);
    const shade = Math.max(-1, Math.min(1, lit * 3));
    if (Math.abs(shade) < 0.03) continue;
    g.fillStyle = shade < 0 ? `rgba(58,34,16,${0.62 * -shade})` : `rgba(255,248,226,${0.5 * shade})`;
    g.fillRect(left + i * step - step / 2, top + j * step - step / 2, step, step);
  }
  g.fillStyle = 'rgba(58,34,16,0.55)';
  for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
    const a = Math.floor(z[j * cols + i] / levels);
    if (a !== Math.floor(z[j * cols + i + 1] / levels) || a !== Math.floor(z[(j + 1) * cols + i] / levels)) {
      if (Pyro.hn(i * 7.1 + j * 13.3) < 0.18) continue;
      const r = 0.7 + 0.6 * Pyro.hn(i * 3.3 + j * 1.7);
      g.beginPath(); g.arc(left + i * step, top + j * step, r, 0, 7); g.fill();
    }
  }
}

function drawShelter(state) {
  const [x, y] = map(state.goal);
  P.smudge(x, y + 3, 42, 28, { tint: 'moss', a: state.senses.cover ? 0.48 : 0.26 });
  P.circle(x, y, 27, { w: 1, a: 0.38, seed: 77 });
  P.curve([[x - 18, y + 7], [x - 12, y - 10], [x + 3, y - 17], [x + 16, y - 11], [x + 16, y + 2], [x + 2, y + 12]],
    { close: true, a: 0.76, w: 1.5, fill: Pyro.tint('moss', 0.4) });
  P.seg(x - 20, y + 12, x + 12, y - 13, { a: 0.68, w: 1 });
  P.label('shelter', x, y + 52, { align: 'center', size: 18 });
}

function drawBug(state) {
  const B = globalThis.DaVinci.style(P, $('drawing').value);
  const [x, y] = map(state.position), tuck = state.curl;
  const rx = 34 - 16 * tuck, ry = 13 + 5 * tuck;
  B.smudge(x + 4, y + 5, rx + 11, ry + 9, { rot: state.heading, a: 0.44 });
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
      B.leg([hip, knee, foot], [1.05, 0.92, 0.32], { seed: i + 71, w: 1 });
    });
    for (const side of [-1, 1]) {
      B.line([[rx - 7, side * 6], [rx + 4, side * 11], [rx + 11, side * 14]], { w: 1.07, seed: side + 55 });
    }
    ctx.globalAlpha = 1;
  }
  B.ball(0, 0, rx, { ry, n: 410, a: 0.95, sa: 0.7, wash: colors.shell, seed: 92 });
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(0, 0, rx - 1, ry - 0.5, 0, 0, Math.PI * 2);
  ctx.clip();
  if (tuck > 0) ctx.rotate(tuck * state.spin);
  globalThis.DaVinci.shell(B, shellPlan, rx, ry);
  ctx.restore();
  if (tuck < 0.65) for (const side of [-1, 1]) B.knot(rx * 0.80, side * 5, 1.65, 1 - tuck);
  ctx.restore();
}

function draw(state) {
  if ($('camera').value === 'relief') { relief.draw(state, trail); return; }
  ctx.drawImage(texture, 0, 0);
  P.trail(trail.map(map), { a: 0.32, w: 2, every: 2 });
  if ($('sensing').value === 'feelers') {
    const [x, y] = map(state.position);
    const c = Math.cos(state.heading), s = Math.sin(state.heading);
    state.senses.tips.forEach((value, i) => {
      const lateral = FEELER_SPREAD * (i === 0 ? 1 : -1);
      const px = x + scale * (FEELER_ARM * c - lateral * s);
      const py = y + scale * (FEELER_ARM * s + lateral * c);
      P.seg(x, y, px, py, { w: 0.65, a: 0.29, ends: false });
      P.circle(px, py, value ? 5 : 3, { w: 1.2, a: value ? 0.85 : 0.5, seed: i + 74 });
    });
  }
  if (world.stones.length) {
    const origin = map(state.position);
    WHISKERS.forEach(({ angle, reach }, i) => {
      const pressure = state.senses.whiskers[i];
      if (pressure <= 0.03) return;
      const length = scale * reach * (1 - pressure), direction = state.heading + angle;
      const tip = [origin[0] + length * Math.cos(direction), origin[1] + length * Math.sin(direction)];
      P.seg(...origin, ...tip, { w: 1.25, a: 0.52, ends: false });
      P.circle(...tip, 3.5, { w: 1.35, a: 0.85, seed: 93 + i });
    });
  }
  drawShelter(state);
  drawBug(state);
  P.seg(left + 3, H - 19, left + 0.25 * scale, H - 19, { w: 1, a: 0.55, ends: false });
  P.label('25 cm', left + 0.25 * scale + 8, H - 14, { size: 16, a: 0.68 });
}

let ticks = 0, jumps = 0, lastChoice = '';
function show(state) {
  const e = state.echo;
  $('echoPanel').hidden = $('mind').value === 'original' || $('wants').value !== 'hand';
  $('jumpCount').textContent = String(jumps);
  $('lastChoice').textContent = lastChoice || 'Waiting';
  $('echoDrive').textContent = !e?.remaining ? 'Following' :
    (e.command < 0 ? 'Turn away ' : 'Approach ') + Math.abs(e.command) + '%';
  $('restGate').value = e?.rest ?? 0;
  $('restValue').value = percent(e?.rest ?? 0);
  const posture = state.senses.cover ? 'Sheltered' : label[state.posture];
  if ($('posture').textContent !== posture) $('posture').textContent = posture;
  for (const [id, value, text] of [
    ['seekWant', state.wants.seek, 'seekValue'], ['rollWant', state.wants.roll, 'rollValue'],
    ['need', state.need, 'needValue'],
    ['energy', state.energy, 'energyValue'],
  ]) {
    $(id).value = value;
    $(text).value = percent(value);
  }
  const { curl, walk, roll } = state.energySpent;
  $('energySpent').textContent = [curl, walk, roll].map(value => (value * 100).toFixed(1) + '%').join(' / ');
  $('speed').textContent = state.speed.toFixed(2) + ' m/s';
  $('rollWork').textContent = (state.rollJoules * 1000).toFixed(0) + ' mJ · ' + (100 * state.heightClimbed).toFixed(1) + ' cm climbed';
  $('loadRow').hidden = $('load').hidden = !state.local;
  $('grownRow').hidden = $('grownNote').hidden = !state.grown;
  if (state.grown) {
    const g = state.grown, n = x => x.toFixed(2);
    $('grownNote').textContent = `roll ${n(g.rates.roll[0])} · walk ${n(g.rates.walk[0])} per m · uphill roll ${n(g.rates.up.roll)} · walk ${n(g.rates.up.walk)} · getting going ${n(g.switchCost)} · stone memory ${g.cells} cells · stalls felt ${g.stalls}${g.rolls ? ` · counts on a roll lasting ${n(g.reach)} m` : ''}${g.frustration > 0 ? ' (stuck now)' : ''}`;
  }
  if (state.local) $('load').textContent = [state.local.load, state.local.drive, state.local.legs].map(percent).join(' · ');
  $('scent').textContent = percent(state.senses.scent);
  const { scentChange, rollShift } = state.senses;
  const delta = Math.round(100 * rollShift);
  const trend = scentChange > .05 ? 'Warmer' : scentChange < -.05 ? 'Colder' : 'Steady';
  $('trend').value = state.arrivedAt !== null ? 'Sheltered · trip recorded' : !readings.length ?
    'Sampling scent…' : trend + ' · Roll desire ' + (delta > 0 ? '+' : '') + delta + ' points';
  $('texture').textContent = [state.senses.tips[0], state.senses.contact, state.senses.tips[1]]
    .map(value => value ? 'Rough' : 'Smooth').join(' / ');
  $('whiskerRow').hidden = world.stones.length === 0;
  $('whiskers').hidden = world.stones.length === 0;
  const [frontLeft, frontRight, sideLeft, sideRight] = state.senses.whiskers;
  $('whiskers').textContent = [Math.max(frontLeft, sideLeft), Math.max(frontRight, sideRight)]
    .map(percent).join(' / ');
  $('gapReadout').hidden = !gap;
  $('gapResult').hidden = !gap;
  if (gap) {
    const result = gap.result();
    $('gapResult').textContent = result.crossed === 'through' ? 'Through gap' :
      result.crossed === 'flank' ? (result.withdrew ? 'Withdrew, went around' : 'Around stones') :
      result.withdrew ? 'Withdrew from gap' : result.bilateral ? 'Both sides touching' :
      result.entered ? 'At the gap' : 'Approaching';
  }
  $('elevation').textContent = (100 * state.pose.center[2]).toFixed(1) + ' cm';
  $('time').textContent = ((state.arrivedAt ?? state.time) - startTime).toFixed(1) + ' s';
}

function restart() {
  ticks = jumps = 0;
  lastChoice = '';
  if ($('demo').value !== 'manual') {
    $('ground').value = 'smooth';
    target = far;
  }
  const kind = $('ground').value;
  const trial = Number($('gapTrial').value);
  world = course(kind, kind === 'gap' ? [...GAP_TRIALS, 149][trial] : 12, Number($('gapWidth').value));
  $('gapControls').hidden = kind !== 'gap';
  gap = kind === 'gap' ? gapObserver(world) : null;
  const seed = kind === 'gap' ? Math.min(3, trial + 1) : 1;
  const mode = $('mind').value;
  const grown = $('wants').value === 'grown';
  const designed = $('wants').value === 'designed' || grown;
  document.querySelector('h1').textContent = grown ? 'Pillbug · grown brain' : designed ? 'Pillbug · designed wants' : mode === 'original' ? 'Pillbug' : 'Pillbug · BOLT brain';
  const mind = mode === 'original' || designed ? null : implant(seed, mode !== 'cut', mode === 'extended');
  // Designed wants: the want layer the designer wrote from the body card (autobrain/, measured costs),
  // run as its schooled cells. The hand-designed pillbug stays the default.
  // Grown: born from the genome, it keeps what it learned from one trip to the next until the page reloads.
  if (grownBrain && grown) grownMemory = grownBrain.memory();
  if (!grown) grownMemory = null;
  grownBrain = grown ? grownHead({ memory: grownMemory }) : null;
  const brain = grown ? grownBrain : designed ? designedHead(DESIGNS.motor, designedBoard(seed, 16)) : null;
  bug = createPillbug({ world, mind, brain, board: toyBoard(seed,window.HyperBench), goal: target, feelers: $('sensing').value === 'feelers',
    need: $('initialNeed').valueAsNumber / 100, energy: $('initialReserve').valueAsNumber / 100,
    scentMode: $('scentMode').value, seed, rollCost: 'motor', ...loadSense($('loadSense').value) });
  resetNose();
  trail = [];
  budget = startTime = 0;
  drawGround();
  setCamera();
  for (const b of document.querySelectorAll('#arenas button')) b.setAttribute('aria-pressed', String(b.dataset.ground === kind));
  refresh();
}

function refresh() {
  const state = bug.snapshot();
  show(state);
  draw(state);
}

function place(point) {
  if (world.stones.some(({ position, radius }) =>
    Math.hypot(point[0] - position[0], point[1] - position[1]) <= radius)) return;
  $('demo').value = 'manual';
  bug.setGoal(point);
  resetNose();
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
$('mind').addEventListener('change', restart);
$('demo').addEventListener('change', restart);
$('ground').addEventListener('change', () => {
  $('demo').value = 'manual';
  target = $('ground').value === 'gap' ? GAP_GOAL : far;
  restart();
});
$('gapWidth').addEventListener('change', restart);
$('gapTrial').addEventListener('change', restart);
for (const b of document.querySelectorAll('#arenas button')) b.addEventListener('click', () => {
  $('ground').value = b.dataset.ground;
  $('ground').dispatchEvent(new Event('change'));
});
$('sensing').addEventListener('change', restart);
$('scentMode').addEventListener('change', restart);
$('loadSense').addEventListener('change', restart);
$('wants').addEventListener('change', restart);
$('near').addEventListener('click', () => { $('demo').value = 'manual'; target = near; restart(); });
$('far').addEventListener('click', () => { $('demo').value = 'manual'; target = gap ? GAP_GOAL : far; restart(); });
$('initialNeed').addEventListener('input', () => {
  $('initialNeedValue').value = percent($('initialNeed').valueAsNumber / 100);
});
$('initialNeed').addEventListener('change', restart);
$('initialReserve').addEventListener('input', () => {
  $('initialReserveValue').value = percent($('initialReserve').valueAsNumber / 100);
});
$('initialReserve').addEventListener('change', restart);
canvas.addEventListener('click', event => {
  const rect = canvas.getBoundingClientRect();
  const px = (event.clientX - rect.left) * W / rect.width;
  const py = (event.clientY - rect.top) * H / rect.height;
  const [x, y] = $('camera').value === 'relief' ? relief.pick(px, py) : [(px - left) / scale, (py - top) / scale];
  if (x >= 0 && x <= WIDTH && y >= 0 && y <= HEIGHT) place([x, y]);
});

function animate(now) {
  if (!paused) {
    budget += Math.min(0.10, (now - last) / 1000);
    while (budget >= DT) {
      if ($('demo').value !== 'manual') {
        const point = shelterMove($('demo').value, ticks, bug.snapshot());
        if (point) { target = point; bug.setGoal(point); resetNose(); startTime = ticks * DT; }
      }
      bug.step();
      if (!$('nose').hidden && ++sampleTicks % Math.round(.5 / DT) === 0) chartScent(bug.snapshot());
      ticks++;
      const e = bug.snapshot().echo;
      if (e?.pulse) jumps++;
      if (e?.remaining === 70) {
        lastChoice = (e.command < 0 ? 'Away' : 'Toward') +
          (e.history && e.prior ? ' (repeat)' : '');
      }
      if (gap) gap.update(bug.snapshot());
      budget -= DT;
      if (++frame % 5 === 0) {
        const state = bug.snapshot();
        if (state.senses.cover) trail.shift();
        else {
          trail.push(state.position);
          if (trail.length > 35) trail.shift();
        }
      }
    }
    refresh();
  }
  last = now;
  requestAnimationFrame(animate);
}
if (!checkEye(reference)) throw Error('Scent eye failed its full-ring replay');
restart();
$('gardenStatus').hidden = true;
updatePause();
requestAnimationFrame(animate);

function setCamera() {
  $('azimuthRow').hidden = $('camera').value !== 'relief';
  relief.setWorld(world, $('azimuth').valueAsNumber * Math.PI / 180);
}
$('camera').addEventListener('change', setCamera);
$('drawing').addEventListener('change', () => draw(bug.snapshot()));
$('azimuth').addEventListener('input', setCamera);
