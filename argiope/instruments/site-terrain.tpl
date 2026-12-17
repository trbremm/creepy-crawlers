<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Volume bugs from shelf parts share a valley with a cliff ridge, a river, a canal and three bridges. A danger eye built from shelf parts and a half-turn seam keeps them out of the water.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* VOICE everyday explainer for the owner: plain words, real numbers, honest about what fails
   IDEA the arena's bugs in a valley with height and water; one new sense, a danger eye, made from shelf parts and a half-turn seam
   PICTURE a top-down map with relief shading, water that flows, plank bridges, the ridge's cliff hatched; bugs as the arena's glyphs
   COLOUR the arena's pale wood and sepia ink; water blue; species keep the arena's categorical palette
   TYPE Alegreya display + Alegreya Sans text */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(22px,2.4vw,28px);margin-top:18px}
h3{font-size:19px;margin-top:10px}
p{margin:.5em 0}
a{color:inherit}
.band{padding:clamp(18px,3vw,40px) max(4vw,16px)}
.wrap{max-width:1320px;margin:0 auto}
.lede{max-width:75ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:18px;align-items:start}
.fig{position:relative;aspect-ratio:1/1;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:pointer}
.side{display:flex;flex-direction:column;gap:12px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible,canvas:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.seg{display:inline-flex}.seg button{border-radius:0;margin-left:-1.5px}.seg button:first-child{border-radius:8px 0 0 8px;margin-left:0}.seg button:last-child{border-radius:0 8px 8px 0}
label.small{font-size:14px;color:var(--dim)}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 10px;font-size:13px;color:var(--dim)}
.kpi b{display:block;font:700 24px/1.15 Alegreya,Georgia,serif;color:var(--ink);font-variant-numeric:tabular-nums}
.prog{height:6px;border-radius:3px;background:var(--line);overflow:hidden;margin-top:4px}.prog i{display:block;height:100%;width:0;background:var(--ink)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
#chart{display:block;width:100%;height:220px}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13.5px;color:var(--dim);margin-top:4px}
.ln{display:inline-block;width:18px;height:0;border-top:2px solid;vertical-align:4px;margin-right:5px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
.note{font-size:14px;color:var(--dim)}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{text-align:left;padding:5px 6px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:10px 0;padding:8px 12px;border-left:3px solid var(--dim);background:var(--panel);font-size:15px}
.about li{margin:4px 0}
.board{width:100%;height:auto;display:block;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.board .p{fill:var(--bg);stroke:var(--ember);stroke-width:2}.board .f{fill:none;stroke:var(--dim);stroke-width:1.6}.board .t{font:500 13px "Alegreya Sans",system-ui,sans-serif;fill:var(--ink)}
.board .s{font-size:11.5px;fill:var(--dim)}.board .seam{stroke:#c0391b;stroke-width:5;stroke-linecap:round}.board .w{fill:none;stroke:var(--ash);stroke-width:2}
#live{font-size:14px;color:var(--dim);min-height:2.6em}
@media(max-width:900px){.stage{grid-template-columns:minmax(0,1fr)}.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:901px){.stage .fig{position:sticky;top:10px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@ <a href="../arena/">evolution arena</a>'s bugs, built from frozen shelf parts, now share a valley: a cliff ridge with one pass, a river and a canal with three bridges, and a hill with berries on top. Food blooms in one quarter of the valley at a time and the bloom moves on, so staying home starves you. Water carries you off and drowns you in three seconds. One new sense, a <b>danger eye</b>, is made only from parts already on the shelf and a half-turn seam.</p>
  <div class="stage">
    <div class="fig" id="fig"><canvas id="map" tabindex="0" aria-label="The valley from above: relief, river and canal, bridges, the ridge, food dots and the bugs. Click a bug to watch its arrows."></canvas></div>
    <div class="side">
      <div data-material="Walking clocks">Watch the clocks across the valley.</div>
      <div class="kpis">
        <div class="kpi">Generation<b id="kGen">0</b><div class="prog"><i id="kProg"></i></div></div>
        <div class="kpi">Food this season<b id="kFood">0</b></div>
        <div class="kpi">Drowned<b id="kDrown">0</b></div>
        <div class="kpi">Danger eyes<b id="kShore">–</b></div>
      </div>
      <div class="row">
        <button id="play" class="on" aria-pressed="true">@@AG:fields:button@@</button>
        <span class="seg" role="group" aria-label="Speed"><button data-sp="1" class="on">@@AG:fields:button-2@@</button><button data-sp="4">@@AG:fields:button-3@@</button><button data-sp="16">@@AG:fields:button-4@@</button><button data-sp="0">@@AG:fields:button-5@@</button></span>
        <button id="skip" title="Run the rest of this season as fast as possible">@@AG:fields:button-6@@</button>
      </div>
      <div class="row">
        <label class="small">@@AG:fields:label@@ <select id="oShore"><option value="evolve" selected>@@AG:fields:option@@</option><option value="all">@@AG:fields:option-2@@</option><option value="none">@@AG:fields:option-3@@</option></select></label>
        <label class="small">@@AG:fields:label-2@@ <select id="oPop"><option>@@AG:fields:option-4@@</option><option selected>@@AG:fields:option-5@@</option></select></label>
        <button id="reset">@@AG:fields:button-7@@</button>
      </div>
      <p id="live" aria-live="off"></p>

      <div class="panel">
        <h3>@@AG:fields:h3@@</h3>
        <canvas id="chart" aria-label="Per generation: mean food per bug, bugs drowned, and the share of bugs with a danger eye"></canvas>
        <div class="legend" id="legend"></div>
      </div>

      <h2>@@AG:fields:h2@@</h2>
      <svg class="board pyro" viewBox="0 0 560 210" role="img" aria-label="Board: food eye ring to bearing part to arrow; danger eye ring to the same bearing part to arrow, through a half-turn seam; both into the arrow adder; adder to steer part to cord and legs">
        <circle cx="46" cy="52" r="26" class="f"/><text x="46" y="56" class="t" text-anchor="middle">food</text><text x="46" y="96" class="t s" text-anchor="middle">12 eyes, 15 m</text>
        <circle cx="46" cy="160" r="26" class="w"/><text x="46" y="164" class="t" text-anchor="middle">water</text><text x="46" y="204" class="t s" text-anchor="middle">same eyes, 4 m</text>
        <rect x="102" y="34" width="92" height="36" rx="6" class="p"/><text x="148" y="57" class="t" text-anchor="middle">bearing</text>
        <rect x="102" y="142" width="92" height="36" rx="6" class="p"/><text x="148" y="165" class="t" text-anchor="middle">bearing</text>
        <path d="M72,52 H102 M72,160 H102" class="f"/>
        <path d="M194,52 H300 V86 M194,160 H300 V124" class="f"/><line x1="262" y1="152" x2="262" y2="168" class="seam"/><text x="262" y="190" class="t s" text-anchor="middle">half turn</text>
        <text x="226" y="148" class="t s" text-anchor="middle">× gain</text>
        <rect x="262" y="86" width="96" height="38" rx="6" class="p"/><text x="310" y="110" class="t" text-anchor="middle">arrow adder</text>
        <path d="M358,105 H392" class="f"/>
        <rect x="392" y="87" width="70" height="36" rx="6" class="p"/><text x="427" y="110" class="t" text-anchor="middle">steer</text>
        <path d="M462,105 H492" class="f"/><text x="524" y="102" class="t" text-anchor="middle">cord,</text><text x="524" y="118" class="t" text-anchor="middle">legs</text>
        <text x="148" y="24" class="t s" text-anchor="middle">trained (vision)</text><text x="310" y="78" class="t s" text-anchor="middle">trained (fruit fly)</text><text x="427" y="78" class="t s" text-anchor="middle">trained</text>
      </svg>
      <p class="note">@@AG:fields:p-2@@ <b>half-turn seam</b> (away from the water) and the <b>arrow adder</b>, the part five copies of which fly the <a href="../fly/">fruit fly</a>, adds it to the food arrow before the steer part. The joins into the adder scale arrows by 0.3 into its trained range. Click a bug that has the eye: the map draws its food arrow (green), its away-from-water arrow (blue) and the sum it steers by (ink).</p>

      <h2>@@AG:fields:h2-2@@</h2>
      <div id="results"></div>

      <h2>@@AG:fields:h2-3@@</h2>
      <ul class="about">
        <li><b>The valley</b>: 60 m square inside cliffs. The ridge runs from the west wall to the river; its only gap is the pass, so the north-west corner is reached only through it. The river (3.6 m wide) flows south at 0.25 m/s; the canal joins it from the east. Bridges are 4 m wide: two over the river, one over the canal.</li>
        <li><b>The ground</b> changes the body's own step, not its brain: uphill slows it (down to 15%), downhill helps (up to 1.3×), a slope steeper than 0.9 stops the step (cliff). In water a bug moves at a third of its speed and drifts with the current; three seconds with its middle in water and it drowns (a cross; out for the season).</li>
        <li><b>Food</b>: 36 pellets. 60% of new pellets grow in the blooming quarter (tinted on the map); the bloom moves every 15 s, round the four quarters. 12% are berries on the hilltop, the rest anywhere on dry land.</li>
        <li><b>Evolution</b> as in the arena (two elites, contests of three, crossover per slot, mutation) with one more slot: no danger eye, or one with arrow adder seed 1, 2 or 3; and its gain drifts. A danger eye needs the eye ring, so bugs with two-eye seek sense cannot carry one.</li>
        <li><b>Not in yet</b>: the fish, crab and octopus from the water thread (the river is ready for swimmers once their page lands), the fruit fly as a visitor, and the grasshopper (gaps to jump).</li>
      </ul>
    </div>
  </div>
</div>
</section>

<script src="../style/pyro.js"></script>
<script src="../arena/parts.js"></script>
<script>VBUG.load(VBUG.parts);</script>
<script src="../arena/arena.js"></script>
<script src="adders.js"></script>
<script src="terrain.js"></script>
<script src="results.js"></script>
<script>
{
const $ = id => document.getElementById(id), T = window.TERRAIN, Wd = T.W;
const DARK = matchMedia('(prefers-color-scheme: dark)');
const PAL = { light: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'], dark: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#0aac23', '#9887ef', '#eb6263'] };
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
let cssCache = {}; DARK.addEventListener('change', () => { cssCache = {}; });
const css = v => cssCache[v] || (probe.style.color = `var(${v})`, cssCache[v] = getComputedStyle(probe).color);
let I = null, speed = 1, playing = true, watch = null, frame = 0, slotOf = new Map();

// ---------- run control ----------
function newRun() {
  const sh = $('oShore').value; I = new T.Valleyland({ pop: +$('oPop').value, shoreAll: sh === 'all' ? 1 : sh === 'none' ? null : undefined });
  slotOf = new Map(); assignColours(); watch = null; drawChart();
}
function assignColours() { const c = {}; for (const B of I.bugs) { const k = T.speciesOf(B.g); c[k] = (c[k] || 0) + 1; }
  for (const k of [...slotOf.keys()]) if (!c[k]) slotOf.delete(k); const used = new Set(slotOf.values());
  for (const [k] of Object.entries(c).sort((a, b) => b[1] - a[1])) { if (slotOf.has(k)) continue; let s = 0; while (used.has(s) && s < 8) s++; if (s >= 8) break; slotOf.set(k, s); used.add(s); } }
const colOf = k => { const s = slotOf.get(k); return s === undefined ? (DARK.matches ? '#8a7a68' : '#a8977f') : PAL[DARK.matches ? 'dark' : 'light'][s]; };
function tick() { if (I.step()) { assignColours(); if (watch && !I.bugs.includes(watch)) watch = null; drawChart(); } }
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; $('play').classList.toggle('on', playing); $('play').setAttribute('aria-pressed', playing); };
document.querySelectorAll('[data-sp]').forEach(b => b.onclick = () => { speed = +b.dataset.sp; document.querySelectorAll('[data-sp]').forEach(x => x.classList.toggle('on', x === b)); });
$('skip').onclick = () => {
  // Long material runs yield between batches so the stage remains interactive.
  const island = I, generation = I.gen;
  $('skip').disabled = true;
  function batch() {
    const start = performance.now();
    while (I === island && I.gen === generation && performance.now()-start < 24) tick();
    if (I === island && I.gen === generation) requestAnimationFrame(batch);
    else $('skip').disabled = false;
  }
  batch();
};
$('reset').onclick = newRun; $('oShore').onchange = newRun;

// ---------- the map, in the owner's pyrography style (docs/style/pyro.js): wood board, burnt contour lines every 0.5 m, hatched
// cliffs, the water as a soft sea wash between burnt banks, plank bridges, bugs as the arena's tubes with knotted legs ----------
const cv = $('map'), g = cv.getContext('2d'), PK = Pyro.kit(g); let still = null, flecks = null, masks = null;
function resize() { const d = Math.min(2, devicePixelRatio || 1), r = cv.getBoundingClientRect(); cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); still = null; masks = null; }
new ResizeObserver(resize).observe(cv);
const DPR = () => Math.min(2, devicePixelRatio || 1);
const scale = () => Math.min(cv.width, cv.height) / Wd.L;
const toScr = p => { const s = scale(); return [cv.width / 2 + p[0] * s, cv.height / 2 - p[1] * s]; };
function contour(F, n, level, toXY, ctx) {        // marching squares on an n x n field; segments added to ctx's current path
  for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) {
    const v = [F[j * n + i], F[j * n + i + 1], F[(j + 1) * n + i + 1], F[(j + 1) * n + i]], c = (v[0] > level) | (v[1] > level) << 1 | (v[2] > level) << 2 | (v[3] > level) << 3;
    if (c === 0 || c === 15) continue;
    const e = k => { const a = v[k], b = v[(k + 1) % 4], t = (level - a) / (b - a), P = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], p = P[k], q = P[(k + 1) % 4]; return toXY(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); };
    const S = { 1: [[3, 0]], 2: [[0, 1]], 3: [[3, 1]], 4: [[1, 2]], 5: [[3, 0], [1, 2]], 6: [[0, 2]], 7: [[3, 2]], 8: [[2, 3]], 9: [[0, 2]], 10: [[0, 1], [2, 3]], 11: [[1, 2]], 12: [[1, 3]], 13: [[0, 1]], 14: [[3, 0]] }[c];
    for (const [k1, k2] of S) { const a = e(k1), b = e(k2); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); } }
}
function makeStill() {                             // everything that does not move, drawn once per canvas size
  const V = T.valley(), N = V.n, c = document.createElement('canvas'); c.width = cv.width; c.height = cv.height; const q = c.getContext('2d'), K = Pyro.kit(q), s = scale(), d = DPR();
  K.ground(c.width, c.height, 4);
  const m = 2, n = N / m, F = new Float32Array(n * n), Wt = new Float32Array(n * n), Cl = new Float32Array(n * n);      // 50 cm samples
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let h = 0, w = 0, cl = 0; for (let b = 0; b < m; b++) for (let a = 0; a < m; a++) { const k = (j * m + b) * N + i * m + a; h += V.H[k]; w += V.wet[k] ? 1 : 0; cl += V.cliff[k] && !V.wet[k] ? 1 : 0; }
    F[j * n + i] = h / (m * m); Wt[j * n + i] = w / (m * m); Cl[j * n + i] = cl / (m * m); }
  const XY = (i, j) => toScr([-Wd.L / 2 + (i + 0.5) * Wd.L / n, -Wd.L / 2 + (j + 0.5) * Wd.L / n]);
  // the water: a soft sea wash under everything, then burnt banks
  const wash = document.createElement('canvas'); wash.width = n; wash.height = n; const wq = wash.getContext('2d'), im = wq.createImageData(n, n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = ((n - 1 - j) * n + i) * 4; if (Wt[j * n + i] > 0.4) { im.data[o] = 52; im.data[o + 1] = 110; im.data[o + 2] = 150; im.data[o + 3] = 105; } }
  wq.putImageData(im, 0, 0); const [x0, y0] = toScr([-Wd.L / 2, Wd.L / 2]); q.imageSmoothingEnabled = true; q.drawImage(wash, x0, y0, Wd.L * s, Wd.L * s);
  // stipple on the slopes that face away from the light (upper left), as on the board
  q.fillStyle = Pyro.ink(0.45);
  for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) { const k = j * n + i; if (Wt[k] > 0.2) continue; const gx = (F[k + 1] - F[k - 1]), gy = (F[k + n] - F[k - n]), away = gx * 0.6 - gy * 0.8;
    if (away <= 0.04) continue; const dens = Math.min(1, away * 1.6); for (let t = 0; t < 3; t++) if (Pyro.hn(k * 3 + t) < dens) { const p = XY(i + Pyro.hn(k + t * 7) - 0.5, j + Pyro.hn(k * 5 + t) - 0.5); q.fillRect(p[0] - 0.6 * d, p[1] - 0.6 * d, 1.2 * d, 1.2 * d); } }
  // contour lines every 0.5 m of height (thin), every 2 m a little darker
  for (let lv = 0.5; lv < 6; lv += 0.5) { q.beginPath(); contour(F, n, lv, XY, q); q.strokeStyle = Pyro.ink(lv % 2 === 0 ? 0.55 : 0.3); q.lineWidth = (lv % 2 === 0 ? 1.1 : 0.8) * d; q.stroke(); }
  // cliffs: short hatching across the slope
  q.strokeStyle = Pyro.ink(0.55); q.lineWidth = 0.9 * d; q.beginPath();
  for (let j = 1; j < n - 1; j += 2) for (let i = 1; i < n - 1; i += 2) { const k = j * n + i; if (Cl[k] < 0.5) continue; let gx = F[k + 1] - F[k - 1], gy = F[k + n] - F[k - n]; const l = Math.hypot(gx, gy) || 1; gx /= l; gy /= l;
    const p = XY(i, j), L = 0.7 * s; q.moveTo(p[0] - gx * L, p[1] + gy * L); q.lineTo(p[0] + gx * L, p[1] - gy * L); }
  q.stroke();
  // the banks: burnt lines where water meets land
  q.beginPath(); contour(Wt, n, 0.5, XY, q); q.strokeStyle = Pyro.ink(0.85); q.lineWidth = 1.5 * d; q.stroke();
  // bridges: plank decks with burnt rails and a light ochre wash
  T.BRIDGES.forEach((b, bi) => { const box = b.axis === 'y' ? [T.riverX(b.at) - Wd.RIV_W - 0.5, b.at - Wd.BR_W, T.riverX(b.at) + Wd.RIV_W + 0.5, b.at + Wd.BR_W] : [b.at - Wd.BR_W, Wd.CANAL_Y - Wd.CAN_W - 0.5, b.at + Wd.BR_W, Wd.CANAL_Y + Wd.CAN_W + 0.5];
    const A = toScr([box[0], box[3]]), B = toScr([box[2], box[1]]); q.fillStyle = 'rgba(234,214,171,1)'; q.fillRect(A[0], A[1], B[0] - A[0], B[1] - A[1]); q.fillStyle = Pyro.tint('ochre', 0.3); q.fillRect(A[0], A[1], B[0] - A[0], B[1] - A[1]);
    const np = 8; for (let k = 1; k < np; k++) { if (b.axis === 'y') { const y = A[1] + (B[1] - A[1]) * k / np; K.seg(A[0], y, B[0], y, { w: 0.8 * d, a: 0.45, seed: bi * 20 + k, ends: false }); } else { const x = A[0] + (B[0] - A[0]) * k / np; K.seg(x, A[1], x, B[1], { w: 0.8 * d, a: 0.45, seed: bi * 20 + k, ends: false }); } }
    if (b.axis === 'y') { K.seg(A[0], A[1], B[0], A[1], { w: 1.8 * d, a: 0.9, seed: bi * 7 }); K.seg(A[0], B[1], B[0], B[1], { w: 1.8 * d, a: 0.9, seed: bi * 7 + 1 }); }
    else { K.seg(A[0], A[1], A[0], B[1], { w: 1.8 * d, a: 0.9, seed: bi * 7 }); K.seg(B[0], A[1], B[0], B[1], { w: 1.8 * d, a: 0.9, seed: bi * 7 + 1 }); } });
  K.line([[x0 + 1, y0 + 1], [x0 + Wd.L * s - 1, y0 + 1], [x0 + Wd.L * s - 1, y0 + Wd.L * s - 1], [x0 + 1, y0 + Wd.L * s - 1]], { close: true, w: 1.6 * d, a: 0.7, seed: 9 });
  K.label('ridge', ...toScr([-22, 4]), { size: 13 * d, a: 0.7 }); K.label('pass', ...toScr([-13, 3.2]), { size: 12 * d, a: 0.7 }); K.label('hill', ...toScr([20.5, -17.5]), { size: 13 * d, a: 0.7 });
  K.label('river', ...toScr([5.5, -7]), { size: 13 * d, a: 0.7 }); K.label('canal', ...toScr([23, 9.5]), { size: 13 * d, a: 0.7 });
  still = c;
  flecks = []; for (let k = 0; k < 4000 && flecks.length < 220; k++) { const p = [(Pyro.hn(k) - 0.5) * Wd.L, (Pyro.hn(k + 0.37) - 0.5) * Wd.L], w = V.water(p[0], p[1]); if (w) flecks.push({ p, w, ph: Pyro.hn(k * 3.3) }); }
}
function makeMasks() { const n = 120; masks = [0, 1, 2, 3].map(r => { const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), im = x.createImageData(n, n), col = Pyro.TINT.moss;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = -Wd.L / 2 + (i + 0.5) * Wd.L / n, Y = Wd.L / 2 - (j + 0.5) * Wd.L / n; if (!T.valley().land(X, Y) || T.regionOf(X, Y) !== r) continue; const o = (j * n + i) * 4;
    im.data[o] = col[0]; im.data[o + 1] = col[1]; im.data[o + 2] = col[2]; im.data[o + 3] = 46; }
  x.putImageData(im, 0, 0); return c; }); }
