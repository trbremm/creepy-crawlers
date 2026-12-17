// Meet a new ball: a hidden body, its own pushes, the card they fill in, and a roll to a mark.
// The ball (body/ball.mjs), the fit (body/card.mjs) and the rules (body/rules.mjs) are the ones the headless runs use.
import { FakeBall, drawBody } from './body/ball.mjs';
import { readPush, buildCard, response } from './body/card.mjs';
import { makeController, TWIN_GUESS } from './body/rules.mjs';

const $ = id => document.getElementById(id);
const cv = $('view'), g = cv.getContext('2d'), P = Pyro.kit(g), W = cv.width, H = cv.height;
const X0 = 170, CM = 26, FLOOR = 330, R = 3.6 * CM;          // start mark, pixels per cm, floor line, ball radius
const ROWS = [
  ['units_per_mps', 'motor units per m/s', v => v.toFixed(0)],
  ['floor_units', 'weakest push that moves it', v => v.toFixed(0) + ' units'],
  ['loop_delay_s', 'how old a reading is', v => (1000 * v).toFixed(0) + ' ms'],
  ['stop_lag_s', 'time to lose its speed', v => (1000 * v).toFixed(0) + ' ms'],
  ['ruler', 'its cm per tape cm', v => v.toFixed(2)],
];
let seed = 7 + Math.floor(Math.random() * 9000), body, runs, pushes, tape, card, last, useTape = false, rule = 'coast', reveal = false, play = null, stops;

function fresh() {
  body = drawBody(seed++); runs = 0; pushes = []; tape = []; card = null; last = null; stops = {};
  say('A new ball. Nothing is known about it yet.'); score(); draw();
}
function truth() {
  const loss = 1 + body.tau * body.drag;
  return { units_per_mps: body.unitsPerMps * loss / body.ruler, floor_units: Math.ceil(body.floor),
    loop_delay_s: body.commandDelay + body.sensorDelay, stop_lag_s: body.tau / loss, ruler: body.ruler };
}
const say = s => { $('say').textContent = s; };
function score() {
  const moved = pushes.filter(p => p && p.moved).length;
  $('score').textContent = pushes.length ? `${pushes.length} push${pushes.length > 1 ? 'es' : ''}, ${moved} moved it` : 'No pushes yet';
}
function refit() { card = buildCard(pushes, useTape ? tape : null); }

function animate(run, kind, done) {
  const t0 = performance.now();
  play = { run, kind, at: 0 };
  const frame = now => {
    if (!play || play.run !== run) return;
    play.at = (now - t0) / 1000;
    draw();
    if (play.at < run.path.at(-1).t) requestAnimationFrame(frame);
    else { play = null; done(); draw(); }
  };
  requestAnimationFrame(frame);
}

function push() {
  if (play) return;
  const units = Number($('units').value), run = new FakeBall(body, seed * 31 + ++runs).pulse({ units, pulseSeconds: 0.8, seconds: 3 });
  const read = readPush(run.lines);
  last = { kind: 'push', read, run, units };
  animate(run, 'push', () => {
    pushes.push(read); tape.push(100 * Math.hypot(...run.truth.position)); refit(); score();
    say(read && read.moved ? `It rolled ${tape.at(-1).toFixed(1)} cm by the tape; it believes ${read.odometry_cm.toFixed(1)} cm.`
      : `${units} units did nothing. Its motors need a harder push than that.`);
  });
}

function roll(which) {
  if (play) return;
  if (which === 'card' && !card) return say('It has no card yet. Push it until something moves.');
  const mark = Number($('mark').value) / 100, c = which === 'card' ? card : TWIN_GUESS;
  const run = new FakeBall(body, seed * 57 + ++runs).run({ seconds: 5, step: makeController({ rule, card: c, mark }) });
  const samples = run.lines.filter(l => l.event === 'sample');
  last = { kind: 'roll', run, t: samples.map(s => s.host_t - samples[0].host_t), speed: samples.map(s => s.sample.velocity[0]) };
  animate(run, 'roll', () => {
    const miss = 100 * (Math.hypot(...run.truth.position) - mark);
    stops[which] = { cm: 100 * Math.hypot(...run.truth.position), miss };
    const how = Math.abs(miss) <= 2 ? 'on the mark' : miss > 0 ? 'past the mark' : 'short of the mark';
    say(`With ${which === 'card' ? 'its own card' : 'the guess'} it stopped ${Math.abs(miss).toFixed(1)} cm ${how}.` +
      (which === 'card' && Math.abs(miss) > 2 && !useTape ? ' Its ruler may be off: let it use your tape.' : ''));
  });
}

