'use strict';
/* Toddler principle on BOLT's rolling body (continuous dynamics).

   A difficulty ladder d in [0, 1] for the simulated twin's body and sensing:
   motor lag, battery sag, weak turning, left/right imbalance, low grip, carpet
   drag, delays both ways and noisy pose readings. The steering controller is the
   shelf one (ShelfController: shelf bearing eye + steer part) with its 8
   handwritten gains opened up; a small evolution strategy schools the gains in
   one band of the ladder (hard .75-1, range 0-1, easy 0-.25) and the frozen
   gains are examined on fresh worlds at d = 0, .25, .5, .75, 1.

   node sphero/rollschool.cjs probe            default gains across the ladder
   node sphero/rollschool.cjs train ARM SEED   school gains, writes results/rollschool/ARM_sSEED.json
   node sphero/rollschool.cjs exam             examines every schooled file + default gains
*/
const fs = require('node:fs');
const path = require('node:path');
const { Twin, RollingBall, reach } = require('../docs/bolt/twin.js');
const { SEEBUG } = globalThis;

const OUT = path.join(__dirname, 'results', 'rollschool');
const EASY = { motorTau: 0.07, torque: 1.0, yaw: 24, imbalance: 0.0, grip: 0.45, rr: 0.010,
  obsMs: 40, cmdMs: 40, posNoise: 0.0, headNoise: 0.0, velNoise: 0.0 };
const HARD = { motorTau: 0.28, torque: 0.5, yaw: 12, imbalance: 0.15, grip: 0.05, rr: 0.030,
  obsMs: 160, cmdMs: 160, posNoise: 0.008, headNoise: 0.05, velNoise: 0.012 };
const BANDS = { hard: [0.75, 1], mix: [0, 1], easy: [0, 0.25] };
const DEFAULT = [1.8, 0.31, 0.60, 1.7, 0.65, 1.05, 0.09, 0.62];
const NAMES = ['speed slope', 'top speed', 'drive feedforward', 'drive feedback', 'drive limit',
  'turn gain', 'yaw damping', 'turn limit'];

function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}
function gauss(r) { return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()); }

// One world: a level d, each parameter jittered by +-.1 in d, a goal and a sign.
function world(d, r) {
  const p = {};
  for (const k of Object.keys(EASY)) {
    const e = Math.max(0, Math.min(1, d + 0.2 * (r() - 0.5)));
    p[k] = EASY[k] + e * (HARD[k] - EASY[k]);
  }
  p.imbalance *= r() < 0.5 ? -1 : 1;
  p.obsMs = 20 * Math.round(p.obsMs / 20);
  p.cmdMs = 20 * Math.round(p.cmdMs / 20);
  const angle = 2 * Math.PI * r();
  const range = 0.25 + 0.45 * r();
  p.goal = [1 + Math.cos(angle) * range, Math.max(0.15, Math.min(1.35, 0.9 + Math.sin(angle) * range))];
  p.seed = Math.floor(r() * 1e9);
  p.d = d;
  return p;
}

const clip = (x, l) => Math.max(-l, Math.min(l, x));
function controller(g) {
  const [slope, top, ff, fb, dlim, kt, kyd, tlim] = g;
  const seer = new SEEBUG.Seer('bearing_s3', 'steer_s1', 12);
  return (o, goal) => {
    const range = Math.hypot(goal[0] - o.pos[0], goal[1] - o.pos[1]);
    // The twin's own settling rule (Twin.coastingAtGoal): coast once near and slow.
    if (range <= reach && Math.hypot(o.velocity[0], o.velocity[1]) < 0.03) return [0, 0];
    const steer = seer.step(SEEBUG.ringEyes(o.pos, o.th, [goal], 12));
    const fwd = o.velocity[0] * Math.cos(o.th) + o.velocity[1] * Math.sin(o.th);
    const target = Math.min(top, Math.max(0, (range - 0.034) * slope));
    const drive = clip(ff * target + fb * (target - fwd), dlim);
    const turn = clip(kt * steer - kyd * o.yawRate, tlim);
    return [drive + turn, drive - turn].map((v) => Math.round(255 * clip(v, 1)));
  };
}

function episode(g, w) {
  const r = rng(w.seed);
  const m = new Twin({ observationDelayMs: w.obsMs, commandDelayMs: w.cmdMs, motorController: () => [0, 0] });
  m.ball = new RollingBall({ grip: w.grip, rollingResistance: w.rr },
    { motorTau: w.motorTau, torque: w.torque, yaw: w.yaw, imbalance: w.imbalance });
  const ctl = controller(g);
  m.motorController = (o, goal) => ctl({
    pos: [o.pos[0] + w.posNoise * gauss(r), o.pos[1] + w.posNoise * gauss(r)],
    th: o.th + w.headNoise * gauss(r),
    velocity: [o.velocity[0] + w.velNoise * gauss(r), o.velocity[1] + w.velNoise * gauss(r)],
    yawRate: o.yawRate,
  }, goal);
  const start = Math.hypot(w.goal[0] - m.ball.pos[0], w.goal[1] - m.ball.pos[1]);
  while (m.status === 'running') m.step(w.goal);
  const left = Math.hypot(w.goal[0] - m.ball.pos[0], w.goal[1] - m.ball.pos[1]);
  const reached = m.status === 'reached';
  const score = reached ? 1 - 0.5 * m.time / 12 : m.status === 'wall' ? 0 : 0.3 * Math.max(0, 1 - left / start);
  return { reached, wall: m.status === 'wall', time: m.time, score };
}