function bugPts(B) { const e = B.e, [c] = e.shape(e.q), hips = e.hips(), feet = e.feet(), grip = e.grip(), W2 = q => e.world(q);
  const body = [W2([c[0][0] + 0.5, 0])].concat(c.map(W2)); const tl = c[c.length - 1]; body.push(W2([tl[0] - 0.45, tl[1]])); return { body, legs: hips.map((h, i) => [W2(h), W2(feet[i]), grip[i] > 0.5]) }; }
const hexRgb = h => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
function drawBug(B) {                              // as the arena (docs/arena/index.html drawBugGlyph): legs as burnt strokes, body a washed tube
  const s = scale(), P = toScr, { body, legs } = bugPts(B), rgb = hexRgb(colOf(T.speciesOf(B.g))), a = B.dead ? 0.35 : 0.9, seed = ((B.g && B.g.id) || 1) * 7;
  legs.forEach(([h, f, gr], i) => { const p0 = P(h), p1 = P(f); PK.line([p0, [(p0[0] + p1[0]) / 2 + (p1[1] - p0[1]) * 0.15, (p0[1] + p1[1]) / 2 - (p1[0] - p0[0]) * 0.15], p1], { w: Math.max(1, 0.08 * s), a: a * 0.85, seed: seed + i, ends: false });
    if (gr) PK.knot(p1[0], p1[1], Math.max(1.2, 0.09 * s), a); });
  const pts = body.map(P), r = Math.max(2.2, 0.3 * s);
  PK.tube(pts, pts.map((_, k) => r * (k === 0 ? 0.8 : k === pts.length - 1 ? 0.55 : 1)), { seed, a, wash: B.dead ? null : `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.45)`, knots: s > 9, cap: false });
  const hd = pts[0]; PK.ball(hd[0], hd[1], Math.max(2, 0.32 * s), { seed: seed + 3, a, n: 10, wash: B.b.shoreOn && !B.dead ? Pyro.tint('ash', 0.6) : null });
  const d = DPR();
  if (B.dead) { const m = P(B.e.pos), q = 0.6 * s, col = Pyro.tint('ember', 0.9); PK.seg(m[0] - q, m[1] - q, m[0] + q, m[1] + q, { w: 2 * d, col }); PK.seg(m[0] + q, m[1] - q, m[0] - q, m[1] + q, { w: 2 * d, col }); }
  else if (B.wet > 0) { const m = P(B.e.pos); g.strokeStyle = Pyro.tint('ember', 0.85); g.lineWidth = 2 * d; g.beginPath(); g.arc(m[0], m[1], 1.2 * s, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * (1 - B.wet / Wd.DROWN)); g.stroke(); }
  else if (B.ate !== undefined && I.t - B.ate < 20) PK.smudge(hd[0], hd[1], (0.7 + 0.08 * (I.t - B.ate)) * s, undefined, { tint: 'moss', a: 0.35 * (1 - (I.t - B.ate) / 20) });
}
const rot = (v, th) => [Math.cos(th) * v[0] - Math.sin(th) * v[1], Math.sin(th) * v[0] + Math.cos(th) * v[1]];
function arrowW(p, v, len, col) { const s = scale(), a = toScr(p), d = DPR(); PK.arrow(a[0], a[1], a[0] + v[0] * len * s, a[1] - v[1] * len * s, { w: 2.2 * d, col, head: 7 * d }); }
function drawMap() {
  if (!still) makeStill(); if (!masks) makeMasks();
  const s = scale(), [x0, y0] = toScr([-Wd.L / 2, Wd.L / 2]), d = DPR();
  g.clearRect(0, 0, cv.width, cv.height); g.drawImage(still, 0, 0); g.imageSmoothingEnabled = true; g.drawImage(masks[I.bloomRegion()], x0, y0, Wd.L * s, Wd.L * s);
  // the current: short burnt strokes drifting downstream
  g.strokeStyle = Pyro.ink(0.35); g.lineWidth = 1 * d; g.lineCap = 'round'; g.beginPath();
  for (const f of flecks) { const dir = f.w === 1 ? [0, -1] : [-1, 0], t = ((frame * 0.004 + f.ph) % 1) * 3, p = [f.p[0] + dir[0] * t, f.p[1] + dir[1] * t]; if (!T.valley().water(p[0], p[1])) continue;
    const a = toScr(p), b = toScr([p[0] + dir[0] * 0.7, p[1] + dir[1] * 0.7]); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); } g.stroke();
  for (const f of I.food) { const p = toScr(f), r = Math.max(2.2 * d, 0.32 * s); PK.ball(p[0], p[1], r, { seed: Math.round(f[0] * 13 + f[1] * 7), wash: Pyro.tint(f[2] === 'berry' ? 'ember' : 'moss', 0.45), n: 8, w: 1 }); }
  if (watch && watch.path.length > 1) PK.trail(watch.path.concat([watch.e.pos]).map(toScr), { w: 1.6 * d, a: 0.5 });
  for (const B of I.bugs) drawBug(B);
  if (watch) { const e = watch.e, hd = e.head(), p = toScr(hd), c = toScr(e.pos); PK.circle(c[0], c[1], (watch.g.ns * 0.5 + 1.6) * s, { w: 1.6 * d, a: 0.7, seed: 5 });
    const sr = watch.b.seer; if (sr && !watch.dead) { arrowW(hd, rot(sr.m, e.th), 4, Pyro.tint('moss', 0.95));
      if (watch.b.shoreOn) { PK.circle(p[0], p[1], Wd.SEE_D * s, { w: 1 * d, col: Pyro.tint('ash', 0.6), seed: 8 });
        arrowW(hd, rot([-sr.gw * sr.mw[0], -sr.gw * sr.mw[1]], e.th), 4, Pyro.tint('ash', 0.95)); arrowW(hd, rot(sr.mIn, e.th), 4, Pyro.ink(0.95)); } } }
  PK.label(`bloom: ${T.REGION_NAMES[I.bloomRegion()]} · 10 m = ${Math.round(10 * s / d)} px`, x0 + 8 * d, y0 + Wd.L * s - 8 * d, { size: 12 * d, a: 0.75 });
}
cv.addEventListener('click', ev => { const r = cv.getBoundingClientRect(), x = (ev.clientX - r.left) * cv.width / r.width, y = (ev.clientY - r.top) * cv.height / r.height;
  let best = null, bd = Infinity; for (const B of I.bugs) { const p = toScr(B.e.pos), dd = Math.hypot(p[0] - x, p[1] - y); if (dd < bd) { bd = dd; best = B; } } if (best && bd < 6 * scale()) watch = best; });