window.addEventListener('davinci-redraw', () => draw());
function draw() {
  P.ground(W, H, 3);
  const mark = Number($('mark').value), now = play ? play.run.path.findLast(p => p.t <= play.at) ?? play.run.path[0] : null;
  // The floor, the tape and the mark.
  P.seg(40, FLOOR, W - 40, FLOOR, { w: 2.2 });
  P.stippleRect(40, FLOOR + 4, W - 80, 46, { side: 'top', seed: 5, n: 900 });
  for (let cm = 0; cm <= 60; cm += 5) {
    const x = X0 + cm * CM;
    P.seg(x, FLOOR + 62, x, FLOOR + (cm % 10 ? 76 : 86), { w: 1.2, a: 0.7, ends: false });
    if (cm % 10 === 0) P.label(cm + ' cm', x, FLOOR + 122, { size: 33, align: 'center', a: 0.7 });
  }
  P.thread([X0, FLOOR + 62], [X0 + 60 * CM, FLOOR + 62], { a: 0.5 });
  const mx = X0 + mark * CM;
  P.seg(mx, FLOOR - 2 * R - 40, mx, FLOOR + 50, { w: 1.6, a: 0.75 });
  P.wash(c => c.rect(mx - 2 * CM, FLOOR - 2 * R - 40, 4 * CM, 2 * R + 40), 'moss', 0.16);
  P.label('the mark', mx, FLOOR - 2 * R - 56, { size: 36, align: 'center' });
  P.label('start', X0, FLOOR - 2 * R - 56, { size: 32, align: 'center', a: 0.55 });
  for (const [which, s] of Object.entries(stops)) {
    P.circle(X0 + s.cm * CM, FLOOR - R, R, { a: 0.3, seed: which.length });
    P.label(which === 'card' ? 'card' : 'guess', X0 + s.cm * CM, FLOOR - R + 8, { size: 32, align: 'center', a: 0.45 });
  }
  const bx = X0 + (now ? Math.hypot(now.x, now.y) * 100 : 0) * CM;
  if (now && now.v > 0.02) P.smudge?.(bx - R * 0.9, FLOOR - R, R * 0.9, R * 0.5, { a: 0.12 });
  P.ball(bx, FLOOR - R, R, { seed: 4, wash: Pyro.tint('ochre', 0.2) });

  // What it reported during its last move.
  const top = 520, base = 790, left = 170, wide = W - 340;
  P.label('speed it reported', left, top - 20, { size: 36 });
  P.seg(left, base, left + wide, base, { w: 1.4, a: 0.7 });
  if (last) {
    const t = last.kind === 'push' ? last.read?.t : last.t, sp = last.kind === 'push' ? last.read?.speed : last.speed;
    const span = last.kind === 'push' ? 3 : 5, upto = play ? play.at : span, peak = Math.max(0.12, ...(sp ?? [0])) * 1.15;
    const x = s => left + wide * s / span, y = v => base - (base - top) * v / peak;
    if (last.kind === 'push' && last.read) {
      P.hatch(x(last.read.on), top, x(last.read.off) - x(last.read.on), base - top, { a: 0.16, gap: 12 });
      P.label('motor on', x(last.read.on) + 8, top + 26, { size: 32, a: 0.6 });
    }
    if (sp) t.forEach((s, i) => { if (s <= upto) P.knot(x(s), y(sp[i]), 5, 0.85); });
    else if (!play) P.label('it did not move', left + wide / 2, (top + base) / 2, { size: 42, align: 'center', a: 0.6 });
    if (!play && last.kind === 'push' && last.read?.moved && card) {
      const pts = [];
      for (let s = 0; s <= span; s += 0.02) pts.push([x(s), y(last.read.top_mps * response(s, last.read.on, last.read.off, card.loop_delay_s, card.lag_s, card.stop_lag_s))]);
      P.line(pts, { w: 2, a: 0.55, wob: 0.3, ends: false });
      P.label('the card\'s account of this push', x(span) - 8, top + 26, { size: 32, align: 'right', a: 0.6 });
    }
    for (let s = 0; s <= span; s++) P.label(s + ' s', x(s), base + 40, { size: 32, align: 'center', a: 0.6 });
  }

  // The card.
  const cy = 880, cols = [170, 720, 960, 1420];
  P.plate?.(120, cy - 20, W - 240, 330, {});
  P.label('body card', cols[0], cy + 34, { size: 42, bold: true });
  P.label('the guess', cols[1], cy + 34, { size: 33, a: 0.6 });
  P.label('its own pushes', cols[2], cy + 34, { size: 33, a: 0.6 });
  if (reveal) P.label('hidden body', cols[3], cy + 34, { size: 33, a: 0.6 });
  const real = truth();
  ROWS.forEach(([key, label, fmt], i) => {
    const y = cy + 84 + i * 48, value = card && card[key];
    P.label(label, cols[0], y, { size: 36 });
    P.label(fmt(TWIN_GUESS[key] ?? 1), cols[1], y, { size: 36, a: 0.6 });
    P.label(value == null ? (key === 'ruler' && card ? 'cannot tell alone' : '?') : fmt(value), cols[2], y, { size: 36, bold: value != null });
    if (reveal) P.label(fmt(real[key]), cols[3], y, { size: 36, a: 0.7 });
  });
}

const seg = (id, key, set) => $(id).addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  for (const o of $(id).children) o.classList.toggle('on', o === b);
  set(b.dataset[key]);
});
seg('tape', 'on', v => { useTape = v === '1'; if (pushes.length) refit(); draw(); });
seg('rules', 'rule', v => { rule = v; });
$('units').addEventListener('input', () => { $('unitsOut').textContent = $('units').value + ' units'; });
$('mark').addEventListener('input', () => { $('markOut').textContent = $('mark').value + ' cm'; stops = {}; draw(); });
$('push').addEventListener('click', push);
$('guess').addEventListener('click', () => roll('guess'));
$('card').addEventListener('click', () => roll('card'));
$('fresh').addEventListener('click', () => { play = null; fresh(); });
$('reveal').addEventListener('click', () => { reveal = !reveal; $('reveal').setAttribute('aria-pressed', reveal); draw(); });
$('unitsOut').textContent = $('units').value + ' units'; $('markOut').textContent = $('mark').value + ' cm';
fresh();
window.bodycardToy = { state: () => ({ card, pushes: pushes.length, stops, truth: truth(), playing: !!play }) };
