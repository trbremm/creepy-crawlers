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
   IDEA the project's pyrography board (as volume/seams.html): burnt sepia dots on pale wood
   PICTURE the trained volume's own 16 points per tape cell, running the real weights in the browser
   COLOUR pale wood ground, sepia ink, ember for the head and for mistakes, ash blue for "off"; charred wood at night
   TYPE Alegreya display + Alegreya Sans text */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px)}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:440px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:180px}
.readout{border-top:1px solid var(--line);padding-top:8px;font-size:16px}
.big{font-family:Alegreya,Georgia,serif;font-size:30px;line-height:1.1}
.verdict{font-family:Alegreya,Georgia,serif;font-size:21px}
.note{font-size:14px;color:var(--dim)}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--dim);margin-top:8px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
.lamp{display:inline-block;width:22px;height:22px;border-radius:50%;border:2px solid var(--ink);vertical-align:-4px;margin-left:8px;background:transparent}
.lamp.on{background:var(--ember);box-shadow:0 0 14px var(--ember)}
[hidden]{display:none!important}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.rules{font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;white-space:pre;overflow-x:auto}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:360px}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start}}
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
  <p class="lede">@@AG:fields:p@@ <b>ribbon tape + head</b>, two parts trained separately and joined, and <b>clocked</b>, one volume whose output is fed back each step.</p>
  <div class="stage">
    <div class="fig"><canvas id="cv" aria-label="The tape, the head and the volume's points above each cell"></canvas></div>
    <div class="side">
      <div data-material="Tape and head">Step the machine and watch the four channels.</div>
      <p class="note">@@AG:fields:p-2@@</p>
      <div class="row" id="machineRow" hidden>
        <label for="machine">@@AG:fields:label@@</label>
        <select id="machine"></select>
      </div>
      <div class="row">
        <button id="play" class="on">@@AG:fields:button@@</button>
        <button id="step">@@AG:fields:button-2@@</button>
        <button id="reset">@@AG:fields:button-3@@</button>
      </div>
      <div class="row">
        <label for="bits">@@AG:fields:label-2@@</label>
        <select id="bits"><option>@@AG:fields:option@@</option><option selected>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option></select>
        <label for="speed">@@AG:fields:label-3@@</label>
        <input id="speed" type="range" min="1" max="60" value="@@AG:initial:speed@@" aria-label="Steps per second">
      </div>
      <div class="row">
        <label for="noise">@@AG:fields:label-4@@</label>
        <input id="noise" type="range" min="0" max="30" value="@@AG:initial:noise@@" aria-label="Neuron noise">
        <span id="noiseV">0</span>
      </div>
      <div class="readout">
        <div>Count on the tape <span class="lamp" id="lamp" title="Halted"></span></div>
        <div class="big" id="count">0</div>
        <div id="tick" class="note"></div>
      </div>
      <div class="verdict" id="verdict"></div>
      <div class="note" id="explain"></div>
    </div>
  </div>
  <div class="legend"><span><i class="sw" style="background:var(--ember)"></i>the head, and any cell that differs from the exact machine</span><span><i class="sw" style="background:var(--ink)"></i>1</span><span><i class="sw" style="background:var(--line)"></i>0</span><span><i class="sw" style="border:1px dashed var(--dim)"></i>blank</span><span>dots above a cell: its 16 points (size = how active)</span></div>
</div>
</section>

<section class="band" style="background:var(--panel);border-block:1px solid var(--line)">
<div class="wrap">
  <h2>@@AG:fields:h2@@</h2>
  <p class="lede" style="margin-top:6px">@@AG:fields:p-3@@</p>
<div class="rules">C reads 1: write 0, move left,  stay C      R reads 0 or 1: write it back, move right, stay R
C reads 0: write 1, move right, become R    R reads blank:  move left, become C
C reads blank: halt (H)                     H: stays where it is</div>
  <p class="lede"><b>Ribbon tape + head.</b> Two ribbons lie side by side, one slice per cell, and nothing in them is ever reset. The <i>tape ribbon</i> was trained alone to hold every cell and to take a new symbol wherever it is asked to write. The <i>head ribbon</i> was trained alone, against a perfect imaginary tape, to carry one bump of activity (the head and its state), ask for the table's write where the bump is, and then move the bump. Joined, each slice of one ribbon feeds the same slice of the other: the tape's symbol into the head, the head's write request into the tape. The only outside signal is a clock with two beats, "act" and "move", 16 updates each.</p>
  <p class="lede"><b>Clocked.</b> One volume does a whole step: each cell's seven numbers (how likely 0, 1, blank; how likely no head, C, R, H) drive the points above it, which settle for 16 updates from rest. The read-out gives the next seven numbers, which drive the next step, so the tape lives in that loop rather than in the volume.</p>