function mean(xs) { return xs.reduce((a, b) => a + b, 0) / xs.length; }

function probe() {
  const r = rng(77);
  for (const d of [0, 0.25, 0.5, 0.75, 1]) {
    const res = Array.from({ length: 30 }, () => episode(DEFAULT, world(d, r)));
    console.log(`d=${d}: reached ${Math.round(100 * mean(res.map((e) => +e.reached)))}%  wall ${Math.round(100 * mean(res.map((e) => +e.wall)))}%  time ${mean(res.filter((e) => e.reached).map((e) => e.time)).toFixed(2)} s`);
  }
}

// (mu, lambda) evolution strategy on log-gains with common worlds per generation.
function train(arm, seed, gens = +(process.env.GENS || 40), lambda = 16, worlds = 12) {
  const r = rng(1000 + seed * 7919);
  const [lo, hi] = BANDS[arm];
  let mu = DEFAULT.map(Math.log);
  let sigma = 0.25;
  let best = { score: -1 };
  const curve = [];
  for (let gen = 0; gen < gens; gen++) {
    const ws = Array.from({ length: worlds }, () => world(lo + (hi - lo) * r(), r));
    const pop = Array.from({ length: lambda }, (_, i) => {
      const z = i === 0 ? mu.map(() => 0) : mu.map(() => gauss(r));
      const x = mu.map((m, j) => m + sigma * z[j]);
      const g = x.map(Math.exp);
      return { x, g, score: mean(ws.map((w) => episode(g, w).score)) };
    });
    pop.sort((a, b) => b.score - a.score);
    const elite = pop.slice(0, 4);
    mu = mu.map((_, j) => mean(elite.map((e) => e.x[j])));
    sigma = Math.max(0.05, sigma * 0.97);
    curve.push(+pop[0].score.toFixed(4));
    if (gen === gens - 1) best = { gains: mu.map(Math.exp), score: pop[0].score };
    process.stderr.write(`${arm} s${seed} gen ${gen} best ${pop[0].score.toFixed(3)} centre ${pop.find((p) => p.x.every((v, j) => v === mu[j]))?.score ?? ''}\n`);
  }
  fs.mkdirSync(OUT, { recursive: true });
  const file = path.join(OUT, `${arm}_s${seed}.json`);
  fs.writeFileSync(file, JSON.stringify({ arm, seed, gens, lambda, worlds, band: BANDS[arm],
    episodes: gens * lambda * worlds, names: NAMES, gains: best.gains, curve }, null, 1));
  console.log(file, best.gains.map((v) => v.toFixed(3)).join(' '));
}

function exam(n = +(process.env.N || 60)) {
  const levels = [0, 0.25, 0.5, 0.75, 1];
  const sets = levels.map((d, i) => { const r = rng(9000 + i); return Array.from({ length: n }, () => world(d, r)); });
  const entries = [{ arm: 'shelf', seed: '-', gains: DEFAULT }];
  for (const f of fs.readdirSync(OUT).filter((f) => /_s\d+\.json$/.test(f)).sort()) {
    const j = JSON.parse(fs.readFileSync(path.join(OUT, f)));
    entries.push({ arm: j.arm, seed: j.seed, gains: j.gains });
  }
  const rows = entries.map((e) => {
    const cells = sets.map((ws) => {
      const res = ws.map((w) => episode(e.gains, w));
      return { reached: mean(res.map((x) => +x.reached)), wall: mean(res.map((x) => +x.wall)),
        time: mean(res.filter((x) => x.reached).map((x) => x.time)) || null, score: mean(res.map((x) => x.score)) };
    });
    console.log(`${e.arm.padEnd(5)} s${String(e.seed).padEnd(3)} reached ${cells.map((c) => String(Math.round(100 * c.reached)).padStart(3)).join(' ')}   time ${cells.map((c) => (c.time ?? NaN).toFixed(1).padStart(4)).join(' ')}`);
    return { ...e, cells };
  });
  const out = path.join(OUT, process.env.EXAM_OUT || 'exam.json');
  fs.writeFileSync(out, JSON.stringify({ levels, n, easy: EASY, hard: HARD, rows }, null, 1));
  console.log(out);
}

if (require.main === module) {
  const [cmd, a, b] = process.argv.slice(2);
  if (cmd === 'probe') probe();
  else if (cmd === 'train') train(a, +b);
  else if (cmd === 'exam') exam();
  else console.log('usage: probe | train ARM SEED | exam');
}
module.exports = { world, episode, controller, DEFAULT, EASY, HARD, BANDS };
