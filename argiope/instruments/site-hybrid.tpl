<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.tv-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
.cc-row label{min-width:6.5em}
#replay{font-size:13px;color:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="620" aria-label="Top: the arena with the nest in the middle and four food places. Bottom: the memory strip, newest on the left, each slice holding a cue and where the food was."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="arm">
            <button class="cc-btn on" type="button" data-arm="H_flat">@@AG:fields:button@@</button>
            <button class="cc-btn" type="button" data-arm="H_fade4">@@AG:fields:button-2@@</button>
            <button class="cc-btn" type="button" data-arm="H_first">@@AG:fields:button-3@@</button>
            <button class="cc-btn" type="button" data-arm="L">@@AG:fields:button-4@@</button>
            <button class="cc-btn" type="button" data-arm="N">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="rev"><button class="cc-btn on" type="button" data-r="0">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-r="1">@@AG:fields:button-7@@</button></span></div>
        <div class="cc-row"><label for="dens">@@AG:fields:label-3@@</label><input id="dens" type="range" min="0" max="3" step="1" value="@@AG:initial:dens@@"><span id="densv">1x</span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="place"><button class="cc-btn on" type="button" data-p="even">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" data-p="jit">@@AG:fields:button-9@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="play">@@AG:fields:button-10@@</button><button class="cc-btn" type="button" id="many">@@AG:fields:button-11@@</button></div>
        <p class="tv-out" id="out"></p>
        <p id="replay"></p>
      </div>
      <p><b>Try first:</b> leave it on <i>matching mean</i> and live a day. The first four trips are lit. After that the creature walks in the dark to the place its memory points at. Then pick <i>two cues swap</i> and run 100 days. The matching mean averages every past lesson, so after the swap it goes back to the old place almost every time. <i>Newest match wins</i> searches its memory outward from now and stops at the first match. It gets both right.</p>
      <div class="cc-note"><b>Honest note.</b> The body, eye, path integration and the end-of-trip reveal are hand scaffolds. The memory strip is a volume (density-averaged links, read by the field port). The match is a schooled ring part (3 seeds; seed 1 here). The mean, the fading power and the first-match latch are hand operations. 200 days per setting, 3 seeds (<code>hybrid/creature.py</code>).</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <table class="cc-claims"><tr><th>Recall by</th><th>Steady days</th><th>After a swap</th></tr>
          <tr><td>Exact attention (a transformer step)</td><td class="ok">1.00</td><td class="fail">0.00</td></tr>
          <tr><td>Same with a distance penalty (0.8 per slice)</td><td class="ok">1.00</td><td class="fail">0.37</td></tr>
          <tr><td>Hybrid: schooled match + mean, ½x-3x</td><td class="ok">0.99-1.00</td><td class="fail">0.00-0.01</td></tr>
          <tr><td>Hybrid + the strip's own fading</td><td class="ok">0.97-1.00</td><td class="fail">0.25-0.32</td></tr>
          <tr><td>Hybrid + fading to the 4th power</td><td>0.82-0.96</td><td>0.86-0.90</td></tr>
          <tr><td>Hybrid, newest match wins</td><td class="ok">1.00</td><td class="ok">1.00</td></tr>
          <tr><td>Last slice only (local)</td><td class="fail">0.34-0.38</td><td class="fail">0.34-0.42</td></tr>
          <tr><td>No memory</td><td class="fail">0.24</td><td class="fail">0.25</td></tr></table>
        <p>@@AG:fields:p-3@@</p>
        <p>@@AG:fields:p-4@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/hybrid/README.md">hybrid/README.md</a>. Related: <a href="../volume/transformers.html">Remembering in a travelling wave</a>, <a href="../volume/tensors.html">Can a volume do what a tensor does?</a></p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="match_data.js"></script>
