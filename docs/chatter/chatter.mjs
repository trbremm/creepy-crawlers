// Talking organs for two balls that share one need and one air.
// Thread "See if interference makes the Spheros invent language" (claude:n0rrc6, 2026-12-16).
// One implementation for the runner (chatter/run.mjs) and the toy (docs/chatter/index.html).
//
// Nothing here gives a code a meaning. Each ball has its own organ: points with place fields
// (eye x clock -> voice ring; ear sheet over the heard wave -> act ring) and a three-factor
// rule dw = eta (R - Rbar) pre (post_chosen - p), R the shared energy, Rbar the organ's own
// running expectation. Voices are 8 phases + silence (3 bits, the partner link's IR byte).
// The channel is world physics: "relay" (hear only the partner), "air" (hear the sum of both
// waves; opposite phases cancel), "copy" (air, and the ear sheet is picked by one's own last
// utterance, an efference copy), "alone" (air, but each ball sees its own food: talk is useless).

export const K = 4; export let T = 2;               // corners, talk ticks
export function setTicks(t) { T = t; }
export let P = 8, V = 9, SIL = 8;                   // phases, voice points (P phases + silence), silence index
// a narrower voice: P phases evenly round the circle (P = 2: two opposite phases that cancel each other)
export function setVoices(p) { P = p; V = p + 1; SIL = p; }
export const CHANNELS = ['relay', 'air', 'copy', 'alone'];
const G = 15, SPAN = 2.1, STEP = 2 * SPAN / (G - 1), WIDTH = 0.3;
export const EAR = G * G;

export function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function gauss(rng) { let u = 0; while (u === 0) u = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rng()); }

export function phasor(sym) { return sym === SIL ? [0, 0] : [Math.cos(sym * 2 * Math.PI / P), Math.sin(sym * 2 * Math.PI / P)]; }

// ear sheet: place-field activity over the heard wave, divided by its sum (density-averaged)
const CX = new Float64Array(EAR), CY = new Float64Array(EAR);
for (let i = 0; i < G; i++) for (let j = 0; j < G; j++) { CX[i * G + j] = -SPAN + i * STEP; CY[i * G + j] = -SPAN + j * STEP; }
export const earCentres = { x: CX, y: CY, grid: G };
// only points within 3 widths of the wave fire (local reach); returns [idx[], act[]]
export function earActivity(z) {
  const idx = [], act = []; let s = 0; const r2 = (3 * WIDTH) ** 2;
  for (let k = 0; k < EAR; k++) {
    const dx = z[0] - CX[k], dy = z[1] - CY[k], d2 = dx * dx + dy * dy;
    if (d2 < r2) { const a = Math.exp(-d2 / (2 * WIDTH * WIDTH)); idx.push(k); act.push(a); s += a; }
  }
  if (s === 0) { // wave outside the sheet: nearest point
    let best = 0, bd = Infinity; for (let k = 0; k < EAR; k++) { const d = (z[0] - CX[k]) ** 2 + (z[1] - CY[k]) ** 2; if (d < bd) { bd = d; best = k; } }
    return [[best], [1]];
  }
  for (let i = 0; i < act.length; i++) act[i] /= s;
  return [idx, act];
}

export function makeOrgan(rng, channel, opt = {}) {
  const sheets = channel === 'copy' ? V : 1;
  const o = {
    channel, sheets,
    wv: new Float64Array(K * T * V).map(() => 0.01 * gauss(rng)),            // (eye corner, tick) -> voice
    wa: new Float64Array(T * sheets * EAR * K).map(() => 0.01 * gauss(rng)), // (tick, own-voice sheet, ear point) -> act
    we: new Float64Array(K * K).map(() => 0.01 * gauss(rng)),                // eye corner -> act (lets "alone" act on its own sight)
    listen: !!opt.listen,                                                     // listen before you speak: last tick's ear -> this tick's voice
    wl: opt.listen ? new Float64Array(T * EAR * V).map(() => 0.01 * gauss(rng)) : null,
    etaV: opt.etaV ?? 0.5, etaA: opt.etaA ?? 0.5, rbar: 0.25, alpha: 0.01, beta: opt.beta ?? 1,
  };
  return o;
}

