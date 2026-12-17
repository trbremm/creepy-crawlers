<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* VOICE everyday explainer for the owner: plain words, real numbers, honest about what fails
   IDEA a season-by-season contest between Volume bugs built from the same trained parts; evolution only picks and nudges parts
   PICTURE a fast top-down arena of simple glyphs (body line, legs, head), plus ink portraits of each species in the glossary
   COLOUR pale wood ground and sepia ink as the other pages; species carry the validated categorical palette (8 slots, grey for the rest)
   TYPE Alegreya display + Alegreya Sans text */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(22px,2.4vw,28px);margin-top:18px}
h3{font-size:19px}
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
.chartbox{position:relative}
#chart{display:block;width:100%;height:250px}
.tip{position:absolute;pointer-events:none;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:13.5px;line-height:1.35;box-shadow:0 4px 14px rgba(0,0,0,.18);white-space:nowrap;display:none;z-index:5}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13.5px;color:var(--dim);margin-top:4px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
.ln{display:inline-block;width:18px;height:0;border-top:2px solid;vertical-align:4px;margin-right:5px}
.note{font-size:14px;color:var(--dim)}
.gloss{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.gcard{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px;cursor:pointer;text-align:left;font:inherit;color:inherit;min-height:0}
.gcard:hover{border-color:var(--dim)}
.gcard.watch{border:2px solid var(--ink)}
.gcard canvas{display:block;width:100%;height:auto;aspect-ratio:2/1;border-radius:6px;background:#efe6d2}
.gcard h3{margin:6px 0 0;display:flex;align-items:center;gap:6px}
.gcard .f{font-size:13.5px;color:var(--dim);line-height:1.35}
.gcard .f b{color:var(--ink);font-weight:600}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{text-align:left;padding:5px 6px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.scroll{overflow-x:auto;max-height:340px}
details summary{cursor:pointer;min-height:40px;display:flex;align-items:center;color:var(--dim)}
.honest{margin:10px 0;padding:8px 12px;border-left:3px solid var(--dim);background:var(--panel);font-size:15px}
.about{max-width:78ch}
.about li{margin:4px 0}
[hidden]{display:none!important}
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
  <p class="lede">@@AG:fields:p@@ <a href="../critters/">critters toy</a>'s library bug and seeing bug. Evolution trains nothing: it only chooses which shelf part fills each slot (including the eye ring and the twisted legs), how many segments the body has, and how strongly the eyes see. The best eaters breed the next season.</p>
  <div class="stage">
    <div class="fig" id="fig"><canvas id="arena" tabindex="0" aria-label="The arena from above: each bug is a coloured line with legs, food is small dots. Click a bug to watch it in the glossary."></canvas></div>
    <div class="side">
      <div data-material="Walking clocks">Watch the clocks across the whole arena.</div>
      <div class="kpis" aria-live="off">
        <div class="kpi">Generation<b id="kGen">0</b><div class="prog"><i id="kProg"></i></div></div>
        <div class="kpi">Best this season<b id="kBest">0</b></div>
        <div class="kpi">Best ever<b id="kEver">–</b></div>
        <div class="kpi">Speed<b id="kSpeed">1×</b></div>
      </div>
      <div class="row">
        <button id="play" class="on" aria-pressed="true">@@AG:fields:button@@</button>
        <span class="seg" role="group" aria-label="Speed">
          <button data-sp="1" class="on">@@AG:fields:button-2@@</button><button data-sp="4">@@AG:fields:button-3@@</button><button data-sp="16">@@AG:fields:button-4@@</button><button data-sp="0">@@AG:fields:button-5@@</button>
        </span>
        <button id="skip" title="Run the rest of this season as fast as possible">@@AG:fields:button-6@@</button>
      </div>
      <div class="row">
        <label class="small">@@AG:fields:label@@ <select id="oPop"><option>@@AG:fields:option@@</option><option selected>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></label>
        <label class="small">@@AG:fields:label-2@@ <select id="oFood"><option>@@AG:fields:option-4@@</option><option selected>@@AG:fields:option-5@@</option><option>@@AG:fields:option-6@@</option></select></label>
        <label class="small">@@AG:fields:label-3@@ <select id="oSpi"><option selected>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option></select></label>
        <button id="reset">@@AG:fields:button-7@@</button>
      </div>
      <p class="note" id="runInfo"></p>

      <div class="panel">
        <h3>@@AG:fields:h3@@</h3>
        <div class="chartbox"><canvas id="chart" aria-label="Food eaten per generation: best bug and mean, with the share of each species below"></canvas><div class="tip" id="tip"></div></div>
        <div class="legend" id="chartLegend"></div>
      </div>

      <h2>@@AG:fields:h2@@</h2>
      <p class="note">@@AG:fields:p-2@@</p>
      <div class="gloss" id="gloss"></div>
      <p class="note" id="glossMore"></p>

      <h2>@@AG:fields:h2-2@@</h2>
      <div class="scroll"><table><thead><tr><th>Gen</th><th>Champion</th><th class="n">Segs</th><th class="n">Food</th><th class="n">Mean</th></tr></thead><tbody id="champs"></tbody></table></div>

      <h2>@@AG:fields:h2-3@@</h2>
      <div class="about">
        <ul>
          <li><b>The bug</b> (since 2026-12-08 afternoon) is built from the part library's shelf: every part is a trained part, joined to the next through the standard field port. A clock ring drives a wave chain along the body; the sense makes a steer, which a cord carries down the body; one leg part runs every leg. The page loads the critters toy's library composer, checked against Python on six bugs (leg commands within 2e-4, the same food eaten), and the exported trained numbers.</li>
          <li><b>What evolves.</b> Which shelf part fills each slot: the clock (invert part, seed 2 or 3), the wave (seed 2 or 3), the sense (two eyes with a seek part, seed 1–3, or the eye ring: 12 eyes, a bearing ring and a steer part, three pairs), the cord (relay, seed 1–3), the legs (the first volume bug's leg part, seed 2 or 3, or a library leg part, seed 2 or 3) and the twist (none, or a twist join on every library leg, turned by an angle part, seed 2 or 3). That makes 576 species (old legs have no twist join). Also the number of segments, 3 to 10, and a gain on the eyes. Nothing is nudged inside a part any more: the earlier arena shifted part biases, and that added nothing.</li>
          <li><b>A season.</b> 40 seconds of bug time (2,000 steps) on a 60 m square that wraps round: walk off one edge and you come in at the other, so there are no walls the bugs cannot sense. Food is shared: a pellet goes to whoever reaches it first and reappears somewhere else. Score: pellets eaten.</li>
          <li><b>Breeding.</b> The two best are kept as they are. Every other place goes to the winner of a contest of three picked at random, half the time mixed slot by slot with a second winner, then mutated: a slot may swap to another of its options (8% per slot), the body may grow or shrink a segment (25%), the eye gain drifts a little.</li>
          <li><b>Spiders</b> (off unless you choose them) are hand-written hunters, not volumes. The bugs cannot see them: a caught bug just stops for the rest of the season, so spiders only reward eating early and fast.</li>
          <li><b>Colours.</b> A species keeps its colour while it lives. Only eight colours exist; smaller species are grey until a colour is free.</li>
        </ul>
        <div class="honest" id="honest"><b>What it did headless</b> (this same code under node, default settings, 4 runs of 40 generations, every slot open to the whole shelf; <code>results/shelf_seed*.json</code>, LOG 2026-12-08 15:11): the mean bug ate <b>5.9</b> pellets in generation 0 (5.4 to 6.5 across the runs) and <b>8.3</b> in generations 35 to 39 (7.7 to 8.9). Evolution threw out the library's own legs: about half the bugs had them at the start, 0 to 3 of 24 at the end, in all four runs, so the twist join they carry is barely tested here. The two eyes and the seek part beat the ring of 12 eyes at these sizes (17 to 23 of 24 bugs by the end). Three runs went to short bodies (3 segments); the fourth to long ones (7.5) and the lowest mean. Season-to-season luck is large, and the runs do not agree on one winner. Read the mean line, not the best.</div>
        <p class="note">@@AG:fields:p-3@@<code>emigrants</code> and <code>immigrate</code> in <code>arena.js</code>); there is no store yet, so nothing leaves your browser.</p>
      </div>
    </div>
  </div>
</div>
</section>

<script src="../style/pyro.js"></script>
<script src="parts.js"></script>
<script>VBUG.load(VBUG.parts);</script>
<script src="arena.js"></script>
<script>
{
const $ = id => document.getElementById(id), A = window.ARENA;
const DARK = matchMedia('(prefers-color-scheme: dark)');
const PAL = { light: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'], dark: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#0aac23', '#9887ef', '#eb6263'] };
const GREY = () => DARK.matches ? '#8a7a68' : '#a8977f';
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
let cssCache = {}; DARK.addEventListener('change', () => cssCache = {});
const css = v => cssCache[v] || (probe.style.color = `var(${v})`, cssCache[v] = getComputedStyle(probe).color);   // canvas cannot read light-dark(): resolve it
let I = null, speed = 1, playing = true, watch = null, watchPinned = false, tps = 0, frame = 0;

// ---------- species: names and colours ----------
// a species is one option per slot (clock, wave, sense, cord, legs, twist); its key is the option numbers, its name is made from the sense,
// the legs and the twist, with clock, wave and cord seeds as a variety
const GENUS = ['Binocula', 'Bifrons', 'Bicornis', 'Cyclops', 'Cyclopella', 'Cyclopina'], EPI = ['veteripes', 'antiquipes', 'novipes', 'neopes'], TWIST = ['', ' tortus', ' torquatus'];
const SLOTWORD = ['clock', 'wave', 'sense', 'cord', 'legs', 'twist'];
const OPTWORD = [['2', '3'], ['2', '3'], ['two eyes, seek 1', 'two eyes, seek 2', 'two eyes, seek 3', 'eye ring, bearing 3 + steer 1', 'eye ring, bearing 1 + steer 1', 'eye ring, bearing 3 + steer 2'], ['1', '2', '3'], ['old 2', 'old 3', 'library 2', 'library 3'], ['none', 'angle 2', 'angle 3']];
function nameOf(k) { const s = k.split('').map(c => +c - 1); return GENUS[s[2]] + ' ' + EPI[s[4]] + (s[4] >= 2 ? TWIST[s[5]] : '') + ' ' + OPTWORD[0][s[0]] + OPTWORD[1][s[1]] + OPTWORD[3][s[3]]; }
const partsOf = k => k.split('').map((v, i) => i === 5 && +k[4] <= 2 ? null : SLOTWORD[i] + ' <b>' + OPTWORD[i][+v - 1] + '</b>').filter(Boolean).join(' · ');
let slotOf = new Map();                          // species -> colour slot (0..7); kept while the species lives
function assignColours() {
  const counts = {}; for (const B of I.bugs) { const k = A.speciesOf(B.g); counts[k] = (counts[k] || 0) + 1; }
  for (const k of [...slotOf.keys()]) if (!counts[k]) slotOf.delete(k);
  const used = new Set(slotOf.values());
  for (const [k] of Object.entries(counts).sort((a, b) => b[1] - a[1])) { if (slotOf.has(k)) continue; let s = 0; while (used.has(s) && s < 8) s++; if (s >= 8) break; slotOf.set(k, s); used.add(s); }
}
function colOf(k) { const s = slotOf.get(k); return s === undefined ? GREY() : PAL[DARK.matches ? 'dark' : 'light'][s]; }

// ---------- run control ----------
function newRun() {
  I = new A.Island({ pop: +$('oPop').value, food: +$('oFood').value, spiders: +$('oSpi').value });
  slotOf = new Map(); assignColours(); watch = null; watchPinned = false; champRows = -1;
  $('runInfo').textContent = `Run seed ${I.seed}: ${I.o.pop} bugs, ${I.o.food} food pellets, ${I.o.spiders} spiders, seasons of ${I.o.season} steps.`;
  buildGloss(); drawChart(); updateChamps();
}
function onSeasonEnd() { assignColours(); if (watchPinned && !I.bugs.includes(watch)) { watch = null; watchPinned = false; } buildGloss(); drawChart(); updateChamps(); }
function tick() { if (I.step()) onSeasonEnd(); }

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
$('reset').onclick = newRun;

// ---------- the arena: fast glyphs ----------
const cv = $('arena'), g = cv.getContext('2d');
let W = 600, S = 10, DPR = 1;
function resize() { DPR = Math.min(2, devicePixelRatio || 1); const r = cv.getBoundingClientRect(); W = Math.max(200, Math.round(Math.min(r.width, r.height) * DPR)); cv.width = Math.round(r.width * DPR); cv.height = Math.round(r.height * DPR); }
new ResizeObserver(resize).observe(cv);
function toScr(p) { const L = I.o.size, s = Math.min(cv.width, cv.height) / L; return [cv.width / 2 + p[0] * s, cv.height / 2 - p[1] * s]; }
function bugPts(B) {                               // world points of the body line (head first) and of each leg (hip, foot, gripping)
  const e = B.e, [c] = e.shape(e.q), hips = e.hips(), feet = e.feet(), grip = e.grip(), W2 = q => e.world(q);
  const body = [W2([c[0][0] + 0.5, 0])].concat(c.map(W2)); const tl = c[c.length - 1]; body.push(W2([tl[0] - 0.45, tl[1]]));
  return { body, legs: hips.map((h, i) => [W2(h), W2(feet[i]), grip[i] > 0.5]) };
}
// The arena in the owner's pyrography style (docs/style/pyro.js): the field as web threads on wood, bugs as outlined
// tubes with knotted legs, the species as a soft wash, food as small stippled seeds, spiders burnt in with eight legs.
const PK = Pyro.kit(g);
function drawBugGlyph(B, off) {
  const L = I.o.size, s = Math.min(cv.width, cv.height) / L, P = q => toScr([q[0] + off[0], q[1] + off[1]]), { body, legs } = bugPts(B), col = colOf(A.speciesOf(B.g)), rgb = hexRgb(col);
  const a = B.dead ? 0.35 : 0.9, seed = ((B.g && B.g.id) || 1) * 7;
  legs.forEach(([h, f, gr], i) => { const p0 = P(h), p1 = P(f); PK.line([p0, [(p0[0] + p1[0]) / 2 + (p1[1] - p0[1]) * 0.15, (p0[1] + p1[1]) / 2 - (p1[0] - p0[0]) * 0.15], p1], { w: Math.max(1, 0.08 * s), a: a * 0.85, seed: seed + i, ends: false });
    if (gr) PK.knot(p1[0], p1[1], Math.max(1.2, 0.09 * s), a); });
  const pts = body.map(P), r = Math.max(2.2, 0.3 * s);
  PK.tube(pts, pts.map((_, k) => r * (k === 0 ? 0.8 : k === pts.length - 1 ? 0.55 : 1)), { seed, a, wash: B.dead ? null : `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.45)`, knots: s > 9, cap: false });
  const hd = pts[0]; PK.ball(hd[0], hd[1], Math.max(2, 0.32 * s), { seed: seed + 3, a, n: 10 });
  if (B.dead) { const m = P(B.e.pos), q = 0.6 * s; PK.seg(m[0] - q, m[1] - q, m[0] + q, m[1] + q, { w: 2 * DPR, col: Pyro.tint('ember', 0.9) }); PK.seg(m[0] + q, m[1] - q, m[0] - q, m[1] + q, { w: 2 * DPR, col: Pyro.tint('ember', 0.9) }); }
  else if (B.ate !== undefined && I.t - B.ate < 20) PK.smudge(hd[0], hd[1], (0.7 + 0.08 * (I.t - B.ate)) * s, undefined, { tint: 'moss', a: 0.35 * (1 - (I.t - B.ate) / 20) });
}
function drawArena() {
  const L = I.o.size, s = Math.min(cv.width, cv.height) / L, [x0, y0] = toScr([-L / 2, L / 2]);
  g.clearRect(0, 0, cv.width, cv.height); PK.ground(cv.width, cv.height, 2); g.save(); g.beginPath(); g.rect(x0, y0, L * s, L * s); g.clip();
  let k0 = 0; for (let k = -L / 2 + 10; k < L / 2; k += 10) { const a = toScr([k, -L / 2]), b = toScr([k, L / 2]), c = toScr([-L / 2, k]), d = toScr([L / 2, k]); PK.thread(a, b, { a: 0.18, sag: 0, seed: k0++ }); PK.thread(c, d, { a: 0.18, sag: 3 * DPR, seed: k0++ }); }
  for (const f of I.food) { const p = toScr(f), r = Math.max(2.2 * DPR, 0.32 * s); PK.ball(p[0], p[1], r, { seed: Math.round(f[0] * 13 + f[1] * 7), wash: Pyro.tint('moss', 0.4), n: 8, w: 1 }); }
  if (watch && !watch.dead) { const seg = []; let prev = null; const flush = () => { if (seg.length > 1) PK.trail(seg.slice(), { w: 1.6 * DPR, a: 0.5 }); seg.length = 0; };
    for (const q of watch.path.concat([watch.e.pos])) { const p = toScr(q); if (prev && Math.hypot(p[0] - prev[0], p[1] - prev[1]) > L * s / 2) flush(); seg.push(p); prev = p; } flush(); }
  for (const B of I.bugs) { const p = B.e.pos, m = 6; const offs = [[0, 0]];
    if (p[0] > L / 2 - m) offs.push([-L, 0]); if (p[0] < -L / 2 + m) offs.push([L, 0]); if (p[1] > L / 2 - m) offs.push([0, -L]); if (p[1] < -L / 2 + m) offs.push([0, L]);
    for (const o of offs) drawBugGlyph(B, o); }
  for (const Sp of I.spiders) { const p = toScr(Sp.p), r = 0.9 * s;
    for (let k = 0; k < 8; k++) { const a = Sp.th + (k < 4 ? 1 : -1) * (0.5 + 0.45 * (k % 4)), w = Math.sin(frame * 0.3 + k) * 0.15, kn = [p[0] + r * 1.0 * Math.cos(a + w), p[1] - r * 1.0 * Math.sin(a + w) - r * 0.3], ft = [p[0] + r * 1.7 * Math.cos(a + w), p[1] - r * 1.7 * Math.sin(a + w)];
      PK.line([p, kn, ft], { w: Math.max(1.2, 0.1 * s), a: 0.9, seed: k + 90, ends: false }); PK.knot(kn[0], kn[1], Math.max(1.2, 0.07 * s)); }
    PK.ball(p[0], p[1], r * 0.6, { seed: 77, wash: Pyro.tint('ember', 0.35) }); PK.ball(p[0] + r * 0.5 * Math.cos(Sp.th), p[1] - r * 0.5 * Math.sin(Sp.th), r * 0.32, { seed: 78 }); }
  if (watch) { const p = toScr(watch.e.pos); PK.circle(p[0], p[1], (watch.g.ns * 0.5 + 1.6) * s, { w: 1.6 * DPR, a: 0.7, seed: 5 }); }
  g.restore();
  PK.line([[x0 + 1, y0 + 1], [x0 + L * s - 1, y0 + 1], [x0 + L * s - 1, y0 + L * s - 1], [x0 + 1, y0 + L * s - 1]], { close: true, w: 1.6 * DPR, a: 0.7, seed: 9 });
  PK.label('10 m grid · edges wrap round', x0 + 6 * DPR, y0 + L * s - 6 * DPR, { size: 12 * DPR, a: 0.7 });
}
cv.addEventListener('click', ev => {
  const r = cv.getBoundingClientRect(), x = (ev.clientX - r.left) * cv.width / r.width, y = (ev.clientY - r.top) * cv.height / r.height;
  let best = null, bd = Infinity; for (const B of I.bugs) { const p = toScr(B.e.pos), d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = B; } }
  const s = Math.min(cv.width, cv.height) / I.o.size; if (best && bd < 5 * s) { watch = best; watchPinned = true; buildGloss(); }
});

// ---------- ink portraits (the glossary): the toy's look, drawn from the bug's own geometry ----------
const PAPER = '#efe6d2', INK = a => `rgba(43,29,18,${a})`, TILT = 0.62, CT = Math.cos(TILT);
const hsh = (a, b) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function hexRgb(h) { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; }
function portrait(c2, B, col) {
  const ctx = c2.getContext('2d'), Wc = c2.width, Hc = c2.height, e = B.e, [c] = e.shape(e.q), segs = e.segs, hips = e.hips(), feet = e.feet(), grip = e.grip();
  const len = e.ns * 0.8, sc = Math.min(Wc / (len + 3.4), Hc / (3.6 * CT + 0.6)), ox = Wc / 2 + (len / 2 - 0.4) * sc, oy = Hc / 2 + 0.1 * sc;
  const P = (x, y, z) => [ox + x * sc, oy - y * sc * CT - z * sc];          // head to the right, seen from above at a slant
  ctx.fillStyle = PAPER; ctx.fillRect(0, 0, Wc, Hc);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // shadow: a soft hatched band under the body
  const sh0 = P(0.7, -0.25, 0), sh1 = P(-len - 0.2, -0.25, 0); ctx.fillStyle = 'rgba(70,44,22,0.12)'; ctx.beginPath(); ctx.ellipse((sh0[0] + sh1[0]) / 2 + 0.2 * sc, (sh0[1] + sh1[1]) / 2 + 0.15 * sc, (sh0[0] - sh1[0]) / 2, 0.45 * sc * CT, 0, 0, 2 * Math.PI); ctx.fill();
  const zb = 0.32, rgb = hexRgb(col);
  const leg = i => {                                  // two-link leg, knee lifted; a lifted foot leaves the ground
    const h = hips[i], f = feet[i], fz = grip[i] < 0.5 ? 0.2 * e.h[i] + 0.05 : 0, H = [h[0], h[1], zb], F = [f[0], f[1], fz], K = [h[0] + (f[0] - h[0]) * 0.5, h[1] + (f[1] - h[1]) * 0.62, 0.5 + 0.5 * fz];
    const a = P(...H), k = P(...K), b = P(...F), w0 = Math.max(1.4, 0.1 * sc), w1 = Math.max(1, 0.05 * sc);
    ctx.strokeStyle = 'rgba(90,60,30,0.12)'; ctx.lineWidth = w0; ctx.beginPath(); const s1 = P(H[0] + 0.3, H[1] - 0.25, 0), s2 = P(K[0] + 0.5, K[1] - 0.35, 0), s3 = P(F[0] + 0.1, F[1] - 0.1, 0); ctx.moveTo(...s1); ctx.lineTo(...s2); ctx.lineTo(...s3); ctx.stroke();
    ctx.strokeStyle = INK(0.92); ctx.lineWidth = w0 + 1.2; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...k); ctx.stroke();
    if (w0 > 3) { ctx.strokeStyle = PAPER; ctx.lineWidth = w0 - 1.6; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...k); ctx.stroke(); }
    ctx.strokeStyle = INK(0.92); ctx.lineWidth = w1 + 1; ctx.beginPath(); ctx.moveTo(...k); ctx.lineTo(...b); ctx.stroke();
    ctx.fillStyle = INK(0.95); ctx.beginPath(); ctx.arc(k[0], k[1], Math.max(1.5, 0.06 * sc), 0, 2 * Math.PI); ctx.fill();
    if (!fz) { ctx.beginPath(); ctx.arc(b[0], b[1], Math.max(1.6, 0.045 * sc), 0, 2 * Math.PI); ctx.fill(); }
  };
  for (let i = 0; i < e.n; i++) if (e.side[i] > 0) leg(i);            // far legs first
  for (let k = segs.length - 1; k >= 0; k--) {                         // segments from the tail, each a stippled oval with a burnt rim
    const [x, y] = c[k], rx = segs[k].L * 0.62 + (k === segs.length - 1 ? 0.12 : 0), ry = segs[k].W * 0.62, [cx, cy] = P(x, y, zb);
    ctx.beginPath(); ctx.ellipse(cx, cy, rx * sc, ry * sc * CT + 0.12 * sc, 0, 0, 2 * Math.PI);
    ctx.fillStyle = PAPER; ctx.fill(); ctx.fillStyle = `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.32)`; ctx.fill();
    ctx.save(); ctx.clip(); ctx.fillStyle = INK(0.55);
    const nd = Math.round(26 + rx * ry * sc * 0.9); for (let q = 0; q < nd; q++) { const t = Math.PI * (0.05 + 0.9 * hsh(k * 97 + q, 3)), r = 1 - 0.5 * hsh(k * 97 + q, 5) ** 2, px = cx + rx * sc * r * Math.cos(t) * 0.98, py = cy + (ry * sc * CT + 0.12 * sc) * r * Math.sin(t) * 0.98, d = 0.9 + 1.2 * hsh(q, k);
      ctx.fillRect(px - d / 2, py - d / 2, d, d); }                                    // stipple on the shadow (lower) half
    ctx.strokeStyle = 'rgba(110,70,35,0.28)'; ctx.lineWidth = ry * sc * 0.4; ctx.stroke(); ctx.restore();
    ctx.strokeStyle = INK(0.9); ctx.lineWidth = Math.max(1.4, 0.05 * sc); ctx.beginPath(); ctx.ellipse(cx, cy, rx * sc, ry * sc * CT + 0.12 * sc, 0, 0, 2 * Math.PI); ctx.stroke();
    ctx.lineWidth = Math.max(2, 0.08 * sc); ctx.beginPath(); ctx.ellipse(cx, cy, rx * sc, ry * sc * CT + 0.12 * sc, 0, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();   // heavier line on the shadow side
  }
  { const [hx, hy] = c[0], [cx, cy] = P(hx + 0.55, hy, zb + 0.05), r = 0.3 * sc;   // head capsule, eyes, feelers
    ctx.beginPath(); ctx.ellipse(cx, cy, r * 1.05, r * CT + 0.06 * sc, 0, 0, 2 * Math.PI); ctx.fillStyle = PAPER; ctx.fill(); ctx.fillStyle = INK(0.22); ctx.fill(); ctx.strokeStyle = INK(0.9); ctx.lineWidth = Math.max(1.4, 0.05 * sc); ctx.stroke();
    for (const sd of [1, -1]) { const [ex, ey] = P(hx + 0.68, hy + sd * 0.17, zb + 0.12); ctx.fillStyle = INK(0.95); ctx.beginPath(); ctx.arc(ex, ey, Math.max(1.6, 0.06 * sc), 0, 2 * Math.PI); ctx.fill(); ctx.fillStyle = PAPER; ctx.beginPath(); ctx.arc(ex + 0.4, ey - 0.4, Math.max(0.6, 0.02 * sc), 0, 2 * Math.PI); ctx.fill();
      const wv = 0.08 * Math.sin(frame * 0.15 + sd), a = P(hx + 0.75, hy + sd * 0.12, zb + 0.1), m = P(hx + 1.2, hy + sd * (0.45 + wv), zb + 0.35), b = P(hx + 1.55, hy + sd * (0.75 + wv), zb + 0.25);
      ctx.strokeStyle = INK(0.85); ctx.lineWidth = Math.max(1, 0.03 * sc); ctx.beginPath(); ctx.moveTo(...a); ctx.quadraticCurveTo(...m, ...b); ctx.stroke(); } }
  for (let i = 0; i < e.n; i++) if (e.side[i] < 0) leg(i);            // near legs over the body
  ctx.strokeStyle = 'rgba(43,29,18,0.25)'; ctx.lineWidth = 1; ctx.strokeRect(0.5, 0.5, Wc - 1, Hc - 1);
}

// ---------- glossary cards ----------
let cards = [];
function speciesGroups() {
  const m = new Map(); for (const B of I.bugs) { const k = A.speciesOf(B.g); if (!m.has(k)) m.set(k, []); m.get(k).push(B); }
  return [...m.entries()].sort((a, b) => b[1].length - a[1].length || b[1].reduce((s, B) => s + B.food, 0) - a[1].reduce((s, B) => s + B.food, 0));
}
function leaderOf(list) { return list.reduce((a, B) => (!a || (!B.dead && (a.dead || B.food > a.food))) ? B : a, null); }
function buildGloss() {
  const box = $('gloss'); box.innerHTML = ''; cards = [];
  const groups = speciesGroups(), shown = groups.filter(([k]) => slotOf.has(k)).slice(0, 8);
  if (watch && !shown.some(([k]) => k === A.speciesOf(watch.g))) { const gw = groups.find(([k]) => k === A.speciesOf(watch.g)); if (gw) shown.push(gw); }
  for (const [k, list] of shown) {
    const el = document.createElement('button'); el.className = 'gcard'; el.type = 'button';
    const s = k.split(''), meanNs = list.reduce((a, B) => a + B.g.ns, 0) / list.length;
    el.innerHTML = `<canvas width="500" height="250" aria-hidden="true"></canvas><h3><span class="sw" style="background:${colOf(k)}"></span>${nameOf(k)}</h3>
      <div class="f">${partsOf(k)}</div>
      <div class="f"><b>${list.length}</b> alive · <b>${meanNs.toFixed(1)}</b> segments on average · since gen <b>${I.firstSeen[k] ?? I.gen}</b></div>
      <div class="f" data-live></div>`;
    el.setAttribute('aria-label', `${nameOf(k)}, ${partsOf(k).replace(/<\/?b>/g, '')}, ${list.length} alive. Watch its best member.`);
    el.onclick = () => { watch = leaderOf(list); watchPinned = true; buildGloss(); };
    box.appendChild(el); cards.push({ k, list, el, cv: el.querySelector('canvas'), live: el.querySelector('[data-live]') });
  }
  const rest = groups.length - shown.length; $('glossMore').textContent = rest > 0 ? `${rest} more species, too few to get a colour (${groups.filter(([k]) => !shown.some(([q]) => q === k)).reduce((a, [, l]) => a + l.length, 0)} bugs, grey in the arena).` : '';
}
function updateGloss() {
  if (!watchPinned) { let lead = null; for (const B of I.bugs) if (!B.dead && (!lead || B.food > lead.food)) lead = B; watch = lead; }
  for (const C of cards) {
    const B = (watch && A.speciesOf(watch.g) === C.k) ? watch : leaderOf(C.list);
    C.el.classList.toggle('watch', !!watch && B === watch);
    if (!B) continue;
    const r = C.cv.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) continue;   // only cards on screen are redrawn
    portrait(C.cv, B, colOf(C.k));
    const tot = C.list.reduce((a, q) => a + q.food, 0);
    C.live.innerHTML = `${B === watch ? 'watching' : 'drawn'}: bug #${B.g.id}, ${B.g.ns} segments, eye gain ${B.g.gain.toFixed(2)}, <b>${B.food}</b> eaten${B.dead ? ' (caught)' : ''} · species total <b>${tot}</b>`;
  }
}