<script>
'use strict';
const $ = id => document.getElementById(id), MD = window.MATCH_DATA;
const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = 900, H = 620;
cv.width = 2 * W; cv.height = 2 * H; ctx.scale(2, 2);
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
const wrap = d => Math.atan2(Math.sin(d), Math.cos(d)), arrow = a => [Math.cos(a), Math.sin(a)], range = n => Array.from({ length: n }, (_, i) => i);
const norm = v => Math.hypot(v[0], v[1]), unit = v => { const l = norm(v) + 1e-12; return [v[0] / l, v[1] / l]; };
const S = 16, TICKS = 30, SPEED = 0.08, TURN = 25 * Math.PI / 180, NOISE = 8 * Math.PI / 180, HIT = 0.2, WIDTH = 0.6, CUT = 2.4;
const PATCH = range(4).map(i => arrow(i * Math.PI / 2)), CUE = range(4).map(c => 2 * Math.PI * c / 4 + 0.3);
const CUE_TINT = ['ember', 'sea', 'moss', 'plum'];

// the schooled match part (tensorvol/product.py Ring: 4 slices, base constant, read-out harmonics 0-2)
function harm(t, ks) { const o = []; for (const k of ks) { if (k === 0) o.push(1); else o.push(Math.cos(k * t), Math.sin(k * t)); } return o; }
function match(x, th) {
  const p = MD.P; let y = 0;
  for (let s = 0; s < p.w.length; s++) for (const t of th) {
    let z = p.b[s][0]; for (let k = 0; k < 4; k++) z += x[k] * (p.w[s][k][0] * Math.cos(t) + p.w[s][k][1] * Math.sin(t));
    const R = harm(t, [0, 1, 2]); let c = 0; for (let j = 0; j < R.length; j++) c += R[j] * p.r[s][j];
    y += Math.tanh(z) * c / th.length;
  }
  return y;
}
(function () { let worst = 0; MD.ref.x.forEach((x, i) => worst = Math.max(worst, Math.abs(match(x, MD.ref.th) - MD.ref.out[i])));
  $('replay').textContent = `Match part replayed against Python: worst difference ${worst.toExponential(1)} over 12 cases.`; })();

// the memory strip: one slice per trip, two rings (cue, food bearing), density-averaged links (tensorvol/induction.py)
function ringDraw(m, how, r) { const n = Math.max(2, Math.round(16 * m)), ph = r() * 2 * Math.PI; return range(n).map(i => ph + 2 * Math.PI * i / n + (how === 'jit' ? 0.08 * gauss(r) : 0)); }
function maps(rings) {
  const n = rings[0].length, Ms = []; let Hm = rings[0].map(p => [Math.cos(p), Math.sin(p)]);
  rings.forEach((rs, s) => {
    if (s > 0) { const prev = rings[s - 1]; Hm = rs.map(pi => { let a = 0, b = 0, den = 0; prev.forEach((pj, j) => { const d = wrap(pi - pj); if (Math.abs(d) <= CUT) { const k = Math.exp(-0.5 * (d / WIDTH) ** 2); a += k * Hm[j][0]; b += k * Hm[j][1]; den += k; } }); return den ? [a / den, b / den] : [a, b]; }); }
    const M = [[0, 0], [0, 0]]; rs.forEach((p, j) => { const c = Math.cos(p) * 2 / n, si = Math.sin(p) * 2 / n; M[0][0] += c * Hm[j][0]; M[0][1] += c * Hm[j][1]; M[1][0] += si * Hm[j][0]; M[1][1] += si * Hm[j][1]; });
    Ms.push(M);
  });
  return Ms;
}
const mul = (M, u) => [M[0][0] * u[0] + M[0][1] * u[1], M[1][0] * u[0] + M[1][1] * u[1]];