function softmaxPick(logits, rng, beta) {
  let m = -Infinity; for (const l of logits) m = Math.max(m, l);
  const p = logits.map(l => Math.exp(beta * (l - m))); const s = p.reduce((a, b) => a + b, 0);
  for (let i = 0; i < p.length; i++) p[i] /= s;
  let r = rng(), c = 0; for (let i = 0; i < p.length; i++) { c += p[i]; if (r < c) return [i, p]; }
  return [p.length - 1, p];
}

export function speak(o, eye, t, rng, prev = null) {
  const base = (eye * T + t) * V; const logits = Array.from(o.wv.subarray(base, base + V));
  if (o.listen && prev) for (let i = 0; i < prev.idx.length; i++) { const row = (t * EAR + prev.idx[i]) * V; for (let j = 0; j < V; j++) logits[j] += prev.act[i] * o.wl[row + j]; }
  const [sym, p] = softmaxPick(logits, rng, o.beta); return { sym, p, base, t, prev };
}

export function act(o, eye, heard, rng) { // heard[t] = {idx, act, sheet}
  const logits = new Array(K).fill(0);
  for (let j = 0; j < K; j++) logits[j] += o.we[eye * K + j];
  for (let t = 0; t < T; t++) {
    const h = heard[t], off = (t * o.sheets + h.sheet) * EAR;
    for (let i = 0; i < h.idx.length; i++) { const row = (off + h.idx[i]) * K; for (let j = 0; j < K; j++) logits[j] += h.act[i] * o.wa[row + j]; }
  }
  const [choice, p] = softmaxPick(logits, rng, o.beta); return { choice, p, logits };
}

export function learn(o, R, says, eye, heard, decision) {
  const d = R - o.rbar; o.rbar += o.alpha * (R - o.rbar);
  for (const s of says) for (let j = 0; j < V; j++) {
    const g = o.etaV * d * ((j === s.sym ? 1 : 0) - s.p[j]); o.wv[s.base + j] += g;
    if (o.listen && s.prev) for (let i = 0; i < s.prev.idx.length; i++) o.wl[(s.t * EAR + s.prev.idx[i]) * V + j] += g * s.prev.act[i];
  }
  for (let j = 0; j < K; j++) {
    const g = o.etaA * d * ((j === decision.choice ? 1 : 0) - decision.p[j]);
    o.we[eye * K + j] += g;
    for (let t = 0; t < T; t++) {
      const h = heard[t], off = (t * o.sheets + h.sheet) * EAR;
      for (let i = 0; i < h.idx.length; i++) o.wa[(off + h.idx[i]) * K + j] += g * h.act[i];
    }
  }
}

// one round. world = {light, warm}; yin = organ of BOLT, yang = organ of SPRK+.
// opts: learn (bool), noise, cut (ear hears only noise), forced: {yin:[syms], yang:[syms]} replaces a voice in the air
export function round(pair, world, rng, opts = {}) {
  const { yin, yang } = pair, ch = yin.channel, noise = opts.noise ?? 0.15;
  const eyeYin = ch === 'alone' ? world.warm : world.light;   // Yin sees the light (Yang's food) ... or its own food when alone
  const eyeYang = ch === 'alone' ? world.light : world.warm;  // Yang feels the warmth (Yin's food) ... or its own food when alone
  const saysYin = [], saysYang = [], heardYin = [], heardYang = [], air = [];
  for (let t = 0; t < T; t++) {
    const a = speak(yin, eyeYin, t, rng, heardYin[t - 1]), b = speak(yang, eyeYang, t, rng, heardYang[t - 1]);
    saysYin.push(a); saysYang.push(b);
    const sa = opts.forced?.yin ? opts.forced.yin[t] : a.sym, sb = opts.forced?.yang ? opts.forced.yang[t] : b.sym;
    const pa = phasor(sa), pb = phasor(sb);
    const nz = () => [noise * gauss(rng), noise * gauss(rng)];
    const n1 = nz(), n2 = nz();
    let zYin, zYang;
    if (opts.cut) { zYin = n1; zYang = n2; }
    else if (ch === 'relay') { zYin = [pb[0] + n1[0], pb[1] + n1[1]]; zYang = [pa[0] + n2[0], pa[1] + n2[1]]; }
    else { const s = [pa[0] + pb[0], pa[1] + pb[1]]; zYin = [s[0] + n1[0], s[1] + n1[1]]; zYang = [s[0] + n2[0], s[1] + n2[1]]; }
    air.push({ yin: sa, yang: sb, zYin, zYang });
    const [iy, ay] = earActivity(zYin), [ig, ag] = earActivity(zYang);
    heardYin.push({ idx: iy, act: ay, sheet: ch === 'copy' ? a.sym : 0 });
    heardYang.push({ idx: ig, act: ag, sheet: ch === 'copy' ? b.sym : 0 });
  }
  const dYin = act(yin, eyeYin, heardYin, rng), dYang = act(yang, eyeYang, heardYang, rng);
  const fedYin = dYin.choice === world.warm ? 1 : 0, fedYang = dYang.choice === world.light ? 1 : 0;
  const R = (fedYin + fedYang) / 2;
  if (opts.learn) { learn(yin, R, saysYin, eyeYin, heardYin, dYin); learn(yang, R, saysYang, eyeYang, heardYang, dYang); }
  return { world, eyeYin, eyeYang, yinSays: saysYin.map(s => s.sym), yangSays: saysYang.map(s => s.sym), air,
           yinGoes: dYin.choice, yangGoes: dYang.choice, fedYin, fedYang, R };
}

