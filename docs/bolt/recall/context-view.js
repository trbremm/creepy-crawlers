import { targetTolerance } from './target.js';

const byId = id => document.getElementById(id);
const canvas = byId('context-board');
const ctx = canvas.getContext('2d');
const pen = Pyro.kit(ctx);
const sector = byId('context-sector');
const policy = byId('context-policy');
const slider = byId('context-time');
const play = byId('context-play');
const clock = byId('context-clock');
let data, example, bounds, cursor = 0, lastTick = 0, frame = null;

const comparedRuns = () => [example.runs.erased, example.runs[policy.value]];

function draw() {
  if (!example) return;
  const w = canvas.clientWidth, h = canvas.clientHeight, ratio = devicePixelRatio || 1;
  if (!w || !h) return;
  const width = Math.round(w * ratio), height = Math.round(h * ratio);
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  pen.ground(w, h);
  const { xmin, xmax, ymin, ymax } = bounds;
  const scale = Math.min((w - 36) / (xmax - xmin + .12), (h - 36) / (ymax - ymin + .12));
  const project = ([x, y]) => [w / 2 + scale * (x - (xmin + xmax) / 2), h / 2 + scale * (y - (ymin + ymax) / 2)];
  const [gx, gy] = project(example.goal);
  const radius = Math.max(3, scale * targetTolerance);
  pen.circle(gx, gy, radius, { w: 1.3, a: .65 });
  pen.knot(gx, gy, 2);
  pen.label('Beacon', gx, gy - radius - 5, { align: 'center', size: 12 });

  const runs = comparedRuns();
  runs.forEach((run, i) => {
    const points = run.poses.slice(0, cursor + 1).map(project);
    pen.trail(points, { w: i ? 3 : 2, a: i ? .9 : .65, tint: i ? 'ember' : 'sea' });
  });
  const control = runs[0].poses[Math.min(cursor, runs[0].poses.length - 1)];
  const current = runs[1].poses[Math.min(cursor, runs[1].poses.length - 1)];
  const [x, y] = project(current), [cx, cy] = project(control);
  pen.ball(x, y, 7, { wash: Pyro.tint('ember', .28) });
  pen.arrow(x, y, x + 17 * Math.cos(current[2]), y + 17 * Math.sin(current[2]), { head: 5, w: 1.5 });
  pen.circle(cx, cy, 9, { col: Pyro.tint('sea', 1), w: 2 });
}

function render() {
  slider.value = cursor;
  clock.textContent = (cursor * data.dt).toFixed(2) + ' s';
  draw();
}

function pause() {
  if (frame !== null) cancelAnimationFrame(frame);
  frame = null;
  play.textContent = 'Play';
}

function animate(now) {
  const ticks = Math.floor((now - lastTick) / (1000 * data.dt));
  if (ticks > 0) {
    cursor = Math.min(Number(slider.max), cursor + ticks);
    lastTick += ticks * 1000 * data.dt;
    render();
  }
  if (cursor >= Number(slider.max)) pause();
  else frame = requestAnimationFrame(animate);
}

function change() {
  pause();
  const rear = sector.value === 'behind';
  for (const option of policy.options) option.disabled = option.value !== 'held' && !rear;
  if (policy.selectedOptions[0].disabled) policy.value = 'held';
  const traces = comparedRuns();
  cursor = 0;
  slider.max = Math.max(...traces.map(run => run.poses.length)) - 1;
  const receipt = run => (run.miss ? 'Miss' : run.seconds.toFixed(2) + ' s to arrival') +
    ' · satisfaction ' + run.score.toFixed(4);
  byId('context-recalled').textContent = receipt(traces[1]);
  byId('context-erased').textContent = receipt(traces[0]);
  byId('context-floor').textContent = example.slick ? 'Low-grip floor' : 'Firm floor';
  render();
}

function chooseTarget() {
  example = data.sample[sector.value];
  const points = [example.goal, ...Object.values(example.runs).flatMap(run => run.poses)];
  const x = points.map(point => point[0]), y = points.map(point => point[1]);
  bounds = { xmin: Math.min(...x), xmax: Math.max(...x), ymin: Math.min(...y), ymax: Math.max(...y) };
  change();
}

try {
  const response = await fetch(new URL('./context-replay.json', import.meta.url));
  if (!response.ok) throw new Error('Replay request failed');
  data = await response.json();
  byId('context-player').hidden = false;
  byId('context-load').hidden = true;
  chooseTarget();
  sector.onchange = chooseTarget;
  policy.onchange = change;
  slider.oninput = () => { pause(); cursor = Number(slider.value); render(); };
  play.onclick = () => {
    if (frame !== null) { pause(); return; }
    if (cursor === Number(slider.max)) { cursor = 0; render(); }
    lastTick = performance.now();
    play.textContent = 'Pause';
    frame = requestAnimationFrame(animate);
  };
  byId('context-recall').addEventListener('bolt:tabhide', pause);
  new ResizeObserver(draw).observe(canvas);
} catch {
  byId('context-player').hidden = true;
  byId('context-load').hidden = false;
  byId('context-load').textContent = 'Replay unavailable. Reload the page to try again.';
}