</div>
</section>

<section class="band">
<div class="wrap">
  <h2 id="search">@@AG:fields:h2-2@@</h2>
  <p class="lede">@@AG:fields:p-4@@ <b>1010</b> for novelty or <b>1100</b> for low effort. The same head turns at the alcove or the dock. The original records stay untouched.</p>
  <p class="lede">@@AG:fields:p-5@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/tm/probe-head-relations.mjs">Run the probe</a></p>
  <h2>@@AG:fields:h2-3@@</h2>
  <div class="scroll" style="margin-top:12px">
  <table>
    <thead><tr><th>Claim</th><th>Result</th><th>Runs</th></tr></thead>
    <tbody>
      <tr><td colspan="3"><b>Ribbon tape + head (two parts trained apart)</b></td></tr>
      <tr><td>Tape ribbon alone: 200 random writes, then 16,000 updates with no input</td><td class="n">no cell lost</td><td class="n">2 of 3 seeds</td></tr>
      <tr><td>Head ribbon alone learns to run 5–9 steps without drifting</td><td class="n">loss .004</td><td class="n">1 of 3 seeds</td></tr>
      <tr><td>Joined: 12 bits to the halt (16,369 steps), 32 bits for 3,000 steps, 64 bits for 1,000</td><td class="n">exact</td><td class="n">2 of 9 pairs: both good tapes with the good head</td></tr>
      <tr><td>Pairs with a part that fails alone</td><td class="n">wrong within 4 steps</td><td class="n">7 of 7</td></tr>
      <tr><td>Noise 0.02 / 0.05 / 0.1 in the neurons (8 bits)</td><td class="n">exact / ~30 steps / 2–6 steps</td><td class="n">10 runs per level</td></tr>
      <tr><td>Where it breaks under noise</td><td class="n">a phantom head far from the real one (13 of 21); the tape rarely</td><td class="n">21 failed runs</td></tr>
      <tr><td colspan="3"><b>Clocked machine</b></td></tr>
      <tr><td>One step right on random 12-cell tapes</td><td class="n">100%</td><td class="n">9 of 9 volumes</td></tr>
      <tr><td>Whole runs, 4 to 64 bits, 20,000 steps, probabilities or rounded</td><td class="n">no wrong cell</td><td class="n">126 of 126 runs</td></tr>
      <tr><td>Halts at the exact step (4, 6, 8, 12 bits)</td><td class="n">exact</td><td class="n">every run</td></tr>
      <tr><td>Noise 0.1 (volumes trained with noise)</td><td class="n">exact for 5,000 steps</td><td class="n">18 of 18</td></tr>
      <tr><td>Noise 0.2 (the same volumes)</td><td class="n">first slip after about 150 steps</td><td class="n">18 runs</td></tr>
      <tr><td>Where the first slip happens</td><td class="n">at or next to the head</td><td class="n">14 of 16</td></tr>
      <tr><td>A separately trained OR tree reads every cell's "halted" as a halt lamp</td><td class="n">exact</td><td class="n">108 of 108</td></tr>
    </tbody>
  </table>
  </div>
  <p class="note">@@AG:fields:p-6@@ <code>tm/tmrib.py</code> (ribbons), <code>tm/tm.py</code> and <code>tm/halt.py</code> (clocked); log entries 2026-12-08 07:39 (clocked) and 10:36 (ribbons).</p>
</div>
</section>
<script src="weights.js"></script>
<script src="../style/pyro.js"></script>
<script>
'use strict';
const REACH = 1.6, BW = 0.3, CEN = [0, .4, .8, 1.2], ALPHA = .5, S = 16;
const SYM0 = 0, SYM1 = 1, BLK = 2, HC = 1, HR = 2, HH = 3;
const TABLE = {'1,1': [0, -1, 1], '1,0': [1, 1, 2], '1,2': [2, 0, 3], '2,0': [0, 1, 2], '2,1': [1, 1, 2], '2,2': [2, -1, 1], '3,0': [0, 0, 3], '3,1': [1, 0, 3], '3,2': [2, 0, 3]};
const sig = x => 1 / (1 + Math.exp(-x));
let randn = () => { let u = 0, v = 0; while (!u) u = Math.random(); v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };

