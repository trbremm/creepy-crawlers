// Teach steering to rules that were only trained to walk: ES (antithetic, rank-based, Adam) on the browser simulation.
// Task as on the laptop (crawl_target.py): command = clip(bearing of a target 40 m away / 90 deg), score = metres gained in 6 s.
'use strict';
global.window = {}; const S = require('./sim.js'); require('./rules.js'); const R = window.RULES;
const fs = require('fs');
const [name, kind, n, body, gensS] = [process.argv[2], process.argv[3], +process.argv[4], process.argv[5], process.argv[6]];
const GENS = +(gensS || 120), POP = 32, SIG = 0.05, LR = 0.03;
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
let s0 = 12345 + name.length; const rnd = () => (s0 = (s0 * 1664525 + 1013904223) >>> 0) / 4294967296;
const gauss = () => { let u = 0; while (!u) u = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rnd()); };
const Z = k => new Array(k).fill(0);
let th0, info;
if (kind === 'chain') th0 = R[name].concat(Z(6));
else { th0 = R[name].slice(); th0[5] = th0[17] = th0[24] = 0; th0 = th0.concat(Z(12)); }
const bodies = body === 'both' ? ['snake', 'wormhead'] : [body];
function make(th, bd) {
  if (kind === 'chain') { const e = new S.Chain(n, bd === 'wormhead' ? 'worm' : bd); const c = new S.SegRule(th);
    if (bd === 'wormhead') { e.bendMask = Array.from({ length: n }, (_, i) => (i >= 1 && i <= 3 ? 1 : 0)); c.bendExtOnly = true; } return [e, c]; }
  const e = new S.Crawler(n); e.bscale = body === 'bscale'; const c = kind === 'leg3' ? new S.LegRule(th, 'leg3', { gAt: 32, qAt: 34 }) : new S.LegRule(th, 'legf'); return [e, c];
}
let phiSeed = 1;
function roll(th, b, bd, sd) {
  const [e, c] = make(th, bd); let o = e.reset(); let ps = sd; const r2 = () => (ps = (ps * 1664525 + 1013904223) >>> 0) / 4294967296;
  c.reset(e, Array.from({ length: e.n }, () => (r2() * 2 - 1) * Math.PI));
  const D = process.env.NEAR && (sd % 2) ? 10 : 40, T = [D * Math.cos(b), D * Math.sin(b)]; let dmin = 1e9;
  for (let t = 0; t < 300; t++) {
    const cm = Math.max(-1, Math.min(1, wrap(Math.atan2(T[1] - e.pos[1], T[0] - e.pos[0]) - e.th) / (Math.PI / 2)));
    o = kind === 'chain' ? e.step(c.act(e.obs(), cm, null)) : e.step(c.act(o, cm, null));
    if (process.env.NEAR) { const hp = kind === 'chain' ? e.pos : e.pos; dmin = Math.min(dmin, Math.hypot(T[0] - hp[0], T[1] - hp[1])); }
  }
  const p = kind === 'chain' ? e.centre() : e.pos; return process.env.NEAR ? D - Math.max(dmin, 1.0) : 40 - Math.hypot(T[0] - p[0], T[1] - p[1]);
}
const TEST = [0, 1, 2, 3, 4, 5, 6, 7].map(k => k * Math.PI / 4);
const test = (th, cmdOff) => { let s = 0, m = 0; for (const bd of bodies) TEST.forEach((b, k) => { s += roll(th, b, bd, 777 + k); m++; }); return s / m; };
const straight = th => { let s = 0; for (const bd of bodies) { const [e, c] = make(th, bd); let o = e.reset(); c.reset(e, Array.from({ length: e.n }, (_, i) => Math.sin(i * 7.1) * 3)); const x0 = kind === 'chain' ? e.centre() : e.pos.slice();
  for (let t = 0; t < 300; t++) o = kind === 'chain' ? e.step(c.act(e.obs(), 0, null)) : e.step(c.act(o, 0, null)); const p = kind === 'chain' ? e.centre() : e.pos; s += Math.hypot(p[0] - x0[0], p[1] - x0[1]); } return s / bodies.length; };
let th = th0.slice(); const m = th.map(() => 0), v = th.map(() => 0); const t0 = Date.now();
const before = test(th0), walk0 = straight(th0); let best = th.slice(), bestS = before;
for (let g = 1; g <= GENS; g++) {
  const r0 = rnd() * 2 * Math.PI, bs = [0, 1, 2].map(k => r0 + k * 2 * Math.PI / 3), sd = (g * 31) >>> 0, E = [], F = [];
  for (let p = 0; p < POP / 2; p++) { const eps = th.map(() => gauss()); E.push(eps); for (const sg of [1, -1]) { const c = th.map((x, j) => x + sg * SIG * eps[j]); let f = 0; for (const bd of bodies) bs.forEach((b, k) => f += roll(c, b, bd, sd + k)); F.push(f); } }
  const N = F.length, ord = [...F.keys()].sort((a, b) => F[a] - F[b]), rk = []; ord.forEach((i, q) => rk[i] = q / (N - 1) - 0.5);
  for (let j = 0; j < th.length; j++) { let gr = 0; for (let q = 0; q < POP / 2; q++) gr += (rk[2 * q] - rk[2 * q + 1]) * E[q][j]; gr /= N * SIG; m[j] = 0.9 * m[j] + 0.1 * gr; v[j] = 0.999 * v[j] + 0.001 * gr * gr; th[j] += LR * (m[j] / (1 - 0.9 ** g)) / (Math.sqrt(v[j] / (1 - 0.999 ** g)) + 1e-8); }
  if (g % 20 === 0) { const s = test(th); if (s > bestS) { bestS = s; best = th.slice(); } }
}
const out = { name, kind, n, body, gens: GENS, before: +before.toFixed(2), after: +bestS.toFixed(2), walk0: +walk0.toFixed(2), walk1: +straight(best).toFixed(2), secs: (Date.now() - t0) / 1000, theta: best };
fs.writeFileSync(`out_${name}_${body}${process.env.NEAR ? '_near' : ''}.json`, JSON.stringify(out));
console.log(name, body, n, 'gain towards target (8 bearings):', out.before, '->', out.after, '| straight walk', out.walk0, '->', out.walk1, '|', out.secs.toFixed(0) + 's');