// ---------- the chart: food per season (best, mean) and species share ----------
const ch = $('chart'), cg = ch.getContext('2d'), tip = $('tip');
let chartGeo = null;
function drawChart() {
  const r = ch.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); ch.width = Math.round(r.width * d); ch.height = Math.round(r.height * d);
  const Wc = ch.width, Hc = ch.height, H = I.history, ink = css('--ink'), dim = css('--dim'), line = css('--line');
  cg.clearRect(0, 0, Wc, Hc); cg.font = `${12 * d}px "Alegreya Sans",system-ui,sans-serif`;
  const ml = 30 * d, mr = 46 * d, mt = 8 * d, top = Hc * 0.68, sb = top + 12 * d, bot = Hc - 16 * d;
  const n = Math.max(10, H.length), ymax = Math.max(5, ...H.map(h => h.best)) * 1.08, X = i => ml + (i + 0.5) * (Wc - ml - mr) / n, Y = v => top - (v / ymax) * (top - mt);
  chartGeo = { X, n, ml, mr, Wc, d, top, sb, bot };
  cg.strokeStyle = line; cg.lineWidth = 1; cg.fillStyle = dim; cg.textAlign = 'right'; cg.textBaseline = 'middle';
  const stepY = ymax > 30 ? 10 : 5; for (let v = 0; v <= ymax; v += stepY) { cg.beginPath(); cg.moveTo(ml, Y(v)); cg.lineTo(Wc - mr, Y(v)); cg.stroke(); cg.fillText(v, ml - 5 * d, Y(v)); }
  cg.textAlign = 'center'; cg.textBaseline = 'top'; const stepX = n > 60 ? 20 : n > 25 ? 10 : 5; for (let i = 0; i < n; i += stepX) cg.fillText(i, X(i), bot + 3 * d);
  if (!H.length) { cg.textAlign = 'left'; cg.textBaseline = 'middle'; cg.fillText('The first season is running…', ml + 8 * d, (mt + top) / 2); }
  const lineOf = (key, col, w) => { cg.strokeStyle = col; cg.lineWidth = w * d; cg.beginPath(); H.forEach((h, i) => i ? cg.lineTo(X(i), Y(h[key])) : cg.moveTo(X(i), Y(h[key]))); cg.stroke();
    if (H.length === 1) { cg.fillStyle = col; cg.beginPath(); cg.arc(X(0), Y(H[0][key]), 3 * d, 0, 7); cg.fill(); } };
  lineOf('best', ink, 2); lineOf('mean', css('--ember'), 2);
  if (H.length) { const l = H[H.length - 1], i = H.length - 1; cg.textAlign = 'left'; cg.textBaseline = 'middle'; cg.fillStyle = ink;
    let yb = Y(l.best), ym = Y(l.mean); if (Math.abs(yb - ym) < 14 * d) { yb -= 7 * d; ym += 7 * d; } cg.fillText('best', X(i) + 6 * d, yb); cg.fillText('mean', X(i) + 6 * d, ym); }
  // species share: one column per season, coloured by species (largest at the bottom), 1px gaps
  const cw = (Wc - ml - mr) / n, gap = cw > 6 * d ? 2 * d : cw > 3 * d ? 1 * d : 0;
  H.forEach((h, i) => { let y = bot; const tot = Object.values(h.species).reduce((a, b) => a + b, 0), list = Object.entries(h.species).sort((a, b) => b[1] - a[1]);
    for (const [k, c] of list) { const hh = (bot - sb) * c / tot; cg.fillStyle = colOf(k); cg.fillRect(X(i) - cw / 2 + gap / 2, y - hh + (gap ? 0.5 * d : 0), Math.max(1, cw - gap), Math.max(0.5, hh - (gap ? 1 * d : 0))); y -= hh; } });
  cg.fillStyle = dim; cg.textAlign = 'left'; cg.textBaseline = 'middle'; cg.fillText('species', Wc - mr + 4 * d, (sb + bot) / 2);
  $('chartLegend').innerHTML = `<span><span class="ln" style="border-color:${ink}"></span>best bug</span><span><span class="ln" style="border-color:${css('--ember')}"></span>mean of all bugs</span><span>bars: share of each species (colours as in the glossary; grey = the rest)</span>`;
}
ch.addEventListener('pointermove', ev => {
  if (!chartGeo || !I.history.length) return; const r = ch.getBoundingClientRect(), x = (ev.clientX - r.left) * chartGeo.d * (ch.width / (r.width * chartGeo.d));
  const i = Math.round((x - chartGeo.ml) / ((chartGeo.Wc - chartGeo.ml - chartGeo.mr) / chartGeo.n) - 0.5), h = I.history[i]; if (!h) { tip.style.display = 'none'; return; }
  const top3 = Object.entries(h.species).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, c]) => `<span class="sw" style="background:${colOf(k)}"></span>${nameOf(k)} ${c}`).join('<br>');
  tip.innerHTML = `<b>Generation ${h.gen}</b><br>best ${h.best} · mean ${h.mean.toFixed(1)} · median ${h.median}<br>segments ${h.meanNs.toFixed(1)} on average${h.caught ? ` · ${h.caught} caught` : ''}<br>${top3}`;
  tip.style.display = 'block'; const px = ev.clientX - r.left; tip.style.left = Math.min(r.width - tip.offsetWidth, Math.max(0, px + 12)) + 'px'; tip.style.top = '10px';
});
ch.addEventListener('pointerleave', () => tip.style.display = 'none');
new ResizeObserver(() => I && drawChart()).observe(ch);
DARK.addEventListener('change', () => { drawChart(); buildGloss(); });