/* a volume: rebuild the links of a chain of T slices from the trained point positions (as tm.Vol.W) */
function Volume(p, T) {
  const K = p.K, D = p.D, N = T * K, nin = p.nin, nout = p.nout;
  const r = p.r_raw.map(sig), z = p.z_raw.map(sig), th = p.th;
  const px = [], py = [], pz = [];
  for (let t = 0; t < T; t++) for (let k = 0; k < K; k++) { px.push(r[k] * Math.cos(th[k])); py.push(r[k] * Math.sin(th[k])); pz.push(t + z[k]); }
  const nb = [];                       // per point: [j, 4x4 matrix]
  for (let i = 0; i < N; i++) {
    const ti = Math.floor(i / K), list = [];
    for (let tj = Math.max(0, ti - 2); tj <= Math.min(T - 1, ti + 2); tj++) for (let k = 0; k < K; k++) {
      const j = tj * K + k; if (j === i) continue;
      const dz = pz[j] - pz[i], d = Math.sqrt((px[j] - px[i]) ** 2 + (py[j] - py[i]) ** 2 + dz * dz + 1e-9);
      const w = Math.max(0, 1 - (d / REACH) ** 2) ** 2; if (!w) continue;
      const M = new Float64Array(D * D);
      for (let b = 0; b < 4; b++) { const bd = w * Math.exp(-(((d - CEN[b]) / BW) ** 2)); for (let q = 0; q < D * D; q++) M[q] += bd * p.B[b * D * D + q] + bd * dz / d * p.G[b * D * D + q]; }
      list.push([j, M]);
    }
    nb.push(list);
  }
  this.T = T; this.K = K; this.D = D; this.N = N; this.p = p; this.nb = nb; this.nin = nin; this.nout = nout;
  this.h = new Float64Array(N * D);
  this.slots = Array(T).fill({r,th,z});
  this.channels = Array.from({length:D}, () => new Float64Array(N));
  this.offset = new Float64Array(N*D);
}
// One material update per machine step, before any fast settling or reset.
Volume.prototype.adapt = function () {
  for (let d=0; d<this.D; d++) {
    const channel = this.channels[d];
    for (let i=0; i<this.N; i++) channel[i] = Math.max(-1,Math.min(1,this.h[i*this.D+d]));
    const drive = HyperBench.volume(channel,channel,this.slots);
    for (let i=0; i<this.N; i++) this.offset[i*this.D+d] = drive[i];
  }
};
Volume.prototype.reset = function () { this.h.fill(0); };
Volume.prototype.settle = function (x, steps, noise) {      // x: T arrays of nin numbers
  const {K, D, N, p, nb, nin} = this; let h = this.h;
  const drive = new Float64Array(N * D);
  for (let i = 0; i < N; i++) { const t = Math.floor(i / K), k = i % K; for (let d = 0; d < D; d++) { let s = p.bias[k * D + d]; for (let n = 0; n < nin; n++) s += p.gin[(k * D + d) * nin + n] * x[t][n]; drive[i * D + d] = s; } }
  for (let st = 0; st < steps; st++) {
    const nh = new Float64Array(N * D);
    for (let i = 0; i < N; i++) {
      for (let dx = 0; dx < D; dx++) {
        let s = drive[i * D + dx] + this.offset[i * D + dx];
        for (let dy = 0; dy < D; dy++) s += p.A[dx * D + dy] * h[i * D + dy];
        for (const [j, M] of nb[i]) for (let dy = 0; dy < D; dy++) s += M[dx * D + dy] * h[j * D + dy];
        let v = (1 - ALPHA) * h[i * D + dx] + ALPHA * Math.tanh(s);
        if (noise) v += noise * randn();
        nh[i * D + dx] = v;
      }
    }
    h = nh;
  }
  this.h = h;
};
Volume.prototype.out = function () {
  const {T, K, D, p, nout, h} = this, o = [];
  for (let t = 0; t < T; t++) { const v = p.c.slice(); for (let k = 0; k < K; k++) for (let d = 0; d < D; d++) { const hv = h[(t * K + k) * D + d]; for (let n = 0; n < nout; n++) v[n] += hv * p.ro[(k * D + d) * nout + n]; } o.push(v); }
  return o;
};
const softmax = a => { const m = Math.max(...a), e = a.map(v => Math.exp(v - m)), s = e.reduce((x, y) => x + y); return e.map(v => v / s); };
const argmax = a => a.indexOf(Math.max(...a));

