import { makeBumpTrial, record, TARGET_MODES } from './twin.mjs';
import { traceMotionShortfall } from './shortfall.mjs';

const $ = id => document.getElementById(id);
const canvas = $('world');
const ctx = canvas.getContext('2d');
const P = Pyro.kit(ctx);
const W = canvas.width, H = canvas.height;
const inset = 25, arenaTop = 42, arenaBottom = 382, arenaWidth = W - 2 * inset;
const chartTop = 429, chartBottom = 485;
const modes = Object.keys(TARGET_MODES);
let runs = {}, mode = 'still', elapsed = 0, playing = false, previousFrame;
let hardware;
const duration = () => hardware?.samples.at(-1).t ?? 4;

function redraw() {
  if (hardware) return drawHardware();
  const run = runs[mode];
  if (!run) return;
  const i = Math.min(run.telemetry.length - 1, Math.round(elapsed / 0.02));
  const pose = run.truth.poses[i];
  const sample = run.telemetry[i];
  const motion = run.motionShortfall[i];
  const hit = run.truth.impacts.find(event => event.kind === 'target');
  const sx = arenaWidth / run.parameters.width;
  const sy = (arenaBottom - arenaTop) / run.parameters.height;
  const point = ([x, y]) => [inset + sx * x, arenaBottom - sy * y];

  P.ground(W, H);
  P.label('Rolling arena', inset + 1, 25, { size: 19, bold: true });
  P.label(`${run.parameters.width.toFixed(1)} m × ${run.parameters.height.toFixed(2)} m`, W - inset, 25, { size: 13, align: 'right' });
  ctx.save();
  ctx.beginPath();
  ctx.rect(inset, arenaTop, arenaWidth, arenaBottom - arenaTop);
  ctx.clip();
  P.grid(inset, arenaTop, arenaWidth, arenaBottom - arenaTop, 42);
  if (i > 0) P.trail(run.truth.poses.slice(Math.max(0, i - 42), i + 1).map(row => point(row.robot.position)),
                    { w: 2, a: 0.56 });
  const [tx, ty] = point(pose.target.position);
  P.ball(tx, ty, pose.target.radius * sx, { ry: pose.target.radius * sy, seed: 33, fill: Pyro.tint('moss', 0.22) });
  if (pose.target.velocity[0]) {
    P.arrow(tx, ty + 35, tx + 160 * pose.target.velocity[0], ty + 35, { a: 0.7 });
  }

  const [x, y] = point(pose.robot.position);
  const heading = sample.command.speed > 0 ? sample.command.heading : Number($('angle').value) * Math.PI / 180;
  const radius = pose.robot.radius * sx;
  P.ball(x, y, radius, { seed: 11, wash: Pyro.tint('ochre', 0.25) });
  P.arrow(x, y, x + Math.cos(heading) * radius * 1.5, y - Math.sin(heading) * radius * 1.5,
          { head: 5, w: 1.4 });
  if (hit && Math.abs(pose.t - hit.t) < 0.09) {
    P.circle(x, y, 22, { col: Pyro.tint('rust', 0.9), w: 2 });
  }
  ctx.restore();
  P.line([[inset, arenaTop], [W - inset, arenaTop], [W - inset, arenaBottom],
          [inset, arenaBottom]], { close: true, w: 1.65, seed: 8 });

  const peaks = run.telemetry.map(row => Math.hypot(...row.acceleration));
  const scale = Math.max(4, ...peaks);
  const timeX = t => inset + t * arenaWidth / 4;
  P.label('Sampled acceleration', inset, 409, { size: 16, bold: true });
  P.label(`${scale.toFixed(1)} m/s²`, W - inset, 409, { size: 13, align: 'right' });
  P.seg(inset, chartBottom, W - inset, chartBottom, { a: 0.32, ends: false });
  if (hit) P.seg(timeX(hit.t), chartTop, timeX(hit.t), chartBottom, { col: Pyro.tint('rust', 0.56), ends: false });
  P.line(peaks.map((a, k) => [timeX(run.telemetry[k].t), chartBottom - a / scale * (chartBottom - chartTop)]),
         { w: 1.45, wob: 0.2, ends: false });
  P.seg(timeX(sample.t), chartTop - 2, timeX(sample.t), chartBottom + 4, { a: 0.67, ends: false });
  for (let t = 0; t <= 4; t++) P.label(`${t} s`, timeX(t), H - 11, { size: 13, align: 'center' });
  $('shortfall').textContent = 'Forward speed ' + motion.measuredSpeed.toFixed(2) + ' / ' +
    motion.expectedSpeed.toFixed(2) + ' m/s expected · Shortfall ' + motion.shortfall.toFixed(2) +
    (motion.sustained ? ' · Sustained' : '') + (motion.impact ? ' · Acceleration spike' : '');
  $('time').value = sample.t;
  $('time-value').textContent = `${sample.t.toFixed(2)} s`;
}