export function makePair(seed, channel, opt = {}) {
  const rng = mulberry32(seed * 7919 + 17);
  return { yin: makeOrgan(rng, channel, opt), yang: makeOrgan(rng, channel, opt), rng };
}
export function randomWorld(rng) { return { light: Math.floor(rng() * K), warm: Math.floor(rng() * K) }; }

// information measures over a list of rounds
export function mi(pairs) { // pairs of [x, y] (any keys); bits
  const n = pairs.length, px = new Map(), py = new Map(), pxy = new Map();
  for (let [x, y] of pairs) { x = String(x); y = String(y); px.set(x, (px.get(x) || 0) + 1); py.set(y, (py.get(y) || 0) + 1); const k = x + '|' + y; pxy.set(k, (pxy.get(k) || 0) + 1); }
  let m = 0; for (const [k, c] of pxy) { const [x, y] = k.split('|'); m += (c / n) * Math.log2((c * n) / (px.get(x) * py.get(y))); }
  return m;
}
export function summarize(rows) {
  const n = rows.length, f = k => rows.reduce((a, r) => a + r[k], 0) / n;
  const voiced = (s) => s !== SIL;
  const both = [], indep = [], yinTick = [], yangTick = [];
  for (let t = 0; t < T; t++) {
    const py = rows.filter(r => voiced(r.yinSays[t])).length / n, pg = rows.filter(r => voiced(r.yangSays[t])).length / n;
    const pb = rows.filter(r => voiced(r.yinSays[t]) && voiced(r.yangSays[t])).length / n;
    both.push(pb); indep.push(py * pg); yinTick.push(py); yangTick.push(pg);
  }
  const vocab = who => { const c = new Array(P).fill(0); for (const r of rows) for (const s of r[who]) if (s !== SIL) c[s]++; return c; };
  const vy = vocab('yinSays'), vg = vocab('yangSays'), sy = vy.reduce((a, b) => a + b, 0) || 1, sg = vg.reduce((a, b) => a + b, 0) || 1;
  const overlap = vy.reduce((a, c, i) => a + Math.min(c / sy, vg[i] / sg), 0);
  return {
    fedYin: f('fedYin'), fedYang: f('fedYang'), R: f('R'),
    miYinSpeaks: mi(rows.map(r => [r.eyeYin, r.yinSays.join('.')])), miYangSpeaks: mi(rows.map(r => [r.eyeYang, r.yangSays.join('.')])),
    miYinHears: mi(rows.map(r => [r.eyeYang, r.yinGoes])), miYangHears: mi(rows.map(r => [r.eyeYin, r.yangGoes])),
    bothVoiced: both.reduce((a, b) => a + b, 0) / T, bothIfIndependent: indep.reduce((a, b) => a + b, 0) / T,
    yinVoicedByTick: yinTick, yangVoicedByTick: yangTick, vocabOverlap: overlap, vocabYin: vy, vocabYang: vg,
  };
}
