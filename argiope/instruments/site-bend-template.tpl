<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Long library bugs turn by bending: the steer bends the leading joint and the bend travels down the body as it walks, head first or tail first.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<link rel="stylesheet" href="../style/pyro.css">
<script src="../style/pyro.js"></script>
<style>
/* Pyrography look (docs/style/STYLE.md): pale wood ground, burnt sepia lines, legs as outlined tubes, stippled bodies. */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:1.2em}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.live{position:sticky;top:12px}
.fig{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.lane canvas{width:100%;aspect-ratio:1;display:block;border-radius:6px}
.lane h3{font-size:18px;margin:2px 4px 4px}
.lane .score{font-size:14px;color:var(--dim);margin:2px 4px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin-top:8px}
.lab{font-size:14px;color:var(--dim);margin-right:2px}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:40px;padding:4px 12px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:140px}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--dim);margin-top:8px}
.sw{display:inline-block;width:18px;height:3px;vertical-align:4px;margin-right:5px}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
@media (max-width:900px){.stage{grid-template-columns:1fr}.live{position:static}}
</style>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a>
<div class="band"><div class="wrap">
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p@@ <b>leaky follower</b>
(the FOLLOW school), and the bug eats as well as with the hand-written follow-the-leader rule it replaces.</p>

<div class="stage">
<div class="live" id="live">
<div class="fig">
      <div data-material="Walking clocks">Reverse the walk in both lanes.</div>
<div class="pair">
<div class="lane"><h3>@@AG:fields:h3@@</h3><canvas id="cvT" width="520" height="520" aria-label="The bug turning with its legs"></canvas><div class="score" id="scT"></div></div>
<div class="lane"><h3>@@AG:fields:h3-2@@</h3><canvas id="cvB" width="520" height="520" aria-label="The bug turning by bending"></canvas><div class="score" id="scB"></div></div>
</div>
<div class="legend"><span><span class="sw" style="background:rgba(180,70,26,.8)"></span>path of the leading end</span><span><span class="sw" style="background:rgba(63,106,138,.8)"></span>path of the trailing end</span><span>small balls: food; tinted segment: the leading end</span></div>
<div class="row"><span class="lab">Segments</span><input type="range" id="ns" min="4" max="16" step="1" value="@@AG:initial:ns@@"><b id="nsV">12</b>
<span class="lab" style="margin-left:8px">Walk</span><button data-w="fwd" aria-pressed="true">@@AG:fields:button@@</button><button data-w="back" aria-pressed="false">@@AG:fields:button-2@@</button></div>
<div class="row"><span class="lab">Parts</span><button data-b="A" aria-pressed="true">@@AG:fields:button-3@@</button><button data-b="B" aria-pressed="false">@@AG:fields:button-4@@</button><button data-b="C" aria-pressed="false">@@AG:fields:button-5@@</button>
<span class="lab" style="margin-left:8px">Speed</span><input type="range" id="sp" min="1" max="8" step="1" value="@@AG:initial:sp@@"><button id="again">@@AG:fields:button-6@@</button></div>
</div>
<p class="note">@@AG:fields:p-2@@<code>walk/web/bend_test.js</code>).</p>
</div>

<div class="text">
<h2>@@AG:fields:h2@@</h2>
<p><b>The steer bends the leading joint</b> (bend = −steer × 0.5 rad). <b>Every other joint follows the bend of its neighbour on the leading side, catching up over about one segment of travel.</b> Each joint has its own FOLLOW cell (a field slice that hears the neighbour's bend sensor, then two part slices; the joint's target is the arrow of the last one). The cells are not ticked by time but by distance: one tick per 1/5 segment walked, counted from the body's forward-speed sense. Each tick the cell moves a fifth of the way toward what it hears, so a bend reaches the next joint smoothly as the body walks one segment: each segment turns where the one ahead turned (follow the leader). A bug that stands still keeps its shape.</p>
<p><b>Why a leak and not a delay.</b> The first board (PR 62) used shelf relay pieces, which pass the bend on unchanged one segment later. It ate 14.0 food where the hand rule ate 17.2. With the same odometer, an <i>exact</i> delay eats 13.7 and an <i>exact</i> leaky follower 17.2: the relay was doing its job well, but a delay is the wrong job. So a new school taught one cell to leak (teacher: out += (in − out)/5, one tick late; averaged links, ½×–3× density).</p>
<p><b>Schooled as a chain.</b> Cells trained alone were good at 12 segments but failed at 16: their steady gain was 0.9–1.3 instead of 1, and since every joint follows its neighbour's real bend, a gain above 1 grows from joint to joint and coils the body. Fine-tuning each cell in a chain of 2–6 copies (each hears the one before, every cell scored against the teacher applied that many times) fixed it for seed 3; seeds 1 and 2 still fail tail first at 16 segments.</p>
<p><b>Backwards.</b> Mirroring every leg front to back (its own swing in, its swing out) makes the same trained legs walk tail first at the same speed, a geometric operation, no training. The odometer then runs backwards, so the pieces hear the neighbour on the tail side, and the steer bends the last joint. The eyes go to the leading end.</p>
<p>@@AG:fields:p-3@@ <code>follow_chain_avg_s3</code>, density-averaged links). The relay board stays in the table for comparison.</p>