function recall(arm, c, mem, st, r) {
  const rand = () => Math.PI / 2 * Math.floor(r() * 4);
  if (arm === 'N' || !mem.length) return { bearing: rand(), w: [] };
  let lags = range(mem.length).map(i => i + 1); if (arm === 'L') lags = [1];
  const qu = arrow(CUE[c]), q = unit(mul(st.Mc[0], qu)), th = ringDraw(st.m, st.how, r);
  const w = [], v = [];
  for (const l of lags) {
    const [ck, pk] = mem[l - 1], k = mul(st.Mc[l], arrow(CUE[ck]));
    let wi = Math.max(0, match([q[0], q[1], ...unit(k)], th));
    if (arm === 'H_fade4') wi *= (norm(k) / norm(mul(st.Mc[1], qu))) ** 4;
    w.push(wi); v.push(unit(mul(st.Mb[l], arrow(pk * Math.PI / 2))));
  }
  if (arm === 'H_first') { const i = w.findIndex(x => x > 0.5); return i < 0 ? { bearing: rand(), w } : { bearing: Math.atan2(v[i][1], v[i][0]), w: w.map((x, j) => j === i ? 1 : 0) }; }
  const sw = w.reduce((a, b) => a + b, 0); if (sw < 1e-3) return { bearing: rand(), w };
  const o = [0, 1].map(k => w.reduce((a, x, j) => a + x * v[j][k], 0)); return { bearing: Math.atan2(o[1], o[0]), w: w.map(x => x / sw) };
}
function walkPath(bearing, r, target) {
  let p = [0, 0], h = 0; const path = [[0, 0]];
  for (let t = 0; t < TICKS; t++) {
    const goal = bearing === null ? PATCH[target] : arrow(bearing), want = Math.atan2(goal[1] - p[1], goal[0] - p[0]);
    h += Math.max(-TURN, Math.min(TURN, wrap(want - h))) + NOISE * gauss(r); p = [p[0] + SPEED * Math.cos(h), p[1] + SPEED * Math.sin(h)]; path.push(p);
    const d = PATCH.map(q => Math.hypot(q[0] - p[0], q[1] - p[1])), i = d.indexOf(Math.min(...d));
    if (d[i] < HIT) return { path, ok: i === target, end: i };
  }
  return { path, ok: false, end: -1 };
}
function day(seed, arm, rev, m, how) {
  const r = rng(seed), pair = range(4).sort(() => r() - 0.5), perm = range(4).sort(() => r() - 0.5);
  let cues = [...perm, ...range(12).map(() => Math.floor(r() * 4))], swap = null;
  if (rev) { const sh = range(4).sort(() => r() - 0.5); swap = sh.slice(0, 2); const other = sh[2]; cues = [...cues.slice(0, 11), ...swap.slice().sort(() => r() - 0.5), ...swap.slice().sort(() => r() - 0.5), other]; }
  const sr = rng(seed + 77), st = { m, how }; st.Mc = maps(range(S).map(() => ringDraw(m, how, sr))); st.Mb = maps(range(S).map(() => ringDraw(m, how, sr)));
  const trips = []; let mem = [];
  cues.forEach((c, t) => {
    if (rev && t === 11) { const a = pair[swap[0]]; pair[swap[0]] = pair[swap[1]]; pair[swap[1]] = a; }
    const lit = t < 4 || (rev && (t === 11 || t === 12));
    const rc = lit ? { bearing: null, w: [] } : recall(arm, c, mem, st, r);
    const wk = walkPath(rc.bearing, r, pair[c]);
    trips.push({ t, c, lit, target: pair[c], memBefore: mem.slice(), w: rc.w, ...wk, swapped: !!(rev && t >= 13 && swap.includes(c)) });
    mem = [[c, pair[c]], ...mem].slice(0, S - 1);
  });
  return trips;
}

const ui = { arm: 'H_flat', rev: 0, m: 1, how: 'even', seed: 1, trips: null, trip: 0, tick: 0, tally: null };
function play() { ui.trips = day(1000 + ui.seed++, ui.arm, ui.rev, ui.m, ui.how); ui.trip = 0; ui.tick = 0; }
function many() {
  let dk = 0, dn = 0, sk = 0, sn = 0;
  for (let k = 0; k < 100; k++) for (const tr of day(50000 + ui.seed++ * 7 + k, ui.arm, ui.rev, ui.m, ui.how)) { if (!tr.lit) { dn++; dk += tr.ok; } if (tr.swapped) { sn++; sk += tr.ok; } }
  ui.tally = { dk, dn, sk, sn }; draw();
}