// ---------- champions table ----------
let champRows = -1;
function updateChamps() {
  const H = I.history; if (H.length === champRows) return; champRows = H.length;
  $('champs').innerHTML = H.slice().reverse().map(h => { const k = A.speciesOf(h.champ); return `<tr><td class="n">${h.gen}</td><td><span class="sw" style="background:${colOf(k)}"></span>${nameOf(k)} <span class="note">(${k}, eye gain ${h.champ.gain.toFixed(2)})</span></td><td class="n">${h.champ.ns}</td><td class="n">${h.best}</td><td class="n">${h.mean.toFixed(1)}</td></tr>`; }).join('') || '<tr><td colspan="5" class="note">After the first season.</td></tr>';
  $('kEver').textContent = I.best ? `${I.best.food}` : '–';
  $('kEver').title = I.best ? `${nameOf(A.speciesOf(I.best))}, generation ${I.best.gen}` : '';
}

// ---------- main loop ----------
let last = performance.now(), acc = 0, tpsN = 0, tpsT = performance.now();
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now; frame++;
  if (playing) {
    const t0 = performance.now(); let n = 0;
    if (speed > 0) { acc += dt * 50 * speed; while (acc >= 1 && performance.now() - t0 < 30) { tick(); acc -= 1; n++; } if (acc > 5) acc = 0; }
    else while (performance.now() - t0 < 14) { tick(); n++; }
    tpsN += n;
  }
  if (now - tpsT > 1000) { tps = tpsN * 1000 / (now - tpsT); tpsN = 0; tpsT = now; $('kSpeed').textContent = (tps / 50).toFixed(tps < 500 ? 1 : 0) + '×'; $('kSpeed').title = `${Math.round(tps)} steps a second (50 = real time)`; }
  $('kGen').textContent = I.gen; $('kProg').style.width = (100 * I.t / I.o.season).toFixed(1) + '%';
  $('kBest').textContent = I.bugs.reduce((a, B) => Math.max(a, B.food), 0);
  drawArena(); if (frame % 3 === 0) updateGloss();
  requestAnimationFrame(loop);
}
resize(); newRun(); requestAnimationFrame(t => { last = t; loop(t); });
}
</script>
<script src="../style/pin.js" data-pin="#fig"></script>
</body>
</html>