<h2>@@AG:fields:h2-2@@</h2>
<div id="results">/*RESULTS*/</div>

<h2>@@AG:fields:h2-3@@</h2>
<p><b>A long relay chain.</b> The first board carried the bend down one long relay chain (pieces of 4, joined). The averaged shelf relays drift when they must hold a value for hundreds of ticks over 60–120 slices: mean error 0.16–0.23 of full bend at 12–24 joints, and <code>relay_avg_s3</code> overshoots (−0.6 in, −0.87 at the tail), which coils the body (turn radius 2.1 m instead of 3.3 m). Reading each joint's input from the real bend of its neighbour instead keeps the pieces short and lets the body turn either way.</p>
<p><b>Two "bend cord" schools</b> tried to make the relay hold better, both standing on the averaged shelf relays and schooled at ½×–3× density: on long chains (500 steps, 4 starts: no gain), then a single piece holding 21 levels (1,500 steps, 4 starts: 0.04–0.06 mean error at 1×, the bar was 0.015; the old summed relay has 0.013). In the body the schooled pieces did worse than the shelf piece. The shelf piece stays; these parts are on the shelf as not ready.</p>
<p><b>The relay board was short of the hand rule</b> (14.0 against 17.2 food at 12 segments). We first blamed the relay's imprecision; the exact-delay control showed the cause was the job itself (a delay), not the precision. Fixed by the FOLLOW cell (above).</p>
<p><b>FOLLOW cells trained alone</b> (seeds 1–3): fine at 12 segments (15.3–17.9 food head first), but at 16 segments tail first two of three coiled (3.3 and 10.2 food): gain above 1, growing down the body. Chain schooling fixed seed 3 only (seeds 1 and 2: 9.7 and 8.4 tail first at 16).</p>
<p class="note">@@AG:fields:p-4@@ <code>library/bendsteer.py</code> (board, tests), <code>library/follow_school.py</code> (the FOLLOW school), <code>library/bendcord_school.py</code> (the failed bend cord schools), <code>walk/web/libbug.js</code> (Bender, JointCords). Log: 2026-12-09 00:13 and after; FOLLOW 2026-12-09 09:08.</p>
</div>
</div>
</div></div>