function draw() {
  P.ground(W, H, 3);
  const cx = 300, cy = 220, R = 150;
  P.label('the arena', 24, 32, { size: 16, bold: true });
  P.circle(cx, cy, R + 40, { w: .8, a: .25, seed: 2 });
  const tr = ui.trips ? ui.trips[Math.min(ui.trip, ui.trips.length - 1)] : null;
  PATCH.forEach((p, i) => { const x = cx + R * p[0], y = cy - R * p[1];
    P.circle(x, y, 18, { w: 1.2, a: .6, seed: 10 + i });
    if (tr && tr.target === i && (tr.lit || ui.tick >= tr.path.length - 1)) P.ball(x, y, 9, { seed: 40 + i, wash: Pyro.tint('ochre', .7) }); });
  P.ball(cx, cy, 10, { seed: 1, n: 3 }); P.label('nest', cx + 14, cy + 4, { size: 12 });
  if (tr) {
    P.wash(g => g.arc(cx, cy, 34, 0, 7), CUE_TINT[tr.c], .35);
    const n = Math.min(ui.tick + 1, tr.path.length), pts = tr.path.slice(0, n).map(p => [cx + R * p[0], cy - R * p[1]]);
    if (pts.length > 1) P.trail(pts, {});
    const e = pts[pts.length - 1]; P.ball(e[0], e[1], 6, { seed: 5, wash: Pyro.tint('rust', .5) });
    P.label(`trip ${tr.t + 1} of 16 · ${tr.lit ? 'lit: it can see the food' : 'dark: it walks to the place it recalls'}`, 520, 60, { size: 14, bold: true });
    if (ui.tick >= tr.path.length - 1 && !tr.lit) P.label(tr.ok ? 'found it' : 'wrong place', 520, 84, { size: 14 });
    if (tr.swapped) P.label('this cue swapped places today', 520, 108, { size: 13 });
  }
  // the strip
  P.label('the memory strip (newest left): cue colour, and an arrow to where the food was', 24, 430, { size: 14, bold: true });
  for (let s = 0; s < S - 1; s++) {
    const x = 50 + s * 54, y = 500; P.circle(x, y, 20, { w: .8, a: .35, seed: 60 + s });
    if (s < S - 2) P.thread([x + 20, y], [x + 34, y], { a: .3 });
    const mem = tr ? tr.memBefore : []; if (s >= mem.length) continue;
    const [c, p] = mem[s]; P.wash(g => g.arc(x, y, 20, 0, 7), CUE_TINT[c], .3);
    const a = arrow(p * Math.PI / 2); P.arrow(x, y, x + 15 * a[0], y - 15 * a[1], { w: 1.4 });
    const w = tr && tr.w[s] ? tr.w[s] : 0; if (w > 0.02 && ui.tick > 0) P.circle(x, y, 24, { w: 1 + 3 * w, a: .8, seed: 90 + s });
  }
  P.label('dark ring: how much that memory counts in the recall', 24, 560, { size: 12 });
  const t = ui.tally; $('out').textContent = t ? `Last 100 days: dark trips found ${(t.dk / t.dn).toFixed(2)}` + (t.sn ? `, swapped cues after the swap ${(t.sk / t.sn).toFixed(2)}` : '') + '.' : '';
}
const seg = (id, fn) => $(id).querySelectorAll('button').forEach(bt => bt.onclick = () => { $(id).querySelectorAll('button').forEach(x => x.classList.remove('on')); bt.classList.add('on'); fn(bt); });
seg('arm', bt => { ui.arm = bt.dataset.arm; ui.tally = null; play(); });
seg('rev', bt => { ui.rev = +bt.dataset.r; ui.tally = null; play(); });
seg('place', bt => { ui.how = bt.dataset.p; ui.tally = null; play(); });
$('dens').oninput = () => { ui.m = [0.5, 1, 2, 3][+$('dens').value]; $('densv').textContent = ['½x', '1x', '2x', '3x'][+$('dens').value]; ui.tally = null; play(); };
$('play').onclick = play; $('many').onclick = many;
play();
setInterval(() => { if (!ui.trips) return; const tr = ui.trips[ui.trip];
  if (ui.tick < tr.path.length + 6) ui.tick++; else if (ui.trip < ui.trips.length - 1) { ui.trip++; ui.tick = 0; } draw(); }, 50);
</script>
</body>
</html>