/* exact machine */
function exactStep(sym, head) {
  const ns = sym.slice(), nh = head.map(() => 0);
  head.forEach((st, t) => { if (!st) return; const [w, mv, s2] = TABLE[st + ',' + sym[t]]; ns[t] = w; const u = t + mv; if (u >= 0 && u < sym.length) nh[u] = s2; });
  return [ns, nh];
}

/* the clocked machine: one volume, reset each step, its read-out fed back */
function ClockedMachine(n) {
  this.n = n; this.T = n + 2; this.vol = new Volume(TM_NETS.tm_b_s1, this.T + 2);
  this.sym = [BLK].concat(Array(n).fill(SYM0), [BLK]); this.head = Array(this.T).fill(0); this.head[n] = HC;
  this.x = this.sym.map((s, t) => [s === 0, s === 1, s === 2, this.head[t] === 0, this.head[t] === 1, this.head[t] === 2, this.head[t] === 3].map(Number));
  this.esym = this.sym.slice(); this.ehead = this.head.slice(); this.tick = 0; this.firstErr = null;
}
ClockedMachine.prototype.step = function (noise) {
  this.vol.adapt();
  const pad = [0, 0, 1, 1, 0, 0, 0];   // clamped blank cell with no head at each end
  const x = [pad].concat(this.x, [pad]);
  this.vol.reset(); this.vol.settle(x, S, noise);
  const o = this.vol.out().slice(1, -1);
  this.x = o.map(v => softmax(v.slice(0, 3)).concat(softmax(v.slice(3, 7))));
  [this.esym, this.ehead] = exactStep(this.esym, this.ehead); this.tick++;
};
ClockedMachine.prototype.cells = function () {
  return this.x.map((v, t) => ({p: v.slice(0, 3), hp: v.slice(3, 7), sym: argmax(v.slice(0, 3)), head: argmax(v.slice(3, 7)), esym: this.esym[t], ehead: this.ehead[t]}));
};
ClockedMachine.prototype.layers = function () { return [[this.vol, 'the volume\'s points above each cell']]; };

/* the ribbon machine: a tape ribbon and a head ribbon, trained apart, wired slice to slice; nothing reset, only a clock given */
function RibbonMachine(n) {
  this.n = n; this.T = n + 4; const T = this.T;           // one spare blank cell at each end: the head was trained away from the ribbon's ends
  this.tape = new Volume(TM_NETS.tmrib_tape, T); this.headv = new Volume(TM_NETS.tmrib_head, T);
  this.sym = [BLK, BLK].concat(Array(n).fill(SYM0), [BLK, BLK]); this.head = Array(T).fill(0); this.head[n + 1] = HC;
  const oh = (v, k) => Array.from({length: k}, (_, i) => +(i === v));
  this.tape.settle(this.sym.map(s => [1].concat(oh(s, 3))), S, 0);
  const tp = this.tapeProbs();
  this.headv.settle(tp.map((p, t) => p.concat([0, 1], oh(this.head[t], 4))), S, 0);
  this.esym = this.sym.slice(); this.ehead = this.head.slice(); this.tick = 0; this.firstErr = null;
}
RibbonMachine.prototype.tapeProbs = function () { return this.tape.out().map(v => softmax(v)); };
RibbonMachine.prototype.headOut = function () { return this.headv.out().map(v => ({hp: softmax(v.slice(0, 4)), we: sig(v[4]), wv: softmax(v.slice(5, 8))})); };
RibbonMachine.prototype.step = function (noise) {
  this.tape.adapt();
  this.headv.adapt();
  for (const phase of [0, 1]) for (let k = 0; k < S; k++) {
    const tp = this.tapeProbs(), ho = this.headOut();
    this.headv.settle(tp.map(p => p.concat(phase ? [0, 1] : [1, 0], [0, 0, 0, 0])), 1, noise);
    this.tape.settle(ho.map(o => [o.we].concat(o.wv)), 1, noise);
  }
  [this.esym, this.ehead] = exactStep(this.esym, this.ehead); this.tick++;
};
RibbonMachine.prototype.cells = function () {
  const tp = this.tapeProbs(), ho = this.headOut();
  return tp.map((p, t) => ({p, hp: ho[t].hp, sym: argmax(p), head: argmax(ho[t].hp), esym: this.esym[t], ehead: this.ehead[t]}));
};
RibbonMachine.prototype.layers = function () { return [[this.headv, 'head ribbon (trained alone)'], [this.tape, 'tape ribbon (trained alone)']]; };

