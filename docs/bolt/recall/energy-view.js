import { compareEnergy } from './energy-comparison.js';

const $ = id => document.getElementById(id);
const canvas = $('energy-plot'), ctx = canvas.getContext('2d');
const P = Pyro.kit(ctx);
const time = $('energy-time'), play = $('energy-play'), metric = $('energy-metric');
const bench = compareEnergy(BoltTwin);
const modes = ['Awake idle', 'Continuous', 'Three starts'];
const colors = ['#6b6152', '#1d645a', '#964f2e'];
const names = { driveJoules: 'Drive energy (J)', supplyAmps: 'Supply current (A)' };
const units = { driveJoules: 'J', supplyAmps: 'A' };
const limits = Object.fromEntries(Object.keys(names).map(key =>
  [key, Math.max(...bench.rows.flatMap(row => row.frames.map(sample => sample[key]))) * 1.12]));
let offset = 0, animation = 0, startedAt = 0;

for (let i = 0; i < bench.rows.length; i++) {
  const { distance, driveJoules, supplyJoules } = bench.rows[i];
  const row = $('energy-summary').insertRow();
  const heading = document.createElement('th');
  heading.scope = 'row';
  heading.textContent = modes[i];
  row.append(heading);
  for (const value of [distance.toFixed(2), driveJoules.toFixed(2), supplyJoules.toFixed(2)]) {
    row.insertCell().textContent = value;
  }
}
time.max = String(bench.rows[0].frames.length - 1);

function draw() {
  const width = canvas.clientWidth, height = canvas.clientHeight;
  if (!width || !height) return;
  const density = Math.min(window.devicePixelRatio || 1, 2);
  if (canvas.width !== Math.round(width * density) || canvas.height !== Math.round(height * density)) {
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
  }
  ctx.setTransform(density, 0, 0, density, 0, 0);
  ctx.fillStyle = '#efe3c9';
  ctx.fillRect(0, 0, width, height);

  const left = 43, right = width - 18, top = 29, bottom = height - 93;
  const frame = Number(time.value), elapsed = frame * bench.dt, field = metric.value;
  const limit = limits[field];
  const x = t => left + (right - left) * t / bench.duration;
  const y = value => bottom - (bottom - top) * value / limit;

  ctx.fillStyle = '#423125';
  ctx.font = '12px system-ui';
  ctx.fillText(names[field], left, 17);
  for (let i = 0; i <= 3; i++) {
    const value = limit * i / 3;
    ctx.strokeStyle = '#806b513e';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(left, y(value));
    ctx.lineTo(right, y(value));
    ctx.stroke();
    ctx.fillText(value.toFixed(1), 8, y(value) + 4);
  }
  for (const [i, row] of bench.rows.entries()) {
    ctx.strokeStyle = colors[i];
    ctx.lineWidth = i === 0 ? 1.3 : 2;
    ctx.setLineDash(i === 0 ? [4, 3] : []);
    ctx.beginPath();
    row.frames.forEach((sample, tick) => {
      const px = x(tick * bench.dt), py = y(sample[field]);
      if (tick === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();
  }
  ctx.setLineDash([2, 3]);
  ctx.strokeStyle = '#423125bb';
  ctx.beginPath();
  ctx.moveTo(x(elapsed), top);
  ctx.lineTo(x(elapsed), bottom);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = '#423125';
  ctx.fillText('0 s', left, bottom + 14);
  ctx.textAlign = 'right';
  ctx.fillText(bench.duration.toFixed(1) + ' s', right, bottom + 14);
  ctx.textAlign = 'left';

  for (const i of [1, 2]) {
    const lane = bottom + 36 + (i - 1) * 31, from = left + 92;
    ctx.fillStyle = colors[i];
    ctx.fillText(modes[i], left, lane + 4);
    P.seg(from, lane, right, lane, { w: 1, a: 0.44, ends: false });
    const travelled = bench.rows[i].frames[frame].x - bench.start;
    const px = from + (right - from) * Math.max(0, Math.min(1, travelled / bench.distance));
    P.ball(px, lane, 9, { n: 60, a: 0.92, seed: i + 71, wash: Pyro.tint(i === 1 ? 'moss' : 'clay', 0.4) });
  }
  $('energy-clock').textContent = elapsed.toFixed(2) + ' s';
  $('energy-now').textContent = bench.rows.map((row, i) =>
    modes[i] + ' ' + row.frames[frame][field].toFixed(2) + ' ' + units[field]).join(' · ');
}

function stop() {
  cancelAnimationFrame(animation);
  animation = 0;
  play.textContent = 'Play';
}
function tick(now) {
  const next = Math.min(Number(time.max), offset + Math.floor((now - startedAt) / (bench.dt * 1000)));
  time.value = String(next);
  draw();
  if (next === Number(time.max)) stop(); else animation = requestAnimationFrame(tick);
}
play.addEventListener('click', () => {
  if (animation) { stop(); return; }
  offset = Number(time.value) >= Number(time.max) ? 0 : Number(time.value);
  startedAt = performance.now();
  play.textContent = 'Pause';
  animation = requestAnimationFrame(tick);
});
time.addEventListener('input', () => { stop(); draw(); });
metric.addEventListener('change', draw);
$('motor-energy').addEventListener('bolt:tabhide', stop);
new ResizeObserver(draw).observe(canvas);
draw();