<script>/*ENGINE*/</script>
<script>
(function () {
const C = LIBBUG.parts.consts, R_ARENA = 20, EAT = 1.5, NFOOD = 10;
function rng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
function newFood(r) { const rr = R_ARENA * Math.sqrt(r()), a = 2 * Math.PI * r(); return [rr * Math.cos(a), rr * Math.sin(a)]; }
let NS = 12, BUG = 'A', REV = false, SEED = 7, lanes = [];
class Lane {
  constructor(bend, cv, sc) { this.bend = bend; this.cv = cv; this.sc = sc; this.reset(); }
  reset() { const r = rng(SEED); this.r = rng(SEED * 31 + 5); this.e = new VBUG.VMilli(NS); this.e.reset(); this.e.th = 2 * Math.PI * r(); this.food = Array.from({ length: NFOOD }, () => newFood(r));
    this.b = new LIBBUG.Brain(BUG, NS); this.b.setReverse(REV); this.b.setBend(this.bend); this.eaten = 0; this.lead = []; this.tail = []; this.t = 0; this.off = []; }
  ends() { const e = this.e, [c, psi] = e.shape(e.q), k = c.length - 1, h = C.SEG / 2;
    const head = e.world([c[0][0] + h * Math.cos(psi[0]), c[0][1] + h * Math.sin(psi[0])]), tail = e.world([c[k][0] - h * Math.cos(psi[k]), c[k][1] - h * Math.sin(psi[k])]);
    return REV ? [tail, head] : [head, tail]; }
  step() { const e = this.e, [lh, lth] = e.lead(REV), eye = VBUG.eyes(lh, lth, this.food), act = this.b.step(eye, e.a, e.h);
    e.step(act, this.b.bend ? this.b.bend.act(this.b.s0, e.q, e.vlast || 0) : null); this.t++;
    for (let i = 0; i < this.food.length; i++) if (Math.hypot(this.food[i][0] - lh[0], this.food[i][1] - lh[1]) < EAT) { this.eaten++; this.food[i] = newFood(this.r); }
    if (this.t % 5 === 0) { const [L, T] = this.ends(); this.lead.push(L); this.tail.push(T); if (this.lead.length > 600) { this.lead.shift(); this.tail.shift(); }
      if (this.lead.length > 24) { let m = 1e9; for (let i = 0; i < this.lead.length - 4; i++) m = Math.min(m, Math.hypot(this.lead[i][0] - T[0], this.lead[i][1] - T[1])); this.off.push(m); if (this.off.length > 400) this.off.shift(); } } }
  draw() {
    const g = this.cv.getContext('2d'), W = this.cv.width, P = this.P || (this.P = Pyro.kit(g));
    const S = W / (2 * R_ARENA + 4), X = p => W / 2 + p[0] * S, Y = p => W / 2 - p[1] * S, xy = p => [X(p), Y(p)];
    P.ground(W, W, this.bend ? 2 : 1);
    const ring = []; for (let i = 0; i <= 72; i++) ring.push([W / 2 + R_ARENA * S * Math.cos(i / 72 * 6.283), W / 2 + R_ARENA * S * Math.sin(i / 72 * 6.283)]);
    P.line(ring, { w: 0.8, a: 0.25, seed: 4, ends: false });
    P.trail(this.tail.map(xy), { tint: 'ash', a: 0.8, w: 2 }); P.trail(this.lead.map(xy), { tint: 'ember', a: 0.8, w: 2 });
    this.food.forEach((f, i) => P.ball(X(f), Y(f), 3.4, { seed: i + 3, n: 6 }));
    const e = this.e, [c, psi] = e.shape(e.q), feet = e.feetAt(e.q, e.a), hips = e.hips(), gr = e.grip();
    for (let i = 0; i < feet.length; i++) { const hp = xy(e.world(hips[i])), ft = xy(e.world(feet[i])), m = [(hp[0] + ft[0]) / 2, (hp[1] + ft[1]) / 2];
      P.leg([hp, m, ft], 1.1, { seed: 50 + i }); if (gr[i] > 0.5) P.knot(ft[0], ft[1], 2); }
    for (let k = c.length - 1; k >= 0; k--) { const w = e.world(c[k]), a = e.th + psi[k];
      P.ball(X(w), Y(w), C.SEG * S * 0.6, { ry: 0.3 * S * 1.15, rot: -a, seed: 20 + k, wash: k === (REV ? c.length - 1 : 0) ? Pyro.tint('ember', 0.35) : null }); }
    const off = this.off.length ? this.off.reduce((a, b) => a + b, 0) / this.off.length : 0;
    this.sc.textContent = `food ${this.eaten} in ${(this.t * C.DT).toFixed(0)} s · trailing end off the lead's path ${off.toFixed(2)} m`;
  }
}
const $ = id => document.getElementById(id);
function build() { lanes = [new Lane(false, $('cvT'), $('scT')), new Lane(true, $('cvB'), $('scB'))]; }
build();
const press = (sel, b) => document.querySelectorAll(sel).forEach(x => x.setAttribute('aria-pressed', x === b));
$('ns').oninput = () => { NS = +$('ns').value; $('nsV').textContent = NS; build(); };
document.querySelectorAll('[data-w]').forEach(b => b.onclick = () => { REV = b.dataset.w === 'back'; press('[data-w]', b); build(); });
document.querySelectorAll('[data-b]').forEach(b => b.onclick = () => { BUG = b.dataset.b; press('[data-b]', b); build(); });
$('again').onclick = () => { SEED = 1 + Math.floor(Math.random() * 1e6); build(); };
function frame() { const n = +$('sp').value; for (let i = 0; i < n; i++) for (const L of lanes) L.step(); for (const L of lanes) L.draw(); requestAnimationFrame(frame); }
requestAnimationFrame(frame);
})();
</script>
<script src="../style/pin.js" data-pin="#live .fig"></script>
</body>
</html>
