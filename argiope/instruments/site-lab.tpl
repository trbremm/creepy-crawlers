<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Wire real trained brain units together, watch a bug use your brain, and test it against reference builds.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);
  --ok:light-dark(#2f6b3a,#7fc08a);--part:light-dark(#8a5a12,#e0b264);--bad:light-dark(#8e2f25,#e8877b)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15.5px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:clamp(14px,3vw,34px) max(2.5vw,12px) 60px}
h1,h2,h3{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15}
h1{font-size:clamp(26px,4vw,40px);margin:0 0 6px}
h2{font-size:19px;margin:0 0 8px}
p{margin:0 0 10px;max-width:76ch}
a{color:var(--acc)}
.mute{color:var(--mute)} .small{font-size:13.5px}
.back{font-size:14px;display:inline-block;margin-bottom:12px}
.cols{display:grid;grid-template-columns:minmax(330px,440px) 1fr;gap:18px;margin-top:14px;align-items:start}
@media (max-width:900px){.cols{grid-template-columns:1fr}}
.box{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.box+.box{margin-top:12px}
.bin{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
.tile{position:relative;text-align:left;font:inherit;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:6px;padding:4px 6px 5px;cursor:pointer;min-height:64px;
  background-image:radial-gradient(color-mix(in srgb,var(--ink) 30%,transparent) .9px,transparent 1.3px);background-size:5px 5px}
.tile:hover{border-color:var(--acc)} .tile:focus-visible,button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.tile .m{position:absolute;right:5px;top:3px;font-size:10.5px;color:var(--mute)}
.tile .sym{display:block;font:600 21px/1 Georgia,serif;margin:12px 0 2px}
.tile .nm{display:block;font-size:11.5px;line-height:1.15}
.lines{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column;gap:6px}
.lines li{display:grid;grid-template-columns:auto 1fr auto auto;gap:6px 8px;align-items:center;padding:6px 8px;border:1px solid var(--line);border-radius:8px}
.lines .who{font-weight:600}
.lines input[type=range]{width:100%;accent-color:var(--acc)}
.lines .s{font-variant-numeric:tabular-nums;min-width:44px;text-align:right;font-size:13.5px}
.ib{font:inherit;font-size:13px;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:6px;padding:2px 7px;cursor:pointer}
.ib:disabled{opacity:.35;cursor:default}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}
select,.btn{font:inherit;font-size:14px;border-radius:7px;border:1px solid var(--line);background:var(--bg);color:var(--ink);padding:5px 10px}
.btn{cursor:pointer} .btn.main{background:var(--acc);border-color:var(--acc);color:var(--panel);font-weight:600}
#fey{display:block;width:100%;height:auto;margin-top:6px}
.fl{fill:none;stroke:var(--ink);stroke-width:1.8;stroke-dasharray:5 4} .fo{fill:none;stroke:var(--ink);stroke-width:2}
.vx{fill:var(--panel);stroke:var(--ink);stroke-width:1.9} .vg{font:600 15px Georgia,serif;fill:var(--ink);text-anchor:middle;dominant-baseline:central}
.tl{font-size:13px;fill:var(--ink)} .tl.m{fill:var(--mute);font-size:11.5px} .dot{fill:var(--ink)} .arw{fill:var(--ink)}
.dial{fill:var(--bg);stroke:var(--acc);stroke-width:1.4} .dialt{font-size:11.5px;fill:var(--acc);text-anchor:middle;dominant-baseline:central;font-weight:600}
.live{stroke:var(--acc);stroke-width:3;stroke-dasharray:none}
.pred{margin:8px 0 0;padding:8px 10px;border-left:3px solid var(--acc);background:var(--bg);font-size:14px}
.pred li{margin:2px 0}
.pred ul{margin:4px 0 0;padding-left:18px}
canvas{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);touch-action:none}
.stats{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin:8px 0 2px}
.stats b{font-variant-numeric:tabular-nums}
.drv{font-size:14px;color:var(--mute)} .drv b{color:var(--acc)}
table{border-collapse:collapse;font-size:13.5px;width:100%;margin-top:6px}
th,td{padding:4px 8px 4px 0;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{color:var(--mute);font-weight:600} td.r,th.r{text-align:right;font-variant-numeric:tabular-nums}
tr.mine td{font-weight:600}
.honest{margin:12px 0 0;padding:9px 12px;border-left:3px solid var(--mute);background:var(--panel);font-size:13.5px;max-width:90ch}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<div class="wrap">
<a class="back" href="../method/">the method</a> <span class="mute small">·</span> <a class="back" href="../catalog/">the parts shelves</a>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@ <a href="../catalog/table.html#reactions">reactions</a> do.</p>

<div class="cols">
<div>
  <div class="box">
    <h2>@@AG:fields:h2@@</h2>
    <div class="bin" id="bin"></div>
    <p class="small mute" style="margin:8px 0 0">@@AG:fields:p-2@@</p>
  </div>
  <div class="box">
    <h2>@@AG:fields:h2-2@@</h2>
    <div class="row" style="margin-top:0"><label for="op">@@AG:fields:label@@</label>
      <select id="op">
        <option value="switch">@@AG:fields:option@@</option>
        <option value="blend">@@AG:fields:option-2@@</option>
        <option value="learned">@@AG:fields:option-3@@</option>
      </select></div>
    <ul class="lines" id="lines"></ul>
    <svg id="fey" viewBox="0 0 420 190" role="img" aria-label="Diagram of your brain"></svg>
    <div class="pred" id="pred"></div>
  </div>
</div>

<div>
  <div class="box">
    <h2>@@AG:fields:h2-3@@</h2>
<div data-material="Hidden cells">Wire a part and let the bug run. Each line keeps its own bends.</div>
    <canvas id="cv" width="900" height="640" aria-label="The bug's world: food seeds, stones, a spider and a chirping mate"></canvas>
    <div class="stats" id="stats"></div>
    <div class="drv" id="drv"></div>
    <div class="row">
      <button class="btn main" id="play">@@AG:fields:button@@</button>
      <select id="speed" aria-label="Speed"><option value="1">@@AG:fields:option-4@@</option><option value="3" selected>@@AG:fields:option-5@@</option><option value="8">@@AG:fields:option-6@@</option></select>
      <button class="btn" id="newday">@@AG:fields:button-2@@</button>
      <button class="btn" id="test">@@AG:fields:button-3@@</button>
      <span class="small mute" id="testmsg"></span>
    </div>
  </div>
  <div class="box">
    <h2>@@AG:fields:h2-4@@</h2>
    <p class="small mute" style="margin:0">@@AG:fields:p-3@@</p>
    <table><thead><tr><th>build</th><th class="r">points</th><th class="r">food</th><th class="r">mates</th><th class="r">caught</th><th class="r">on stones</th></tr></thead><tbody id="board"></tbody></table>
  </div>
</div>
</div>

<p class="honest"><b>What is real here.</b> The units are the trained weights from the laptop runs (skill school, two-halves brains, the learned chooser from the creature runs), on the dot body they were first trained on (turn rate and speed from the leg measurements). Each unit sees only the senses of its own school, as in the critters toy. <b>What is new:</b> this world mixes all the things at once, and "blend" and the dials are reactions nobody trained for, so the scoreboard is a real experiment each time you press Test. Orbit and hug were never in the mixed creature; the learned chooser does not know them and ignores them.</p>
</div>

<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script>
<script>
const W = @@AG:measurements:weights@@;
// ---------- shared pieces copied from walk/web/sim.js and page.html (same equations) ----------
const clip = (v, a, b) => Math.max(a, Math.min(b, v));
const EYES = [Math.PI / 4, -Math.PI / 4], SKA = [70, 25, 0, -25, -70].map(d => d * Math.PI / 180), RB = 1.0;
function skillSenses(pos, th, T, X, obs) {
  const x = new Array(22).fill(0), look = (P, o) => { const b = Math.atan2(P[1] - pos[1], P[0] - pos[0]) - th; x[o] = (1 + Math.cos(b - EYES[0])) / 2; x[o + 1] = (1 + Math.cos(b - EYES[1])) / 2; x[o + 2] = clip(1 - Math.hypot(P[0] - pos[0], P[1] - pos[1]) / 20, 0, 1); };
  if (T) look(T, 0); if (X) look(X, 3);
  for (let k = 0; k < 5; k++) { const ux = Math.cos(th + SKA[k]), uy = Math.sin(th + SKA[k]); let best = Infinity;
    for (const o of obs) { const wx = o[0] - pos[0], wy = o[1] - pos[1], rr = o[2] + 0.8 * RB, pr = wx * ux + wy * uy, disc = rr * rr - (wx * wx + wy * wy) + pr * pr;
      if (disc >= 0) { const sq = Math.sqrt(disc); if (pr + sq > 0) best = Math.min(best, Math.max(pr - sq, 0)); } }
    x[6 + k] = clip(1 - best / 6, 0, 1); }
  return x;
}
function bendHidden(key,h) {
  const d=globalThis.HyperBench?.bank(key,h);
  if(d) for(let j=0;j<h.length;j++) h[j]=clip(h[j]+d[j]*(1-h[j]*h[j]),-1,1);
}
function skillAct(t, x, st) { const H = 6, NI = 22, i = H * NI, h = []; for (let j = 0; j < H; j++) { let s = t[i + j]; for (let k = 0; k < NI; k++) s += t[j * NI + k] * x[k]; h.push(Math.tanh(s)); }
  bendHidden(st,h);
  let o = t[i + 3 * H]; for (let j = 0; j < H; j++) o += t[i + H + j] * h[j]; return Math.tanh(o); }
function halvesCmd(th, x, wire, st) {
  const L = [0, 2, 6, 7, 8], Rr = [1, 2, 10, 9, 8];
  const half = (idx, other) => { const h = []; for (let j = 0; j < 4; j++) { let s = th[20 + j]; for (let k = 0; k < 5; k++) s += Math.abs(th[j * 5 + k]) * x[idx[k]]; for (let k = 0; k < 4; k++) s += th[29 + j * 4 + k] * other[k]; h.push(Math.tanh(s)); }
    st.sides ??= [{},{}];
    bendHidden(st.sides[idx===L?0:1],h);
    let o = th[28]; for (let j = 0; j < 4; j++) o += Math.abs(th[24 + j]) * h[j]; return [1 / (1 + Math.exp(-o)), h]; };
  let [dl, hl] = half(L, st[1]), [dr, hr] = half(Rr, st[0]); st[0] = hl; st[1] = hr;
  if (wire === 'cross') [dl, dr] = [dr, dl];
  return clip(dr - dl, -1, 1);
}
// dot body (walk/brain.py): command smoothed with tau 0.3 s; turn rate and speed from the measured leg tables
const DT = 0.02, TAU = 0.3, CMD = [0, 0.1, 0.25, 0.5, 0.75, 1.0], YAW = [0, 0.11, 0.43, 1.32, 1.52, 1.45], SPD = [5.67, 5.52, 4.99, 2.88, 2.24, 2.13];
const interp = (a, X, Y) => { if (a <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (a <= X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (a - X[i - 1]) / (X[i] - X[i - 1]); return Y[Y.length - 1]; };

// ---------- units ----------
const UNITS = {
  seek:   {sym: 'Se', name: 'Seek food', n: 152, w: 'c_seek', mask: [0, 3], when: (x, s) => true, why: 'always'},
  seek2:  {sym: 'Se²', name: 'Seek · two halves', n: 45, w: 'h_seek', halves: 'cross', mask: [0, 3], when: (x, s) => true, why: 'always', arb: 'seek'},
  avoid:  {sym: 'Av', name: 'Avoid stones', n: 152, w: 'c_avoid', mask: [6, 11], when: x => Math.max(...x.slice(6, 11)) > 0.5, why: 'a stone ahead'},
  avoid2: {sym: 'Av²', name: 'Avoid · two halves', n: 45, w: 'h_avoid', halves: 'same', mask: [6, 11], when: x => Math.max(...x.slice(6, 11)) > 0.5, why: 'a stone ahead', arb: 'avoid'},
  flee:   {sym: 'Fl', name: 'Flee the spider', n: 152, w: 'c_flee', mask: [3, 6], when: x => x[5] > 0.35, why: 'spider within 13 m'},
  listen: {sym: 'Li', name: 'Listen for the mate', n: 152, w: 'c_listen', mask: [16, 18], when: (x, s) => s.hunger < 0.3 && Math.max(x[16], x[17]) > 0.02, why: 'not hungry and the mate is heard'},
  orbit:  {sym: 'Or', name: 'Orbit (circle food)', n: 152, w: 'skill_orbit', mask: [0, 3], when: () => true, why: 'always'},
  hug:    {sym: 'Hu', name: 'Hug (follow stones)', n: 152, w: 'skill_hug', mask: [6, 11], when: () => true, why: 'always'},
};
const ARBSK = ['flee', 'avoid', 'warm', 'trail', 'listen', 'seek'];
let build = {op: 'switch', lines: [{u: 'flee', s: 1}, {u: 'avoid', s: 1}, {u: 'listen', s: 1}, {u: 'seek', s: 1}]};

function unitCmd(line, x, st) {
  const U = UNITS[line.u], xi = new Array(22).fill(0); for (let k = U.mask[0]; k < U.mask[1]; k++) xi[k] = x[k];
  const u = U.halves ? halvesCmd(W[U.w], xi, U.halves, st) : skillAct(W[U.w], xi, st); return clip(line.s * u, -1, 1);
}
function learnedPick(x, hunger, have) {
  const A = W.arb_v2_3, f = [x[5], Math.max(...x.slice(6, 11)), 0, 0, 5 * Math.max(x[16], x[17]), hunger], h = [];
  for (let j = 0; j < 8; j++) { let s = A[48 + j]; for (let k = 0; k < 6; k++) s += A[j * 6 + k] * f[k]; h.push(Math.tanh(s)); }
  let best = -1, bs = -Infinity; for (let i = 0; i < 6; i++) { if (!have.has(ARBSK[i])) continue; let s = A[104 + i]; for (let j = 0; j < 8; j++) s += A[56 + i * 8 + j] * h[j]; if (s > bs) { bs = s; best = i; } }
  return best < 0 ? null : ARBSK[best];
}
// the brain: returns [turn command, index of the driving line or -1 (blend: all)]
function brainStep(b, x, S) {
  const L = b.lines; if (!L.length) return [0, null];
  if (b.op === 'blend') { let u = 0; L.forEach((l, i) => u += unitCmd(l, x, S.st[i])); return [clip(u, -1, 1), 'all']; }
  if (b.op === 'learned') {
    const have = new Set(L.map(l => UNITS[l.u].arb || l.u).filter(k => ARBSK.includes(k))), pick = learnedPick(x, S.hunger, have);
    const i = L.findIndex(l => (UNITS[l.u].arb || l.u) === pick); if (i < 0) return [0, null]; return [unitCmd(L[i], x, S.st[i]), i];
  }
  for (let i = 0; i < L.length; i++) if (UNITS[L[i].u].when(x, S)) return [unitCmd(L[i], x, S.st[i]), i];
  return [0, null];
}

// ---------- world ----------
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const R0 = 30, CFG = {stones: 14, spiderV: 3.6, chaseR: 12, food: 3};   // world settings; the page uses these defaults (lab_sweep.js varies them)
function newWorld(seed) {
  const r = rng(seed), U = (a, b) => a + (b - a) * r(), obs = [], food = [];
  for (let k = 0; k < 64; k++) { const a = k / 64 * 2 * Math.PI; obs.push([(R0 + 3) * Math.cos(a), (R0 + 3) * Math.sin(a), 1.6, 1]); }   // the rim
  while (obs.length < 64 + CFG.stones) { const a = U(0, 2 * Math.PI), d = U(5, R0 - 3), rr = U(1, 2.3); const p = [d * Math.cos(a), d * Math.sin(a)]; if (obs.every(o => Math.hypot(o[0] - p[0], o[1] - p[1]) > o[2] + rr + 2.5)) obs.push([p[0], p[1], rr, 0]); }
  const free = () => { for (;;) { const a = U(0, 2 * Math.PI), d = R0 * Math.sqrt(r()) * 0.8, p = [d * Math.cos(a), d * Math.sin(a)]; if (obs.every(o => Math.hypot(o[0] - p[0], o[1] - p[1]) > o[2] + 1.5)) return p; } };
  for (let k = 0; k < CFG.food; k++) food.push(free());
  const sa = U(0, 2 * Math.PI);
  return {r, U, free, obs, food, t: 0, pos: [0, 0], th: U(-Math.PI, Math.PI), c: 0, spider: [24 * Math.cos(sa), 24 * Math.sin(sa)], sleep: 2, chase: 0, rest: 0, sv: U(0, 6.3), mate: free(), mv: U(0, 6.3), phase: U(0, 0.6), ear: [0, 0],
    hunger: 0, eaten: 0, caught: 0, mates: 0, touchN: 0, n: 0, mateCool: 0, st: [[[0,0,0,0],[0,0,0,0]], [[0,0,0,0],[0,0,0,0]], [[0,0,0,0],[0,0,0,0]], [[0,0,0,0],[0,0,0,0]]], trail: [], drv: null, flash: 0};
}
function step(w, b) {
  w.t += DT; w.n++; w.hunger = Math.min(1, w.hunger + DT / 20); w.mateCool = Math.max(0, w.mateCool - DT);
  const near = w.obs.filter(o => Math.abs(o[0] - w.pos[0]) < 9 && Math.abs(o[1] - w.pos[1]) < 9);
  let T = null, bd = Infinity; for (const f of w.food) { const d = Math.hypot(f[0] - w.pos[0], f[1] - w.pos[1]); if (d < bd) { bd = d; T = f; } }
  const x = skillSenses(w.pos, w.th, T, w.sleep > 0 ? null : w.spider, near);
  x[16] = w.ear[0]; x[17] = w.ear[1];
  const [u, drv] = brainStep(b, x, w); w.drv = drv; w.x = x;
  w.c += (u - w.c) * DT / TAU; const ac = Math.abs(w.c); w.th += Math.sign(w.c) * interp(ac, CMD, YAW) * DT;
  const v = interp(ac, CMD, SPD); w.pos = [w.pos[0] + v * Math.cos(w.th) * DT, w.pos[1] + v * Math.sin(w.th) * DT];
  let hit = false; for (const o of near) { const dx = w.pos[0] - o[0], dy = w.pos[1] - o[1], d = Math.hypot(dx, dy); if (d < o[2] + RB) { w.pos = [o[0] + dx / d * (o[2] + RB), o[1] + dy / d * (o[2] + RB)]; hit = true; } }
  w.touchN += hit;
  for (let i = 0; i < w.food.length; i++) if (Math.hypot(w.food[i][0] - w.pos[0], w.food[i][1] - w.pos[1]) < 1.3) { w.eaten++; w.hunger = 0; w.food[i] = w.free(); w.flash = 0.4; }
  // spider: hunts in bouts. It wanders at 1 m/s; when the bug is within 12 m it chases at 3.6 m/s for up to 5 s, then rests 4 s.
  // After a catch it naps 3 s on the far side. (The bug's top speed is 5.7 m/s, slower while turning.)
  const d = [w.pos[0] - w.spider[0], w.pos[1] - w.spider[1]], dd = Math.hypot(...d) || 1e-9;
  if (w.sleep > 0) w.sleep -= DT;
  else if (w.chase > 0 || (w.rest <= 0 && dd < CFG.chaseR)) {
    if (w.chase <= 0) w.chase = 5; w.chase -= DT; w.spider = [w.spider[0] + d[0] / dd * CFG.spiderV * DT, w.spider[1] + d[1] / dd * CFG.spiderV * DT];
    if (w.chase <= 0) w.rest = 4;
    if (dd < 1.5) { w.caught++; const a = Math.atan2(w.pos[1], w.pos[0]) + Math.PI; w.spider = [24 * Math.cos(a), 24 * Math.sin(a)]; w.sleep = 3; w.chase = 0; w.rest = 0; w.flash = -0.6; }
  } else { w.rest -= DT; w.sv += (w.r() - 0.5) * 0.4; const sp = [w.spider[0] + Math.cos(w.sv) * DT, w.spider[1] + Math.sin(w.sv) * DT]; if (Math.hypot(...sp) < R0 - 2) w.spider = sp; else w.sv += Math.PI; }
  // mate: wanders slowly and chirps every 0.6 s (sound as in the critters page)
  w.mv += (w.r() - 0.5) * 0.3; const mp = [w.mate[0] + 0.6 * Math.cos(w.mv) * DT, w.mate[1] + 0.6 * Math.sin(w.mv) * DT]; if (Math.hypot(...mp) < R0 - 2) w.mate = mp; else w.mv += Math.PI;
  const dm = [w.mate[0] - w.pos[0], w.mate[1] - w.pos[1]], on = (((w.t + w.phase) % 0.6) < 0.15) && w.mateCool <= 0, bb = Math.atan2(dm[1], dm[0]) - w.th;
  w.ear = [Math.PI / 2, -Math.PI / 2].map((ea, j) => Math.max(w.ear[j] * (1 - DT / 0.4), on / (1 + Math.hypot(...dm) / 30) * (0.3 + 0.7 * Math.max(0, Math.cos(bb - ea)))));
  if (Math.hypot(...dm) < 2 && w.mateCool <= 0) { w.mates++; w.mateCool = 8; w.mate = w.free(); }
  if (w.n % 5 === 0) { w.trail.push(w.pos.slice()); if (w.trail.length > 160) w.trail.shift(); }
}
const points = w => w.eaten + w.mates - 2 * w.caught;

// ---------- UI: bin, lines, diagram, predictions ----------
const $ = id => document.getElementById(id);
for (const [k, U] of Object.entries(UNITS)) { const b = document.createElement('button'); b.className = 'tile'; b.type = 'button'; b.title = 'Add ' + U.name;
  b.innerHTML = `<span class="m">${U.n}</span><span class="sym">${U.sym}</span><span class="nm">${U.name}</span>`;
  b.onclick = () => { if (build.lines.length < 4) { build.lines.push({u: k, s: 1}); changed(); } }; $('bin').appendChild(b); }
$('op').onchange = e => { build.op = e.target.value; changed(); };
function renderLines() {
  const ul = $('lines'); ul.innerHTML = '';
  build.lines.forEach((l, i) => { const U = UNITS[l.u], li = document.createElement('li');
    li.innerHTML = `<span class="who">${U.sym}</span><input type="range" min="-1" max="2" step="0.25" value="${l.s}" aria-label="dial for ${U.name}"><span class="s">×${l.s}</span>
      <span><button class="ib" ${i ? '' : 'disabled'} title="move up" aria-label="move ${U.name} up">↑</button> <button class="ib" title="remove" aria-label="remove ${U.name}">✕</button></span>`;
    const [rg, sp] = [li.querySelector('input'), li.querySelector('.s')], [up, rm] = li.querySelectorAll('button');
    rg.oninput = () => { l.s = +rg.value; sp.textContent = '×' + l.s; drawFey(); predict(); };
    up.onclick = () => { [build.lines[i - 1], build.lines[i]] = [build.lines[i], build.lines[i - 1]]; changed(); };
    rm.onclick = () => { build.lines.splice(i, 1); changed(); };
    ul.appendChild(li); });
  if (!build.lines.length) ul.innerHTML = '<li class="mute small" style="display:block">No lines yet: click tiles in the bin.</li>';
}
function drawFey() {
  const L = build.lines, n = Math.max(L.length, 1), vx = 238, vy = 95, ys = L.length === 1 ? [vy] : L.map((_, i) => 22 + i * 146 / Math.max(L.length - 1, 1));
  const g = {switch: '1st', blend: '+', learned: '?'}[build.op];
  let s = '';
  L.forEach((l, i) => { const y = ys[i], U = UNITS[l.u], ex = vx - 17, ey = vy + (y - vy) * 0.15, live = world && (world.drv === i || world.drv === 'all');
    s += `<line class="fl${live ? ' live' : ''}" x1="118" y1="${y}" x2="${ex}" y2="${ey}"/><circle class="dot" cx="118" cy="${y}" r="2.8"/>`;
    s += `<text class="tl" x="111" y="${y - 6}" text-anchor="end">${U.name}</text><text class="tl m" x="111" y="${y + 9}" text-anchor="end">${U.n} numbers, frozen</text>`;
    if (l.s !== 1) { const mx = (118 + ex) / 2, my = (y + ey) / 2; s += `<rect class="dial" x="${mx - 19}" y="${my - 10}" width="38" height="20" rx="4"/><text class="dialt" x="${mx}" y="${my}">×${l.s}</text>`; } });
  s += `<line class="fo" x1="${vx + 17}" y1="${vy}" x2="360" y2="${vy}"/><path class="arw" d="M${310} ${vy} l-9 -4.5 v9 z"/><circle class="dot" cx="360" cy="${vy}" r="2.8"/><text class="tl" x="366" y="${vy - 5}">body</text><text class="tl m" x="366" y="${vy + 10}">turn</text>`;
  s += `<circle class="vx" cx="${vx}" cy="${vy}" r="17"/><text class="vg" x="${vx}" y="${vy}">${g}</text>`;
  $('fey').innerHTML = s;
}
function predict() {
  const L = build.lines, P = [], has = k => L.some(l => l.u === k || UNITS[l.u].arb === k), seeky = L.some(l => ['seek', 'seek2', 'orbit'].includes(l.u) && l.s > 0);
  if (!L.length) P.push('An empty brain: the bug walks straight into the rim and stays there.');
  if (L.length && !seeky) P.push('Nothing seeks food: expect almost no food.');
  if (build.op === 'switch' && L.length) {
    P.push('Switching composes when each unit gets its moment (law: pairs and switches compose; superposition does not). The first line whose moment it is drives; "always" units block every line below them.');
    const fi = L.findIndex(l => l.u === 'flee'), ai = L.findIndex(l => UNITS[l.u].when === UNITS.seek.when);
    if (fi > 0 && ai >= 0 && ai < fi) P.push(`${UNITS[L[ai].u].name} is above Flee and is "always": flee never gets its turn, so expect the spider to catch it.`);
    if (has('flee') === false) P.push('No flee: the spider will catch it now and then (−2 each).');
  }
  if (build.op === 'blend' && L.length > 1) P.push('Blend adds every unit\'s turn command into one output, all the time. Tested over 27 world designs: a blend works when every unit is quiet outside its moment. Avoid and seek blend well (blend better in 27 of 27 worlds); flee\'s eyes see the spider across the arena and listen\'s ears hear the mate everywhere, so they never go quiet and spoil a blend (flee + seek: blend worse in 27 of 27).');
  if (build.op === 'learned') { P.push('The learned chooser (trained in the creature runs) picks one of flee, avoid, listen, seek from what it senses and how hungry it is. In the hub tests learned choosers scored about the same as the hand switch.');
    if (L.some(l => ['orbit', 'hug'].includes(l.u))) P.push('It was never taught orbit or hug, so it ignores those lines.'); }
  for (const l of L) { const U = UNITS[l.u];
    if (l.s < 0) P.push(`${U.name} ×${l.s}: a mirrored dial. Expect the opposite behaviour (the tentacle\'s eigen mirror at ×−1 gave a purposeful opposite), e.g. seek ×−1 should turn away from food.`);
    else if (l.s === 0) P.push(`${U.name} ×0: switched off. In a priority switch it still takes its turn, so it blocks the lines below it while its moment lasts.`);
    else if (l.s > 1) P.push(`${U.name} ×${l.s}: amplified past anything it trained on. Expect sharper turns, maybe overshoot or zig-zag.`);
    else if (l.s < 1) P.push(`${U.name} ×${l.s}: dampened. Expect gentler, slower turns.`); }
  $('pred').innerHTML = '<b>What the laws predict</b><ul>' + P.map(p => `<li>${p}</li>`).join('') + '</ul>';
}
function changed() { renderLines(); drawFey(); predict(); world = newWorld(seed); }

// ---------- drawing (sepia ink on wood: the owner's pyrography style, shared kit docs/style/pyro.js) ----------
const cv = $('cv'), g = cv.getContext('2d'), PK = Pyro.kit(g); let world, seed = 1, playing = true, grain = null;
const INK = {'--ink': '#2b1d12', '--acc': '#7a3b1e', '--mute': '#7d6a55', '--panel': '#fbf3e2', '--bad': '#8e2f25'}, css = v => INK[v];   // the board is always pale wood with burnt ink (docs/style/STYLE.md)
function paper() {
  const c = document.createElement('canvas'); c.width = cv.width; c.height = cv.height; const q = c.getContext('2d'), r = rng(7), dark = false;
  const gr = q.createRadialGradient(c.width / 2, c.height / 2, 80, c.width / 2, c.height / 2, c.width * 0.7); gr.addColorStop(0, dark ? '#2a2119' : '#f1e3c8'); gr.addColorStop(1, dark ? '#1b1510' : '#dcc39a');
  q.fillStyle = gr; q.fillRect(0, 0, c.width, c.height); q.strokeStyle = dark ? 'rgba(255,220,170,0.05)' : 'rgba(110,70,30,0.09)';
  for (let k = 0; k < 70; k++) { const y0 = r() * c.height; q.lineWidth = 0.6 + r() * 1.2; q.beginPath(); for (let x = 0; x <= c.width; x += 20) q.lineTo(x, y0 + 7 * Math.sin(x / 140 + k) + 3 * Math.sin(x / 37 + 2 * k)); q.stroke(); }
  return c;
}
function draw() {
  if (!grain) grain = Pyro.board(cv.width, cv.height, 10); const w = world, Wd = cv.width, Hd = cv.height, sc = Math.min(Wd, Hd) / (2 * (R0 + 5)), X = p => Wd / 2 + p[0] * sc, Y = p => Hd / 2 - p[1] * sc;
  const ink = css('--ink'), acc = css('--acc'), mute = css('--mute');
  g.drawImage(grain, 0, 0); g.lineCap = 'round';
  // rim thread
  g.strokeStyle = mute; g.lineWidth = 1; g.setLineDash([2, 5]); g.beginPath(); g.arc(Wd / 2, Hd / 2, (R0 + 3) * sc, 0, 7); g.stroke(); g.setLineDash([]);
  // stones: outline + stipple on the shadow side
  const sr = rng(3);
  for (const o of w.obs) { const cx = X(o), cy = Y(o), rr = o[2] * sc; g.strokeStyle = ink; g.lineWidth = 1.3; g.beginPath(); g.arc(cx, cy, rr, 0, 7); g.stroke(); g.fillStyle = ink;
    for (let k = 0; k < (o[3] ? 6 : 14); k++) { const a = 0.6 + sr() * 2.2, d = rr * (0.45 + 0.5 * sr()); g.fillRect(cx + d * Math.cos(a) - 0.7, cy + d * Math.sin(a) - 0.7, 1.4, 1.4); } }
  // food seeds
  for (const f of w.food) PK.ball(X(f), Y(f), 4.5, { ry: 3, rot: 0.6, seed: Math.round(f[0] * 31 + f[1] * 17), wash: Pyro.tint('rust', 0.55), n: 8, w: 1 });
  // trail
  g.strokeStyle = mute; g.lineWidth = 1; g.beginPath(); w.trail.forEach((p, i) => i ? g.lineTo(X(p), Y(p)) : g.moveTo(X(p), Y(p))); g.lineTo(X(w.pos), Y(w.pos)); g.stroke();
  // mate with chirp arcs
  const mx = X(w.mate), my = Y(w.mate); g.strokeStyle = ink; g.lineWidth = 1.2; g.beginPath(); g.ellipse(mx, my, 6, 4, 0, 0, 7); g.stroke();
  if (((w.t + w.phase) % 0.6) < 0.15 && w.mateCool <= 0) for (let k = 1; k <= 3; k++) { g.beginPath(); g.arc(mx, my, 6 + 6 * k, -0.6, 0.6); g.stroke(); g.beginPath(); g.arc(mx, my, 6 + 6 * k, Math.PI - 0.6, Math.PI + 0.6); g.stroke(); }
  // spider
  const sx = X(w.spider), sy = Y(w.spider); g.strokeStyle = ink; g.fillStyle = ink; g.lineWidth = 1.4;
  for (let k = 0; k < 8; k++) { const a = (k < 4 ? -1 : 1) * (0.5 + 0.35 * (k % 4)) + (k < 4 ? 0 : Math.PI), wig = Math.sin(w.t * 14 + k) * 0.12; g.beginPath(); g.moveTo(sx, sy); g.quadraticCurveTo(sx + 9 * Math.cos(a + wig), sy - 9 * Math.sin(a + wig) - 5, sx + 13 * Math.cos(a + wig), sy - 13 * Math.sin(a + wig)); g.stroke(); }
  g.beginPath(); g.arc(sx, sy, 5, 0, 7); g.globalAlpha = w.sleep > 0 ? 0.35 : 1; g.fill(); g.globalAlpha = 1;
  // the bug
  const bx = X(w.pos), by = Y(w.pos), a = -w.th; g.save(); g.translate(bx, by); g.rotate(a); g.strokeStyle = ink; g.lineWidth = 1.3;
  for (let k = 0; k < 3; k++) for (const s of [-1, 1]) { const ph = Math.sin(w.t * 18 + k * 2 + (s > 0 ? Math.PI : 0)) * 2; g.beginPath(); g.moveTo(-4 + k * 4, 0); g.lineTo(-4 + k * 4 + ph, s * 10); g.stroke(); }
  g.fillStyle = w.flash > 0 ? acc : css('--panel'); g.beginPath(); g.ellipse(0, 0, 8, 5, 0, 0, 7); g.fill(); g.stroke();
  g.fillStyle = ink; g.beginPath(); g.arc(9.5, 0, 3, 0, 7); g.fill();
  g.beginPath(); g.moveTo(11, -1); g.lineTo(17, -5); g.moveTo(11, 1); g.lineTo(17, 5); g.stroke(); g.restore();
  if (w.flash < 0) { g.strokeStyle = css('--bad') || acc; g.lineWidth = 2; g.beginPath(); g.arc(bx, by, 16, 0, 7); g.stroke(); }
  g.fillStyle = ink; g.font = '15px Georgia, serif'; g.fillText(`day ${seed} · ${w.t.toFixed(0)} s of 60`, 14, 24);
}
function stats() {
  const w = world; $('stats').innerHTML = `<span>food <b>${w.eaten}</b></span><span>mate visits <b>${w.mates}</b></span><span>caught <b>${w.caught}</b></span><span>on stones <b>${(100 * w.touchN / Math.max(w.n, 1)).toFixed(0)}%</b></span><span>points <b>${points(w)}</b></span><span>hunger <b>${(100 * w.hunger).toFixed(0)}%</b></span>`;
  const L = build.lines, d = w.drv; $('drv').innerHTML = d === 'all' ? 'Driving: <b>all lines at once</b> (blend)' : d == null ? 'Driving: <b>nobody</b> (walks straight)' : `Driving: <b>${UNITS[L[d].u].name}</b>` + (build.op === 'switch' ? ` <span class="small">(its moment: ${UNITS[L[d].u].why})</span>` : '');
}
let last = performance.now(), acc0 = 0, lastDrv = null;
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing) { acc0 += dt * +$('speed').value; while (acc0 >= DT) { step(world, build); acc0 -= DT; if (world.flash > 0) world.flash = Math.max(0, world.flash - DT); else if (world.flash < 0) world.flash = Math.min(0, world.flash + DT); if (world.t >= 60) { seed++; world = newWorld(seed); } } }
  draw(); stats(); if (world.drv !== lastDrv) { lastDrv = world.drv; drawFey(); }
  requestAnimationFrame(frame);
}
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; };
$('newday').onclick = () => { seed++; world = newWorld(seed); };
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { grain = null; });