function drawHardware() {
  const { model, samples } = hardware;
  const end = Math.max(duration(), 0.01);
  const i = Math.max(0, samples.findLastIndex(row => row.t <= elapsed));
  const sample = samples[i];
  const timeX = t => inset + t * arenaWidth / end;
  P.ground(W, H);
  P.label(model, inset, 25, { size: 19, bold: true });

  const reach = samples.reduce((max, row) => Math.max(max, Math.hypot(...row.position)), 0.05);
  const pixelsPerMetre = (arenaBottom - arenaTop - 34) / (2 * reach);
  const middle = (arenaTop + arenaBottom) / 2;
  const point = ([x, y]) => [W / 2 + x * pixelsPerMetre, middle - y * pixelsPerMetre];
  P.grid(inset, arenaTop, arenaWidth, arenaBottom - arenaTop, 42);
  if (i > 0) P.trail(samples.slice(0, i + 1).map(row => point(row.position)), { w: 2, a: 0.65 });
  P.ball(...point(sample.position), 12, { seed: 33, fill: Pyro.tint('ochre', 0.3) });
  P.label(`Position ${sample.position.map(value => value.toFixed(3)).join(', ')} m`, W - inset, 25,
    { align: 'right', size: 13 });

  const speeds = samples.map(row => Math.hypot(...row.velocity));
  const maxSpeed = samples.reduce((max, row, k) => Math.max(max, row.command.speed, speeds[k]), 0.05);
  const speedY = value => chartBottom - value / maxSpeed * (chartBottom - chartTop);
  P.label('Odometry speed (dark) and command (rust)', inset, 409, { size: 16, bold: true });
  P.label(`${maxSpeed.toFixed(2)} m/s`, W - inset, 409, { size: 13, align: 'right' });
  if (samples.length > 1) {
    P.line(samples.map((row, k) => [timeX(row.t), speedY(speeds[k])]), { ends: false });
    P.line(samples.map(row => [timeX(row.t), speedY(row.command.speed)]),
      { col: Pyro.tint('rust', 0.72), ends: false });
  }
  P.seg(timeX(sample.t), chartTop, timeX(sample.t), chartBottom, { ends: false });
  $('time').value = elapsed;
  $('time-value').textContent = `${sample.t.toFixed(2)} s`;
}

function beetle(x, y, rotation, radius, time, speed) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rotation);
  const bodyX = -radius - 14;
  for (let pair = 0; pair < 3; pair++) {
    for (const sign of [-1, 1]) {
      const knee = bodyX + (pair - 1) * 8;
      const swing = 3.5 * Math.min(1, speed * 2) * Math.sin(time * 32 + pair * Math.PI + sign);
      const points = [[knee, 4 * sign], [knee - 4 + swing, 11 * sign],
                      [knee - 10 + swing, 17 * sign], [knee - 13 + swing, 16 * sign]];
      P.line(points, { w: 1.8, wob: 0.55, seed: 17 + pair, ends: false });
      P.knot(points[1][0], points[1][1], 1.2);
    }
  }
  P.seg(timeX(sample.t), chartTop, timeX(sample.t), chartBottom, { ends: false });
  $('time').value = elapsed;
  $('time-value').textContent = `${sample.t.toFixed(2)} s`;
}

function setPlaying(on) {
  playing = on;
  previousFrame = undefined;
  $('play').textContent = on ? 'Pause' : elapsed >= duration() ? 'Replay' : 'Play';
}

// Both the straight calibration roll and each impact run start on a fresh
// sheet. Sample true contact every 20 ms, independently of sensor noise.
function floor(world) {
  const {width,height,dt}=world.config;
  const nx=13, ny=8, load=new Float64Array(nx*ny);
  const geometry=()=>Array.from(load,(_,i)=>({x:.32*(i%nx),y:.32*Math.floor(i/nx),z:0}));
  let tick=0, surfaceDrag=0;
  return ()=>{
    if(tick++ % Math.round(.02/dt)===0){
      const [x,y]=world.snapshot().robot.position;
      const a=x*(nx-1)/width, b=y*(ny-1)/height;
      for(let i=0;i<load.length;i++){
        load[i]=Math.max(0,1-Math.abs(a-i%nx))*Math.max(0,1-Math.abs(b-Math.floor(i/nx)));
      }
      const drive=HyperBench.sites(world,load,geometry);
      surfaceDrag=2*load.reduce((sum,v,i)=>sum+v*drive[i],0);
    }
    return {surfaceDrag};
  };
}