function live() {
  const alive = I.bugs.filter(B => !B.dead), sh = alive.filter(B => B.b.shoreOn).length;
  $('kGen').textContent = I.gen; $('kProg').style.width = (100 * I.t / I.o.season).toFixed(1) + '%'; $('kFood').textContent = I.bugs.reduce((a, B) => a + B.food, 0);
  $('kDrown').textContent = I.bugs.filter(B => B.dead).length; $('kShore').textContent = `${I.bugs.filter(B => B.b.shoreOn).length}/${I.bugs.length}`;
  if (watch) { const B = watch; $('live').innerHTML = `Watching bug #${B.g.id}: ${B.g.ns} segments, ${B.b.seer ? 'eye ring' : 'two eyes'}${B.b.shoreOn ? `, danger eye (gain ${B.g.wgain.toFixed(2)})` : ', no danger eye'} · ate <b>${B.food}</b> · crossed ${B.cross} times (${B.bridge} by bridge)${B.dead ? ' · <b>drowned</b>' : B.wet ? ' · in the water!' : ''}`; }
  else $('live').textContent = `${alive.length} bugs alive, ${sh} of them with a danger eye. Click a bug to watch its arrows.`;
}

// ---------- chart ----------
const ch = $('chart'), cg = ch.getContext('2d');
function drawChart() {
  const r = ch.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); ch.width = Math.round(r.width * d); ch.height = Math.round(r.height * d);
  const Wc = ch.width, Hc = ch.height, H = I.history; cg.clearRect(0, 0, Wc, Hc); cg.font = `${12 * d}px "Alegreya Sans",system-ui,sans-serif`;
  const ml = 30 * d, mr = 40 * d, mt = 8 * d, mb = 20 * d, n = Math.max(10, H.length), ymax = Math.max(8, ...H.map(h => Math.max(h.mean, h.drowned))) * 1.1;
  const X = i => ml + (i + 0.5) * (Wc - ml - mr) / n, Y = v => Hc - mb - (v / ymax) * (Hc - mb - mt), Yp = v => Hc - mb - v * (Hc - mb - mt);
  cg.strokeStyle = css('--line'); cg.fillStyle = css('--dim'); cg.lineWidth = 1; cg.textAlign = 'right'; cg.textBaseline = 'middle';
  for (let v = 0; v <= ymax; v += ymax > 20 ? 5 : 2) { cg.beginPath(); cg.moveTo(ml, Y(v)); cg.lineTo(Wc - mr, Y(v)); cg.stroke(); cg.fillText(v, ml - 5 * d, Y(v)); }
  cg.textAlign = 'left'; cg.fillText('100%', Wc - mr + 4 * d, Yp(1)); cg.fillText('0%', Wc - mr + 4 * d, Yp(0));
  cg.textAlign = 'center'; cg.textBaseline = 'top'; for (let i = 0; i < n; i += n > 30 ? 10 : 5) cg.fillText(i, X(i), Hc - mb + 4 * d);
  if (!H.length) { cg.textAlign = 'left'; cg.textBaseline = 'middle'; cg.fillText('The first season is running…', ml + 8 * d, Hc / 2); }
  const line = (f, col, yf, dash) => { cg.strokeStyle = col; cg.lineWidth = 2 * d; cg.setLineDash(dash ? [4 * d, 3 * d] : []); cg.beginPath(); H.forEach((h, i) => i ? cg.lineTo(X(i), yf(f(h))) : cg.moveTo(X(i), yf(f(h)))); cg.stroke(); cg.setLineDash([]);
    if (H.length === 1) { cg.fillStyle = col; cg.beginPath(); cg.arc(X(0), yf(f(H[0])), 3 * d, 0, 7); cg.fill(); } };
  line(h => h.mean, css('--ember'), Y); line(h => h.drowned, css('--ash'), Y); line(h => h.shoreShare, css('--ink'), Yp, true);
  $('legend').innerHTML = `<span><span class="ln" style="border-color:${css('--ember')}"></span>food per bug</span><span><span class="ln" style="border-color:${css('--ash')}"></span>bugs drowned</span><span><span class="ln" style="border-color:${css('--ink')};border-top-style:dashed"></span>share with a danger eye (right axis)</span>`;
}
new ResizeObserver(() => I && drawChart()).observe(ch);

// ---------- results (filled from results.js, made by docs/terrain/summary.py) ----------
if (window.TERRAIN_RESULTS) $('results').innerHTML = window.TERRAIN_RESULTS.html;

// ---------- main loop ----------
let last = performance.now(), acc = 0;
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now; frame++;
  if (playing) { const t0 = performance.now(); if (speed > 0) { acc += dt * 50 * speed; while (acc >= 1 && performance.now() - t0 < 30) { tick(); acc -= 1; } if (acc > 5) acc = 0; } else while (performance.now() - t0 < 14) tick(); }
  drawMap(); if (frame % 6 === 0) live(); requestAnimationFrame(loop);
}
resize(); newRun(); requestAnimationFrame(t => { last = t; loop(t); });
}
</script>
<script src="../style/pin.js" data-pin="#fig"></script>
</body>
</html>