// ---------- test: 10 days, the same days for every build ----------
const REF = [['Seek alone', {op: 'switch', lines: [{u: 'seek', s: 1}]}], ['Hand switch: flee, avoid, listen, seek', {op: 'switch', lines: [{u: 'flee', s: 1}, {u: 'avoid', s: 1}, {u: 'listen', s: 1}, {u: 'seek', s: 1}]}]];
const DAYS = Array.from({length: 10}, (_, i) => 1000 + i);
function runDays(b) { const t = {p: 0, food: 0, mates: 0, caught: 0, touch: 0}; for (const d of DAYS) { const w = newWorld(d); while (w.t < 60) step(w, b); t.p += points(w); t.food += w.eaten; t.mates += w.mates; t.caught += w.caught; t.touch += w.touchN / w.n; }
  for (const k in t) t[k] /= DAYS.length; return t; }
const describe = b => b.lines.length ? ({switch: 'switch', blend: 'blend', learned: 'learned chooser'}[b.op] + ': ' + b.lines.map(l => UNITS[l.u].sym + (l.s !== 1 ? '×' + l.s : '')).join(', ')) : 'empty brain';
let refDone = false;
$('test').onclick = () => {
  $('testmsg').textContent = 'running 10 days…'; setTimeout(() => {
    const rows = []; if (!refDone) { for (const [nm, b] of REF) rows.push([nm, runDays(b), false]); refDone = true; }
    rows.push(['yours · ' + describe(build), runDays(JSON.parse(JSON.stringify(build))), true]);
    for (const [nm, t, mine] of rows) { const tr = document.createElement('tr'); if (mine) tr.className = 'mine';
      tr.innerHTML = `<td>${nm}</td><td class="r">${t.p.toFixed(1)}</td><td class="r">${t.food.toFixed(1)}</td><td class="r">${t.mates.toFixed(1)}</td><td class="r">${t.caught.toFixed(1)}</td><td class="r">${(100 * t.touch).toFixed(0)}%</td>`; $('board').appendChild(tr); }
    $('testmsg').textContent = 'done: averages over the same 10 days';
  }, 30);
};
world = newWorld(seed); changed(); requestAnimationFrame(frame);
</script>
<script src="../style/pin.js" data-pin="#cv"></script>
</body>
</html>