function prepare() {
  try {
    const speed = Number($('speed').value);
    const heading = Number($('angle').value) * Math.PI / 180;
    const restitution = Number($('bounce').value);
    const noise = $('noise').checked ? { positionNoise: 0.002, velocityNoise: 0.012, accelerationNoise: 0.1 } : {};
    $('speed-value').textContent = `${speed.toFixed(2)} m/s`;
    $('angle-value').textContent = `${$('angle').value}°`;
    $('bounce-value').textContent = restitution.toFixed(2);
    runs = Object.fromEntries(modes.map(key => [
      key, record(makeBumpTrial({ mode: key, speed, heading, floor, parameters: { restitution, ...noise } }),
                  undefined,4,floor),
    ]));
    for (const run of Object.values(runs)) {
      run.motionShortfall = traceMotionShortfall(run.telemetry, run.parameters, new globalThis.EffortCell());
    }
    $('results').replaceChildren(...modes.map(key => {
      const label = document.querySelector(`[data-mode="${key}"]`).textContent;
      const event = runs[key].truth.impacts.find(impact => impact.kind === 'target');
      const row = document.createElement('tr');
      for (const [k, value] of [label, event?.t.toFixed(2) ?? 'Miss', event?.impulse.toFixed(3) ?? '—'].entries()) {
        const cell = document.createElement(k === 0 ? 'th' : 'td');
        if (k === 0) cell.scope = 'row';
        cell.textContent = value;
        row.append(cell);
      }
      return row;
    }));
    $('status').textContent = '';
    $('export').disabled = false;
    redraw();
  } catch (error) {
    setPlaying(false);
    runs = {};
    $('export').disabled = true;
    $('results').replaceChildren();
    $('status').textContent = error.message;
    $('shortfall').textContent = '';
    P.ground(W, H);
  }
}

$('rerun').addEventListener('click',prepare);
for (const button of document.querySelectorAll('[data-mode]')) {
  button.addEventListener('click', () => {
    mode = button.dataset.mode;
    for (const item of document.querySelectorAll('[data-mode]')) {
      item.setAttribute('aria-pressed', String(item === button));
    }
    redraw();
  });
}
for (const id of ['speed', 'angle', 'bounce', 'noise']) {
  $(id).addEventListener('input', prepare);
}
$('play').addEventListener('click', () => {
  if (!hardware && !runs[mode]) return;
  if (elapsed >= duration()) elapsed = 0;
  setPlaying(!playing);
});
$('reset').addEventListener('click', () => {
  elapsed = 0;
  setPlaying(false);
  redraw();
});
$('time').addEventListener('input', () => {
  elapsed = Number($('time').value);
  setPlaying(false);
  redraw();
});
$('export').addEventListener('click', () => {
  const file = new Blob([JSON.stringify({ format: 1, floor: 'hyper-slice-13x8-v1', results: Object.values(runs) })], { type: 'application/json' });
  const url = URL.createObjectURL(file);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'sphero-trials.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

$('hardware-file').addEventListener('change', async ({ target }) => {
  const [file] = target.files;
  if (!file) return;
  try {
    const records = (await file.text()).trim().split(/\r?\n/).map(line => JSON.parse(line));
    const [session] = records;
    const samples = records.filter(row => row.event === 'sample').map(row => row.sample);
    if (session?.event !== 'session' || session.format !== 1 || !samples.length ||
        samples.some((row, i) => !Number.isFinite(row?.t) || row.t < 0 ||
          (i && row.t <= samples[i - 1].t) ||
          ![row.position, row.velocity].every(pair => Array.isArray(pair) &&
            pair.length === 2 && pair.every(Number.isFinite)) || !Number.isFinite(row.command?.speed))) {
      throw new Error('Expected a host recording with timed motion samples.');
    }
    hardware = { model: session.model, samples };
    $('hardware-status').textContent = `${file.name} · ${samples.length} samples`;
    $('hardware-close').hidden = false;
    $('time').max = duration();
    $('time').step = 'any';
    $('reset').click();
  } catch (error) {
    $('hardware-status').textContent = error.message;
  }
});
$('hardware-close').addEventListener('click', () => {
  hardware = undefined;
  $('hardware-file').value = '';
  $('hardware-status').textContent = '';
  $('hardware-close').hidden = true;
  $('time').max = 4;
  $('time').step = 0.02;
  $('reset').click();
});

function animate(now) {
  if (playing) {
    if (previousFrame !== undefined) elapsed = Math.min(duration(), elapsed + (now - previousFrame) / 1000);
    previousFrame = now;
    redraw();
    if (elapsed >= duration()) setPlaying(false);
  }
  requestAnimationFrame(animate);
}
prepare();
requestAnimationFrame(animate);

window.addEventListener('davinci-redraw', redraw);