/* ---------------- page */
const MACHINES = {
  ribbon: {label: 'Ribbon tape + head', make: n => new RibbonMachine(n),
    note: 'Two ribbons trained apart (tape seed 1, head seed 1). Without noise this pair is exact to the halt at 4, 6 and 8 bits, and for 1,000 steps at 32 bits. It has no robustness to noise: even 0.05 in the neurons usually breaks it within tens of steps. The head was trained with noise only up to 0.05, and nothing rounds the signals between the two parts.'},
  clocked: {label: 'Clocked: one volume', make: n => new ClockedMachine(n),
    note: 'Try the noise slider. This volume was trained with noise 0.1, and at that level it stays exact for thousands of steps. Past it there is a cliff: at 0.2 it usually slips within a few hundred steps, and the slip happens at the head.'}};
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), PK = Pyro.kit(ctx);   // drawn in the owner's pyrography style (docs/style/pyro.js)
const $ = id => document.getElementById(id);
let M, playing = true, acc = 0, last = 0;
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
function css(v) { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; }   // resolves light-dark() for the canvas
function start() { const k = $('machine').value || 'ribbon'; M = MACHINES[k].make(+$('bits').value); $('explain').textContent = MACHINES[k].note; draw(); }
function noiseLevel() { return $('noise').value / 100; }
function stepOnce() {
  M.step(noiseLevel());
  const cells = M.cells();
  if (M.firstErr === null && cells.some(c => c.sym !== c.esym || c.head !== c.ehead)) M.firstErr = M.tick;
}
function value(cells) { let v = 0; const m = M.T - M.n === 4 ? 2 : 1; for (const c of cells.slice(m, -m)) { if (c.sym === BLK) return null; v = 2 * v + c.sym; } return v; }
function draw() {
  const W = cv.clientWidth, H = cv.clientHeight, dpr = devicePixelRatio || 1;
  if (cv.width !== W * dpr || cv.height !== H * dpr) { cv.width = W * dpr; cv.height = H * dpr; }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H); PK.ground(W, H, 4);
  const cells = M.cells(), T = cells.length, cw = Math.min(70, (W - 40) / T), x0 = (W - cw * T) / 2, ty = H * 0.68, ink = css('--ink'), ember = css('--ember'), line = css('--line'), dim = css('--dim'), ash = css('--ash');
  // the points of each volume above each cell (one band per volume; pads not drawn)
  const layers = M.layers(), bandH = (ty - 60) / layers.length;
  layers.forEach(([vol, label], li) => {
    const off = vol.T > T ? 1 : 0, p = vol.p, top = 30 + li * bandH;
    PK.label(label, 12, top + 4, { size: 14, a: 0.7 });
    for (let t = 0; t < T; t++) for (let k = 0; k < vol.K; k++) {
      const i = ((t + off) * vol.K + k) * vol.D; let a = 0; for (let d = 0; d < vol.D; d++) a += vol.h[i + d]; a /= vol.D;
      const r = sig(p.r_raw[k]), th = p.th[k], z = sig(p.z_raw[k]);
      const cx = x0 + (t + z) * cw, cy = top + 14 + (bandH - 30) * (0.5 + 0.5 * r * Math.sin(th));
      const aa = Math.min(1, Math.abs(a)); if (aa > 0.15) PK.smudge(cx, cy, 3 + 6 * aa, undefined, { tint: a >= 0 ? null : 'ash', a: 0.3 * aa }); ctx.fillStyle = a >= 0 ? Pyro.ink(0.3 + 0.7 * aa) : Pyro.tint('ash', 0.3 + 0.7 * aa); ctx.beginPath(); ctx.arc(cx, cy, 1 + 2.4 * aa, 0, 7); ctx.fill();
    }
  });
  // the tape: cells burnt into the board (a 1 is a burnt square, a 0 a hatched one, a blank a faint dashed outline), the head a burnt arrow
  cells.forEach((c, t) => {
    const x = x0 + t * cw + 3, w = cw - 6, wrong = c.sym !== c.esym || c.head !== c.ehead, sure = 0.35 + 0.65 * c.p[c.sym], ec = Pyro.tint('ember', 0.95);
    if (c.sym === SYM1) { ctx.fillStyle = Pyro.ink(0.82 * sure); ctx.fillRect(x, ty, w, w); PK.stippleRect(x, ty, w, w, { side: 'even', a: 0.4, seed: t }); }
    else if (c.sym === SYM0) PK.hatch(x, ty, w, w, { gap: 5, a: 0.35 * sure, seed: t });
    if (c.sym === BLK) { ctx.setLineDash([4, 4]); PK.line([[x, ty], [x + w, ty], [x + w, ty + w], [x, ty + w]], { close: true, w: 1.2, a: 0.4, seed: t + 3 }); ctx.setLineDash([]); }
    else PK.line([[x, ty], [x + w, ty], [x + w, ty + w], [x, ty + w]], { close: true, w: 1.8, a: 0.9, col: wrong ? ec : null, seed: t + 3 });
    ctx.fillStyle = c.sym === SYM1 ? '#f4e4c4' : Pyro.ink(0.9); ctx.font = `600 ${Math.round(w * .45)}px Alegreya, serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(c.sym === BLK ? '' : String(c.sym), x + w / 2, ty + w / 2);
    if (c.head) {
      ctx.globalAlpha = c.hp[c.head]; PK.smudge(x + w / 2, ty - 18, 16, 14, { tint: 'ember', a: 0.35 });
      PK.line([[x + w / 2 - 11, ty - 26], [x + w / 2, ty - 6], [x + w / 2 + 11, ty - 26]], { w: 2, a: 0.9, seed: t + 9 }); PK.seg(x + w / 2, ty - 30, x + w / 2, ty - 8, { w: 2, a: 0.9, seed: t + 11, ends: false });
      ctx.fillStyle = ec; ctx.font = '700 16px Alegreya, Georgia, serif'; ctx.textBaseline = 'middle'; ctx.fillText('CRH'[c.head - 1], x + w / 2, ty - 42); ctx.globalAlpha = 1;
    }
    if (wrong) { ctx.fillStyle = ec; ctx.font = '600 13px Alegreya, serif'; ctx.fillText('≠', x + w / 2, ty + w + 14); }
  });
  ctx.textBaseline = 'alphabetic';
  PK.label('the tape (most likely symbol; paler = less sure)', 12, ty + cw + 30 > H - 8 ? H - 8 : ty + cw + 30, { size: 14, a: 0.7 });
  const v = value(cells); const m = M.T - M.n === 4 ? 2 : 1; $('count').textContent = v === null ? '?' : `${v}  (${cells.slice(m, -m).map(c => c.sym).join('')})`;
  const halted = Math.max(...cells.map(c => c.hp[HH])); $('lamp').classList.toggle('on', halted > .5);
  $('tick').textContent = `step ${M.tick}`;
  $('verdict').textContent = M.firstErr === null ? (M.tick ? `Exact so far: every cell agrees with the exact machine.` : '') : `First slip at step ${M.firstErr}. From there the volume runs its own (wrong) tape.`;
  $('verdict').style.color = M.firstErr === null ? css('--ok') : ember;
}
function loop(ts) {
  if (playing) { acc += (ts - last) / 1000 * +$('speed').value; let k = 0; while (acc >= 1 && k < 6) { stepOnce(); acc -= 1; k++; } if (acc > 3) acc = 0; }
  last = ts; draw(); requestAnimationFrame(loop);
}
for (const [k, m] of Object.entries(MACHINES)) { const o = document.createElement('option'); o.value = k; o.textContent = m.label; $('machine').appendChild(o); }
$('machineRow').hidden = Object.keys(MACHINES).length < 2;
$('machine').onchange = start; $('bits').onchange = start; $('reset').onclick = start;
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; $('play').classList.toggle('on', playing); };
$('step').onclick = () => { stepOnce(); draw(); };
$('noise').oninput = () => { $('noiseV').textContent = noiseLevel().toFixed(2); };
addEventListener('resize', draw);
start(); requestAnimationFrame(t => { last = t; loop(t); });
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
