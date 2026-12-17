<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A fish, an octopus and a crab built from shelf parts of volumetric networks, swimming and walking in a drag-only pond. One new mini school: the fin cell.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* Sepia ink as the rest of the site (docs/style/STYLE.md), on a paper washed with pond water. Built by water/build_page.py: do not edit docs/water/index.html by hand. */
:root{color-scheme:light dark;--bg:light-dark(#e9e4d2,#11181a);--panel:light-dark(#f4f0e2,#182124);--water:light-dark(#dfe7de,#14242a);--ink:light-dark(#3a2415,#eedfc4);--dim:light-dark(#6d5a45,#b6a48a);--line:light-dark(#cfc4a8,#34433f);--ember:light-dark(#b9470f,#ff8a4c);--teal:light-dark(#1f6a6a,#7cc8c2);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:1.2em}
h3{font-size:20px;margin-top:1em}
p{margin:.5em 0}
a{color:inherit}
code{font:14.5px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;aspect-ratio:1/1;max-height:88vh;background:var(--water);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:crosshair}
.hud{position:absolute;left:10px;top:8px;font-size:14px;color:#6d4a2c;pointer-events:none;line-height:1.35}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
.lab{font-size:14px;color:var(--dim);min-width:72px}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:26px;line-height:1.15}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px;margin-top:8px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.parts{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin-top:10px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.card h3{margin:0 0 6px}
.card ul{margin:.3em 0;padding-left:1.2em}
.new{color:var(--ember);font-weight:700}
.bars{height:46px;width:100%;display:block}
@media(max-width:900px){.stage{grid-template-columns:minmax(0,1fr)}}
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
  <p class="lede">@@AG:fields:p@@</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <b>fish</b> is the bug's clock and body-wave chain with no legs,
  and a <b>fin cell</b> at every joint. That cell is the one new part, from a small school. The <b>octopus</b> is eight fish tails on one head.
  The <b>crab</b> is the bug's walking machine turned sideways, with two claws that the eye's arrow aims. Every brain below runs the trained
  volumes live, in your browser. Click the pond to drop food.</p></details>
  <div class="stage">
    <div class="fig" id="pond"><canvas id="cv" aria-label="The pond: creatures swimming and walking after food"></canvas><div class="hud" id="hud"></div></div>
    <div class="side">
      <div data-material="Swimming clocks">Follow a fish or an octopus through a turn.</div>
      <div class="row"><span class="lab">Creatures</span>
        <button data-who="all" class="on">@@AG:fields:button@@</button><button data-who="fish">@@AG:fields:button-2@@</button><button data-who="octo">@@AG:fields:button-3@@</button><button data-who="crab">@@AG:fields:button-4@@</button></div>
      <div class="row"><span class="lab">Muscles</span><select id="mus" aria-label="Muscle at each joint (fish and octopus)"></select></div>
      <div class="row"><span class="lab">Body wave</span><select id="wave" aria-label="Body-wave chain (fish and octopus)"><option value="avg">@@AG:fields:option@@</option><option value="field">@@AG:fields:option-2@@</option></select></div>
      <div class="row"><span class="lab">Eye seed</span><select id="mix" aria-label="Seed of the eye, steer and leg parts"><option value="1">@@AG:fields:option-3@@</option><option value="2">@@AG:fields:option-4@@</option><option value="3">@@AG:fields:option-5@@</option></select></div>
      <div class="row"><span class="lab">Speed</span><button data-sp="1" class="on">@@AG:fields:button-5@@</button><button data-sp="3">@@AG:fields:button-6@@</button><button data-sp="8">@@AG:fields:button-7@@</button><button id="pause">@@AG:fields:button-8@@</button><button id="restart">@@AG:fields:button-9@@</button></div>
      <div class="readout">
        <div class="big" id="score">–</div>
        <div class="note" id="scoreNote">food per minute since the start, per creature</div>
      </div>
      <div class="readout">
        <div class="note">Inside the fish, live: the clock's beat, the wave chain's value at each joint (top) and the steer each joint hears through the cord (bottom).</div>
        <canvas class="bars" id="bars" aria-label="Wave and steer along the fish"></canvas>
      </div>
      <p class="note">@@AG:fields:p-3@@</p>
    </div>
  </div>
</div>
</section>

<section class="band" style="padding-top:0">
<div class="wrap">
  <h2>@@AG:fields:h2@@</h2>
  <div class="parts">
    <div class="card"><h3>@@AG:fields:h3@@</h3><ul>
      <li>clock ring (<code>wave_invert</code>, 7 slices, beats every 16 ticks)</li>
      <li>body-wave chain (<code>wave_body_avg_s2</code>; the field part <code>wave_body_field_s1-3</code> is a switch: it holds the chain at ½× but the fish eats no more), one slice per joint: the beat runs tail-ward one tick per joint</li>
      <li>eye ring → bearing ring → steer part (vision thread, 3 seeds)</li>
      <li>cord (<code>relay_avg_s3</code>) carries the steer down the body</li>
      <li><span class="new">fin cell</span> at each of 8 joints: (wave, steer) → bend</li></ul></div>
    <div class="card"><h3>@@AG:fields:h3-2@@</h3><ul>
      <li>the fish's clock, wave chain, eye, steer and cord, once</li>
      <li>8 arms of 6 pieces; piece k reads the wave chain's slice 2k (two ticks of lag per piece)</li>
      <li>the same fin cell in every arm piece (48 copies)</li>
      <li>left arms hear (wave, steer) through a <b>mirror join</b> (the wave turned over, the steer kept), so the sides beat as mirror images and lean together to turn</li>
      <li>nothing new trained</li></ul></div>
    <div class="card"><h3>@@AG:fields:h3-3@@</h3><ul>
      <li>the bug's clock, wave, cord, a leg cell per leg with the angle part's twist (every part from the shelf)</li>
      <li>eye ring → bearing → steer, as the fish</li>
      <li>the bug's body physics; the walking line runs across the crab, so it walks sideways</li>
      <li>two claws: the bearing ring's arrow turns each claw (the <b>twist join</b>); it eats only what a claw tip reaches (0.6 m)</li>
      <li>nothing new trained</li></ul></div>
  </div>

  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-4@@ <b>averaged links and a new density every batch</b> (½× to 3× points), the rule of 12-08.</p>
  <ol>
    <li><b>Supervised:</b> copy the hand glue (bend = 0.4 wave − 0.12 steer, one tick late). 2,000 steps, 2 minutes.</li>
    <li><b>In the water:</b> evolution strategies on the fish (the shelf's clock, wave and cord fixed) following a heading that turns every 2 to 4 seconds. The reward is metres per second swum along the target heading.</li>
  </ol>
  <div class="scroll"><table id="finTable"><thead><tr><th>part</th><th>seed</th><th class="n">teacher error ½× / 1× / 2× / 3×</th><th class="n">course speed ½× / 1× / 2× / 3× (m/s)</th></tr></thead><tbody></tbody></table></div>
  <p class="note" id="finNote"></p>

  <h2>@@AG:fields:h2-3@@</h2>
  <div id="results"></div>

  <h2>@@AG:fields:h2-4@@</h2>
  <ul>
    <li>The water (drag per piece, no inertia) and the kinematic muscles (a joint takes the bend it is given at once).</li>
    <li>The joins: one tick per port, as every library board. The mirror join on the octopus's left arms and the twist join on the claws are port operations, not trained.</li>
    <li>The crab's drawing. Its dynamics are the bug's: the foot moves along the walking line by the leg's swing, as a crab's legs reach out and pull in,
      but the feet push from where the bug's feet are, so its turning is the bug's turning.</li>
    <li>The pond's edge pushes swimmers back in. The crab is not held in the pond in the Python runs; on this page it is.</li>
  </ul>
  <p class="note">@@AG:fields:p-5@@ <code>water/</code> (water.py, fish.py, octopus.py, crab.py, finschool.py; page built by water/build_page.py). The JavaScript is checked against Python tick by tick (<code>node water/web/water_test.js</code>).</p>
</div>
</section>
<script src="../style/pyro.js"></script>
<script>
// JavaScript port of walk/crawl.py (Crawler), walk/crawl_es.py (LegRule: leg / leg3) and walk/chain.py (Chain, SegRule).
// Same equations, same constants; checked step by step against the Python originals (see test.js).
(function (root) {
const C = { DT: 0.02, AMAX: 0.6, VA: 6.0, VH: 10.0, LEG: 1.0, BELLY: 30.0 };
const clip = (x, a, b) => Math.min(b, Math.max(a, x));

function solve3(A, b) {           // Gaussian elimination with partial pivoting, 3x3
  const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) {
    let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; }
  }
  const x = [0, 0, 0];
  for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; }
  return x;
}

class Crawler {
  constructor(n = 6, width = 0.6) {
    this.n = n; const P = n / 2, length = 0.8 * (P - 1);
    this.side = []; this.hip = []; this.alive = [];
    for (let i = 0; i < n; i++) {
      const s = i % 2 === 0 ? 1 : -1, pr = Math.floor(i / 2);
      const hx = P === 1 ? 0 : length / 2 - pr * length / (P - 1);
      this.side.push(s); this.hip.push([hx, s * width / 2]); this.alive.push(true);
    }
    this.reset();
  }
  reset(a0) { this.pos = [0, 0]; this.th = 0; this.a = a0 ? a0.slice() : new Array(this.n).fill(0); this.h = new Array(this.n).fill(0); this.t = 0; this.belly = false; return this.obs([0, 0, 0], false); }
  feet() { return this.hip.map((p, i) => [p[0] + C.LEG * Math.sin(this.a[i]), p[1] + this.side[i] * C.LEG * Math.cos(this.a[i])]); }
  grip() { return this.h.map((h, i) => this.alive[i] ? clip((0.5 - h) / 0.2, 0, 1) : 0); }
  obs(v, belly) { const g = this.grip(); return { leg: this.a.map((a, i) => [a / C.AMAX, this.h[i] * 2 - 1, g[i]]), body: [v[0], v[1], v[2], belly ? 1 : 0] }; }
  step(act) {
    const n = this.n, a2 = [], h2 = [], u = [];
    const p = this.feet(), w = this.grip();
    for (let i = 0; i < n; i++) {
      const sa = clip(act[i][0], -1, 1), sh = clip(act[i][1], -1, 1);
      a2.push(clip(this.a[i] + C.VA * sa * C.DT, -C.AMAX, C.AMAX)); h2.push(clip(this.h[i] + C.VH * sh * C.DT, 0, 1));
      const adot = (a2[i] - this.a[i]) / C.DT;
      u.push([C.LEG * adot * Math.cos(this.a[i]), -this.side[i] * C.LEG * adot * Math.sin(this.a[i])]);
    }
    const st = p.filter((_, i) => w[i] > 0.5); let belly = true;
    if (st.length >= 3) {
      const ang = st.map(q => Math.atan2(q[1], q[0])).sort((x, y) => x - y); let g = 0;
      for (let k = 0; k < ang.length; k++) g = Math.max(g, (k + 1 < ang.length ? ang[k + 1] : ang[0] + 2 * Math.PI) - ang[k]);
      belly = g >= Math.PI;
    }
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const J = [-p[i][1], p[i][0]], wi = w[i];
      A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
      b[0] -= wi * u[i][0]; b[1] -= wi * u[i][1]; b[2] -= wi * (J[0] * u[i][0] + J[1] * u[i][1]);
    }
    A[2][0] = A[0][2]; A[2][1] = A[1][2];
    for (let k = 0; k < 3; k++) A[k][k] += 1e-6 + (belly ? C.BELLY * (this.bscale ? this.n / 6 : 1) : 0);   // bscale: belly drag grows with leg count (laptop BELLYSCALE=1)
    const v = solve3(A, b), c = Math.cos(this.th), s = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (c * v[0] - s * v[1]), this.pos[1] + C.DT * (s * v[0] + c * v[1])];
    this.th += C.DT * v[2]; this.a = a2; this.h = h2; this.t++; this.belly = belly;
    return this.obs(v, belly);
  }
}

// Millipede: a crawler whose body is a chain of leg pairs with bendable joints (NEW, browser only, not trained).
// Legs run the learned leg rule. The joints follow a hand-written follow-the-leader rule: the head joint bends towards
// the command, and each bend travels backwards along the body as it walks. Contact physics as in Crawler (least squares
// over all gripping feet, including the feet's motion from bending), belly drag scaled with size (BELLY * n / 6).
class Milli extends Crawler {
  constructor(n = 40, width = 0.6) { super(n, width); this.w = width; this.P = n / 2; this.q = new Array(this.P - 1).fill(0); this.SP = 0.8; this.QMAX = 0.45; this.QV = 1.5; this.QTOT = +(globalThis.QTOT || 1e9); this.HEAD = +(globalThis.HEAD || 2); }
  reset(a0) { const o = super.reset(a0); if (this.q) this.q.fill(0); return o; }
  shape(q) {                       // pair centres and headings in the head frame
    const c = [[0, 0]], psi = [0];
    for (let k = 1; k < this.P; k++) { const p = psi[k - 1] + q[k - 1]; c.push([c[k - 1][0] - this.SP * Math.cos(psi[k - 1] + q[k - 1] / 2), c[k - 1][1] - this.SP * Math.sin(psi[k - 1] + q[k - 1] / 2)]); psi.push(p); }
    return [c, psi];
  }
  feetAt(q, a) {
    const [c, psi] = this.shape(q);
    return a.map((ai, i) => { const k = i >> 1, s = this.side[i], lx = C.LEG * Math.sin(ai), ly = s * (this.w / 2 + C.LEG * Math.cos(ai)), cs = Math.cos(psi[k]), sn = Math.sin(psi[k]);
      return [c[k][0] + cs * lx - sn * ly, c[k][1] + sn * lx + cs * ly]; });
  }
  feet() { return this.feetAt(this.q, this.a); }
  hips() { const [c, psi] = this.shape(this.q); return this.side.map((s, i) => { const k = i >> 1; return [c[k][0] - Math.sin(psi[k]) * s * this.w / 2, c[k][1] + Math.cos(psi[k]) * s * this.w / 2]; }); }
  step(act, steer = 0) {
    const n = this.n, a2 = [], h2 = [];
    for (let i = 0; i < n; i++) {
      a2.push(clip(this.a[i] + C.VA * clip(act[i][0], -1, 1) * C.DT, -C.AMAX, C.AMAX)); h2.push(clip(this.h[i] + C.VH * clip(act[i][1], -1, 1) * C.DT, 0, 1));
    }
    const vf = Math.max(0, this.vlast || 0), q2 = this.q.slice();
    let tq = -steer * this.QMAX; const tot = this.q.reduce((a, x) => a + x, 0);
    if (tq * tot > 0 && Math.abs(tot) > this.QTOT) tq = 0;       // anti-coil: no more bending once the body already curls by QTOT
    if (this.q.length) q2[0] = clip(this.q[0] + clip(tq * this.HEAD - this.q[0], -this.QV * C.DT, this.QV * C.DT), -this.QMAX * this.HEAD, this.QMAX * this.HEAD);   // the head joint can bend further than the body
    const r = Math.min(1, vf * C.DT / this.SP);
    for (let k = 1; k < this.q.length; k++) q2[k] = clip(this.q[k] + r * (this.q[k - 1] - this.q[k]), -this.QMAX, this.QMAX);
    const p = this.feet(), p2 = this.feetAt(q2, a2), w = this.grip();
    const [c] = this.shape(this.q); let cx = 0, cy = 0; c.forEach(z => { cx += z[0] / c.length; cy += z[1] / c.length; });
    const st = p.filter((_, i) => w[i] > 0.5); let belly = true;
    if (st.length >= 3) {
      const ang = st.map(z => Math.atan2(z[1] - cy, z[0] - cx)).sort((x, y) => x - y); let g = 0;
      for (let k = 0; k < ang.length; k++) g = Math.max(g, (k + 1 < ang.length ? ang[k + 1] : ang[0] + 2 * Math.PI) - ang[k]);
      belly = g >= Math.PI;
    }
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const u = [(p2[i][0] - p[i][0]) / C.DT, (p2[i][1] - p[i][1]) / C.DT], J = [-p[i][1], p[i][0]], wi = w[i];
      A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
      b[0] -= wi * u[0]; b[1] -= wi * u[1]; b[2] -= wi * (J[0] * u[0] + J[1] * u[1]);
    }
    A[2][0] = A[0][2]; A[2][1] = A[1][2];
    const B = belly ? C.BELLY * n / 6 : 0;          // belly drag acts at the body's middle
    A[0][0] += 1e-6 + B; A[1][1] += 1e-6 + B; A[0][2] += B * -cy; A[2][0] += B * -cy; A[1][2] += B * cx; A[2][1] += B * cx; A[2][2] += 1e-6 + B * (cx * cx + cy * cy + (this.IZ ?? this.P * this.SP * this.SP / 12));
    const v = solve3(A, b), cs = Math.cos(this.th), sn = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (cs * v[0] - sn * v[1]), this.pos[1] + C.DT * (sn * v[0] + cs * v[1])];
    this.th += C.DT * v[2]; this.a = a2; this.h = h2; this.q = q2; this.t++; this.belly = belly; this.vlast = v[0];
    return this.obs(v, belly);
  }
  localCmd(T) {                    // bearing of a world point T seen from each leg pair's own heading, per leg, as clip(b / 90 deg)
    const [c, psi] = this.shape(this.q), out = [];
    for (let i = 0; i < this.n; i++) { const k = i >> 1, w = this.world(c[k]); let b = Math.atan2(T[1] - w[1], T[0] - w[0]) - this.th - psi[k];
      b = ((b + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out.push(clip(b / (Math.PI / 2), -1, 1)); }
    return out;
  }
  world(pt) { const cs = Math.cos(this.th), sn = Math.sin(this.th); return [this.pos[0] + cs * pt[0] - sn * pt[1], this.pos[1] + sn * pt[0] + cs * pt[1]]; }
}


// Build-your-bug body (NEW, browser only, not trained): a chain of segments, each carrying 0-4 leg pairs. Legs are numbered pair
// by pair from head to tail, so the shared leg rule's neighbours (partner across, pair ahead, pair behind) still make sense
// whether the pairs sit on one segment (spider, insect thorax) or one or two per segment (centipede, millipede).
// When several pairs share a segment, their resting angles fan out (front legs reach forward, rear legs back), as on a spider.
// Joints exist only BETWEEN segments; with "bendy body" on they follow the leader as in Milli. Physics as in Milli.
const SEGROLE = { head: [0.55, 0.5], legs: [0.34, 0.62], plain: [0.75, 0.7] };   // [length, width] base sizes
function bugPlan(spec, gap = 1) {
  const segs = spec.map((m, k) => { const L = m > 0 ? SEGROLE.legs[0] + 0.32 * m * gap : (k === 0 ? SEGROLE.head[0] : SEGROLE.plain[0]);
    const Wd = m > 0 ? SEGROLE.legs[1] + 0.05 * m : (k === 0 ? SEGROLE.head[1] : SEGROLE.plain[1] + (k === spec.length - 1 && spec.length <= 3 ? 0.35 : 0)); return { m, L, W: Wd }; });
  const legSeg = [], legX = [], splay = [];
  segs.forEach((g, k) => { for (let j = 0; j < g.m; j++) { const x = g.m === 1 ? 0 : g.L * 0.32 * (1 - 2 * j / (g.m - 1)), sp = g.m === 1 ? 0 : 0.45 * Math.min(1, (g.m - 1) / 3) * 2 * (0.5 - j / (g.m - 1));
    for (let s = 0; s < 2; s++) { legSeg.push(k); legX.push(x); splay.push(sp); } } });
  return { segs, legSeg, legX, splay };
}
class Bug extends Milli {
  constructor(spec, width = 0.6, opts = {}) {
    const plan = bugPlan(spec, opts.gap || 1), n = plan.legSeg.length; super(Math.max(2, n), width);
    this.spec = spec.slice(); Object.assign(this, plan); this.P = plan.segs.length; this.q = new Array(this.P - 1).fill(0);
    const P = n / 2; this.lens = Array.from({ length: n }, (_, i) => { const j = i >> 1, f = P > 1 ? j / (P - 1) : 0.5, sd = i % 2;
      return { even: 1, spider: [1.35, 1.05, 0.85, 1.2][Math.min(3, Math.round(f * 3))], front: 1.35 - 0.6 * f, back: 0.75 + 0.6 * f, long: 1.3, short: 0.7, lopsided: sd ? 1.3 : 0.7 }[opts.len || 'even']; });
    const tot = plan.segs.reduce((a, g) => a + g.L, 0); this.SP = tot / this.P; this.len = tot; this.IZ = tot * tot / 12;
  }
  shape(q) {                       // segment centres and headings in the head frame
    const g = this.segs, c = [[0, 0]], psi = [0];
    for (let k = 1; k < g.length; k++) { const p = psi[k - 1] + q[k - 1], a = g[k - 1].L / 2, b = g[k].L / 2;
      c.push([c[k - 1][0] - a * Math.cos(psi[k - 1]) - b * Math.cos(p), c[k - 1][1] - a * Math.sin(psi[k - 1]) - b * Math.sin(p)]); psi.push(p); }
    return [c, psi];
  }
  feetAt(q, a) {
    const [c, psi] = this.shape(q);
    return a.map((ai, i) => { const k = this.legSeg[i], s = this.side[i], sp = this.splay[i], LL = C.LEG * this.lens[i], lx = this.legX[i] + LL * Math.sin(ai + sp), ly = s * (this.segs[k].W / 2 + LL * Math.cos(ai + sp)), cs = Math.cos(psi[k]), sn = Math.sin(psi[k]);
      return [c[k][0] + cs * lx - sn * ly, c[k][1] + sn * lx + cs * ly]; });
  }
  hips() { const [c, psi] = this.shape(this.q); return this.side.map((s, i) => { const k = this.legSeg[i], lx = this.legX[i], ly = s * this.segs[k].W / 2, cs = Math.cos(psi[k]), sn = Math.sin(psi[k]); return [c[k][0] + cs * lx - sn * ly, c[k][1] + sn * lx + cs * ly]; }); }
}

// Steering brain trained on a dot body (laptop, walk/brain.py): 2 target eyes + 3 antennae -> 6 tanh -> 1 turn command.
const BR = { EYES: [Math.PI / 4, -Math.PI / 4], ANT: [25, 0, -25].map(d => d * Math.PI / 180), ANTL: 6.0, RB: 1.0 };
function brainSenses(pos, th, T, obs, ant = true) {
  const b = Math.atan2(T[1] - pos[1], T[0] - pos[0]) - th, x = [(1 + Math.cos(b - BR.EYES[0])) / 2, (1 + Math.cos(b - BR.EYES[1])) / 2, 0, 0, 0];
  if (ant) for (let k = 0; k < 3; k++) {
    const ux = Math.cos(th + BR.ANT[k]), uy = Math.sin(th + BR.ANT[k]); let best = Infinity;
    for (const o of obs) { const wx = o[0] - pos[0], wy = o[1] - pos[1], rr = o[2] + 0.8 * BR.RB, pr = wx * ux + wy * uy, disc = rr * rr - (wx * wx + wy * wy) + pr * pr;
      if (disc >= 0) { const sq = Math.sqrt(disc); if (pr + sq > 0) best = Math.min(best, Math.max(pr - sq, 0)); } }
    x[2 + k] = clip(1 - best / BR.ANTL, 0, 1);
  }
  return x;
}
class Brain {
  constructor(theta, H = 6) { this.th = theta; this.H = H; }
  act(x) { const H = this.H, t = this.th; let s = t[t.length - 1];
    for (let i = 0; i < H; i++) { let z = t[H * 5 + i]; for (let j = 0; j < 5; j++) z += t[i * 5 + j] * x[j]; s += t[H * 6 + i] * Math.tanh(z); }
    return Math.tanh(s); }
}
function pushOut(pos, obs) {
  if (!obs.length) return [pos, false];
  let j = -1, bd = Infinity; for (let i = 0; i < obs.length; i++) { const d = Math.hypot(pos[0] - obs[i][0], pos[1] - obs[i][1]) - obs[i][2]; if (d < bd) { bd = d; j = i; } }
  const o = obs[j], vx = pos[0] - o[0], vy = pos[1] - o[1], d = Math.hypot(vx, vy);
  if (d < o[2] + BR.RB) return [[o[0] + vx / Math.max(d, 1e-9) * (o[2] + BR.RB), o[1] + vy / Math.max(d, 1e-9) * (o[2] + BR.RB)], true];
  return [pos, false];
}


// Mini-skill brains (laptop, walk/skills.py): 22 senses -> 6 tanh -> turn command (and a claw command, unused here).
// Senses: target eyes 2 + nearness, danger eyes 2 + nearness, 5 antennae (70/25/0/-25/-70 deg, 6 m), smell 2, touch 3, ears 2, warmth 2, gravity 2.
const SKA = [70, 25, 0, -25, -70].map(d => d * Math.PI / 180);
function skillSenses(pos, th, T, X, obs, touch) {
  const x = new Array(22).fill(0), look = (P, o) => { const b = Math.atan2(P[1] - pos[1], P[0] - pos[0]) - th; x[o] = (1 + Math.cos(b - BR.EYES[0])) / 2; x[o + 1] = (1 + Math.cos(b - BR.EYES[1])) / 2; x[o + 2] = clip(1 - Math.hypot(P[0] - pos[0], P[1] - pos[1]) / 20, 0, 1); };
  if (T) look(T, 0); if (X) look(X, 3);
  for (let k = 0; k < 5; k++) { const ux = Math.cos(th + SKA[k]), uy = Math.sin(th + SKA[k]); let best = Infinity;
    for (const o of obs) { const wx = o[0] - pos[0], wy = o[1] - pos[1], rr = o[2] + 0.8 * BR.RB, pr = wx * ux + wy * uy, disc = rr * rr - (wx * wx + wy * wy) + pr * pr;
      if (disc >= 0) { const sq = Math.sqrt(disc); if (pr + sq > 0) best = Math.min(best, Math.max(pr - sq, 0)); } }
    x[6 + k] = clip(1 - best / 6, 0, 1); }
  if (touch) { x[13] = touch[0]; x[14] = touch[1]; x[15] = touch[2]; }
  return x;
}
function skillAct(t, x) { const H = 6, NI = 22, i = H * NI, h = []; for (let j = 0; j < H; j++) { let s = t[i + j]; for (let k = 0; k < NI; k++) s += t[j * NI + k] * x[k]; h.push(Math.tanh(s)); }
  let o = t[i + 3 * H]; for (let j = 0; j < H; j++) o += t[i + H + j] * h[j]; return Math.tanh(o); }

// Reversing / spinning leg rule (laptop crawl_reverse.py, KIND=legr3, 56 numbers): every leg runs the 28-number steering rule
// shifted by (1 - drive) / 2 times a learned 28-number delta, with a drive per SIDE: (1, 1) walk, (-1, -1) walk backwards,
// (-1, 1) left legs reverse while right legs walk = a turn on the spot to the left.
class LegRev3 {
  constructor(theta) { this.th = theta; this.kind = 'legr3'; }
  reset(env, phi0) {
    const n = env.n; this.side = env.side; this.nb = []; this.ok = [];
    for (let i = 0; i < n; i++) { const nb = [i ^ 1, i - 2, i + 2], okr = [], nbr = []; for (let k = 0; k < 3; k++) { const inr = nb[k] >= 0 && nb[k] < n, j = inr ? nb[k] : 0; nbr.push(j); okr.push(inr && env.alive[j]); } this.nb.push(nbr); this.ok.push(okr); }
    this.phi = phi0 ? phi0.slice() : Array.from({ length: n }, () => (Math.random() * 2 - 1) * Math.PI);
  }
  act(o, cmd = 0, drive = [1, 1]) {
    const n = o.leg.length, out = [], old = this.phi.slice(), th = this.th;
    for (let i = 0; i < n; i++) {
      const d = this.side[i] > 0 ? drive[0] : drive[1], e = (1 - d) / 2, t = k => th[k] + e * th[28 + k];
      const c = cmd * this.side[i], L = o.leg[i], f = [L[0], L[1], L[2], o.body[3], c]; let fp = 0; for (let k = 0; k < 5; k++) fp += f[k] * t(1 + k);
      let coup = 0; for (let k = 0; k < 3; k++) if (this.ok[i][k]) coup += t(6 + k) * Math.sin(old[this.nb[i][k]] - old[i] - t(9 + k));
      this.phi[i] = old[i] + (2 * Math.PI * 1.5 * Math.exp(t(0)) * (1 + Math.tanh(fp)) + 2 * Math.PI * coup) * C.DT;
      const x = [Math.cos(this.phi[i]), Math.sin(this.phi[i]), L[0], L[1], L[2], c, 1];
      out.push([0, 1].map(j => { const b = 12 + 7 * j; let r = 0; for (let k = 2; k < 7; k++) r += t(b + k) * x[k]; return Math.tanh((t(b) * x[0] + t(b + 1) * x[1]) * (1 + c * t(26 + j)) + r); }));
    }
    return out;
  }
}
class LegRule {                                  // kinds 'leg' (26 numbers), 'leg3' (32), 'legg' (28, steering), 'legf' (38, steering + threat)
  constructor(theta, kind, opt = {}) { this.th = theta; this.kind = kind; this.gAt = opt.gAt ?? (kind === 'legg' || kind === 'legf' ? 26 : null); this.qAt = opt.qAt ?? (kind === 'legf' ? 28 : null); }
  reset(env, phi0) {
    const th = this.th, n = env.n; this.side = env.side;
    this.w0 = 2 * Math.PI * 1.5 * Math.exp(th[0]); this.Fp = th.slice(1, 6);
    this.W = [th.slice(12, 19), th.slice(19, 26)];
    this.nb = []; this.ok = []; this.cw = []; this.cpsi = [];
    for (let i = 0; i < n; i++) {
      const nb = [i ^ 1, i - 2, i + 2], okr = [], nbr = [];
      for (let k = 0; k < 3; k++) { const inr = nb[k] >= 0 && nb[k] < n, j = inr ? nb[k] : 0; nbr.push(j); okr.push(inr && env.alive[j]); }
      this.nb.push(nbr); this.ok.push(okr);
    }
    const mid = this.ok.map(r => r.filter(Boolean).length === 3);
    for (let i = 0; i < n; i++) {
      const cwr = [], cpr = [];
      for (let k = 0; k < 3; k++) {
        const m = this.kind === 'leg3' && (mid[i] || mid[this.nb[i][k]]) ? 1 : 0;
        cwr.push(th[6 + k] + (this.kind === 'leg3' ? th[26 + k] * m : 0)); cpr.push(th[9 + k] + (this.kind === 'leg3' ? th[29 + k] * m : 0));
      }
      this.cw.push(cwr); this.cpsi.push(cpr);
    }
    this.G = this.gAt != null ? [th[this.gAt], th[this.gAt + 1]] : [0, 0];                // the command scales the swing/lift oscillation (legg)
    this.Q = this.qAt != null ? [th.slice(this.qAt, this.qAt + 5), th.slice(this.qAt + 5, this.qAt + 10)] : null;   // per threat number [phase rate, 2 joint outputs, 2 oscillation sizes] (legf)
    this.phi = phi0 ? phi0.slice() : Array.from({ length: n }, () => (Math.random() * 2 - 1) * Math.PI);
  }
  act(o, cmd = 0, threat = null) {
    const n = o.leg.length, out = [], old = this.phi.slice(), Q = this.Q;
    for (let i = 0; i < n; i++) {
      const c = (Array.isArray(cmd) ? cmd[i] : cmd) * this.side[i], L = o.leg[i], t = Q && threat ? [threat[0] * this.side[i], threat[1]] : [0, 0];
      const f = [L[0], L[1], L[2], o.body[3], c]; let fp = 0; for (let k = 0; k < 5; k++) fp += f[k] * this.Fp[k];
      if (Q) fp += t[0] * Q[0][0] + t[1] * Q[1][0];
      let coup = 0; for (let k = 0; k < 3; k++) if (this.ok[i][k]) coup += this.cw[i][k] * Math.sin(old[this.nb[i][k]] - old[i] - this.cpsi[i][k]);
      this.phi[i] = old[i] + (this.w0 * (1 + Math.tanh(fp)) + 2 * Math.PI * coup) * C.DT;
      const x = [Math.cos(this.phi[i]), Math.sin(this.phi[i]), L[0], L[1], L[2], c, 1];
      out.push(this.W.map((r, j) => Math.tanh((r[0] * x[0] + r[1] * x[1]) * (1 + c * this.G[j] + (Q ? t[0] * Q[0][3 + j] + t[1] * Q[1][3 + j] : 0)) + r.slice(2).reduce((s, wk, k) => s + wk * x[k + 2], 0) + (Q ? t[0] * Q[0][1 + j] + t[1] * Q[1][1 + j] : 0))));
    }
    return out;
  }
}

const K = { L0: 0.5, BMAX: 0.9, SMAX: 0.4, VB: 5.0, VS: 3.0 };
const BODIES = { snake: { bend: 1, stretch: 0, ct: 1, cn: 10, anchor: 0 }, worm: { bend: 0, stretch: 1, ct: 1, cn: 3, anchor: 6 }, eel: { bend: 1, stretch: 1, ct: 1, cn: 10, anchor: 6 } };

class Chain {
  constructor(n = 12, body = 'snake') { this.n = n; this.body = body; Object.assign(this, BODIES[body]); this.reset(); }
  reset(b0) { this.pos = [0, 0]; this.th = 0; this.t = 0; this.b = b0 ? b0.slice() : new Array(this.n).fill(0); this.b[0] = 0; this.s = new Array(this.n).fill(0); this.x0 = this.centre(); return this.obs(); }
  shape(b = this.b, s = this.s) {
    const n = this.n, nodes = [[0, 0]], al = []; let a = 0, x = 0, y = 0;
    for (let i = 0; i < n; i++) { a += b[i]; al.push(a); const l = K.L0 * (1 + s[i]); x -= l * Math.cos(a); y -= l * Math.sin(a); nodes.push([x, y]); }
    const mids = []; for (let i = 0; i < n; i++) mids.push([(nodes[i][0] + nodes[i + 1][0]) / 2, (nodes[i][1] + nodes[i + 1][1]) / 2]);
    return [nodes, mids, al];
  }
  world() { const c = Math.cos(this.th), s = Math.sin(this.th); return this.shape()[0].map(p => [this.pos[0] + c * p[0] - s * p[1], this.pos[1] + s * p[0] + c * p[1]]); }
  centre() { const w = this.world(); return [w.reduce((a, p) => a + p[0], 0) / w.length, w.reduce((a, p) => a + p[1], 0) / w.length]; }
  obs() { const n = this.n; return this.b.map((bi, i) => [bi / K.BMAX, (i + 1 < n ? this.b[i + 1] : 0) / K.BMAX, this.s[i] / K.SMAX]); }
  step(act) {
    const n = this.n, b2 = [], s2 = [];
    for (let i = 0; i < n; i++) {
      b2.push(clip(this.b[i] + K.VB * (this.taper ? 1 - this.taper * i / Math.max(1, n - 1) : 1) * clip(act[i][0], -1, 1) * C.DT, -K.BMAX, K.BMAX) * (this.bendMask ? this.bendMask[i] : this.bend));   // bendMask (browser only): e.g. a worm that can swing its head
      s2.push(clip(this.s[i] + K.VS * clip(act[i][1], -1, 1) * C.DT, -K.SMAX, K.SMAX) * this.stretch);
    }
    b2[0] = 0;
    const [, m0, al] = this.shape(), [, m1] = this.shape(b2, s2);
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], r = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const u = [(m1[i][0] - m0[i][0]) / C.DT, (m1[i][1] - m0[i][1]) / C.DT];
      const k = K.L0 * (1 + this.s[i]) * Math.pow(1 / (1 + this.s[i]), this.anchor);
      const t = [Math.cos(al[i]), Math.sin(al[i])], q = [-t[1], t[0]];
      const KK = [[k * (this.ct * t[0] * t[0] + this.cn * q[0] * q[0]), k * (this.ct * t[0] * t[1] + this.cn * q[0] * q[1])],
                  [k * (this.ct * t[1] * t[0] + this.cn * q[1] * q[0]), k * (this.ct * t[1] * t[1] + this.cn * q[1] * q[1])]];
      const B = [[1, 0, -m0[i][1]], [0, 1, m0[i][0]]];
      const KB = [0, 1].map(a => [0, 1, 2].map(c => KK[a][0] * B[0][c] + KK[a][1] * B[1][c]));
      const Ku = [KK[0][0] * u[0] + KK[0][1] * u[1], KK[1][0] * u[0] + KK[1][1] * u[1]];
      for (let a = 0; a < 3; a++) { for (let c = 0; c < 3; c++) A[a][c] += B[0][a] * KB[0][c] + B[1][a] * KB[1][c]; r[a] -= B[0][a] * Ku[0] + B[1][a] * Ku[1]; }
    }
    for (let a = 0; a < 3; a++) A[a][a] += 1e-9;
    const v = solve3(A, r), c = Math.cos(this.th), s = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (c * v[0] - s * v[1]), this.pos[1] + C.DT * (s * v[0] + c * v[1])];
    this.th += C.DT * v[2]; this.b = b2; this.s = s2; this.t++;
    return this.obs();
  }
}

class SegRule {                                  // 20 numbers; optional 6 more (browser only, start at 0): command and threat inputs
  constructor(theta) { this.th = theta; this.E = theta.length >= 26 ? theta.slice(20, 26) : null; }
  reset(env, phi0) {
    const th = this.th, n = env.n; this.w0 = 2 * Math.PI * Math.exp(th[0]); this.Fp = th.slice(1, 4); this.cw = th.slice(4, 6); this.cpsi = th.slice(6, 8);
    this.W = [th.slice(8, 14), th.slice(14, 20)];
    this.phi = phi0 ? phi0.slice() : Array.from({ length: n }, () => (Math.random() * 2 - 1) * Math.PI);
  }
  act(o, cmd = 0, threat = null) {
    const n = o.length, old = this.phi.slice(), out = [], E = this.E, t = threat || [0, 0];
    for (let i = 0; i < n; i++) {
      let coup = 0; const nb = [i - 1, i + 1];
      for (let k = 0; k < 2; k++) if (nb[k] >= 0 && nb[k] < n) coup += this.cw[k] * Math.sin(old[nb[k]] - old[i] - this.cpsi[k]);
      let fp = o[i][0] * this.Fp[0] + o[i][1] * this.Fp[1] + o[i][2] * this.Fp[2];
      if (E) fp += E[2] * cmd + E[5] * t[1];
      this.phi[i] = old[i] + (this.w0 * (1 + Math.tanh(fp)) + 2 * Math.PI * coup) * C.DT;
      const x = [Math.cos(this.phi[i]), Math.sin(this.phi[i]), o[i][0], o[i][1], o[i][2], 1];
      const extra = E ? [E[0] * cmd + E[1] * cmd * i / Math.max(1, n - 1) + E[3] * t[0] + E[4] * t[1], 0] : [0, 0];
      out.push(this.W.map((r, j) => Math.tanh((j === 0 && this.bendExtOnly ? 0 : r.reduce((s, wk, k) => s + wk * x[k], 0)) + extra[j])));
    }
    return out;
  }
}

root.Sim = { C, K, Crawler, Milli, Bug, LegRev3, bugPlan, skillSenses, skillAct, LegRule, Chain, SegRule, Brain, brainSenses, pushOut };
if (typeof module !== 'undefined') module.exports = root.Sim;
})(typeof window !== 'undefined' ? window : globalThis);

// The volume bug in the browser: a JavaScript port of bug/vol.py (Ribbon), bug/bug.py (Clock, Brain), bug/seek.py (eyes) and the
// body of walk/milli.py (Millipede, without a world). The parts are the frozen trained numbers exported by bug/export_js.py
// (vbug_parts.json); the link weights are rebuilt from them here exactly as vol.weights does, so any number of segments works
// with the same parts (no retraining). Checked against Python by vbug_test.js (bug/results/js_ref_*.json).
// Needs Sim (sim.js) loaded first only for VMilli, which borrows the Bug drawing geometry; VBUG.Ribbon and VBUG.Brain stand alone.
(function (root) {
let P = null, KC = null;                   // parts and constants, set by load()
const clip = (x, a, b) => Math.min(b, Math.max(a, x));

// ---------- the volume: rows of slices, 16 points per slice, links from distance bands with the listener's curves ----------
function pairs(S, loop, K) {               // vol.pairs: every point hears every other point within two slices (once per pair)
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
class Ribbon {
  // parts: list of part objects (r, th, z, B, G, A, bias, gin [K][C] or [K], ro [K][O] or [K], c); owner: part index per slice
  constructor(parts, owner, loop = false) {
    const K = KC.K, S = owner.length, N = S * K; this.S = S; this.N = N; this.K = K;
    const g2 = (m, i) => Array.isArray(m[i]) ? m[i] : [m[i]];
    this.C = Math.max(...parts.map(p => g2(p.gin, 0).length)); this.O = Math.max(...parts.map(p => g2(p.ro, 0).length));
    const ow = n => parts[owner[Math.floor(n / K)]], pt = n => n % K;
    this.gin = new Float64Array(N * this.C); this.ro = new Float64Array(N * this.O); this.bias = new Float64Array(N); this.A = new Float64Array(N);
    for (let n = 0; n < N; n++) { const p = ow(n), k = pt(n), gi = g2(p.gin, k), r = g2(p.ro, k);
      for (let c = 0; c < gi.length; c++) this.gin[n * this.C + c] = gi[c]; for (let o = 0; o < r.length; o++) this.ro[n * this.O + o] = r[o];
      this.bias[n] = p.bias[k]; this.A[n] = p.A; }
    this.c = owner.map(o => { const c = Array.isArray(parts[o].c) ? parts[o].c : [parts[o].c]; return Array.from({ length: this.O }, (_, i) => c[i] || 0); });
    // vol.weights: listener I, speaker J; distance bands, the listener's curves B (any direction) and G (times the axis direction)
    const s = n => Math.floor(n / K) + ow(n).z[pt(n)], R = n => ow(n).r[pt(n)], T = n => ow(n).th[pt(n)];
    const I = [], J = [], Wv = [];
    for (const [i, j] of pairs(S, loop, K)) {
      let dz = s(j) - s(i); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = R(j) * Math.cos(T(j)) - R(i) * Math.cos(T(i)), dy = R(j) * Math.sin(T(j)) - R(i) * Math.sin(T(i));
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), win = Math.max(0, 1 - (d / KC.REACH) ** 2) ** 2, p = ow(i);
      let w = 0; for (let c = 0; c < 4; c++) { const bd = win * Math.exp(-(((d - KC.CENTRES[c]) / KC.BW) ** 2)); w += bd * p.B[c] + bd * p.G[c] * dz / d; }
      I.push(i); J.push(j); Wv.push(w); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv);
    this.tmp = new Float64Array(N);
  }
  state() { return new Float64Array(this.N); }
  // one tick: h (state, changed in place), x [S][C] inputs per slice -> read-outs [S][O]
  step(h, x) {
    const N = this.N, K = this.K, C = this.C, a = KC.ALPHA, u = this.tmp;
    for (let n = 0; n < N; n++) { const xs = x[Math.floor(n / K)]; let dr = this.bias[n]; for (let c = 0; c < C; c++) dr += (xs[c] || 0) * this.gin[n * C + c]; u[n] = this.A[n] * h[n] + dr; }
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    const out = [];
    for (let s = 0; s < this.S; s++) { const o = this.c[s].slice(); for (let k = 0; k < K; k++) { const n = s * K + k; for (let q = 0; q < this.O; q++) o[q] += h[n] * this.ro[n * this.O + q]; } out.push(o); }
    return out;
  }
}
function reflect(p) { const q = Object.assign({}, p); q.gin = p.gin.map(g => g.map((v, c) => c < 2 ? -v : v)); return q; }   // leg.reflect: the right legs' part

// ---------- the bug's wiring (bug.py) ----------
class Clock {                              // the wave part closed into a ring of n slices, kicked once at birth with a half sine
  constructor(p, n) { this.R = new Ribbon([p], new Array(n).fill(0), true); this.h = this.R.state(); this.n = n; this.t = 0; }
  kick(t) { return t < this.n ? Math.sin(Math.PI * t / this.n) : 0; }
  step() { const x = Array.from({ length: this.n }, () => [0, 1]); x[0][0] = this.kick(this.t); this.t++; return this.R.step(this.h, x)[0][0]; }
}
class Brain {
  // bug: a string of four seeds (wave + clock, cord, leg, seek), e.g. '2222'; ns: segments
  constructor(bug = '2222', ns = 4) {
    const [w, c, l, s] = bug.split(''); this.bug = bug; this.kind = 'vbug';
    this.parts = { wave: P.wave[w], cord: P.cord[c], leg: P.leg[l], seek: P.seek[s] };
    this.clock = new Clock(this.parts.wave, KC.RING); this.seekR = new Ribbon([this.parts.seek], new Array(KC.SEEK_NSLICE).fill(0)); this.hs = this.seekR.state();
    this.legL = new Ribbon([this.parts.leg], new Array(KC.LEG_NSLICE).fill(0)); this.legR = new Ribbon([reflect(this.parts.leg)], new Array(KC.LEG_NSLICE).fill(0));
    this.c_out = 0; this.s_out = 0; this.t = 0; this.resize(ns);
  }
  reset() {}                               // the toy calls this after a leg is pulled off: the parts keep their state
  // a new body length: the wave chain and the cord are rebuilt for it (same parts, new layout); the clock keeps running, and the legs
  // of segments that stay keep their state. Nothing is retrained.
  resize(ns) {
    const split = Math.max(1, ns >> 1); this.ns = ns;
    this.owner = new Array(split).fill(1).concat(new Array(KC.PW).fill(0), new Array(ns - split).fill(1));
    this.seg = []; for (let i = 0; i < split; i++) this.seg.push(i); for (let i = split + KC.PW; i < this.owner.length; i++) this.seg.push(i);
    this.wave = new Ribbon([P.port, this.parts.wave], this.owner); this.hw = this.wave.state();
    this.cord = new Ribbon([this.parts.cord], new Array(ns).fill(0)); this.hc = this.cord.state();
    const old = this.hl || []; this.hl = Array.from({ length: 2 * ns }, (_, i) => old[i] || this.legL.state());
    this.y = new Array(ns).fill(0); this.sseg = new Array(ns).fill(0);
  }
  // eyes [L, R]; a, h: leg angles and lifts (2 ns, left legs even) -> leg commands [2 ns][swing, lift]
  step(eye, a, h) {
    this.t++;
    const s0 = this.seekR.step(this.hs, Array.from({ length: KC.SEEK_NSLICE }, () => [eye[0], eye[1]]))[KC.SEEK_NSLICE - 1][0];
    const xc = Array.from({ length: this.ns }, () => [0, 1]); xc[0][0] = this.s_out; const sseg = this.cord.step(this.hc, xc).map(o => o[0]); this.s_out = s0;
    const c = this.clock.step();
    const xw = Array.from({ length: this.owner.length }, () => [0, 1]); xw[0][0] = this.c_out; const yall = this.wave.step(this.hw, xw); this.c_out = c;
    const y = this.seg.map(i => yall[i][0]); this.y = y; this.sseg = sseg; this.s0 = s0; this.clockV = c;
    const act = [];
    for (let i = 0; i < 2 * this.ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / KC.AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL;
      act.push(R.step(this.hl[i], [x, x])[KC.LEG_NSLICE - 1].slice(0, 2)); }
    return act;
  }
}
function eyes(head, th, food) {            // seek.eyes: brightness of the left and right eye (45 degrees out, 15 m)
  return KC.EYES.map(e => { let m = 0; for (const f of food) { const dx = f[0] - head[0], dy = f[1] - head[1], d = Math.hypot(dx, dy), ang = Math.atan2(dy, dx) - th;
    m = Math.max(m, Math.max(0, 1 - d / KC.SEE) * Math.max(0, Math.cos(ang - e))); } return m; });
}

// ---------- the body (walk/milli.py Millipede, no world): one leg pair per segment, rigid unless bent ----------
const MC = { DT: 0.02, AMAX: 0.6, VA: 6.0, VH: 10.0, LEG: 1.0, SEG: 0.8, WIDTH: 0.6, BMAX: 0.5, VB: 3.0, BELLY_SEG: 10.0 };
function solve3(A, b) { const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) { let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; } }
  const x = [0, 0, 0]; for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; } return x; }
function se2(pos, th, v, dt) { const w = v[2] * dt; let s, c1; if (Math.abs(w) < 1e-9) { s = 1; c1 = 0; } else { s = Math.sin(w) / w; c1 = (1 - Math.cos(w)) / w; }
  const dx = dt * (s * v[0] - c1 * v[1]), dy = dt * (c1 * v[0] + s * v[1]), cs = Math.cos(th), sn = Math.sin(th); return [[pos[0] + cs * dx - sn * dy, pos[1] + sn * dx + cs * dy], th + w]; }
function makeVMilli(Base) {
  return class VMilli extends Base {
    constructor(ns) {
      super(new Array(ns).fill(1)); this.ns = ns;
      // the Python body's geometry: segments 0.8 long, 0.6 wide, legs 1 m from the hips at the side, no fan-out
      this.segs = Array.from({ length: ns }, () => ({ m: 1, L: MC.SEG, W: MC.WIDTH })); this.legSeg = []; this.legX = []; this.splay = []; this.lens = [];
      for (let i = 0; i < 2 * ns; i++) { this.legSeg.push(i >> 1); this.legX.push(0); this.splay.push(0); this.lens.push(1); }
      this.P = ns; this.q = new Array(ns - 1).fill(0); this.SP = MC.SEG; this.len = ns * MC.SEG; this.IZ = this.len * this.len / 12; this.vol = true;
    }
    support(w) {                           // a segment is held up if a left and a right foot grip on it or its two neighbours
      const ns = this.ns, L = new Array(ns).fill(false), R = new Array(ns).fill(false);
      for (let i = 0; i < 2 * ns; i++) if (w[i] > 0.5) (i % 2 ? R : L)[i >> 1] = true;
      const win = x => x.map((v, k) => v || (k > 0 && x[k - 1]) || (k < ns - 1 && x[k + 1]));
      const l = win(L), r = win(R); return l.map((v, k) => v && r[k]);
    }
    step(act, bact) {                      // milli.Millipede.step with no world; bact: bend velocities in [-1, 1] (null: stiff body)
      const n = this.n, a2 = [], h2 = [], b2 = this.q.map((q, k) => bact ? clip(q + MC.VB * clip(bact[k], -1, 1) * MC.DT, -MC.BMAX, MC.BMAX) : q);
      for (let i = 0; i < n; i++) { a2.push(clip(this.a[i] + MC.VA * clip(act[i][0], -1, 1) * MC.DT, -MC.AMAX, MC.AMAX)); h2.push(clip(this.h[i] + MC.VH * clip(act[i][1], -1, 1) * MC.DT, 0, 1)); }
      const f0 = this.feetAt(this.q, this.a), f1 = this.feetAt(b2, a2), w = this.grip();
      const am = this.a.map((v, i) => (v + a2[i]) / 2), bm = this.q.map((v, k) => (v + b2[k]) / 2), p = this.feetAt(bm, am), [c] = this.shape(bm), [c0] = this.shape(this.q), [c1] = this.shape(b2);
      const held = this.support(w), Pp = [], U = [], Wt = [];
      for (let i = 0; i < n; i++) { Pp.push(p[i]); U.push([(f1[i][0] - f0[i][0]) / MC.DT, (f1[i][1] - f0[i][1]) / MC.DT]); Wt.push(w[i]); }
      for (let k = 0; k < this.ns; k++) { Pp.push(c[k]); U.push([(c1[k][0] - c0[k][0]) / MC.DT, (c1[k][1] - c0[k][1]) / MC.DT]); Wt.push(held[k] ? 0 : MC.BELLY_SEG * this.segs[k].L * this.segs[k].W / (MC.SEG * MC.WIDTH)); }
      const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
      for (let i = 0; i < Pp.length; i++) { const J = [-Pp[i][1], Pp[i][0]], wi = Wt[i];
        A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
        b[0] -= wi * U[i][0]; b[1] -= wi * U[i][1]; b[2] -= wi * (J[0] * U[i][0] + J[1] * U[i][1]); }
      A[2][0] = A[0][2]; A[2][1] = A[1][2]; for (let k = 0; k < 3; k++) A[k][k] += 1e-6;
      const v = solve3(A, b); [this.pos, this.th] = se2(this.pos, this.th, v, MC.DT);
      this.a = a2; this.h = h2; this.q = b2; this.t++; const nb = held.filter(x => !x).length; this.belly = nb > this.ns / 2; this.bellyShare = nb / this.ns; this.vlast = v[0];
      return this.obs(v, this.belly);
    }
    head() { return this.world([MC.SEG / 2, 0]); }
    lead(rev) {                            // the leading end and the way it faces (library/bendsteer.py lead_pose): the head, or walking backwards the tail end facing back
      if (!rev) return [this.head(), this.th]; const [c, psi] = this.shape(this.q), k = c.length - 1;
      return [this.world([c[k][0] - MC.SEG / 2 * Math.cos(psi[k]), c[k][1] - MC.SEG / 2 * Math.sin(psi[k])]), this.th + psi[k] + Math.PI]; }
  };
}
let VMilli = null;
function load(parts) { P = parts; KC = parts.consts; if (root.Sim && root.Sim.Bug) VMilli = makeVMilli(root.Sim.Bug); root.VBUG.VMilli = VMilli; }
root.VBUG = { load, Ribbon, Brain, Clock, eyes, reflect, MC, get parts() { return P; }, VMilli: null };
if (typeof module !== 'undefined') module.exports = root.VBUG;
})(typeof window !== 'undefined' ? window : globalThis);

VBUG.load({"consts":{"K":16,"REACH":1.6,"ALPHA":0.5,"BW":0.3,"CENTRES":[0.0,0.4000000059604645,0.800000011920929,1.2000000476837158],"PW":2,"RING":11,"LEG_NSLICE":2,"SEEK_NSLICE":2,"SEE":15.0,"EYES":[0.7853981633974483,-0.7853981633974483],"AMAX":0.6},"port":{"r":[0.714483380317688,0.2664489448070526,0.5380772948265076,0.7178052067756653,0.16308854520320892,0.7401118874549866,0.3184434771537781,0.9093047380447388,0.5582306385040283,0.16783051192760468,0.5444390177726746,0.5722485780715942,0.4446326196193695,0.8085129261016846,0.7397749423980713,0.23181739449501038],"th":[5.346053600311279,1.8610059022903442,5.131222248077393,2.9283509254455566,1.3933964967727661,4.8621392250061035,1.9065614938735962,2.2268686294555664,3.776177406311035,1.3531676530838013,5.895975589752197,0.6180119514465332,5.905547142028809,3.088912010192871,-0.1275773048400879,4.949568271636963],"z":[0.02468227408826351,0.8924742341041565,0.5221915245056152,0.28231915831565857,0.3727697730064392,0.9504226446151733,0.8456188440322876,0.902595579624176,0.9502100348472595,0.3728030323982239,0.08382710069417953,0.010098200291395187,0.8466484546661377,0.3992445170879364,0.0367145761847496,0.8089236617088318],"B":[0.7444765567779541,-0.3728035092353821,-0.28923577070236206,1.1626561880111694],"G":[-0.3064475953578949,-0.4036145806312561,0.7003597617149353,-1.7306365966796875],"A":-0.5420870780944824,"bias":[0.024889742955565453,0.05729473754763603,0.14167073369026184,-0.0384540930390358,0.30122846364974976,-0.05106315761804581,0.1848965883255005,-0.23425190150737762,0.32219475507736206,0.0023383675143122673,-0.2668249309062958,-0.08352580666542053,0.23694805800914764,0.043471209704875946,0.013941064476966858,-0.047807592898607254],"gin":[[1.6673728227615356,-0.0273099597543478],[1.8339183330535889,-0.020351998507976532],[-0.17467236518859863,-0.07823764532804489],[1.5640859603881836,0.12524232268333435],[-0.24470077455043793,-0.32793354988098145],[1.5302704572677612,0.09578478336334229],[1.9267832040786743,-0.19211414456367493],[1.658531665802002,0.34010306000709534],[1.70963454246521,-0.41934430599212646],[-0.529437780380249,0.03082195669412613],[1.7489184141159058,0.3039017617702484],[1.9136923551559448,0.05301198363304138],[1.521381139755249,-0.2284989207983017],[0.724020779132843,-0.3438526690006256],[2.03719425201416,0.007125298958271742],[1.2953828573226929,0.06680291891098022]],"ro":[0.051373280584812164,0.11317337304353714,-0.12915530800819397,-0.04587646201252937,-0.1049884557723999,0.1032077819108963,0.1077517569065094,0.14577628672122955,0.14960084855556488,-0.10272649675607681,0.10360923409461975,0.11827494949102402,-0.03819466009736061,0.09036219120025635,0.06654375791549683,0.0048714810982346535],"c":[0.013657859526574612]},"wave":{"1":{"r":[0.8098507523536682,0.778171718120575,0.2637515962123871,0.4496319890022278,0.7884623408317566,0.5035337209701538,0.7940352559089661,0.8242650628089905,0.6427178382873535,0.6872100234031677,0.6815521121025085,0.3329014182090759,0.9724411368370056,0.49807482957839966,0.9491225481033325,0.7565864324569702],"th":[1.552877426147461,-0.38756489753723145,4.618618965148926,4.6206159591674805,2.401731014251709,3.070296287536621,3.7067928314208984,2.7961933612823486,2.56963849067688,-0.015980098396539688,6.1602654457092285,-0.7309687733650208,2.2415390014648438,5.920356750488281,3.143031597137451,2.572988986968994],"z":[0.12837833166122437,0.6218416690826416,0.6067458987236023,0.37409400939941406,0.715333878993988,0.2696218490600586,0.17004644870758057,0.16713683307170868,0.7517591714859009,0.7275264263153076,0.5715593099594116,0.023069268092513084,0.29134389758110046,0.5113300681114197,0.20803818106651306,0.769601583480835],"B":[-1.1612579822540283,-0.3865458071231842,1.1996980905532837,1.0601351261138916],"G":[-1.0636732578277588,-1.3476862907409668,-1.2808952331542969,-1.0029659271240234],"A":0.4712996780872345,"bias":[-0.37708503007888794,-0.376645565032959,-0.8459629416465759,0.03565482795238495,-0.8173208236694336,-0.36443963646888733,-1.2383464574813843,0.2378421276807785,-1.1769261360168457,0.35344743728637695,0.22961410880088806,0.3439164161682129,1.0263184309005737,-0.6733439564704895,-0.7353090643882751,0.33756062388420105],"gin":[[-3.6927340030670166,-0.6064295768737793],[6.117694854736328,-0.45588767528533936],[2.655911684036255,-1.7505921125411987],[3.8595073223114014,-0.1155087873339653],[-3.839294195175171,-1.1511310338974],[-4.740848064422607,0.5429827570915222],[-0.5091516971588135,-1.5583584308624268],[1.3610279560089111,0.5662499070167542],[0.6462852358818054,-1.5377472639083862],[3.1339194774627686,0.9654361605644226],[6.513149261474609,0.2869674861431122],[-1.184210181236267,0.8691145181655884],[-0.9315586090087891,0.5836677551269531],[1.2880668640136719,-1.3255274295806885],[-1.4121657609939575,-0.5355810523033142],[-4.320310115814209,-0.16957378387451172]],"ro":[0.11737451702356339,0.0960381031036377,-0.023537926375865936,-0.12451248615980148,0.060096271336078644,0.07253297418355942,-0.026335252448916435,-0.24788588285446167,-0.023133834823966026,0.4005119502544403,-0.49620822072029114,0.5281979441642761,-0.302693247795105,0.004981609061360359,0.04319378733634949,0.02467641420662403],"c":[0.1382172852754593]},"2":{"r":[0.9864351749420166,0.9146825075149536,0.8157891631126404,0.6387202143669128,0.802365779876709,0.9595211744308472,0.6212691068649292,0.8042122721672058,0.7765539288520813,0.8483605980873108,0.9709771871566772,0.798043966293335,0.864551305770874,0.8160824775695801,0.7498480081558228,0.708334743976593],"th":[1.629431128501892,3.412410020828247,-0.0688609704375267,3.7566299438476562,6.196771621704102,4.120100021362305,5.969295978546143,2.14884352684021,3.15285325050354,-0.447625070810318,1.6351264715194702,3.113267421722412,-0.4175923764705658,-0.4457213282585144,3.132570743560791,3.1765711307525635],"z":[0.7990092635154724,0.5132030844688416,0.5635983347892761,0.24492444097995758,0.5556591749191284,0.442861407995224,0.0022448545787483454,0.7220672369003296,0.19658507406711578,0.04613232612609863,0.759372353553772,0.19749192893505096,0.029926881194114685,0.012913231737911701,0.20053090155124664,0.16598822176456451],"B":[-0.761438250541687,0.34837764501571655,-0.3277067542076111,-1.4945142269134521],"G":[-0.44243335723876953,-0.1272859275341034,0.6053958535194397,1.3941494226455688],"A":-0.19050641357898712,"bias":[0.19848690927028656,-0.004429625812917948,-0.13959737122058868,0.17482319474220276,0.0401095449924469,-0.5622557997703552,-0.0952247679233551,0.06064772605895996,0.35318154096603394,-0.30327537655830383,0.3731570541858673,0.8104608654975891,0.07978970557451248,-0.28706657886505127,0.011035912670195103,-0.2918998897075653],"gin":[[3.2853143215179443,-0.10324493795633316],[-1.3030354976654053,-0.0780637115240097],[2.1763970851898193,0.02244061790406704],[0.2755803167819977,-0.07067868858575821],[2.273475170135498,-0.1166662722826004],[-1.913607120513916,-1.2151230573654175],[-1.8057833909988403,0.12968041002750397],[-0.32027629017829895,0.3974764347076416],[2.3709542751312256,-0.08326747268438339],[-2.3504831790924072,0.17439405620098114],[0.04433901980519295,-0.3685990273952484],[2.727595329284668,-0.25093793869018555],[-2.61000394821167,-0.13067372143268585],[-2.9744913578033447,0.25746971368789673],[1.6023194789886475,0.1301959753036499],[3.065563678741455,0.36972776055336]],"ro":[0.0968298688530922,0.21800284087657928,-0.08523067831993103,-0.2789342403411865,0.011927662417292595,0.07681239396333694,0.19385965168476105,0.12284652143716812,-0.01901748590171337,0.10115166753530502,0.23377124965190887,-0.01715666800737381,0.0872509628534317,0.08768343925476074,0.007391745690256357,-0.007840096019208431],"c":[0.038823451846838]},"3":{"r":[0.025650009512901306,0.4826370179653168,0.9916973114013672,0.9879078269004822,0.36045923829078674,0.9700690507888794,0.9823724627494812,0.18280360102653503,0.6236743330955505,0.7653437852859497,0.08660845458507538,0.052365392446517944,0.8019281625747681,0.9458029270172119,0.9597655534744263,0.5865597724914551],"th":[0.6620756983757019,3.1117732524871826,4.711362361907959,3.1195123195648193,2.1414859294891357,0.5190450549125671,5.621559143066406,6.623992919921875,0.6297716498374939,0.3062573969364166,5.89320707321167,0.08378058671951294,-0.1970527321100235,4.741607666015625,0.5049378275871277,0.6232543587684631],"z":[0.1001577079296112,0.11070814728736877,0.6150298118591309,0.6410987377166748,0.04652505740523338,0.825910210609436,0.6737938523292542,0.005177271086722612,0.17633359134197235,0.1191551685333252,0.0610346645116806,0.06605581194162369,0.11926320195198059,0.11944179236888885,0.7447874546051025,0.24679583311080933],"B":[-0.673147439956665,0.3709426522254944,-0.3379896879196167,-0.8796154856681824],"G":[-0.9541123509407043,-0.1255827397108078,0.6746459603309631,0.7116474509239197],"A":-0.026937948539853096,"bias":[-0.20111048221588135,0.11818345636129379,-0.08886103332042694,0.04820626974105835,0.014840034767985344,0.15011517703533173,0.3148888647556305,-0.4280235171318054,-0.2274201214313507,-0.05350824445486069,-0.20450077950954437,-0.30443522334098816,-0.30683064460754395,0.21284924447536469,-0.13924650847911835,-0.09004836529493332],"gin":[[-1.7482742071151733,0.13847675919532776],[-1.518047571182251,-0.10109011083841324],[-1.7219641208648682,0.08684361726045609],[0.21794837713241577,-0.07127977907657623],[-1.1847038269042969,-0.06396298110485077],[-0.02731788158416748,-0.11253383755683899],[-1.6090906858444214,-0.29927727580070496],[-2.521376132965088,0.44130969047546387],[-1.1038514375686646,0.2950948476791382],[-1.9612860679626465,0.05092193931341171],[-2.370335817337036,0.19672907888889313],[-2.7779197692871094,0.2687285542488098],[-2.2427215576171875,0.29583555459976196],[-3.7380645275115967,-0.2798739969730377],[0.6133573055267334,0.0993875116109848],[-1.515324592590332,0.1384982317686081]],"ro":[-0.06194688379764557,0.2488069236278534,0.14046157896518707,-0.18623292446136475,0.12921693921089172,-0.2604019045829773,-0.14748598635196686,0.20854464173316956,-0.16756510734558105,0.21521243453025818,-0.046707551926374435,-0.1351182460784912,0.1732640564441681,-0.10069191455841064,0.10140343010425568,0.17951738834381104],"c":[-0.0007783739129081368]}},"cord":{"1":{"r":[0.8989006280899048,0.8173976540565491,0.7453324794769287,0.7750197052955627,0.8781979084014893,0.8027820587158203,0.9604870676994324,0.5878316164016724,0.6600784063339233,0.9335695505142212,0.9285507202148438,0.2730724513530731,0.9736800193786621,0.654632568359375,0.9685941934585571,0.9163389801979065],"th":[2.119178056716919,0.2640300393104553,4.2222900390625,4.016786575317383,2.548893690109253,3.2823801040649414,4.226881504058838,2.8966519832611084,2.740431547164917,-0.06678788363933563,6.133553981781006,-2.1969006061553955,2.293442487716675,6.4557271003723145,3.6986806392669678,1.789734125137329],"z":[0.2915882468223572,0.6029600501060486,0.49582499265670776,0.5904261469841003,0.4147728383541107,0.6299227476119995,0.36475661396980286,0.23667995631694794,0.787442147731781,0.7012410163879395,0.6445571780204773,0.48377320170402527,0.7863503694534302,0.6626107096672058,0.2589031755924225,0.686062216758728],"B":[-0.5171119570732117,-0.493789941072464,0.9207183122634888,1.292549967765808],"G":[0.021600671112537384,-0.5497090816497803,-1.2126781940460205,-1.2836521863937378],"A":-0.08546721190214157,"bias":[-0.4350545108318329,-0.12580011785030365,-0.5268958806991577,-0.4411369860172272,-0.3090042471885681,-0.28471070528030396,-0.7309308648109436,-0.6753454208374023,-0.3616870045661926,0.17203417420387268,0.9045907258987427,-1.1593233346939087,0.15413251519203186,1.0904971361160278,-0.4775732457637787,-0.46741560101509094],"gin":[[-1.331392526626587,-0.6644005179405212],[-3.548969030380249,-0.20504142343997955],[-0.7206381559371948,-1.4315239191055298],[-1.0649645328521729,-0.5922995209693909],[1.4788204431533813,-0.6428127884864807],[0.7591544389724731,0.6227138638496399],[-0.5159915685653687,-1.0509392023086548],[0.5192633867263794,-0.3469374179840088],[0.4076145887374878,-0.7225093841552734],[-2.859445333480835,0.7840235829353333],[-3.5065340995788574,0.9619441032409668],[-1.6880661249160767,-0.6341238617897034],[-2.0475685596466064,-0.28851833939552307],[-2.960674285888672,0.43831515312194824],[-0.40032345056533813,-0.27784404158592224],[-2.400763988494873,-0.9745485186576843]],"ro":[0.012459495104849339,-0.2914780378341675,0.016945110633969307,0.004709694068878889,0.0006713008042424917,0.004374995827674866,0.008634306490421295,-0.035686954855918884,0.0058656176552176476,-0.2795294523239136,-0.3254299461841583,0.07179579883813858,-0.022682538256049156,-0.2646748125553131,0.016618182882666588,0.017299652099609375],"c":[0.11766643077135086]},"2":{"r":[0.693998396396637,0.5926858186721802,0.6054829359054565,0.4325989782810211,0.5847374200820923,0.8875823020935059,0.5362423658370972,0.6121035814285278,0.6121352910995483,0.3927775025367737,0.24341444671154022,0.904430091381073,0.8137868642807007,0.46232664585113525,0.6732882857322693,0.6909394860267639],"th":[2.8733277320861816,4.370701789855957,-0.5198438167572021,4.379459857940674,5.382013320922852,4.057079792022705,6.878603935241699,2.8011176586151123,4.133878231048584,1.4065661430358887,0.8987414836883545,3.1496827602386475,1.8738493919372559,2.3067684173583984,4.329560279846191,4.5915398597717285],"z":[0.775189220905304,0.41812923550605774,0.5119554996490479,0.42419958114624023,0.4667889475822449,0.3227910101413727,0.015788627788424492,0.9450077414512634,0.4236094057559967,0.1511928290128708,0.7269715666770935,0.226690873503685,0.7082343101501465,0.039763450622558594,0.4164591431617737,0.41214263439178467],"B":[-0.2252315729856491,-0.19414563477039337,0.052015919238328934,0.5225515365600586],"G":[0.2660863399505615,0.281803160905838,-0.21634921431541443,-0.5217056274414062],"A":-1.1669471263885498,"bias":[0.1373271346092224,0.04562217742204666,-0.04884250834584236,0.11392311006784439,0.08682037144899368,0.16936278343200684,-0.025075912475585938,-0.14394061267375946,0.14302130043506622,-0.10908249765634537,0.27434486150741577,0.37824490666389465,0.05422070994973183,-0.20034509897232056,-0.07732925564050674,-0.2967923581600189],"gin":[[0.1558326780796051,-0.164404958486557],[1.4086891412734985,-0.028011759743094444],[0.9389758110046387,0.11319535225629807],[1.4999264478683472,-0.13157913088798523],[1.0943270921707153,-0.06995538622140884],[0.8710285425186157,-0.4835069179534912],[0.9412379860877991,0.1998300552368164],[0.25772592425346375,0.19288770854473114],[1.4760890007019043,-0.293427973985672],[1.0091357231140137,0.36858662962913513],[0.454738974571228,-0.4674098491668701],[0.7711305022239685,-0.6831526160240173],[0.7898279428482056,-0.15624289214611053],[1.0106697082519531,0.3441908061504364],[1.4271639585494995,0.041830938309431076],[1.3818455934524536,0.3648351728916168]],"ro":[0.27052053809165955,0.06139077991247177,0.1228775829076767,0.05045800283551216,0.10216179490089417,0.1264570951461792,0.12544429302215576,0.16699069738388062,0.03658569976687431,0.11528382450342178,0.23250986635684967,0.1338798701763153,0.14988923072814941,0.09899230301380157,0.06162364035844803,0.07364563643932343],"c":[0.015349796041846275]},"3":{"r":[0.038419209420681,0.19601784646511078,0.8744346499443054,0.928416907787323,0.3304871916770935,0.6483466029167175,0.9021227955818176,0.357106477022171,0.3360225558280945,0.7460767030715942,0.37954020500183105,0.1645105481147766,0.6833319664001465,0.49705320596694946,0.7945632338523865,0.4627273380756378],"th":[0.7739454507827759,2.4854161739349365,5.228173732757568,3.2883694171905518,1.9349393844604492,1.030743956565857,5.2422332763671875,6.332892417907715,1.0574759244918823,0.7948961853981018,5.091291427612305,0.15720140933990479,-0.5418847799301147,3.510279655456543,0.8196136355400085,1.0370835065841675],"z":[0.24967436492443085,0.058842554688453674,0.7869045734405518,0.8173531293869019,0.12393832951784134,0.9635279178619385,0.6992000341415405,0.0415535494685173,0.21810469031333923,0.1247689500451088,0.19535261392593384,0.21017582714557648,0.182487353682518,0.24438320100307465,0.9412210583686829,0.5661640167236328],"B":[-0.5197935104370117,-0.09112164378166199,-0.19075565040111542,0.8585448265075684],"G":[-0.21409478783607483,0.026389028877019882,0.04187023267149925,-1.0924652814865112],"A":-0.2851867079734802,"bias":[-0.3833947777748108,0.19267797470092773,-0.3585236966609955,0.08873020857572556,0.03733577951788902,0.6186301708221436,-0.006343002896755934,-0.1314631849527359,-0.5256572365760803,-0.029469599947333336,0.12164682149887085,-0.5008880496025085,0.049167804419994354,-0.17343978583812714,0.34212809801101685,-0.09240353852510452],"gin":[[2.3761777877807617,-0.04380733519792557],[1.9371135234832764,-0.026596372947096825],[0.8272724747657776,-0.1828189641237259],[-0.09704863280057907,-0.030756346881389618],[1.9228326082229614,-0.04146713390946388],[0.9042418599128723,0.35598012804985046],[1.0539381504058838,-0.62050861120224],[2.095125198364258,0.7378696799278259],[2.3607029914855957,-0.0031420832965523005],[1.4008985757827759,0.07496057450771332],[2.194566011428833,0.522875964641571],[2.5134453773498535,0.07227516919374466],[1.6255584955215454,0.6518340706825256],[1.553785800933838,-0.6661628484725952],[0.7912411093711853,0.5807624459266663],[0.03836480900645256,0.13614274561405182]],"ro":[0.04337862879037857,0.05796113237738609,0.17224985361099243,0.19415982067584991,0.033276937901973724,0.06074776127934456,0.0883299708366394,0.06262335926294327,0.06966947764158249,0.048660993576049805,0.10405752062797546,0.015662115067243576,0.12036444246768951,0.13953925669193268,0.07821757346391678,-0.21438056230545044],"c":[-0.02516600489616394]}},"leg":{"1":{"r":[0.9726191759109497,0.9823262095451355,0.76959228515625,0.8511123061180115,0.9277045726776123,0.7654936909675598,0.9292224049568176,0.6477339267730713,0.8448158502578735,0.3504221439361572,0.7101215720176697,0.20247916877269745,0.8906063437461853,0.6984984278678894,0.8863664269447327,0.9649895429611206],"th":[2.0505168437957764,0.16143275797367096,3.758470058441162,4.735258102416992,2.491793394088745,4.096153736114502,4.295264720916748,2.6047449111938477,2.97304368019104,-0.28037598729133606,5.854450225830078,-0.40943196415901184,2.92535662651062,5.90816068649292,2.7118022441864014,1.478937029838562],"z":[0.4271044433116913,0.8857129812240601,0.7328919768333435,0.7451390624046326,0.2227170616388321,0.3237781524658203,0.3926864266395569,0.5233540534973145,0.5418802499771118,0.7993820309638977,0.6077892184257507,0.12470099329948425,0.6840091943740845,0.49681878089904785,0.15339693427085876,0.411043643951416],"B":[-1.3152415752410889,-0.7469062805175781,0.6003584265708923,0.49579617381095886],"G":[1.616883397102356,1.2040878534317017,-1.3733302354812622,-0.01716919057071209],"A":-0.588394820690155,"bias":[-0.1475011110305786,0.14193564653396606,-0.5287079215049744,-0.038674578070640564,-0.7895894646644592,-0.31590673327445984,-0.5042601227760315,-0.5544472336769104,-0.26628875732421875,0.0957217589020729,0.4023049473762512,-0.4207608699798584,-2.6211400032043457,-0.8412121534347534,0.40508994460105896,-0.36974164843559265],"gin":[[0.0415792353451252,-0.7568014860153198,-2.8206851482391357,0.48413312435150146],[9.53310489654541,0.27683931589126587,0.15420080721378326,0.05925559625029564],[-0.8702964186668396,-1.9168343544006348,-1.3740133047103882,1.7453023195266724],[1.6829856634140015,0.5390328168869019,2.366284132003784,4.204105854034424],[0.6896752119064331,-2.246879816055298,1.9396520853042603,0.814362645149231],[1.1503242254257202,-0.7835704684257507,-0.40049687027931213,0.44375187158584595],[-1.361214518547058,-1.1822336912155151,-1.9401733875274658,-1.2444789409637451],[0.46575602889060974,0.3700779676437378,0.8004768490791321,-0.02139987424015999],[-0.3276662230491638,-0.9191977381706238,1.5706056356430054,1.031721591949463],[-0.1792519986629486,-0.0881030261516571,-1.9283266067504883,-1.089249849319458],[0.15538790822029114,-3.777879476547241,-1.4145034551620483,8.05090618133545],[-0.1868930608034134,-0.45866334438323975,1.9425153732299805,0.17586186528205872],[0.33865851163864136,-2.7634544372558594,1.5055063962936401,-2.756033420562744],[-0.027418168261647224,-1.7883952856063843,-0.5990580320358276,-1.554550051689148],[0.7738490104675293,0.1451781541109085,-0.5799052715301514,-2.2871029376983643],[-0.3489915430545807,-0.3712860941886902,0.3097037971019745,0.14172565937042236]],"ro":[[0.17291106283664703,-0.3006167411804199],[0.03307947888970375,-0.9150601029396057],[0.2406577616930008,-0.17171649634838104],[-0.27864909172058105,-0.6107852458953857],[0.21661673486232758,-0.0037920689210295677],[0.049833640456199646,-0.04879360273480415],[0.10197807103395462,0.13069182634353638],[-0.20060130953788757,0.1441967934370041],[-0.030761143192648888,0.004540826193988323],[0.496615469455719,0.2645650804042816],[0.4553413689136505,0.23646102845668793],[-0.12632612884044647,0.09439557790756226],[-0.4699958860874176,0.14965923130512238],[-0.16862159967422485,0.11321050673723221],[0.2507028877735138,0.3180076479911804],[-0.14594696462154388,0.00018771993927657604]],"c":[-0.19322507083415985,0.1132342517375946]},"2":{"r":[0.7762117981910706,0.8340652585029602,0.5104832053184509,0.4683162569999695,0.9203404784202576,0.843997597694397,0.4978930652141571,0.3644012212753296,0.7450011968612671,0.2587396204471588,0.5472856163978577,0.6724825501441956,0.9788843393325806,0.41354426741600037,0.9411184191703796,0.8336368203163147],"th":[2.530844211578369,3.98930025100708,0.10778816789388657,4.061079978942871,5.862368583679199,4.359299659729004,6.224789142608643,2.8317277431488037,3.6449949741363525,2.6239593029022217,0.5410354137420654,3.4936718940734863,1.9517475366592407,1.6180166006088257,3.9797589778900146,4.623632431030273],"z":[0.3956739008426666,0.6747607588768005,0.5765997767448425,0.3845231235027313,0.48910626769065857,0.42410513758659363,0.1398869752883911,0.7991763949394226,0.6244763135910034,0.4386899769306183,0.5864985585212708,0.21306271851062775,0.41578415036201477,0.17441900074481964,0.5125356912612915,0.3482191562652588],"B":[-2.161574125289917,-0.9818634390830994,1.508939504623413,-0.8604472279548645],"G":[2.416337490081787,2.4760096073150635,-0.9169362783432007,0.4381123483181],"A":-0.8275243639945984,"bias":[-1.081287145614624,-1.751009464263916,0.12572762370109558,1.2081904411315918,-0.08242182433605194,-1.182091474533081,-0.19178733229637146,0.06004393845796585,1.0810317993164062,-0.14375516772270203,0.1795305758714676,-0.700671374797821,-0.2224373072385788,0.18411755561828613,-2.4935765266418457,1.347195029258728],"gin":[[-0.3847612738609314,-3.1059391498565674,-0.5539438724517822,1.0720999240875244],[-0.04684007912874222,-3.9638702869415283,1.0948913097381592,0.5011847019195557],[-2.2559006214141846,-0.48067253828048706,-2.1206259727478027,-4.484166622161865],[0.05444491282105446,0.5106168985366821,2.1916344165802,1.2990785837173462],[-0.08991333097219467,-0.1647176742553711,0.08812062442302704,1.8630180358886719],[0.3833560049533844,-3.411634922027588,1.5598887205123901,-4.640653610229492],[1.4597725868225098,-0.25240859389305115,1.7402478456497192,3.146153211593628],[1.4626362323760986,0.30376189947128296,-0.07669626921415329,0.5500657558441162],[0.1446881890296936,3.0778324604034424,0.011216018348932266,0.25615420937538147],[13.364782333374023,-0.16752564907073975,-1.4002859592437744,-1.8393524885177612],[-0.6552338600158691,-0.036625850945711136,-1.627250075340271,-0.31606370210647583],[1.4305263757705688,2.3767497539520264,-0.28599148988723755,-6.455655097961426],[-0.08402874320745468,-0.0366155169904232,4.902924060821533,-0.3879778981208801],[-5.175509452819824,0.29711782932281494,-0.8392748236656189,-1.6003777980804443],[1.1490494012832642,-0.5868756771087646,-0.4685668349266052,-10.499906539916992],[-0.3885151147842407,-0.16211926937103271,1.0180225372314453,0.18639105558395386]],"ro":[[0.14371056854724884,-0.0409628190100193],[0.5349316596984863,0.01926356554031372],[0.06928594410419464,0.6198316812515259],[-0.3807128667831421,-0.04777178913354874],[-0.03905816748738289,-0.2062828093767166],[-0.17524226009845734,0.061294034123420715],[-0.08234041929244995,0.0009951802203431726],[-0.06173007935285568,-0.28585827350616455],[0.4905884861946106,0.008602379821240902],[-0.005792340729385614,-0.9526227116584778],[0.057141900062561035,0.4200972020626068],[0.05027970299124718,0.026244468986988068],[-0.38734421133995056,0.16866934299468994],[0.016751306131482124,-0.10368102043867111],[0.06872852891683578,-0.006005756091326475],[-0.24317771196365356,0.04775112122297287]],"c":[0.079773910343647,-0.040249165147542953]},"3":{"r":[0.08737458288669586,0.053585659712553024,0.8307904005050659,0.9629957675933838,0.45195460319519043,0.439872145652771,0.9650022387504578,0.48959973454475403,0.728747546672821,0.8381873965263367,0.4959453344345093,0.22979795932769775,0.5267723202705383,0.8611204028129578,0.6745187044143677,0.5260066986083984],"th":[0.8376929759979248,3.572739839553833,4.5506205558776855,2.0013773441314697,2.197401762008667,1.9981423616409302,5.225718975067139,5.845961570739746,1.5541974306106567,1.0361659526824951,4.279200553894043,0.5096743106842041,-0.5193197131156921,3.7559382915496826,1.5474985837936401,0.4537665545940399],"z":[0.2812698185443878,0.1531190425157547,0.7015292644500732,0.4593272805213928,0.012625312432646751,0.9662965536117554,0.6536709666252136,0.08636891841888428,0.4923990070819855,0.09918448328971863,0.12870927155017853,0.24447260797023773,0.22063755989074707,0.5026715993881226,0.673175573348999,0.24553877115249634],"B":[0.09491503238677979,0.23990970849990845,-1.351658821105957,1.560356616973877],"G":[-2.244312047958374,-1.6038081645965576,-0.543200671672821,0.42230483889579773],"A":-0.810871958732605,"bias":[-0.8612080216407776,1.0767632722854614,0.012557817623019218,0.5233392119407654,0.7872923612594604,0.5868209004402161,2.035862445831299,1.0775737762451172,-0.12993644177913666,0.4212074875831604,-1.2378700971603394,-1.3539586067199707,-2.383915901184082,-0.16341707110404968,-1.0257651805877686,-0.475366473197937],"gin":[[0.5039491653442383,-1.4062294960021973,-3.0713295936584473,0.6586092114448547],[0.7793084383010864,1.472044587135315,-0.9953187108039856,1.6735517978668213],[8.164895057678223,0.17148923873901367,0.3777504861354828,-0.550348699092865],[-0.12531892955303192,0.5301433205604553,2.572923421859741,2.308519124984741],[-0.8135890960693359,-0.7439061999320984,-1.8328285217285156,-2.992809534072876],[0.7170166373252869,1.3558404445648193,1.5546531677246094,-0.46797695755958557],[-1.25314462184906,2.433748245239258,-1.1610474586486816,1.3227591514587402],[1.2186052799224854,3.45109486579895,1.5290372371673584,-1.1331380605697632],[1.1108756065368652,0.7593591213226318,-2.1158413887023926,-3.0440335273742676],[-1.5593308210372925,-0.4993222951889038,-0.6161226630210876,-1.505495548248291],[-0.12807554006576538,5.696435928344727,-1.119802474975586,1.8729175329208374],[0.01111507136374712,-2.750049114227295,-1.8329627513885498,1.065834641456604],[-0.38295403122901917,-2.901465892791748,1.483946681022644,-4.6650590896606445],[0.09939227253198624,-0.12393222004175186,0.04582894220948219,0.9356088638305664],[1.0406708717346191,-0.639701783657074,1.8471276760101318,-4.659836769104004],[0.6775282025337219,0.365082323551178,1.8268566131591797,-1.3659743070602417]],"ro":[[0.20053119957447052,0.07713525742292404],[0.14654935896396637,-0.06147930398583412],[0.0011710702674463391,-0.9521731734275818],[-0.528219997882843,-0.08993048965930939],[0.09977156668901443,0.6967432498931885],[-0.13955983519554138,0.10801002383232117],[0.309948205947876,0.035086557269096375],[-0.22253845632076263,-0.0012035290710628033],[0.3226458728313446,0.15279679000377655],[-0.01821080781519413,0.0869164764881134],[0.08379654586315155,-0.031080136075615883],[0.4201371669769287,0.01976480707526207],[-0.38311389088630676,0.03189809247851372],[-0.03513026982545853,-0.5472311973571777],[0.22205395996570587,0.007805314380675554],[-0.20947778224945068,0.33157891035079956]],"c":[-0.035142090171575546,-0.03645548224449158]}},"seek":{"1":{"r":[0.9386803507804871,0.8826864361763,0.6747018098831177,0.553353488445282,0.9258854389190674,0.639208197593689,0.9885715842247009,0.5652469992637634,0.605812132358551,0.9255372881889343,0.9256917238235474,0.37943965196609497,0.854955792427063,0.5824571251869202,0.9917452931404114,0.9098494648933411],"th":[2.125162124633789,0.6226771473884583,4.681439399719238,3.9201912879943848,2.028855562210083,4.155623435974121,4.609884738922119,2.2011029720306396,1.7036411762237549,0.051293112337589264,6.332579612731934,1.0302925109863281,1.9578365087509155,7.010563373565674,4.220876693725586,1.7890361547470093],"z":[0.6955371499061584,0.9768850803375244,0.41926759481430054,0.4267145097255707,0.4931202232837677,0.25716644525527954,0.5162227153778076,0.2850354015827179,0.7293453812599182,0.8928184509277344,0.9164007902145386,0.10758596658706665,0.6568800806999207,0.15006506443023682,0.5721258521080017,0.7096450924873352],"B":[-0.06341149657964706,-0.528940737247467,0.43081074953079224,0.7573495507240295],"G":[0.8497030735015869,-0.8484944105148315,-0.2255638986825943,1.0420193672180176],"A":-0.13806208968162537,"bias":[-0.09645461291074753,0.12183254957199097,0.4114837646484375,-0.1999272257089615,0.053706347942352295,-0.2522198557853699,0.17289695143699646,-0.2724197804927826,-0.3136386275291443,0.11137116700410843,-0.14865972101688385,-0.2357206493616104,0.03783087432384491,-0.032845526933670044,0.11120165139436722,0.07633139193058014],"gin":[[-2.555356740951538,-3.1298091411590576],[2.081670045852661,-1.6531682014465332],[-1.8092917203903198,-4.9464569091796875],[-0.10312948375940323,-0.5557316541671753],[-0.44010311365127563,0.573371171951294],[2.3945744037628174,0.6194924712181091],[2.805967330932617,-3.379650592803955],[0.8541041612625122,-0.8955978155136108],[1.0109333992004395,-1.0489882230758667],[-3.1737635135650635,0.27861276268959045],[-2.295649290084839,1.746199607849121],[-1.3951910734176636,0.2672103941440582],[-1.9015568494796753,2.8960957527160645],[-0.8914253115653992,-0.8733700513839722],[2.5575270652770996,-2.955385208129883],[-0.8798961639404297,0.37081530690193176]],"ro":[[0.15807044506072998],[0.11243390291929245],[0.32142865657806396],[-0.04832150787115097],[0.021591151133179665],[0.30415433645248413],[0.4643724858760834],[-0.1302962303161621],[-0.37646833062171936],[0.25839993357658386],[-0.057659998536109924],[0.021340036764740944],[-0.23801220953464508],[-0.08197984844446182],[0.7123063206672668],[-0.13292010128498077]],"c":[0.0009669206338003278]},"2":{"r":[0.7818851470947266,0.6375847458839417,0.6821692585945129,0.4232165813446045,0.7024739980697632,0.5698310136795044,0.46543967723846436,0.8380469083786011,0.7093091607093811,0.604827344417572,0.4185418486595154,0.819323718547821,0.9146351218223572,0.5937227010726929,0.8187689185142517,0.9229021072387695],"th":[1.8528629541397095,4.375574111938477,-0.09276197105646133,3.550114154815674,5.7626166343688965,4.058651447296143,5.166289329528809,3.6912457942962646,4.270374774932861,1.5209356546401978,0.6267576217651367,3.7987983226776123,2.116563320159912,1.7079253196716309,4.437147617340088,4.866919040679932],"z":[0.5667722225189209,0.5875684022903442,0.5852611064910889,0.41565418243408203,0.5167232751846313,0.40682265162467957,0.2607375681400299,0.9404127597808838,0.5893341898918152,0.30923354625701904,0.6223636865615845,0.3157472312450409,0.32625219225883484,0.2847338914871216,0.6195417046546936,0.460593044757843],"B":[-0.025088664144277573,0.31817427277565,0.23958605527877808,-0.2158263921737671],"G":[0.8598705530166626,0.9804319143295288,-0.11900649964809418,0.10282007604837418],"A":-0.21714559197425842,"bias":[-0.026544637978076935,0.2734960615634918,0.02289036102592945,-0.11193369328975677,0.15248426795005798,0.13809846341609955,0.07415937632322311,-0.47403693199157715,0.15719948709011078,-0.0054918196983635426,0.14121024310588837,0.10998181253671646,0.16813787817955017,-0.1582885980606079,-0.09168770909309387,0.4968758523464203],"gin":[[1.3390963077545166,-1.2295111417770386],[0.8507863283157349,-0.3207826018333435],[0.44999122619628906,-0.7489972710609436],[1.3201327323913574,-1.9495916366577148],[-0.3382346034049988,-0.5411168336868286],[1.0666282176971436,-3.7365031242370605],[-1.165671706199646,1.0446103811264038],[0.7452584505081177,0.395864874124527],[0.3109225332736969,-0.8795743584632874],[0.3211166262626648,0.24935796856880188],[0.5841456055641174,-1.407442569732666],[-0.16462135314941406,-0.08716171979904175],[2.8087799549102783,-3.3515141010284424],[-1.1380503177642822,0.8236343264579773],[2.58017897605896,-1.5648528337478638],[1.4659236669540405,4.0055084228515625]],"ro":[[0.06720589101314545],[-0.00547393411397934],[0.06754128634929657],[0.3029688894748688],[-0.0681808665394783],[0.33541354537010193],[-0.22735247015953064],[-0.03388778492808342],[-0.05058153346180916],[-0.1588703989982605],[0.11815880239009857],[-0.20583069324493408],[0.5624515414237976],[-0.3485850393772125],[0.3009866178035736],[-0.46276170015335083]],"c":[0.49570751190185547]},"3":{"r":[0.1036720797419548,0.1787787228822708,0.9124966263771057,0.9616335034370422,0.28181660175323486,0.6250766515731812,0.9542623162269592,0.39046937227249146,0.4768145680427551,0.8122662305831909,0.36128702759742737,0.37566715478897095,0.47836124897003174,0.7416344285011292,0.6544756889343262,0.5278233885765076],"th":[0.5211157202720642,3.2917943000793457,4.4249348640441895,2.9287540912628174,2.7505557537078857,0.7896091341972351,5.64526891708374,5.753398418426514,1.2945380210876465,0.495504230260849,4.975473880767822,0.9233956336975098,0.3303162455558777,3.6427814960479736,0.7910432815551758,1.1197372674942017],"z":[0.3010203540325165,0.0935017392039299,0.6820880174636841,0.7644681930541992,0.02889157645404339,0.8243070244789124,0.7133673429489136,0.03206615895032883,0.2591659426689148,0.07388237118721008,0.15998080372810364,0.33717429637908936,0.32394149899482727,0.5074781179428101,0.8013591766357422,0.26877322793006897],"B":[-0.6870635747909546,0.5645593404769897,-0.7985818386077881,0.9076168537139893],"G":[-0.7907122373580933,-0.6066328287124634,0.2090085744857788,0.15859144926071167],"A":-0.23936834931373596,"bias":[-0.334885835647583,-0.44761237502098083,-0.11040236800909042,0.04831141233444214,-0.21845978498458862,0.558590829372406,0.009739224798977375,-0.05766782537102699,-0.02917248010635376,0.1120571568608284,-0.527550458908081,0.20454128086566925,0.3444914221763611,-0.13649585843086243,-0.18590618669986725,-0.10396365821361542],"gin":[[1.3211430311203003,-0.7252286672592163],[-1.5787261724472046,1.5316030979156494],[0.19142243266105652,0.6855905652046204],[-0.6105145812034607,0.41301193833351135],[2.7409589290618896,1.2896732091903687],[1.1577094793319702,-1.7459276914596558],[2.3180296421051025,-2.802103042602539],[-0.6199653148651123,1.2418768405914307],[-0.7988739013671875,1.2991585731506348],[0.540675163269043,-1.5041743516921997],[-0.7160406112670898,2.4698331356048584],[-4.767908096313477,4.660938262939453],[-1.2916228771209717,0.9151180982589722],[-4.477448463439941,-5.990238189697266],[2.3398234844207764,-0.6166211366653442],[-0.3509851098060608,1.3167994022369385]],"ro":[[0.32507920265197754],[-0.14547526836395264],[-0.014461949467658997],[0.03733164817094803],[-0.20557524263858795],[0.07457385957241058],[0.3487403690814972],[-0.10311964899301529],[-0.05015093460679054],[0.1761108785867691],[-0.18374843895435333],[-0.6116282939910889],[0.024477306753396988],[0.3335268199443817],[0.1322268694639206],[-0.1527705192565918]],"c":[0.37683719396591187]}},"bugs":["2222","3333","3111"],"source":"bug/export_js.py from branch claude/bug-from-parts: wave = ribbon/runs/gait_invert_ported_s*_l1n12.pt, port = gait_body_ref_l1n12.pt, cord = ribbon/runs/cord_relay_s*.pt, leg = bug/runs/leg_s*.pt, seek = bug/runs/seek_s*_dark.pt"});

// The seeing bug in the browser (library/arena.py stage VC, LOG 2026-12-08 13:14): a JavaScript port of library/port.py (Strip, the
// standard field port), library/compose.py (Chain, Ring, Brain with a seer and old legs) and library/vision.py (ring_eyes, Seer).
// Parts: seebug_parts.json (library/export_js.py); the old legs and the Ribbon runner come from vbug.js (load that first).
// Checked against Python by seebug_test.js (library/results/js_ref_seer_*.json).
(function (root) {
const V = root.VBUG || (typeof require !== 'undefined' ? require('./vbug.js') : null);
let P = null, KS = null;
const KC = () => V.parts.consts;

// ---------- a strip: part slices and field slices, links from distances as port.Strip ----------
function stripPairs(S, loop, K) {
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { if (loop && S < 5 && (off === -2 || off === 2)) continue; let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
class Strip {
  constructor(slots, loop = false) {                 // slots: part objects (r, th, z, B, G, A, base) or null for a field slice
    const c = KC(), K = c.K, S = slots.length, N = S * K; this.K = K; this.S = S; this.N = N;
    const FTH = Array.from({ length: K }, (_, k) => 2 * Math.PI * k / K), first = slots.find(p => p);
    this.isF = slots.map(p => !p); this.fidx = []; slots.forEach((p, i) => { if (!p) this.fidx.push(i); });
    const r = new Float64Array(N), th = new Float64Array(N), z = new Float64Array(N); this.A = new Float64Array(N); this.base = new Float64Array(N);
    for (let n = 0; n < N; n++) { const s = Math.floor(n / K), k = n % K, p = slots[s];
      if (p) { r[n] = p.r[k]; th[n] = p.th[k]; z[n] = p.z[k]; this.A[n] = p.A; this.base[n] = p.base[k]; } else { r[n] = KS.FIELD_R; th[n] = FTH[k]; z[n] = KS.FIELD_Z; } }
    const I = [], J = [], Wv = [];
    for (const [i, j] of stripPairs(S, loop, K)) {
      let dz = (Math.floor(j / K) + z[j]) - (Math.floor(i / K) + z[i]); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = r[j] * Math.cos(th[j]) - r[i] * Math.cos(th[i]), dy = r[j] * Math.sin(th[j]) - r[i] * Math.sin(th[i]);
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), win = Math.max(0, 1 - (d / c.REACH) ** 2) ** 2, p = slots[Math.floor(i / K)] || first;
      let w = 0; for (let q = 0; q < 4; q++) { const bd = win * Math.exp(-(((d - c.CENTRES[q]) / c.BW) ** 2)); w += bd * p.B[q] + bd * p.G[q] * dz / d; }
      I.push(i); J.push(j); Wv.push(w); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv); this.cos = Float64Array.from(th, Math.cos); this.sin = Float64Array.from(th, Math.sin);
    this.FTH = FTH; this.u = new Float64Array(N);
  }
  state() { return new Float64Array(this.N); }
  step(h, fields) {                                  // fields: [[mx, my]] per field slice, in order -> arrows [S][2] of the new state
    const N = this.N, K = this.K, a = KC().ALPHA, u = this.u;
    for (let n = 0; n < N; n++) u[n] = this.A[n] * h[n] + this.base[n];
    if (this.materialSlots) globalThis.HyperBench?.clock(h,u,this.materialSlots);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    this.fidx.forEach((s, j) => { const f = fields[j] || [0, 0]; for (let k = 0; k < K; k++) h[s * K + k] = f[0] * Math.cos(this.FTH[k]) + f[1] * Math.sin(this.FTH[k]); });
    const ar = []; for (let s = 0; s < this.S; s++) { let x = 0, y = 0; for (let k = 0; k < K; k++) { const n = s * K + k; x += h[n] * this.cos[n]; y += h[n] * this.sin[n]; } ar.push([x * 2 / K, y * 2 / K]); }
    return ar;
  }
}
class Chain {                                        // compose.Chain: [field] piece [field] piece ...; joins copy the slice before, one tick late
  constructor(pieces) { const slots = [null]; this.seg = [];
    pieces.forEach(([name, n], i) => { if (i) slots.push(null); for (let k = 0; k < n; k++) { this.seg.push(slots.length); slots.push(P.parts[name]); } });
    this.st = new Strip(slots); this.h = this.st.state(); this.prev = slots.map(() => [0, 0]); this.joins = this.st.fidx.filter(i => i > 0); }
  step(head) { const f = [head].concat(this.joins.map(i => this.prev[i - 1])); this.prev = this.st.step(this.h, f); return this.seg.map(i => this.prev[i][0]); }
}
class Ring {                                         // compose.Ring: n slices of an invert part closed with one field slice, kicked for n + 1 ticks
  constructor(name, n) { const slots = [null, ...Array(n).fill(P.parts[name])]; this.st = new Strip(slots, true); this.st.materialSlots = slots; this.n = n; this.L = n + 1; this.h = this.st.state(); this.prev = new Array(n + 1).fill([0, 0]); this.t = 0; }
  step() { const f = this.t < this.L ? [Math.sin(Math.PI * this.t / this.L), 0] : this.prev[this.n]; this.t++; this.prev = this.st.step(this.h, [f]); return this.prev[0][0]; }
}
function ringEyes(head, th, food, N) {               // vision.ring_eyes: N ommatidia round the head
  const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
  for (const f of food) { const dx = f[0] - head[0], dy = f[1] - head[1], near = Math.max(0, 1 - Math.hypot(dx, dy) / KS.SEE), ang = Math.atan2(dy, dx) - th; if (!near) continue;
    for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], near * Math.exp(-dd * dd / (2 * acc * acc))); } }
  return out;
}
class Seer {                                         // vision.Seer: brightness ring -> bearing ring (and its mirror image) -> arrow -> steer
  constructor(bearing, steer, N) { const p = P.parts[bearing], q = P.parts[steer]; this.N = N; this.mi = Array.from({ length: N }, (_, i) => (N - i) % N);
    this.eye = new V.Ribbon([p], new Array(N).fill(0), true); this.he = this.eye.state(); this.hm = this.eye.state(); this.st = new V.Ribbon([q], [0, 0]); this.hs = this.st.state(); this.m = [0, 0]; this.o = new Array(N).fill(0); }
  step(b) { const N = this.N, oa = this.eye.step(this.he, b.map(v => [v])), ob = this.eye.step(this.hm, this.mi.map(i => [b[i]]));
    const o = Array.from({ length: N }, (_, i) => 0.5 * (oa[i][0] + ob[this.mi[i]][0])); this.o = o;
    const s = this.st.step(this.hs, [this.m, this.m])[1][0];
    let mx = 0, my = 0; for (let i = 0; i < N; i++) { const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); } this.m = [mx * 2 / N, my * 2 / N]; return s; }
}
class Brain {
  constructor(bug = 'A', ns = 4) { this.bug = bug; this.kind = 'seebug'; const d = P.bugs[bug]; this.d = d; this.t = 0;
    this.clock = new Ring(d.clock, KS.CLOCK_N); this.seer = new Seer(d.bearing, d.steer, KS.N_EYE); this.c_prev = [0, 0]; this.s_prev = [0, 0];
    const leg = V.parts.leg[d.legs]; this.legL = new V.Ribbon([leg], new Array(KC().LEG_NSLICE).fill(0)); this.legR = new V.Ribbon([V.reflect(leg)], new Array(KC().LEG_NSLICE).fill(0));
    this.resize(ns); }
  resize(ns) {                                       // chains cut into pieces of 4 slices (the last piece shorter), parts used in turn; the clock and the eye keep running
    const cuts = []; for (let i = 0; i < Math.floor(ns / KS.PIECE); i++) cuts.push(KS.PIECE); if (ns % KS.PIECE) cuts.push(ns % KS.PIECE); this.ns = ns;
    this.wave = new Chain(cuts.map((n, i) => [this.d.wave[i % this.d.wave.length], n])); this.cord = new Chain(cuts.map((n, i) => [this.d.cord[i % this.d.cord.length], n]));
    const old = this.hl || []; this.hl = Array.from({ length: 2 * ns }, (_, i) => old[i] || this.legL.state()); }
  reset() {}
  eyes(head, th, food) { return ringEyes(head, th, food, KS.N_EYE); }
  step(eye, a, h) {
    this.t++; this.eyeIn = eye; const s0 = this.seer.step(eye); const sseg = this.cord.step(this.s_prev); this.s_prev = [s0, 0];
    const c = this.clock.step(); const y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.s0 = s0; this.clockV = c; this.y = y; this.sseg = sseg; const act = [];
    for (let i = 0; i < 2 * this.ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / KC().AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL; act.push(R.step(this.hl[i], [x, x])[KC().LEG_NSLICE - 1].slice(0, 2)); }
    return act;
  }
}
function load(parts) { P = parts; KS = parts.consts; }
root.SEEBUG = { load, Strip, Chain, Ring, Seer, Brain, ringEyes, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.SEEBUG;
})(typeof window !== 'undefined' ? window : globalThis);

SEEBUG.load({"consts":{"CLOCK_N":7,"PIECE":4,"N_EYE":12,"SEE":15.0,"FIELD_R":0.6,"FIELD_Z":0.5},"parts":{"wave_invert_s1":{"r":[0.7950200438499451,0.8297244310379028,0.49200859665870667,0.5247496962547302,0.7117264866828918,0.5892674922943115,0.9314700961112976,0.4076225459575653,0.4738336503505707,0.8683085441589355,0.756852924823761,0.18596762418746948,0.9564861059188843,0.43405044078826904,0.8266886472702026,0.8173190355300903],"th":[1.5320700407028198,-1.6096657514572144,4.732967376708984,4.686468601226807,1.5440582036972046,4.7025370597839355,4.730386257171631,1.6685848236083984,4.716026306152344,-1.5200468301773071,4.676021575927734,-1.5787993669509888,1.6115940809249878,4.694603443145752,1.5455819368362427,1.4877434968948364],"z":[0.30050724744796753,0.837150514125824,0.5190925002098083,0.4893253445625305,0.3257567882537842,0.5066471695899963,0.32953134179115295,0.17401030659675598,0.8223845958709717,0.8169253468513489,0.8317475318908691,0.22999872267246246,0.7987568378448486,0.2871509790420532,0.35107043385505676,0.7152958512306213],"B":[0.3883640468120575,0.3296256363391876,0.9091336131095886,1.000914216041565],"G":[0.00981686171144247,-0.2619273364543915,-0.13591913878917694,0.4043726921081543],"A":0.5193690657615662,"base":[-0.41764360666275024,-0.39595353603363037,-0.5659749507904053,-0.2896750271320343,-0.333415150642395,0.7598400712013245,-0.9534958600997925,-0.09565993398427963,-0.6148630380630493,0.07587867975234985,-0.20809674263000488,0.3662167191505432,-0.3247721791267395,-0.8326904773712158,-0.7139765024185181,-0.2243610918521881]},"wave_invert_s2":{"r":[0.5391290187835693,0.7609331607818604,0.6935469508171082,0.702297031879425,0.6358703970909119,0.7969791293144226,0.6072126030921936,0.9134494066238403,0.7703604698181152,0.618285596370697,0.5549436807632446,0.8691471219062805,0.8644335865974426,0.8310326933860779,0.8492216467857361,0.8861565589904785],"th":[1.2725825309753418,3.452838897705078,-0.334326833486557,3.67649245262146,5.898974418640137,3.604572296142578,5.774966716766357,1.7314152717590332,3.4505484104156494,-0.042311061173677444,-0.2087736427783966,3.5008840560913086,-0.5758063197135925,1.8169925212860107,3.2231945991516113,3.139453172683716],"z":[0.39819586277008057,0.40646183490753174,0.4780769646167755,0.41699904203414917,0.49827635288238525,0.3475399613380432,0.06608988344669342,0.7785957455635071,0.3655273914337158,0.375963032245636,0.5202979445457458,0.33588626980781555,0.5411991477012634,0.08279279619455338,0.4438105523586273,0.4186384081840515],"B":[-0.384836345911026,-0.2343624383211136,-0.5686807632446289,-0.8738040924072266],"G":[-0.6287679672241211,0.022912941873073578,0.7038619518280029,0.8380089998245239],"A":-0.18501929938793182,"base":[-2.477509021759033,1.3838435411453247,0.670872688293457,-0.974827766418457,0.5412884950637817,-1.2175524234771729,2.651163101196289,2.343088150024414,1.5928348302841187,-1.3208214044570923,-0.3138881027698517,0.7216469645500183,0.05791628360748291,1.9753824472427368,-0.3206597864627838,-0.6618165373802185]},"wave_invert_s3":{"r":[0.3556910455226898,0.6318146586418152,0.6799209713935852,0.8874863386154175,0.8055352568626404,0.5617571473121643,0.9635552763938904,0.5151785612106323,0.5865258574485779,0.7128668427467346,0.6139141917228699,0.47299692034721375,0.6948443651199341,0.7966467142105103,0.4759122431278229,0.6716554164886475],"th":[-0.13091371953487396,3.7204504013061523,3.930730104446411,2.6598191261291504,3.241976737976074,1.1668486595153809,4.953224182128906,6.424929141998291,0.32789820432662964,0.593517541885376,6.421815872192383,0.43856850266456604,0.4858596622943878,2.6936490535736084,1.2600877285003662,0.4878811240196228],"z":[0.13676151633262634,0.08245547860860825,0.08033335208892822,0.4820990264415741,0.1761840432882309,0.9756670594215393,0.8809898495674133,0.06563004106283188,0.18774549663066864,0.22600498795509338,0.0976855531334877,0.24291908740997314,0.19629119336605072,0.4104606807231903,0.9118269085884094,0.2353425920009613],"B":[-0.6590925455093384,0.07096228748559952,-0.7709839344024658,-0.6837437152862549],"G":[-0.7802138924598694,-0.1399090588092804,0.8226445913314819,0.8549429774284363],"A":-0.15328145027160645,"base":[0.9597427845001221,1.5131256580352783,-1.0579099655151367,0.1377788484096527,0.4159351587295532,-0.5979881882667542,-0.20427106320858002,-0.7062143683433533,1.2338844537734985,1.1457372903823853,1.102668285369873,-1.3730731010437012,-0.7535359859466553,0.1882561296224594,1.9117684364318848,-1.7498747110366821]},"relay_s1":{"r":[0.9290503859519958,0.9083676338195801,0.9317245483398438,0.8981130719184875,0.891353189945221,0.777988612651825,0.9225318431854248,0.6817043423652649,0.7090743184089661,0.958836019039154,0.8957006931304932,0.72374427318573,0.9592628479003906,0.6324724555015564,0.9257215261459351,0.9642015099525452],"th":[2.2574193477630615,0.06910211592912674,4.022665023803711,3.922348976135254,2.4528520107269287,3.547351837158203,3.9226691722869873,3.2343339920043945,2.892648935317993,-0.6197811961174011,5.692931652069092,0.20790056884288788,2.750074625015259,6.866022109985352,3.366715431213379,2.144073486328125],"z":[0.3831508457660675,0.5789870023727417,0.47301048040390015,0.3504372239112854,0.3479788899421692,0.38513919711112976,0.3514099419116974,0.3883034586906433,0.5339367985725403,0.5940052270889282,0.5948260426521301,0.548747181892395,0.4461318254470825,0.22097308933734894,0.40236952900886536,0.5156747102737427],"B":[-0.3949722647666931,-0.6299821734428406,0.35395172238349915,0.9744277596473694],"G":[-0.18003183603286743,-0.2128256857395172,-0.3428623080253601,-1.1100174188613892],"A":-0.36333853006362915,"base":[-0.5250419974327087,0.004053012002259493,0.1949663609266281,-0.66349858045578,0.7750855088233948,0.690890908241272,-0.6451462507247925,-0.7180845141410828,-0.5631028413772583,-0.09128225594758987,-0.031045367941260338,-0.30164074897766113,0.6430710554122925,0.30992797017097473,0.7717589735984802,0.23478621244430542]},"relay_s2":{"r":[0.9022735953330994,0.9056742787361145,0.9045607447624207,0.8985180854797363,0.9554070830345154,0.9925271272659302,0.9709840416908264,0.9213980436325073,0.9510408043861389,0.9523738622665405,0.8616518378257751,0.9743130207061768,0.8782206177711487,0.9627960324287415,0.9607628583908081,0.9711853861808777],"th":[2.9151601791381836,3.5752480030059814,-0.4456307590007782,3.0298640727996826,5.607492923736572,3.7958080768585205,5.466293811798096,2.0467638969421387,3.795180320739746,1.4381003379821777,2.3504855632781982,3.175570249557495,2.53535795211792,1.464792251586914,3.1070964336395264,3.5854053497314453],"z":[0.34121426939964294,0.24093995988368988,0.4414463937282562,0.31718185544013977,0.2975441813468933,0.22917424142360687,0.2970060408115387,0.9142931699752808,0.22955217957496643,0.48786985874176025,0.5305377840995789,0.25873222947120667,0.45189791917800903,0.1381959468126297,0.2757710814476013,0.24145501852035522],"B":[-0.29526424407958984,-0.18304936587810516,0.10283660888671875,0.6906384825706482],"G":[-0.12062832713127136,-1.3285633325576782,-0.9791117310523987,-0.040161579847335815],"A":-0.6599221229553223,"base":[-0.41200610995292664,0.007058095186948776,0.01118769682943821,0.4732411801815033,0.01773005910217762,0.004378266166895628,0.004040081053972244,0.061657924205064774,0.015616144984960556,-0.23361261188983917,0.03052930347621441,0.03875940665602684,0.14982269704341888,-0.14117658138275146,-0.13590164482593536,-0.05198076739907265]},"relay_s3":{"r":[0.33269745111465454,0.31589770317077637,0.9677386283874512,0.9976223111152649,0.9853981733322144,0.8656202554702759,0.9890404343605042,0.8089438080787659,0.4043005704879761,0.7983243465423584,0.7508494257926941,0.31201785802841187,0.7902770638465881,0.9921349287033081,0.9299872517585754,0.746458888053894],"th":[-0.15397924184799194,0.47576358914375305,5.498365879058838,3.466541290283203,3.9592525959014893,1.1383806467056274,5.8645477294921875,6.5382866859436035,0.44176313281059265,0.4624473750591278,5.95246696472168,0.46611857414245605,-0.07901839166879654,3.989041328430176,1.1665343046188354,0.7290418744087219],"z":[0.062356095761060715,0.07711584866046906,0.3098432123661041,0.1769915521144867,0.031018424779176712,0.9934173822402954,0.3261137008666992,0.12644082307815552,0.13281218707561493,0.16113324463367462,0.15094253420829773,0.0997028648853302,0.14601562917232513,0.22341163456439972,0.8726708889007568,0.16486528515815735],"B":[-1.377458930015564,-0.03242550045251846,0.055104486644268036,0.830536425113678],"G":[-0.6493592262268066,-0.7241679430007935,-1.3531174659729004,-0.19842088222503662],"A":-0.18073557317256927,"base":[0.19012302160263062,-0.07990331202745438,-0.044118378311395645,-0.18363921344280243,0.22181525826454163,0.4787033200263977,0.12962287664413452,-0.5276217460632324,0.2878476083278656,0.6982497572898865,-0.7451297044754028,-0.5045868754386902,0.723605751991272,0.39743518829345703,-0.4045012891292572,-0.28268638253211975]},"bearing_s1":{"r":[0.6710078120231628,0.6731241941452026,0.5624721050262451,0.8515816330909729,0.8011407852172852,0.6140856742858887,0.9881046414375305,0.5268791913986206,0.5831643342971802,0.9382195472717285,0.8321279883384705,0.1896800845861435,0.9675621390342712,0.5305926203727722,0.6726924180984497,0.9634916186332703],"th":[1.8155773878097534,0.8406070470809937,4.144980430603027,4.161007404327393,1.7210445404052734,3.2412514686584473,4.732339859008789,2.7984349727630615,3.022087812423706,0.38300344347953796,6.188591003417969,0.6302889585494995,2.428088665008545,6.629151344299316,2.6528520584106445,1.4929629564285278],"z":[0.4325779974460602,0.6664488911628723,0.3919227421283722,0.3740754723548889,0.4573993980884552,0.6366388201713562,0.7203481793403625,0.19091494381427765,0.632924497127533,0.9800177812576294,0.9153834581375122,0.38364526629447937,0.6478539109230042,0.7837951183319092,0.21835117042064667,0.5610560178756714],"B":[-0.11953236907720566,-0.9798782467842102,0.2084231972694397,0.8156894445419312],"G":[0.9226784110069275,1.2707325220108032,-2.0549943447113037,0.584139347076416],"A":-0.29649820923805237,"bias":[-0.025418441742658615,0.05223133787512779,0.44293782114982605,0.11851133406162262,0.3805236220359802,0.1874222308397293,-0.07172588258981705,0.020752297714352608,0.13389647006988525,-0.23719651997089386,0.896880030632019,0.3895104229450226,0.8462401032447815,0.9741746783256531,-0.6532145142555237,0.34133991599082947],"gin":[[-2.123086929321289],[-2.589816093444824],[-1.3182258605957031],[0.4937455356121063],[0.3448179364204407],[-2.6066555976867676],[-1.5853967666625977],[0.718471109867096],[-2.480314254760742],[-2.8659534454345703],[-2.1125426292419434],[3.8541035652160645],[-1.5129436254501343],[-2.236572265625],[1.8944929838180542],[-1.088828682899475]],"ro":[[-0.06002167984843254],[0.10542070120573044],[-0.13755466043949127],[0.14639660716056824],[-0.10174082964658737],[-0.20845293998718262],[0.048829786479473114],[0.7024794816970825],[-0.3165520131587982],[0.04194282367825508],[-0.017377588897943497],[-0.36502841114997864],[0.04828588664531708],[0.18748162686824799],[0.164919912815094],[-0.08366892486810684]],"c":[0.21844041347503662]},"bearing_s2":{"r":[0.6599794626235962,0.4662140905857086,0.8622593879699707,0.06176387891173363,0.973202645778656,0.9972091317176819,0.7573703527450562,0.9924915432929993,0.548677921295166,0.9215761423110962,0.420614629983902,0.6371079683303833,0.9945545196533203,0.6104947328567505,0.8624154329299927,0.907789945602417],"th":[2.131741523742676,3.984133720397949,0.4439813494682312,4.5475993156433105,6.18655252456665,4.916820049285889,5.5781707763671875,3.2020459175109863,3.985771656036377,0.492654949426651,0.18521924316883087,3.0643393993377686,2.257192611694336,2.0439839363098145,4.427398681640625,4.507063388824463],"z":[0.9459046721458435,0.3957608938217163,0.6403121948242188,0.32110777497291565,0.8717902302742004,0.13428983092308044,0.0007356572896242142,0.9951615929603577,0.38560378551483154,0.6483208537101746,0.7237008213996887,0.17678678035736084,0.6423079967498779,0.002749598352238536,0.4946470856666565,0.44586169719696045],"B":[-0.9270349740982056,-0.8583801984786987,1.7789413928985596,-1.241335391998291],"G":[-1.4913500547409058,-0.8637047410011292,3.0665085315704346,-3.37663197517395],"A":-0.598656415939331,"bias":[0.03478288650512695,0.5062587857246399,0.3372211754322052,0.14052103459835052,0.003992590121924877,-0.7573851943016052,0.9105908870697021,0.14409403502941132,0.8236121535301208,0.21299518644809723,0.6104044318199158,1.1499642133712769,0.0865778774023056,-0.5353425145149231,-1.0821757316589355,-0.3653307259082794],"gin":[[0.16114984452724457],[-2.395054578781128],[-2.797344923019409],[-3.513122320175171],[-1.3093619346618652],[2.937279462814331],[2.9029760360717773],[-2.260894536972046],[-3.2471184730529785],[-0.39327484369277954],[-1.8849186897277832],[-3.3400135040283203],[0.8121733665466309],[2.557908058166504],[1.1876999139785767],[0.7674576640129089]],"ro":[[0.11776904761791229],[-0.05019095912575722],[0.21559485793113708],[0.23063024878501892],[0.7805207371711731],[0.016612514853477478],[0.20236214995384216],[-0.3792553246021271],[-0.2413053959608078],[-0.1281292587518692],[-0.37234747409820557],[0.07212025672197342],[0.17693965137004852],[0.15833093225955963],[0.44656985998153687],[-0.033412836492061615]],"c":[0.165442556142807]},"bearing_s3":{"r":[0.1261318325996399,0.19114962220191956,0.9615569114685059,0.993981659412384,0.2612510621547699,0.7572341561317444,0.8836373686790466,0.33688539266586304,0.4971758723258972,0.8249688744544983,0.36473602056503296,0.08678387105464935,0.4264008700847626,0.6149649620056152,0.8794020414352417,0.40099766850471497],"th":[-0.6015864014625549,1.7180397510528564,5.419843673706055,2.9126627445220947,2.503312110900879,1.7276668548583984,5.54782247543335,6.019133567810059,0.44610756635665894,1.5855902433395386,5.969738006591797,-0.199289470911026,-0.29239436984062195,3.4794535636901855,1.048916220664978,1.0017423629760742],"z":[0.30030152201652527,0.14328037202358246,0.9585174322128296,0.9523193836212158,0.1501806676387787,0.9873344898223877,0.8396809101104736,0.0037543808575719595,0.06545235961675644,0.03447520732879639,0.07954202592372894,0.26316455006599426,0.4039969742298126,0.40438416600227356,0.6525530815124512,0.3080965280532837],"B":[-1.4173756837844849,0.6041094064712524,-0.999898374080658,1.5870963335037231],"G":[-1.3472594022750854,0.22931689023971558,0.8647871017456055,-1.7602349519729614],"A":-0.42944109439849854,"bias":[-1.5427844524383545,0.32511982321739197,-0.22038282454013824,0.7962419390678406,1.1285450458526611,1.3561875820159912,-0.012472267262637615,-0.3794512450695038,0.47478947043418884,-0.04595702141523361,0.1919006109237671,-0.7349932193756104,-0.5173594951629639,-0.5041019916534424,0.3231581449508667,-0.6695953607559204],"gin":[[3.656222343444824],[-1.4146790504455566],[-5.413071632385254],[-0.5856554508209229],[-4.684333324432373],[-2.9281063079833984],[-1.8169726133346558],[-0.8663620352745056],[4.719995021820068],[-2.1907317638397217],[-1.1034975051879883],[-0.9271115660667419],[2.9613659381866455],[-0.4412272274494171],[0.3314124643802643],[2.4075000286102295]],"ro":[[0.46355363726615906],[-0.09155295044183731],[-0.1538490355014801],[0.12822325527668],[0.18606680631637573],[-0.07258698344230652],[0.29512766003608704],[-0.05534190312027931],[-0.49930572509765625],[0.15821677446365356],[-0.16942697763442993],[-0.041686050593853],[0.3052062690258026],[-0.15617163479328156],[0.15045438706874847],[0.41592419147491455]],"c":[0.38964948058128357]},"steer_s1":{"r":[0.9376866817474365,0.9637932777404785,0.5891218185424805,0.8580860495567322,0.9254310727119446,0.8598278760910034,0.9253465533256531,0.6129789352416992,0.5780032277107239,0.8184526562690735,0.8177938461303711,0.23986047506332397,0.9242942333221436,0.7679924368858337,0.9643139839172363,0.8901195526123047],"th":[2.0303189754486084,0.4999997615814209,4.910487174987793,3.930307388305664,2.0712521076202393,3.8050198554992676,3.98801851272583,2.547714948654175,2.897955894470215,-0.22636336088180542,6.086649417877197,0.47414568066596985,2.9827041625976562,5.878504753112793,3.6130363941192627,1.175501823425293],"z":[0.33750206232070923,0.8922392129898071,0.6366730332374573,0.6585581302642822,0.5599566698074341,0.6190885305404663,0.13325457274913788,0.21456699073314667,0.7770745158195496,0.8631690144538879,0.8405637145042419,0.16402333974838257,0.5923903584480286,0.24149085581302643,0.15902578830718994,0.5187141299247742],"B":[0.7875537872314453,-1.0459061861038208,0.34598681330680847,0.6459733247756958],"G":[0.5707100629806519,-0.8074818253517151,-0.12095992267131805,0.9630408883094788],"A":-0.29865705966949463,"bias":[-0.11657203733921051,-0.14325053989887238,0.050520531833171844,0.013217927888035774,-0.007571056950837374,0.4066826105117798,-0.6938929557800293,-0.3224644362926483,0.4727700650691986,0.12256467342376709,0.16331996023654938,-0.5022802948951721,-0.3115459680557251,-0.6562362313270569,-0.08490211516618729,-0.45429855585098267],"gin":[[-1.4810714721679688,-0.38840314745903015],[-1.5706074237823486,0.05623003840446472],[0.46438977122306824,-1.7307544946670532],[0.29500922560691833,2.370457649230957],[0.03385664522647858,-1.3213568925857544],[0.3975617289543152,13.686064720153809],[0.8260381817817688,-1.1976321935653687],[1.2181135416030884,2.735518217086792],[0.9685722589492798,-6.276111602783203],[-0.1000104546546936,4.604785919189453],[0.891804039478302,0.46015724539756775],[-1.7052470445632935,0.7025251984596252],[-0.4142298698425293,-1.370106816291809],[-2.7209765911102295,-5.24600076675415],[-0.10063476115465164,0.3787609338760376],[-0.9232569336891174,0.1342954784631729]],"ro":[[-0.010726462118327618],[0.07265979796648026],[0.03000250644981861],[-0.13782432675361633],[0.013257969170808792],[1.5378944873809814],[0.5250735878944397],[-0.4013006091117859],[-0.6336690187454224],[0.1373978853225708],[-0.20619715750217438],[-0.0972069725394249],[-0.24768640100955963],[-0.29847878217697144],[0.5375332236289978],[0.007972168736159801]],"c":[-0.03091306984424591]},"steer_s2":{"r":[0.8382601141929626,0.48040783405303955,0.8441278338432312,0.27913787961006165,0.5998497009277344,0.9393871426582336,0.6152206659317017,0.8837118148803711,0.7956593632698059,0.64694744348526,0.35483700037002563,0.5778376460075378,0.5557351112365723,0.5632363557815552,0.8334131240844727,0.9386650919914246],"th":[2.9190268516540527,4.4431233406066895,0.192085862159729,3.2476394176483154,5.531912326812744,3.8236899375915527,6.674638271331787,2.6765592098236084,3.6791234016418457,1.3130005598068237,0.4830400049686432,3.3395519256591797,1.7143036127090454,2.034672260284424,4.485414981842041,4.698082447052002],"z":[0.3475625216960907,0.6567942500114441,0.7787580490112305,0.4213813245296478,0.28443872928619385,0.21929988265037537,0.04978012293577194,0.7745983600616455,0.4820074439048767,0.5717592835426331,0.474464476108551,0.3285425901412964,0.07958163321018219,0.154218390583992,0.48799002170562744,0.5913349390029907],"B":[0.927757203578949,0.5965527892112732,-0.6775795817375183,0.21326889097690582],"G":[0.7480026483535767,1.7965019941329956,-0.6632426381111145,-0.27703458070755005],"A":-0.49292370676994324,"bias":[0.1729118376970291,0.3867581784725189,-0.17530310153961182,0.04248537868261337,0.1647636890411377,-0.3090728521347046,-0.0032076449133455753,-0.1627730429172516,0.15474285185337067,0.03213823214173317,-0.038010139018297195,0.3985316753387451,-0.06555724143981934,0.16252565383911133,1.1645928621292114,-0.040548309683799744],"gin":[[0.3914509117603302,-0.30838364362716675],[0.4384952187538147,0.8177411556243896],[0.33150914311408997,1.5603355169296265],[0.3391994833946228,0.16491392254829407],[-0.8497658371925354,0.24243029952049255],[-0.46071290969848633,-0.23165836930274963],[-0.007331042550504208,0.15092521905899048],[0.008908094838261604,0.2947094440460205],[0.4721720516681671,-2.6231472492218018],[0.17090463638305664,1.521913766860962],[-0.0292828269302845,-0.8523557186126709],[1.050363302230835,-4.530930042266846],[0.33011478185653687,-0.16761371493339539],[0.3603805601596832,12.587679862976074],[2.893423557281494,1.9464396238327026],[0.8775452971458435,0.7159398794174194]],"ro":[[0.2434137463569641],[-0.09468857198953629],[-0.04560250788927078],[0.2714597284793854],[0.08046845346689224],[0.331787109375],[0.2502174973487854],[-0.051114995032548904],[-0.10438966006040573],[0.2578888535499573],[0.07379894703626633],[-0.5312029123306274],[-0.5785837769508362],[1.6318272352218628],[0.24936352670192719],[-0.11401328444480896]],"c":[-0.050556350499391556]},"steer_s3":{"r":[0.036950673907995224,0.10594909638166428,0.8910112380981445,0.9197890758514404,0.213449627161026,0.7190222144126892,0.8765664100646973,0.2876625955104828,0.5342490673065186,0.7399244904518127,0.4451756775379181,0.43867141008377075,0.7100640535354614,0.49917957186698914,0.700950026512146,0.5087474584579468],"th":[1.4903489351272583,2.9949567317962646,4.698822021484375,2.961361885070801,3.032121181488037,1.3724356889724731,5.70491886138916,5.530872821807861,-0.027020294219255447,1.15268075466156,5.0199408531188965,0.5643629431724548,0.01240810751914978,3.879075288772583,0.8122589588165283,0.7299254536628723],"z":[0.24334202706813812,0.03657356649637222,0.871126651763916,0.7347061038017273,0.1029476523399353,0.8991780281066895,0.7928078770637512,0.06519381701946259,0.2672934830188751,0.044926028698682785,0.1191546842455864,0.25724416971206665,0.3703181743621826,0.4536231458187103,0.7201473712921143,0.39196765422821045],"B":[0.6041733622550964,0.43067091703414917,-0.7197685837745667,0.7956851124763489],"G":[-1.4761066436767578,-0.7700722217559814,0.6819671988487244,-1.0602370500564575],"A":-0.6644437909126282,"bias":[0.47599220275878906,0.9446601867675781,-0.13215698301792145,0.08036766201257706,0.4689275920391083,0.1933291256427765,0.3771481215953827,0.29217633605003357,-0.3169882297515869,-0.4324321746826172,-0.4347432255744934,-0.13856515288352966,-0.5291685461997986,-0.061961136758327484,-0.044318582862615585,-0.11289564520120621],"gin":[[2.8273298740386963,1.3940542936325073],[0.7697100043296814,0.7828035950660706],[-0.5544819235801697,-0.25880929827690125],[-0.10068217664957047,-0.417667955160141],[0.26314911246299744,-0.41734641790390015],[-0.2964399755001068,-2.652371406555176],[0.5665354132652283,-0.9266618490219116],[1.1064674854278564,9.569788932800293],[-0.5517655611038208,1.2568252086639404],[0.10335608571767807,0.6993001103401184],[0.4295489192008972,-0.16868750751018524],[0.07868047803640366,2.7137062549591064],[-2.0678396224975586,4.652853488922119],[0.17068608105182648,-14.233428001403809],[-0.06899593025445938,-0.7061535716056824],[0.05476952716708183,0.0616878904402256]],"ro":[[0.21281057596206665],[-0.30486029386520386],[-0.3415469229221344],[-0.24682006239891052],[-0.23723815381526947],[-0.06964712589979172],[0.13134239614009857],[0.8435806035995483],[-0.29199790954589844],[0.2243213802576065],[-0.4004365801811218],[-0.07833892107009888],[0.37304362654685974],[-1.2185198068618774],[0.14217433333396912],[-0.1285974085330963]],"c":[0.07794147729873657]}},"bugs":{"A":{"clock":"wave_invert_s3","wave":["wave_invert_s2"],"cord":["relay_s2"],"bearing":"bearing_s3","steer":"steer_s1","legs":3,"src":"arena_VC_ns4 mix 4: 15.0 food"},"B":{"clock":"wave_invert_s2","wave":["wave_invert_s2","wave_invert_s3"],"cord":["relay_s1"],"bearing":"bearing_s1","steer":"steer_s1","legs":2,"src":"arena_VC_ns8 mix 2: 13.2 food"},"C":{"clock":"wave_invert_s2","wave":["wave_invert_s2"],"cord":["relay_s1","relay_s3"],"bearing":"bearing_s3","steer":"steer_s2","legs":2,"src":"arena_VC_ns8 mix 0: 10.9 food"}},"source":"library/export_js.py: library/parts/*.pt (branch claude/part-library); bearing and steer shelved from the vision thread (PR 36)"});

// The all-library bug with twisted legs (library/arena.py stage DT, LOG 2026-12-08 14:20) in the browser: every part is a library part on
// the field port. Clock ring, wave chain, seek cell (two eyes), cord chain, a leg cell per leg, and on every leg a TWIST join: the leg's
// swing arrow is turned by the angle of an angle part's arrow, which multiplies the swing by the gain that the steer asks for.
// Optional: an antenna cell between the seek cell and the cord ((steer, feelers) -> steer), or the scanning antenna board (ScanAntenna).
// Parts: libbug_parts.json (library/export_libbug.py). Uses SEEBUG.Strip (seebug.js) and VBUG.eyes (vbug.js): load those first.
// Checked against Python by libbug_test.js (library/results/js_ref_lib_*.json).
(function (root) {
const SB = root.SEEBUG || (typeof require !== 'undefined' ? require('./seebug.js') : null);
const V = root.VBUG || (typeof require !== 'undefined' ? require('./vbug.js') : null);
let P = null;
const part = n => P.parts[n];
class Chain {                                        // compose.Chain
  constructor(pieces) { const slots = [null]; this.seg = [];
    pieces.forEach(([name, n], i) => { if (i) slots.push(null); for (let k = 0; k < n; k++) { this.seg.push(slots.length); slots.push(part(name)); } });
    this.st = new SB.Strip(slots); this.h = this.st.state(); this.prev = slots.map(() => [0, 0]); this.joins = this.st.fidx.filter(i => i > 0); }
  step(head) { const f = [head].concat(this.joins.map(i => this.prev[i - 1])); this.prev = this.st.step(this.h, f); return this.seg.map(i => this.prev[i][0]); }
}
class Ring {                                         // compose.Ring
  constructor(name, n) { const slots = [null, ...Array(n).fill(part(name))]; this.st = new SB.Strip(slots, true); this.st.materialSlots = slots; this.n = n; this.L = n + 1; this.h = this.st.state(); this.prev = new Array(n + 1).fill([0, 0]); this.t = 0; }
  step() { const f = this.t < this.L ? [Math.sin(Math.PI * this.t / this.L), 0] : this.prev[this.n]; this.t++; this.prev = this.st.step(this.h, [f]); return this.prev[0][0]; }
}
class Cell {                                         // compose.Cell: slots from the part's metadata ('F' = field slice); one state per copy
  constructor(name) { const c = P.cells[name]; this.name = name; this.outs = c.outs; this.st = new SB.Strip(c.slots.map(s => s === 'F' ? null : part(name))); }
  state() { return this.st.state(); }
  step(h, fields) { return this.st.step(h, fields); }    // -> arrows of every slice
}
class PairCell {                                     // library/antscan.py PairCell: a cell run as a mirror pair, out = (g(f) - g(mirror f)) / 2
  constructor(name) { this.c = new Cell(name); this.h = [this.c.state(), this.c.state()]; }
  step(fields) { const m = fields.map(f => [-f[0], f[1]]), a = this.c.step(this.h[0], fields)[this.c.outs[0]][0], b = this.c.step(this.h[1], m)[this.c.outs[0]][0]; return 0.5 * (a - b); }
}
class ScanAntenna {                                  // library/antscan.py Board: feeler arrows -> mean + mirror join -> HOLD -> commit (hand rule) -> OVERRIDE
  // Feelers pivot at the head, swept by the bug's own clock: phi = +-base + scan * clock (in phase). Each feeler reports 1 - (distance to
  // the first contact) / length, written as the arrow t (sin phi, cos phi) (lateral, forward; left > 0). Trained parts: hold, override.
  constructor(name) { const d = P.scans[name]; this.name = name; this.d = d; this.hold = new PairCell(d.hold); this.ov = new PairCell(d.override); this.hp = 0; this.cp = 0; this.hm = 0; this.dir = 0; }
  angles(c) { return [this.d.base + this.d.scan * c, -this.d.base + this.d.scan * c]; }
  step(s, ar) {
    const u = [-(ar[0][0] + ar[1][0]) / 2, (ar[0][1] + ar[1][1]) / 2];
    const hn = this.hold.step([[u[1], 0]]), side = u[0], m = this.hp; this.hp = Math.max(0, hn);
    this.hm = m; if (m < 0.04) this.dir = 0; else if (this.dir === 0) this.dir = side >= 0 ? 1 : -1;      // commit: hand-written (no school met its bar yet)
    const c = this.dir ? this.dir * Math.min(1, 0.3 + 1.4 * m) : 0;
    const out = this.ov.step([[s, 0], [this.cp, 0]]); this.cp = c; return out; }
}
const turn = (m, u) => { const ph = Math.atan2(u[1], u[0]), c = Math.cos(ph), s = Math.sin(ph); return [c * m[0] - s * m[1], s * m[0] + c * m[1]]; };   // port.turn with a control arrow
class Brain {
  // bug: a name in libbug_parts.json (A, B, C) or a spec { clock, wave: [..], seek | seer: { bearing, steer }, cord: [..], legs: [..] | 'old:<seed>', twist | null }
  // (the general composer of library/compose.py; the evolution arena builds its bugs this way). seer parts come from seebug_parts.json,
  // old legs (the first volume bug's leg part, plain-number ports) from vbug_parts.json.
  constructor(bug = 'A', ns = 4, antenna = null) { const d = typeof bug === 'string' ? P.bugs[bug] : bug; this.bug = typeof bug === 'string' ? bug : (d.name || 'spec'); this.kind = 'libbug'; this.d = d; this.t = 0; this.antenna = antenna;
    this.clock = new Ring(d.clock, P.consts.CLOCK_N); this.setAntenna(antenna);
    if (d.seer) this.seer = new SB.Seer(d.seer.bearing, d.seer.steer, d.seer.N || 12); else { this.seek = new Cell(d.seek); this.hs = this.seek.state(); }
    this.oldLegs = typeof d.legs === 'string'; if (this.oldLegs) { const leg = V.parts.leg[d.legs.slice(4)], NS = V.parts.consts.LEG_NSLICE; this.legL = new V.Ribbon([leg], new Array(NS).fill(0)); this.legR = new V.Ribbon([V.reflect(leg)], new Array(NS).fill(0)); }
    this.c_prev = [0, 0]; this.s_prev = [0, 0]; this.cells = {}; this.tw = d.twist ? new Cell(d.twist) : null; this.resize(ns); }
  cell(n) { return this.cells[n] || (this.cells[n] = new Cell(n)); }
  resize(ns) {                                       // chains cut into pieces of 4 slices, parts used in turn; legs list used in turn along the body
    const PIECE = P.consts.PIECE, cuts = []; for (let i = 0; i < Math.floor(ns / PIECE); i++) cuts.push(PIECE); if (ns % PIECE) cuts.push(ns % PIECE); this.ns = ns;
    this.wave = new Chain(cuts.map((n, i) => [this.d.wave[i % this.d.wave.length], n])); this.cord = new Chain(cuts.map((n, i) => [this.d.cord[i % this.d.cord.length], n]));
    const oL = this.hl || [], oT = this.ht || [];
    if (this.oldLegs) { this.legs = null; this.hl = Array.from({ length: 2 * ns }, (_, i) => oL[i] || this.legL.state()); }
    else { this.legs = Array.from({ length: 2 * ns }, (_, i) => this.d.legs[i % this.d.legs.length]); this.hl = this.legs.map((n, i) => oL[i] && oL[i].n === n ? oL[i] : Object.assign(this.cell(n).state(), { n })); }
    this.ht = this.tw ? Array.from({ length: 2 * ns }, (_, i) => oT[i] || this.tw.state()) : null; if (this.bend) this.setBend(true); }
  setAntenna(name) { this.antenna = name; this.scan = name && P.scans && P.scans[name] ? new ScanAntenna(name) : null; this.ant = name && !this.scan ? new Cell(name) : null; this.ha = this.ant ? this.ant.state() : null; }
  feelAngles() { return this.scan ? this.scan.angles(this.c_prev[0]) : [0.5, -0.5]; }   // where the feelers point now (the clock value of the last tick, as Python)
  setBend(on) { this.bend = on ? new Bender(this.ns - 1, P.consts.BENDCELL || P.consts.BENDCORD) : null; }   // turn by bending (library/bendsteer.py, arm leaky; before 12-09 09:08 arm joint)
  setReverse(on) { this.reverse = !!on; }
  setMemory(on) { this.mem = on && P.parts.bit_ring_b4_s2 ? new MemMap() : null; return !!this.mem; }   // the place memory (MemMap below)
  setDanger(adderSeed, gain = 1.5) { this.danger = this.seer && adderSeed ? new DangerSeer(this.seer, adderSeed, gain) : null; return !!this.danger; }   // the danger eye (needs the eye ring)
  reset() {}
  eyes(head, th, food) { return this.seer ? SB.ringEyes(head, th, food, this.seer.N) : V.eyes(head, th, food); }
  step(eye, a, h, feel) {
    this.t++; const ns = this.ns, AMAX = P.consts.AMAX;
    this.eyeIn = eye; let s0 = this.danger ? this.danger.step(eye) : this.seer ? this.seer.step(eye) : this.seek.step(this.hs, [[eye[0], eye[1]]])[this.seek.outs[0]][0];
    if (this.scan) s0 = this.scan.step(s0, feel || [[0, 0], [0, 0]]);              // feel = the two feeler arrows
    else if (this.ant) s0 = this.ant.step(this.ha, [[s0, 0], feel || [0, 0]])[this.ant.outs[0]][0];
    const sseg = this.cord.step(this.s_prev); this.s_prev = [s0, 0];
    const c = this.clock.step(); const y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.s0 = s0; this.clockV = c; this.y = y; this.sseg = sseg; const act = []; this.gain = [];
    if (this.oldLegs) { const NS = V.parts.consts.LEG_NSLICE;      // compose.Brain with 'old:' legs: the first volume bug's leg ribbons, (wave, steer) not turned
      for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / V.parts.consts.AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL; act.push(R.step(this.hl[i], [x, x])[NS - 1].slice(0, 2)); }
      return act; }
    const rv = this.reverse ? -1 : 1, ls = (this.bend ? 0 : 1) * rv;   // reverse: each leg mirrored front to back; bending: the legs hear no steer (compose.Brain leg_steer 0)
    for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, side = i % 2 ? -1 : 1, L = this.cell(this.legs[i]), sk = sseg[k] * ls;
      const ar = L.step(this.hl[i], [[y[k] * side, sk * side], [rv * a[i] / AMAX, 2 * h[i] - 1]]), o = [ar[L.outs[0]][0], ar[L.outs[1]][0]];
      if (this.tw) { const u = this.tw.step(this.ht[i], [[sk * side, 0]])[this.tw.outs[0]]; o[0] = turn([o[0], 0], u)[0]; this.gain.push(Math.cos(Math.atan2(u[1], u[0]))); }
      if (rv < 0) o[0] = -o[0]; act.push(o); }
    return act;
  }
}
// ---------- turning by bending (library/bendsteer.py, ARM=joint; LOG 2026-12-09) ----------
// The steer bends the leading joint; every other joint's target is what its neighbour on the leading side bent one segment of travel
// ago, carried by a piece of the bend cord part (4 slices behind a field slice) that takes one tick per SEG / msub of travel. Walking
// backwards the tail leads. The odometer, the head gain and the joint servo are the only hand-written pieces.
// Since LOG 2026-12-09 09:08 (ARM=leaky) the piece is the trained FOLLOW cell (a leaky follower, library/follow_school.py), ticked
// BENDRATE times per segment of travel; a relay piece name still gives the old board (ARM=joint).
class JointCords {
  constructor(nj, name) { const p = part(name), cell = P.cells[name]; this.slots = cell ? cell.slots.map(c => c === 'F' ? null : p) : [null, p, p, p, p];
    this.oi = cell ? cell.outs[0] : 4; this.st = new SB.Strip(this.slots); this.nj = nj; this.h = Array.from({ length: nj }, () => this.st.state());
    this.out = new Array(nj).fill(0); this.odo = 0; this.msub = cell ? P.consts.BENDRATE : this.lag(); }
  lag() { const st = new SB.Strip(this.slots), h = st.state(); for (let t = 1; t < 40; t++) { const ar = st.step(h, [[0.8, 0]]); if (ar[4][0] > 0.4) return t; } return 5; }
  step(lead, b, fwd) {                                // lead: the leading joint's target / BMAX; b: bends / BMAX; fwd: signed travel (m) -> targets / BMAX
    this.odo += fwd; const d = P.consts.SEG / this.msub, nj = this.nj;
    while (Math.abs(this.odo) >= d) { const sg = this.odo > 0 ? 1 : -1; this.odo -= sg * d;
      for (let k = 0; k < nj; k++) { const src = sg > 0 ? (k ? b[k - 1] : lead) : (k < nj - 1 ? b[k + 1] : lead); this.out[k] = this.st.step(this.h[k], [[src, 0]])[this.oi][0]; } }
    return this.out;
  }
}
class Bender {
  constructor(nj, name) { this.nj = nj; this.tgt = new Array(nj).fill(0); this.jc = new JointCords(nj, name); this.G = 1; }
  act(s0, q, vf) {                                    // steer (> 0 = left), bends, forward speed -> bend velocities in [-1, 1] (Bender.act, arm joint)
    const C = P.consts, BM = C.BMAX, nj = this.nj, hh = Math.max(-1, Math.min(1, -this.G * s0)); this.tgt[0] = hh * BM;
    const out = this.jc.step(vf >= 0 ? hh : -hh, q.map(x => x / BM), vf * C.DT);
    if (vf >= 0) for (let k = 1; k < nj; k++) this.tgt[k] = out[k] * BM;
    else { for (let k = 0; k < nj - 1; k++) this.tgt[k] = out[k] * BM; this.tgt[nj - 1] = -hh * BM; }
    return this.tgt.map((x, k) => Math.max(-1, Math.min(1, (x - q[k]) / (C.VB * C.DT))));
  }
}
// ---------- the danger eye (docs/terrain/terrain.js addShore; LOG 2026-12-09 00:40): no new training ----------
// A second copy of the seer's trained bearing ring looks at DANGER points (water edges, pits) within a few metres instead of food. Its
// arrow goes through a HALF-TURN seam (away from the danger) and the shelf ARROW ADDER (fruit fly sum_avg_s1..3, ADDERS from
// docs/terrain/adders.js) adds it to the food arrow before the steer part: steer( adder( food arrow, seam(gain x danger arrow) ) ).
const JOIN = 0.3;                                    // joins scale arrows into the adder's trained range (|arrow| < 0.5) and back out
class Adder {                                        // library/density.DenseStrip [field a, sum part, field b], averaged links
  constructor(a) { this.a = a; this.i = Int32Array.from(a.W.i); this.j = Int32Array.from(a.W.j); this.w = Float64Array.from(a.W.w); this.h = new Float64Array(a.n); this.tmp = new Float64Array(a.n); }
  step(x, y) {
    const a = this.a, h = this.h, t = this.tmp, AL = root.ADDERS.ALPHA; t.fill(0); for (let k = 0; k < this.w.length; k++) t[this.i[k]] += this.w[k] * h[this.j[k]];
    for (let k = 0; k < a.n; k++) { if (a.isf[k]) h[k] = x[0] * a.fa[k][0] + x[1] * a.fa[k][1] + y[0] * a.fb[k][0] + y[1] * a.fb[k][1];
      else h[k] = (1 - AL) * h[k] + AL * Math.tanh(a.A[k] * h[k] + t[k] + a.base[k]); }
    let ox = 0, oy = 0; for (let k = 0; k < a.n; k++) if (a.sl[k] === 1) { ox += h[k] * a.rd[k][0]; oy += h[k] * a.rd[k][1]; }
    return [ox, oy];
  }
}
class DangerSeer {                                   // wraps an SB.Seer: food ring + danger ring -> seam -> adder -> steer (terrain addShore, same order)
  constructor(seer, adderSeed, gain) { this.s = seer; this.add = new Adder(root.ADDERS.seeds[adderSeed]); this.gw = gain; this.seed = adderSeed;
    this.he2 = seer.eye.state(); this.hm2 = seer.eye.state(); this.mw = [0, 0]; this.mIn = [0, 0]; this.danger = new Array(seer.N).fill(0); }
  ring(h1, h2, x) { const s = this.s, N = s.N, oa = s.eye.step(h1, x.map(v => [v])), ob = s.eye.step(h2, s.mi.map(i => [x[i]]));
    let mx = 0, my = 0; const o = []; for (let i = 0; i < N; i++) { o.push(0.5 * (oa[i][0] + ob[s.mi[i]][0])); const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); }
    return [o, [mx * 2 / N, my * 2 / N]]; }
  step(b) { const s = this.s, k = JOIN;
    const o2 = this.add.step([k * s.m[0], k * s.m[1]], [-k * this.gw * this.mw[0], -k * this.gw * this.mw[1]]);   // the half-turn seam is the minus sign
    this.mIn = [o2[0] / k, o2[1] / k];
    const st = s.st.step(s.hs, [this.mIn, this.mIn])[1][0];
    const [o, m] = this.ring(s.he, s.hm, b), [, mw] = this.ring(this.he2, this.hm2, this.danger); s.o = o; s.m = m; this.mw = mw;
    return st; }
}
// ---------- the place memory (memory/bitschool.py, docs/memory/; thread "Build memory skills", log 2026-12-09) ----------
// A map of trained RING BITS (bit_ring_b4_s2: a write slice inside a ring of 3 part slices, a mirror pair), one per 4 m cell, made when
// first written. Eating in a cell writes + for 3 ticks; arriving in a + cell and finding no food within 3 m writes - (hand rules: when to
// write). The bits hold by themselves; a cell is stepped only until it has settled (60 quiet ticks; it is then a fixed point to 1e-7).
// It is read back through the eye: every + cell farther than 4 m shines as dim food (MEM_G x (1 - d / MEM_R)) into the same eye ring.
class MemMap {
  constructor(name = 'bit_ring_b4_s2', cell = 4, n = 3) { this.cell = cell; this.n = n; this.st = new SB.Strip([null].concat(new Array(n).fill(part(name))), true); this.cells = new Map(); this.writes = 0; }
  key(x, y) { return Math.floor(x / this.cell) + ',' + Math.floor(y / this.cell); }
  at(x, y) { return this.cells.get(this.key(x, y)); }
  write(x, y, v, ticks = 3) { const k = this.key(x, y); let r = this.cells.get(k);
    if (!r) { r = { ha: this.st.state(), hb: this.st.state(), x: 0, w: 0, v: 0, quiet: 0, cx: (Math.floor(x / this.cell) + 0.5) * this.cell, cy: (Math.floor(y / this.cell) + 0.5) * this.cell }; this.cells.set(k, r); }
    r.w = ticks; r.v = v; r.quiet = 0; this.writes++; }
  step() { for (const r of this.cells.values()) { if (r.quiet >= 60) continue; const c = r.w > 0 ? r.v : 0;
    const a = this.st.step(r.ha, [[c, 0]]), b = this.st.step(r.hb, [[-c, 0]]); let m = 0; for (let i = 1; i <= this.n; i++) m += 0.5 * (a[i][0] - b[i][0]); r.x = m / this.n;
    if (r.w > 0) r.w--; else r.quiet++; } }
  eyes(head, th, N, R, g, near = 4) { const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
    for (const r of this.cells.values()) { if (r.x < 0.3) continue; const dx = r.cx - head[0], dy = r.cy - head[1], d = Math.hypot(dx, dy); if (d < near || d > R) continue;
      const b = g * (1 - d / R) * Math.min(1, r.x / 0.8), ang = Math.atan2(dy, dx) - th;
      for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], b * Math.exp(-dd * dd / (2 * acc * acc))); } }
    return out; }
}
function dangerEyes(head, th, pts, N, see) {         // vision.ring_eyes with its own range (terrain ringEyesR)
  const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
  for (const f of pts) { const dx = f[0] - head[0], dy = f[1] - head[1], near = Math.max(0, 1 - Math.hypot(dx, dy) / see), ang = Math.atan2(dy, dx) - th; if (!near) continue;
    for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], near * Math.exp(-dd * dd / (2 * acc * acc))); } }
  return out;
}
function load(parts) { P = parts; }
root.LIBBUG = { load, Brain, MemMap, Cell, Chain, Ring, turn, PairCell, ScanAntenna, Bender, JointCords, Adder, DangerSeer, dangerEyes, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.LIBBUG;
})(typeof window !== 'undefined' ? window : globalThis);

// Water creatures in the browser: a port of water/water.py (drag-only water), water/fish.py, water/octopus.py and water/crab.py.
// Every brain part is a shelf part run by LIBBUG (libbug.js: Strip, Chain, Ring, Cell) and SEEBUG (seebug.js: Seer); the crab is LIBBUG.Brain
// on VBUG.VMilli (the bug's walking body). Parts: water_parts.json (water/export_js.py). Checked against Python by water_test.js.
(function (root) {
const LB = root.LIBBUG || (typeof require !== 'undefined' ? require('../../walk/web/libbug.js') : null);
const SB = root.SEEBUG || (typeof require !== 'undefined' ? require('../../walk/web/seebug.js') : null);
const WC = { DT: 0.02, CN: 1.0, CT: 0.35, BMAX: 1.0, R_ARENA: 20, NFOOD: 10, EAT: 1.5, FAMP: 0.4 / 0.75, AMP: 0.4, GS: 0.12, NEYE: 12, CLOCK_N: 7 };
let P = null;

function solve3(A, b) {
  const M = A.map((r, i) => r.concat([b[i]]));
  for (let c = 0; c < 3; c++) { let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; } }
  const x = [0, 0, 0]; for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; } return x;
}
class Body {                                          // water.Body
  constructor(chains, headLen = 0.5, headW = 0.25, headCn = 1.0, fin = null) {
    this.chains = chains; this.nj = chains.map(c => c.n); this.headLen = headLen; this.headW = headW;
    this.head = [headLen / 2, 0, -headLen / 2].map(x => [[x, 0], [1, 0], headLen / 3, headCn * (1 + 2 * headW)]);
    this.fin = fin || chains.map(c => new Array(c.n).fill(1)); this.nose = [headLen / 2, 0]; this.reset(); }
  reset(x = 0, y = 0, th = 0) { this.x = x; this.y = y; this.th = th; this.bends = this.nj.map(n => new Array(n).fill(0)); this.prev = this.shape(); this.dist = 0; }
  shape(bends = this.bends) { const out = this.head.slice();
    this.chains.forEach((c, ci) => { let p = c.anchor.slice(), a = c.dir; for (let k = 0; k < c.n; k++) { a += bends[ci][k]; const t = [Math.cos(a), Math.sin(a)];
      out.push([[p[0] + t[0] * c.L / 2, p[1] + t[1] * c.L / 2], t, c.L, this.fin[ci][k] * WC.CN]); p = [p[0] + t[0] * c.L, p[1] + t[1] * c.L]; } }); return out; }
  world(p) { const c = Math.cos(this.th), s = Math.sin(this.th); return [this.x + c * p[0] - s * p[1], this.y + s * p[0] + c * p[1]]; }
  points() { return this.chains.map((c, ci) => { let p = c.anchor.slice(), a = c.dir; const pts = [this.world(p)];
    for (let k = 0; k < c.n; k++) { a += this.bends[ci][k]; p = [p[0] + c.L * Math.cos(a), p[1] + c.L * Math.sin(a)]; pts.push(this.world(p)); } return pts; }); }
  noseWorld() { return this.world(this.nose); }
  step(bends) {
    this.bends = bends.map(b => Array.from(b, v => Math.max(-WC.BMAX, Math.min(WC.BMAX, v)))); const nw = this.shape(), A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < nw.length; i++) { const p0 = this.prev[i][0], [p, t, L, cn] = nw[i], w = [(p[0] - p0[0]) / WC.DT, (p[1] - p0[1]) / WC.DT];
      const D = [[L * (WC.CT * t[0] * t[0] + cn * (1 - t[0] * t[0])), L * (WC.CT - cn) * t[0] * t[1]], [L * (WC.CT - cn) * t[0] * t[1], L * (WC.CT * t[1] * t[1] + cn * (1 - t[1] * t[1]))]];
      const J = [[1, 0, -p[1]], [0, 1, p[0]]], Fl = [0, 1].map(r => [0, 1, 2].map(c => D[r][0] * J[0][c] + D[r][1] * J[1][c])), Fw = [D[0][0] * w[0] + D[0][1] * w[1], D[1][0] * w[0] + D[1][1] * w[1]];
      for (let c = 0; c < 3; c++) { A[0][c] += Fl[0][c]; A[1][c] += Fl[1][c]; A[2][c] += p[0] * Fl[1][c] - p[1] * Fl[0][c]; }
      b[0] -= Fw[0]; b[1] -= Fw[1]; b[2] -= p[0] * Fw[1] - p[1] * Fw[0]; }
    const [U, V, W] = solve3(A, b); this.prev = nw; const c = Math.cos(this.th), s = Math.sin(this.th), vx = c * U - s * V, vy = s * U + c * V;
    this.x += vx * WC.DT; this.y += vy * WC.DT; this.th += W * WC.DT; this.dist += Math.hypot(vx, vy) * WC.DT; return [vx, vy, W]; }
}
function fish(n = 8, L = 0.25, tailFin = 3.0) { const fin = new Array(n).fill(1); fin[n - 1] = tailFin; return new Body([{ anchor: [-0.25, 0], dir: Math.PI, n, L }], 0.5, 0.25, 1.0, [fin]); }
function octopus(arms = 8, n = 6, L = 0.2, spread = 0.6, headLen = 0.6) {
  const ch = []; for (let i = 0; i < arms; i++) { const a = -spread + 2 * spread * i / (arms - 1); ch.push({ anchor: [-headLen / 2 + 0.05 * Math.cos(a), 0.12 * Math.sin(a)], dir: Math.PI + a, n, L }); }
  return new Body(ch, headLen, 0.35); }

class Muscles {                                       // finschool.FinMuscles: 'hand' glue or a fin cell per joint
  constructor(kind, n) { this.kind = kind; this.n = n; if (kind !== 'hand') { this.cell = new LB.Cell(kind); this.h = Array.from({ length: n }, () => this.cell.state()); } }
  step(y, s) { const out = new Array(this.n);
    for (let j = 0; j < this.n; j++) out[j] = this.kind === 'hand' ? WC.AMP * y[j] - WC.GS * s[j] : WC.FAMP * this.cell.step(this.h[j], [[y[j], s[j]]])[this.cell.outs[0]][0];
    this.out = out; return out; }
}
class FishBrain {                                     // fish.FishBrain
  constructor(spec, nj = 8) { this.spec = spec; this.nj = nj; this.clock = new LB.Ring(spec.clock, WC.CLOCK_N); this.wave = new LB.Chain([[spec.wave, nj]]); this.cord = new LB.Chain([[spec.cord, nj]]);
    this.seer = new SB.Seer(spec.bearing, spec.steer, WC.NEYE); this.mus = new Muscles(spec.muscle, nj); this.c_prev = [0, 0]; this.s_prev = [0, 0]; }
  step(eye) { const s0 = this.seer.step(eye), s = this.cord.step(this.s_prev); this.s_prev = [s0, 0]; const c = this.clock.step(), y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.y = y; this.s = s; this.s0 = s0; this.clockV = c; return [this.mus.step(y, s)]; }
}
class OctoBrain {                                     // octopus.OctoBrain: eight fish tails; left arms hear (y, s) through a mirror join
  constructor(spec, arms = 8, np_ = 6, spread = 0.6) { this.arms = arms; this.np = np_; this.clock = new LB.Ring(spec.clock, WC.CLOCK_N);
    this.wave = new LB.Chain([[spec.wave, 2 * np_]]); this.cord = new LB.Chain([[spec.cord, 2 * np_]]); this.seer = new SB.Seer(spec.bearing, spec.steer, WC.NEYE);
    this.left = []; for (let i = 0; i < arms; i++) { const a = -spread + 2 * spread * i / (arms - 1); for (let k = 0; k < np_; k++) this.left.push(a > 0); }
    this.mus = new Muscles(spec.muscle, arms * np_); this.c_prev = [0, 0]; this.s_prev = [0, 0]; }
  step(eye) { const s0 = this.seer.step(eye), s2 = this.cord.step(this.s_prev); this.s_prev = [s0, 0]; const c = this.clock.step(), y2 = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    const y = [], s = []; for (let i = 0; i < this.arms; i++) for (let k = 0; k < this.np; k++) { const j = i * this.np + k; y.push(this.left[j] ? -y2[2 * k] : y2[2 * k]); s.push(s2[2 * k]); }
    this.y = y2; this.s = s2; this.s0 = s0; this.clockV = c; const b = this.mus.step(y, s), out = []; for (let i = 0; i < this.arms; i++) out.push(b.slice(i * this.np, (i + 1) * this.np)); return out; }
}
const CRAB = { NS: 4, CLAW_L: 1.4, GRAB: 0.6, CLAW_RANGE: 1.9 };
function crabClaws(e, arrow) {                        // crab.claws: the eye arrow turns each claw (twist join), clipped about the crab's front
  const [c] = e.shape(e.q); let mx = 0, my = 0; c.forEach(p => { mx += p[0] / c.length; my += p[1] / c.length; }); const mid = e.world([mx, my]), fwd = e.th + Math.PI / 2;
  const ang = Math.hypot(arrow[0], arrow[1]) > 0.05 ? Math.atan2(arrow[1], arrow[0]) : Math.PI / 2;
  let rel = ang - Math.PI / 2 + Math.PI; rel = ((rel % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; rel = Math.max(-CRAB.CLAW_RANGE, Math.min(CRAB.CLAW_RANGE, rel));
  const sh = [], tips = []; for (const side of [-1, 1]) { const s = [mid[0] + 0.45 * Math.cos(fwd) + side * 0.35 * Math.cos(e.th), mid[1] + 0.45 * Math.sin(fwd) + side * 0.35 * Math.sin(e.th)];
    const a = fwd + rel; sh.push(s); tips.push([s[0] + CRAB.CLAW_L * Math.cos(a), s[1] + CRAB.CLAW_L * Math.sin(a)]); }
  return { mid, sh, tips, rel };
}
function ringEyes(p, th, food) { return SB.ringEyes(p, th, food, WC.NEYE); }
function load(parts) { P = parts; LB.load(parts); }
root.WATER = { WC, CRAB, Body, fish, octopus, Muscles, FishBrain, OctoBrain, crabClaws, ringEyes, load, solve3, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.WATER;
})(typeof window !== 'undefined' ? window : globalThis);

WATER.load({"consts":{"CLOCK_N":7,"PIECE":4,"AMAX":0.6},"parts":{"wave_invert_s2":{"r":[0.5391290187835693,0.7609331607818604,0.6935469508171082,0.702297031879425,0.6358703970909119,0.7969791293144226,0.6072126030921936,0.9134494066238403,0.7703604698181152,0.618285596370697,0.5549436807632446,0.8691471219062805,0.8644335865974426,0.8310326933860779,0.8492216467857361,0.8861565589904785],"th":[1.2725825309753418,3.452838897705078,-0.334326833486557,3.67649245262146,5.898974418640137,3.604572296142578,5.774966716766357,1.7314152717590332,3.4505484104156494,-0.042311061173677444,-0.2087736427783966,3.5008840560913086,-0.5758063197135925,1.8169925212860107,3.2231945991516113,3.139453172683716],"z":[0.39819586277008057,0.40646183490753174,0.4780769646167755,0.41699904203414917,0.49827635288238525,0.3475399613380432,0.06608988344669342,0.7785957455635071,0.3655273914337158,0.375963032245636,0.5202979445457458,0.33588626980781555,0.5411991477012634,0.08279279619455338,0.4438105523586273,0.4186384081840515],"B":[-0.384836345911026,-0.2343624383211136,-0.5686807632446289,-0.8738040924072266],"G":[-0.6287679672241211,0.022912941873073578,0.7038619518280029,0.8380089998245239],"A":-0.18501929938793182,"base":[-2.477509021759033,1.3838435411453247,0.670872688293457,-0.974827766418457,0.5412884950637817,-1.2175524234771729,2.651163101196289,2.343088150024414,1.5928348302841187,-1.3208214044570923,-0.3138881027698517,0.7216469645500183,0.05791628360748291,1.9753824472427368,-0.3206597864627838,-0.6618165373802185]},"wave_invert_s3":{"r":[0.3556910455226898,0.6318146586418152,0.6799209713935852,0.8874863386154175,0.8055352568626404,0.5617571473121643,0.9635552763938904,0.5151785612106323,0.5865258574485779,0.7128668427467346,0.6139141917228699,0.47299692034721375,0.6948443651199341,0.7966467142105103,0.4759122431278229,0.6716554164886475],"th":[-0.13091371953487396,3.7204504013061523,3.930730104446411,2.6598191261291504,3.241976737976074,1.1668486595153809,4.953224182128906,6.424929141998291,0.32789820432662964,0.593517541885376,6.421815872192383,0.43856850266456604,0.4858596622943878,2.6936490535736084,1.2600877285003662,0.4878811240196228],"z":[0.13676151633262634,0.08245547860860825,0.08033335208892822,0.4820990264415741,0.1761840432882309,0.9756670594215393,0.8809898495674133,0.06563004106283188,0.18774549663066864,0.22600498795509338,0.0976855531334877,0.24291908740997314,0.19629119336605072,0.4104606807231903,0.9118269085884094,0.2353425920009613],"B":[-0.6590925455093384,0.07096228748559952,-0.7709839344024658,-0.6837437152862549],"G":[-0.7802138924598694,-0.1399090588092804,0.8226445913314819,0.8549429774284363],"A":-0.15328145027160645,"base":[0.9597427845001221,1.5131256580352783,-1.0579099655151367,0.1377788484096527,0.4159351587295532,-0.5979881882667542,-0.20427106320858002,-0.7062143683433533,1.2338844537734985,1.1457372903823853,1.102668285369873,-1.3730731010437012,-0.7535359859466553,0.1882561296224594,1.9117684364318848,-1.7498747110366821]},"wave_body_avg_s2":{"r":[0.8682029247283936,0.8633530139923096,0.9334650635719299,0.8074391484260559,0.9502569437026978,0.8856155276298523,0.911855161190033,0.8669105768203735,0.8631001710891724,0.9018120765686035,0.7725945711135864,0.879067599773407,0.9390338063240051,0.9638209342956543,0.8434467911720276,0.871894359588623],"th":[2.3019888401031494,3.4506709575653076,-0.34314897656440735,3.446033239364624,6.3970770835876465,3.417832136154175,5.615767002105713,3.4659156799316406,3.495239496231079,-0.23972702026367188,0.04193821921944618,3.402780532836914,2.0571839809417725,1.7791396379470825,3.3728444576263428,3.311767578125],"z":[0.7125603556632996,0.3650747537612915,0.28929197788238525,0.38758882880210876,0.2563534379005432,0.3837210237979889,0.27386409044265747,0.531738817691803,0.28089502453804016,0.27494779229164124,0.24835126101970673,0.26491543650627136,0.6125766634941101,0.02102789655327797,0.3591703772544861,0.255551278591156],"B":[-0.16654135286808014,0.0016003621276468039,0.14859600365161896,0.5449587106704712],"G":[0.26782864332199097,-0.3456428050994873,-0.11475823074579239,-0.7198330163955688],"A":-0.6815053820610046,"base":[0.00958666019141674,0.011167462915182114,-0.0003880807780660689,-0.0014043685514479876,-0.008205810561776161,0.01379051711410284,0.00406929524615407,0.029261291027069092,-0.012455007992684841,0.020015673711895943,-0.004969684407114983,-0.01351393386721611,0.0045205531641840935,-0.002303516725078225,-0.008474443107843399,0.009793909266591072]},"relay_avg_s3":{"r":[0.8048239350318909,0.8845952749252319,0.9863200783729553,0.9964159727096558,0.8214061856269836,0.9784804582595825,0.9873773455619812,0.8217234015464783,0.8159088492393494,0.8424654006958008,0.9436895251274109,0.831034779548645,0.9419882893562317,0.9839262366294861,0.9750461578369141,0.8303160071372986],"th":[0.30002301931381226,3.228067636489868,5.453543186187744,3.1006126403808594,3.5689332485198975,1.448687195777893,5.457104682922363,6.546462059020996,0.33036869764328003,0.3119049072265625,5.457130432128906,0.31609949469566345,-0.8043972253799438,3.5735983848571777,1.4059538841247559,0.2353401631116867],"z":[0.25019779801368713,0.13961161673069,0.3635903596878052,0.13972143828868866,0.12340401113033295,0.9850747585296631,0.3708172142505646,0.23838584125041962,0.17706869542598724,0.2535229027271271,0.3553621470928192,0.21329782903194427,0.36267828941345215,0.13783793151378632,0.9498976469039917,0.21395105123519897],"B":[-0.2541368901729584,0.046854205429553986,0.06840088963508606,0.6601771116256714],"G":[0.08763113617897034,-0.4636973440647125,-0.38472744822502136,-0.5981531739234924],"A":-0.9158145189285278,"base":[0.015427600592374802,-0.014328237622976303,-0.008372809737920761,-0.009484129026532173,0.021707912907004356,0.003525611711665988,0.013002595864236355,-0.013001126237213612,0.01128428615629673,-0.004122133832424879,0.009049635380506516,0.010010347701609135,-0.011326227337121964,-0.0046102553606033325,-0.027444656938314438,-0.00830817874521017]},"leg_s2":{"r":[0.2920421361923218,0.9901424050331116,0.323912113904953,0.6957371830940247,0.698371410369873,0.6306526064872742,0.9342356324195862,0.5341307520866394,0.5318495035171509,0.181834876537323,0.45050790905952454,0.5914534330368042,0.7711989879608154,0.24823495745658875,0.6121935844421387,0.5381602644920349],"th":[-0.2513319253921509,4.3446879386901855,0.09048688411712646,3.78436541557312,5.38145112991333,3.41218900680542,5.5840163230896,2.0891458988189697,3.555218458175659,1.9690344333648682,-0.46251925826072693,3.4338245391845703,2.5576260089874268,2.4589569568634033,3.6865601539611816,3.547769069671631],"z":[0.6680547595024109,0.621385395526886,0.7480288743972778,0.4187619388103485,0.7568257451057434,0.21299560368061066,0.04732463136315346,0.873498260974884,0.24052724242210388,0.008671528659760952,0.4138452410697937,0.6161827445030212,0.06359311193227768,0.0546034574508667,0.5667412281036377,0.259500652551651],"B":[-1.2923882007598877,1.5519291162490845,-0.3707890808582306,-0.015514874830842018],"G":[-0.5889633893966675,-0.47566843032836914,2.731527328491211,-5.170871257781982],"A":-0.8787880539894104,"base":[-0.12733027338981628,1.0791105031967163,0.2479550838470459,-1.9701868295669556,-0.12135995179414749,-0.8557714819908142,0.0834912657737732,-0.329571932554245,1.0411980152130127,-0.9141538143157959,-0.12005236744880676,1.6056151390075684,1.0847052335739136,-1.1144976615905762,-1.3158506155014038,0.20383714139461517]},"leg_s3":{"r":[0.0003710832097567618,0.33978939056396484,0.5266283750534058,0.9873080849647522,0.3639187216758728,0.4070797562599182,0.9794147610664368,0.23757101595401764,0.4499267041683197,0.9462749361991882,0.6411629915237427,0.3126448392868042,0.6836888790130615,0.682513952255249,0.40842586755752563,0.5752689242362976],"th":[-0.0015904654283076525,2.429191827774048,4.310695171356201,3.014619827270508,2.694392442703247,0.5017554759979248,5.389057159423828,6.1367974281311035,0.6296017169952393,0.22748100757598877,5.8037333488464355,-0.5642882585525513,-0.10902644693851471,3.4083645343780518,2.5857183933258057,0.29017117619514465],"z":[0.08505788445472717,0.04040498286485672,0.7665820121765137,0.7438647747039795,0.0015891781076788902,0.9967503547668457,0.6357061266899109,7.586192077724263e-05,0.23501169681549072,0.14433197677135468,0.24670083820819855,0.3119204044342041,0.25529205799102783,0.4771738350391388,0.8440914750099182,0.3172776699066162],"B":[-2.3825721740722656,1.9368140697479248,-2.181959390640259,1.1786079406738281],"G":[-1.7872350215911865,-1.8441338539123535,0.7159896492958069,-0.15239457786083221],"A":0.5887784361839294,"base":[-0.08647120743989944,0.22985604405403137,-0.9813151359558105,-0.6556440591812134,-0.7317940592765808,-0.5561103224754333,-1.3504211902618408,-0.36200955510139465,-1.9250555038452148,1.1488769054412842,0.32502204179763794,3.839097499847412,-0.7080333828926086,0.6368663907051086,0.4715839922428131,-1.6735668182373047]},"angle_s2":{"r":[0.808758020401001,0.8614562749862671,0.5551440715789795,0.6631003618240356,0.5501191020011902,0.8194587230682373,0.23451124131679535,0.6836268901824951,0.6716159582138062,0.14372293651103973,0.2938927412033081,0.7825751304626465,0.7190760374069214,0.5868586301803589,0.6723933219909668,0.9263041019439697],"th":[2.4201319217681885,4.650043487548828,-0.7041795253753662,2.297790050506592,5.534345626831055,3.40343976020813,6.72357177734375,3.294071674346924,3.4166741371154785,0.8962609171867371,1.0453523397445679,2.414155960083008,2.3576250076293945,1.9066530466079712,4.5312819480896,4.8559889793396],"z":[0.3870721757411957,0.282477468252182,0.39844298362731934,0.3348085582256317,0.3964749872684479,0.343883752822876,0.005243963096290827,0.9108631610870361,0.48479318618774414,0.24113716185092926,0.9042549729347229,0.3672218918800354,0.34659820795059204,0.15206661820411682,0.4884122908115387,0.500687837600708],"B":[-0.4306621551513672,0.9004810452461243,-0.6180068850517273,-1.8599765300750732],"G":[1.1820334196090698,0.3404267728328705,1.2739763259887695,1.5429790019989014],"A":-0.5514383316040039,"base":[-0.9819020628929138,0.046426765620708466,0.614928126335144,-0.1687486618757248,0.6582828164100647,-1.7960175275802612,1.252299427986145,-1.2089182138442993,-1.3116933107376099,1.4164644479751587,0.7953872680664062,-0.18859151005744934,-0.1674429029226303,0.28327053785324097,-0.3489501178264618,-0.4622388482093811]},"angle_s3":{"r":[0.013784204609692097,0.215546116232872,0.9366623163223267,0.9785853624343872,0.23708553612232208,0.737066388130188,0.935412585735321,0.35221797227859497,0.24233292043209076,0.8743690252304077,0.7377995848655701,0.24716931581497192,0.7872939109802246,0.8575918674468994,0.5724683403968811,0.4287148118019104],"th":[1.145810604095459,2.661511182785034,4.630028247833252,3.4954540729522705,2.4938340187072754,0.7536768317222595,5.502680778503418,5.473142623901367,2.299828052520752,0.4137336015701294,5.396066665649414,-0.7458872199058533,-0.872211217880249,4.374967575073242,1.113081693649292,0.8153868913650513],"z":[0.28415387868881226,0.07041312009096146,0.6361257433891296,0.936056911945343,0.08285681903362274,0.9808016419410706,0.7500857710838318,0.024422867223620415,0.13557761907577515,0.10864753276109695,0.04714253172278404,0.2895808219909668,0.0799669474363327,0.5517652034759521,0.9210307598114014,0.37981927394866943],"B":[-1.0884335041046143,0.8212168216705322,-1.9783453941345215,2.6531126499176025],"G":[-1.475524663925171,0.9448063969612122,1.9695930480957031,-0.08327672630548477],"A":0.23542235791683197,"base":[0.7249794006347656,-0.920777440071106,-0.9432769417762756,-0.8211060166358948,-0.828961193561554,1.4345908164978027,1.687322974205017,0.24574434757232666,0.04368962347507477,1.6297802925109863,0.5567777156829834,0.9058241248130798,0.6634479761123657,-1.0179144144058228,1.3233778476715088,1.167762041091919]},"fin_sup_s1":{"r":[0.9377959370613098,0.8853337168693542,0.7869946956634521,0.7199141383171082,0.9323163032531738,0.8476746082305908,0.9729211926460266,0.6171885132789612,0.5723855495452881,0.89414381980896,0.8657204508781433,0.44878220558166504,0.9627282023429871,0.5620592832565308,0.9399094581604004,0.9356347918510437],"th":[2.382110834121704,-0.13971661031246185,3.707266092300415,3.2686445713043213,2.2046918869018555,3.0783843994140625,3.4447977542877197,2.6484267711639404,2.550907611846924,-0.5981783866882324,6.433886528015137,-0.388118177652359,2.6919775009155273,6.047243595123291,2.873243570327759,1.8699491024017334],"z":[0.4323118329048157,0.42810866236686707,0.7367452383041382,0.5925315618515015,0.47579288482666016,0.45055636763572693,0.5059218406677246,0.4077548682689667,0.49386894702911377,0.41000252962112427,0.540800929069519,0.3237430453300476,0.39390504360198975,0.32287538051605225,0.259099543094635,0.638023853302002],"B":[0.17923487722873688,-0.3050805926322937,0.1992514431476593,0.3532417416572571],"G":[0.5259738564491272,-0.316012978553772,-0.20660488307476044,-0.4328404664993286],"A":-0.40974053740501404,"base":[-0.0011271004332229495,-0.018733642995357513,0.027373865246772766,-0.05329105630517006,-0.022236624732613564,-0.023458926007151604,0.02673041634261608,-0.0032844101078808308,-0.04302361607551575,-0.025638019666075706,-0.01807045377790928,-0.0004302762681618333,-0.042270250618457794,0.015459761023521423,-0.0098280543461442,-0.012789302505552769]},"fin_sup_s2":{"r":[0.8018185496330261,0.8640986084938049,0.6758897304534912,0.6116839647293091,0.7082074284553528,0.96513432264328,0.7098947763442993,0.8361581563949585,0.8421275019645691,0.7390866875648499,0.5032229423522949,0.9511433839797974,0.9101862907409668,0.8400068283081055,0.9280610084533691,0.9330143332481384],"th":[2.6106057167053223,3.924107313156128,-0.38842400908470154,2.858996629714966,6.032550811767578,3.9958138465881348,6.091222286224365,1.4710687398910522,3.6895554065704346,2.6433663368225098,-0.3911040723323822,2.513509750366211,2.8558449745178223,2.5830342769622803,3.8111701011657715,3.464568614959717],"z":[0.3316517472267151,0.7708747982978821,0.22618553042411804,0.40469714999198914,0.22349552810192108,0.5843430161476135,0.08263383060693741,0.82309889793396,0.5069781541824341,0.31158486008644104,0.2284088134765625,0.1373969167470932,0.215525820851326,0.1680295169353485,0.6220057010650635,0.55678391456604],"B":[-0.0765039324760437,-0.1324259340763092,0.253937691450119,0.0718781128525734],"G":[0.3844270408153534,-0.27065110206604004,-0.2615964710712433,-0.290242999792099],"A":-0.552097499370575,"base":[-0.00672199297696352,0.009510483592748642,-0.022287437692284584,0.029380787163972855,0.05525293946266174,-0.029656095430254936,-0.05797380954027176,0.0029736103024333715,0.007284699007868767,-0.03523484244942665,0.01672498695552349,0.07209447771310806,-0.058051351457834244,-0.017877118661999702,0.00522313266992569,0.04386395961046219]},"fin_sup_s3":{"r":[0.3674689531326294,0.389122873544693,0.6293020844459534,0.8441585898399353,0.6046572327613831,0.8271481394767761,0.9415186047554016,0.7186387181282043,0.41937193274497986,0.8762117624282837,0.6864026784896851,0.25857701897621155,0.7783411741256714,0.6294170022010803,0.8022685050964355,0.8311681747436523],"th":[-0.4912528991699219,2.8334195613861084,2.836980104446411,1.9579343795776367,2.895723342895508,1.2595758438110352,4.600592136383057,5.854074001312256,0.31133994460105896,-0.1110304445028305,5.592682361602783,-0.2948084771633148,-0.3314889967441559,2.9890635013580322,1.1903730630874634,0.2547750771045685],"z":[0.17847466468811035,0.10672400146722794,0.25199514627456665,0.2648785710334778,0.055805087089538574,0.9673571586608887,0.3456842601299286,0.01614834927022457,0.33219096064567566,0.1064552292227745,0.06881406903266907,0.3036784529685974,0.10769090801477432,0.15408888459205627,0.8527827262878418,0.28573793172836304],"B":[-0.07967498153448105,-0.11884898692369461,0.04329148307442665,-0.06045524775981903],"G":[0.3258422017097473,-0.4323224723339081,-0.4344899356365204,0.11586301773786545],"A":-0.3713323771953583,"base":[0.0352802574634552,-0.023944295942783356,0.02072170190513134,-0.02183625102043152,0.0004852294223383069,-0.0013308310881257057,0.08900564163923264,0.005770881660282612,-0.010340124368667603,0.01658324897289276,0.019482141360640526,0.01520680170506239,0.0062263282015919685,0.014198040589690208,-0.006456262897700071,-0.027941100299358368]},"fin_es_s1":{"r":[0.9397843480110168,0.8837200999259949,0.7896547317504883,0.7209259271621704,0.9308256506919861,0.842415452003479,0.9734606146812439,0.6214053630828857,0.5676277875900269,0.8966103196144104,0.8617571592330933,0.455128014087677,0.9632028937339783,0.5624611377716064,0.9408085942268372,0.9357308149337769],"th":[2.3633930683135986,-0.10626112669706345,3.714928388595581,3.2949697971343994,2.1979997158050537,3.085474967956543,3.435175895690918,2.666289806365967,2.5514075756073,-0.6174111366271973,6.432402610778809,-0.3896659314632416,2.668836832046509,6.044129848480225,2.8353705406188965,1.8631492853164673],"z":[0.42891526222229004,0.42789793014526367,0.7421539425849915,0.5940539836883545,0.48001840710639954,0.4532166123390198,0.5108656287193298,0.40588271617889404,0.4966997504234314,0.409763902425766,0.5487129092216492,0.3234398663043976,0.39269015192985535,0.32816845178604126,0.2569452226161957,0.6381080746650696],"B":[0.1607963591814041,-0.2708129584789276,0.23763522505760193,0.3942115902900696],"G":[0.5420107245445251,-0.30661457777023315,-0.2014196217060089,-0.4379316568374634],"A":-0.39404523372650146,"base":[0.03765321150422096,-0.023045331239700317,0.017752764746546745,-0.04189860075712204,-0.01227604504674673,-0.0386023074388504,0.0003182583604939282,-0.005763068795204163,-0.03367207199335098,-0.025259610265493393,-0.019359078258275986,0.003391924547031522,-0.014395110309123993,-0.007051365450024605,-0.027312077581882477,-0.04838482290506363]},"fin_es_s2":{"r":[0.803598165512085,0.864913284778595,0.6695699095726013,0.6096563339233398,0.710975170135498,0.9652669429779053,0.709112286567688,0.8328511714935303,0.8410484790802002,0.7361294031143188,0.5030690431594849,0.9520015120506287,0.9100028276443481,0.8400816917419434,0.9293408989906311,0.9328122735023499],"th":[2.61153507232666,3.907771110534668,-0.3736766278743744,2.8615427017211914,6.032918453216553,4.0046610832214355,6.085141181945801,1.4807446002960205,3.693718194961548,2.6478111743927,-0.38589799404144287,2.5317225456237793,2.842531204223633,2.586045503616333,3.8126144409179688,3.4625227451324463],"z":[0.32507625222206116,0.7686612010002136,0.2293654978275299,0.4040250778198242,0.22271791100502014,0.5837097764015198,0.08137238770723343,0.8231294751167297,0.5110002756118774,0.3109244108200073,0.2303396463394165,0.13989607989788055,0.21863028407096863,0.16765381395816803,0.6244550347328186,0.5574487447738647],"B":[-0.05860675871372223,-0.10417820513248444,0.2880934178829193,0.09148168563842773],"G":[0.376028448343277,-0.27481377124786377,-0.2808198630809784,-0.2710116505622864],"A":-0.5413922071456909,"base":[-0.004958619363605976,0.011026297695934772,-0.026453711092472076,0.01398743037134409,0.0498439222574234,-0.027657480910420418,-0.05087995156645775,-0.0027003877330571413,0.013080495409667492,-0.03490264713764191,0.02348126843571663,0.0715547725558281,-0.08290701359510422,-0.03206776827573776,-0.010215629823505878,0.036836493760347366]},"fin_es_s3":{"r":[0.3665563464164734,0.3865872025489807,0.6286749839782715,0.8440256714820862,0.6052208542823792,0.8284039497375488,0.9415821433067322,0.7192694544792175,0.42153045535087585,0.8762978911399841,0.6833334565162659,0.2595309615135193,0.7782079577445984,0.6288898587226868,0.8027874827384949,0.8321443796157837],"th":[-0.501381516456604,2.840125560760498,2.833613395690918,1.9573112726211548,2.886057138442993,1.2527954578399658,4.594792366027832,5.860332012176514,0.30315738916397095,-0.12068444490432739,5.594044208526611,-0.284789502620697,-0.3369040787220001,2.984860420227051,1.1954807043075562,0.25529149174690247],"z":[0.17797228693962097,0.10703165084123611,0.25293782353401184,0.264323353767395,0.05594778060913086,0.9678348898887634,0.34787309169769287,0.01631627045571804,0.33025112748146057,0.10754136741161346,0.06874654442071915,0.3033975064754486,0.10778278112411499,0.15358775854110718,0.8537787795066833,0.28658387064933777],"B":[-0.07084472477436066,-0.09891059994697571,0.06196353957056999,-0.06516187638044357],"G":[0.31461676955223083,-0.4334195554256439,-0.44477608799934387,0.11488755792379379],"A":-0.3568383455276489,"base":[0.04284694045782089,-0.023994332179427147,0.016380786895751953,-0.008426926098763943,-0.002563327783718705,0.00156392902135849,0.0873471349477768,-0.005746763199567795,-0.002354356460273266,0.0176249872893095,0.013515399768948555,0.007588749285787344,0.0009415828390046954,0.00920278299599886,-0.0003667779383249581,-0.028114795684814453]},"wave_body_field_s1@1x":{"r":[0.8372994065284729,0.7339980006217957,0.7101227045059204,0.8007198572158813,0.88107830286026,0.9055843353271484,0.9104281067848206,0.9394552111625671,0.9763619303703308,0.9800000190734863,0.9800000190734863,0.9800000190734863,0.9560064077377319,0.9222140908241272,0.9131066799163818,0.8991888165473938],"th":[4.002148151397705,4.394847393035889,4.787546157836914,5.180245399475098,5.572944641113281,5.965643882751465,6.35834264755249,6.751041889190674,7.143740653991699,7.536439895629883,7.929139137268066,8.32183837890625,8.714536666870117,9.107236862182617,9.499935150146484,9.892634391784668],"z":[0.5813445448875427,0.7270516753196716,0.7411523461341858,0.6192886829376221,0.45511630177497864,0.39026176929473877,0.3986622393131256,0.3572120666503906,0.23081709444522858,0.13457128405570984,0.12172038853168488,0.18764248490333557,0.3029657006263733,0.36331281065940857,0.3650927245616913,0.42011940479278564],"B":[0.08681689947843552,-0.14753350615501404,0.11146824806928635,1.7231577634811401],"G":[-0.612318217754364,0.504856526851654,-0.3779105544090271,-2.196258783340454],"A":-1.6166232824325562,"base":[-0.04880642890930176,-3.184640884399414,-3.872342824935913,-1.4089672565460205,1.7079582214355469,2.5813944339752197,1.0156784057617188,-0.644770622253418,-0.521148681640625,0.7059344053268433,1.0482232570648193,0.005109071731567383,-0.757842481136322,0.27747631072998047,2.1885993480682373,2.4287848472595215]},"wave_body_field_s2@1x":{"r":[0.9787898659706116,0.9800000190734863,0.9800000190734863,0.9800000190734863,0.9718724489212036,0.9501182436943054,0.9465101361274719,0.943696916103363,0.9126570820808411,0.8420825004577637,0.804639458656311,0.8603893518447876,0.9212420582771301,0.9416983127593994,0.9423720836639404,0.9541200399398804],"th":[4.002148151397705,4.394847393035889,4.787546157836914,5.180245399475098,5.572944641113281,5.965643882751465,6.35834264755249,6.751041889190674,7.143740653991699,7.536439895629883,7.929139137268066,8.32183837890625,8.714536666870117,9.107236862182617,9.499935150146484,9.892634391784668],"z":[0.15192203223705292,0.07673554122447968,0.06101842597126961,0.10067451000213623,0.2126513123512268,0.32102108001708984,0.3466767370700836,0.38036495447158813,0.5216490030288696,0.6989126205444336,0.755394697189331,0.6574422717094421,0.4571603834629059,0.3275594115257263,0.2944127321243286,0.25201043486595154],"B":[0.07152444869279861,-0.10698763281106949,0.200556680560112,1.6623928546905518],"G":[0.055488985031843185,0.31548213958740234,-0.33364591002464294,-2.194573163986206],"A":-1.8761157989501953,"base":[0.8005906343460083,-0.4273621141910553,-1.0566295385360718,-0.1641637086868286,0.8536985516548157,0.20232939720153809,-1.7214739322662354,-2.4965715408325195,-0.5969706773757935,2.4852066040039062,3.6599342823028564,1.6846411228179932,-1.4100210666656494,-2.612877130508423,-1.2345342636108398,0.6233879327774048]},"wave_body_field_s3@1x":{"r":[0.970249354839325,0.9800000190734863,0.9800000190734863,0.9800000190734863,0.9548442959785461,0.9097391963005066,0.8990880250930786,0.8971877694129944,0.8522197008132935,0.7528062462806702,0.7012099027633667,0.7736846804618835,0.8625578284263611,0.8950116038322449,0.8992014527320862,0.9264666438102722],"th":[4.002148151397705,4.394847393035889,4.787546157836914,5.180245399475098,5.572944641113281,5.965643882751465,6.35834264755249,6.751041889190674,7.143740653991699,7.536439895629883,7.929139137268066,8.32183837890625,8.714536666870117,9.107236862182617,9.499935150146484,9.892634391784668],"z":[0.23386801779270172,0.15150153636932373,0.13882209360599518,0.19885201752185822,0.3073776662349701,0.3766109347343445,0.3892902731895447,0.433178186416626,0.5636520385742188,0.6996199488639832,0.7335526347160339,0.650174081325531,0.5071166157722473,0.417462557554245,0.38891899585723877,0.3380570411682129],"B":[0.04399556666612625,-0.10763120651245117,0.1842237263917923,1.6470098495483398],"G":[-0.4922358989715576,0.2691626250743866,-0.3828265070915222,-2.188669443130493],"A":-1.7336812019348145,"base":[-0.5941510200500488,0.7317489385604858,1.2425886392593384,0.15974101424217224,-0.8858004212379456,-0.07544815540313721,1.9582176208496094,2.5772006511688232,0.3326084613800049,-2.978686809539795,-4.071043014526367,-1.825189471244812,1.4465980529785156,2.6216416358947754,1.1694930791854858,-0.6124929785728455]}},"cells":{"leg_s2":{"slots":["F","P","P","F"],"outs":[1,2]},"leg_s3":{"slots":["F","P","P","F"],"outs":[1,2]},"angle_s2":{"slots":["F","P","P"],"outs":[1]},"angle_s3":{"slots":["F","P","P"],"outs":[1]},"fin_sup_s1":{"slots":["F","P","P"],"outs":[1]},"fin_sup_s2":{"slots":["F","P","P"],"outs":[1]},"fin_sup_s3":{"slots":["F","P","P"],"outs":[1]},"fin_es_s1":{"slots":["F","P","P"],"outs":[1]},"fin_es_s2":{"slots":["F","P","P"],"outs":[1]},"fin_es_s3":{"slots":["F","P","P"],"outs":[1]}},"bugs":{},"fins":["fin_sup_s1","fin_sup_s2","fin_sup_s3","fin_es_s1","fin_es_s2","fin_es_s3"],"fin_scores":{"fin_sup_s1":{"rmse_m0.5":0.1769,"rmse_m1.0":0.0271,"rmse_m2.0":0.0382,"rmse_m3.0":0.0276},"fin_sup_s2":{"rmse_m0.5":0.2684,"rmse_m1.0":0.0133,"rmse_m2.0":0.0382,"rmse_m3.0":0.0425},"fin_sup_s3":{"rmse_m0.5":0.1386,"rmse_m1.0":0.0182,"rmse_m2.0":0.0308,"rmse_m3.0":0.0345},"fin_es_s1":{"es":{"m0.5":4.057,"m1.0":4.555,"m2.0":4.44,"m3.0":4.488},"sup":{"m0.5":3.198,"m1.0":4.066,"m2.0":3.605,"m3.0":3.687},"hand":{"m0.5":3.291,"m1.0":4.128,"m2.0":3.881,"m3.0":3.762}},"fin_es_s2":{"es":{"m0.5":3.908,"m1.0":4.509,"m2.0":4.358,"m3.0":4.404},"sup":{"m0.5":3.72,"m1.0":4.248,"m2.0":3.595,"m3.0":3.633},"hand":{"m0.5":3.291,"m1.0":4.128,"m2.0":3.881,"m3.0":3.762}},"fin_es_s3":{"es":{"m0.5":3.707,"m1.0":4.53,"m2.0":4.261,"m3.0":4.218},"sup":{"m0.5":3.228,"m1.0":4.342,"m2.0":3.797,"m3.0":3.73},"hand":{"m0.5":3.291,"m1.0":4.128,"m2.0":3.881,"m3.0":3.762}}},"source":"water/export_js.py: library/parts/*.pt (fin cells from water/finschool.py)"});

const RES = @@AG:measurements:summary@@;
</script>
<script>
(function () {
const WA = WATER, WC = WA.WC, R = WC.R_ARENA, cv = document.getElementById('cv'), ctx = cv.getContext('2d'), bars = document.getElementById('bars'), bctx = bars.getContext('2d');
const probe = document.createElement('span'); probe.style.display = 'none'; document.body.appendChild(probe);
const css = n => { probe.style.color = `var(${n})`; return getComputedStyle(probe).color; };      // resolves light-dark() to a colour the canvas understands
let who = 'all', speed = 1, paused = false, rng = 1, world = null;
const musSel = document.getElementById('mus'), mixSel = document.getElementById('mix');
musSel.innerHTML = '<option value="hand">hand glue</option>' + WA.parts.fins.map(f => `<option value="${f}">${f.replace('fin_', 'fin ').replace('_s', ' seed ')}</option>`).join('');
const pref = WA.parts.fins.filter(f => f.startsWith('fin_es')); musSel.value = (RES.best_fin && WA.parts.fins.includes(RES.best_fin)) ? RES.best_fin : (pref[0] || WA.parts.fins[0] || 'hand');
const rand = () => { rng = (rng * 16807) % 2147483647; return (rng - 1) / 2147483646; };
const newFood = () => { const r = R * Math.sqrt(rand()), a = 2 * Math.PI * rand(); return [r * Math.cos(a), r * Math.sin(a)]; };
const waveSel = document.getElementById('wave');
function spec(i, m) { return { clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: waveSel.value === 'avg' ? 'wave_body_avg_s2' : `wave_body_field_s${i}@1x`, cord: 'relay_avg_s3', bearing: `bearing_s${i}`, steer: `steer_s${i}`, muscle: m }; }
function crabSpec(i) { const legs = [Array(7).fill('leg_s2').concat(['leg_s3']), ['leg_s3', 'leg_s2', 'leg_s3', 'leg_s2', 'leg_s3', 'leg_s2', 'leg_s3', 'leg_s2'], Array(7).fill('leg_s2').concat(['leg_s3'])][i - 1];
  return { clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: ['wave_invert_s3'], seer: { bearing: `bearing_s${i}`, steer: `steer_s${i}`, N: 12 }, cord: ['relay_avg_s3'], legs, twist: ['angle_s3', 'angle_s2', 'angle_s3'][i - 1] }; }
function build() {
  rng = 12345; const i = +mixSel.value, m = musSel.value, cs = [];
  if (who === 'all' || who === 'fish') { const b = WA.fish(); b.reset(-6, -4, 2 * Math.PI * rand()); cs.push({ kind: 'fish', body: b, brain: new WA.FishBrain(spec(i, m)), eaten: 0, trail: [] }); }
  if (who === 'all' || who === 'octo') { const b = WA.octopus(); b.reset(6, -5, 2 * Math.PI * rand()); cs.push({ kind: 'octo', body: b, brain: new WA.OctoBrain(spec(i, m)), eaten: 0, trail: [] }); }
  if (who === 'all' || who === 'crab') { const e = new VBUG.VMilli(4); e.reset(); e.pos = [0, 7]; e.th = 2 * Math.PI * rand(); cs.push({ kind: 'crab', body: e, brain: new LIBBUG.Brain(crabSpec(i), 4), eaten: 0, trail: [] }); }
  world = { t: 0, cs, food: Array.from({ length: who === 'all' ? 16 : WC.NFOOD }, newFood), ripples: [] };
}
function tick() {
  const w = world; w.t++;
  for (const c of w.cs) {
    let mouths;
    if (c.kind === 'crab') { const e = c.body, cl0 = WA.crabClaws(e, c.brain.seer ? c.brain.seer.m : [0, 0]), eye = WA.ringEyes(cl0.mid, e.th, w.food);
      e.step(c.brain.step(eye, e.a, e.h)); const r = Math.hypot(e.pos[0], e.pos[1]); if (r > R) e.pos = [e.pos[0] * R / r, e.pos[1] * R / r];
      c.claw = WA.crabClaws(e, c.brain.seer.m); mouths = c.claw.tips.map(p => [p, WA.CRAB.GRAB]); c.at = c.claw.mid; }
    else { const b = c.body, eye = WA.ringEyes(b.noseWorld(), b.th, w.food); b.step(c.brain.step(eye)); const r = Math.hypot(b.x, b.y); if (r > R) { b.x *= R / r; b.y *= R / r; }
      mouths = [[b.noseWorld(), WC.EAT]]; c.at = [b.x, b.y]; }
    for (let k = 0; k < w.food.length; k++) for (const [p, rad] of mouths) if (Math.hypot(w.food[k][0] - p[0], w.food[k][1] - p[1]) < rad) { c.eaten++; w.ripples.push([w.food[k][0], w.food[k][1], 0]); w.food[k] = newFood(); break; }
    if (w.t % 10 === 0) { c.trail.push(c.at.slice()); if (c.trail.length > 90) c.trail.shift(); }
  }
  w.ripples.forEach(r => r[2]++); w.ripples = w.ripples.filter(r => r[2] < 60);
}
// ---------------------------------------------------------------- drawing
let S = 1, O = [0, 0], CAM = [0, 0], ZOOM = 1;
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); S0 = Math.min(cv.width, cv.height) / (2 * R + 3);
  const rb = bars.getBoundingClientRect(); bars.width = Math.round(rb.width * d); bars.height = Math.round(rb.height * d); }
let S0 = 1;
const X = p => [O[0] + (p[0] - CAM[0]) * S, O[1] - (p[1] - CAM[1]) * S];
let PK = null;                                         // the owner's pyrography kit (docs/style/pyro.js), drawn in pixels
const px = pts => pts.map(X), Tn = (n, a) => Pyro.tint(n, a);
function fishDraw(c) {
  const b = c.body, pts = b.points()[0], body = px([b.world([0.25, 0]), b.world([0.02, 0])].concat(pts)), n = body.length;
  PK.tube(body, body.map((_, i) => Math.max(1.2, S * (0.24 - 0.19 * i / (n - 1)))), { wash: Tn('sea', 0.28), seed: 21 });
  const t = pts[pts.length - 1], p = pts[pts.length - 2], a = Math.atan2(t[1] - p[1], t[0] - p[0]), nn = [-Math.sin(a), Math.cos(a)];
  const fin = px([t, [t[0] + Math.cos(a) * 0.32 + nn[0] * 0.3, t[1] + Math.sin(a) * 0.32 + nn[1] * 0.3], [t[0] + Math.cos(a) * 0.2, t[1] + Math.sin(a) * 0.2], [t[0] + Math.cos(a) * 0.32 - nn[0] * 0.3, t[1] + Math.sin(a) * 0.32 - nn[1] * 0.3]]);
  PK.wash(g => { fin.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); }, 'sea', 0.3); PK.line(fin, { close: true, w: 1.3, seed: 5 });
  const h = X(b.world([0.04, 0])); PK.ball(h[0], h[1], 0.32 * S, { ry: 0.25 * S, rot: -b.th, wash: Tn('sea', 0.22), seed: 7 });
  for (const s of [1, -1]) { const e = X(b.world([0.14, 0.1 * s])); PK.knot(e[0], e[1], Math.max(1.4, S * 0.05)); }
}
function octoDraw(c) {
  const b = c.body; b.points().forEach((pts, i) => { const q = px(pts); PK.tube(q, q.map((_, k) => Math.max(0.8, S * (0.09 - 0.075 * k / (q.length - 1)))), { wash: Tn('plum', 0.25), seed: 30 + i, cap: false }); });
  const h = X(b.world([0.05, 0])); PK.ball(h[0], h[1], 0.55 * S, { ry: 0.37 * S, rot: -b.th, wash: Tn('plum', 0.3), seed: 9 });
  for (const s of [1, -1]) { const e = X(b.world([-0.1, 0.2 * s])); PK.knot(e[0], e[1], Math.max(1.4, S * 0.06)); }
}
function crabDraw(c) {
  const e = c.body, cl = c.claw || WA.crabClaws(e, [0, 0]), wl = [Math.cos(e.th), Math.sin(e.th)], fr = [-wl[1], wl[0]], mid = cl.mid;
  // legs: bug leg row k -> crab leg pair k front to back; the foot moves along the walking line by the leg's swing (LEG sin a); lifted feet drawn hollow
  for (let i = 0; i < 8; i++) { const k = i >> 1, side = i % 2 ? -1 : 1, acr = (0.5 - k) * 0.32, hip = [mid[0] + fr[0] * acr + wl[0] * side * 0.7, mid[1] + fr[1] * acr + wl[1] * side * 0.7];
    const ext = 0.75 + 0.55 * Math.sin(e.a[i]) * side, foot = [hip[0] + wl[0] * side * ext - fr[0] * (k - 1.5) * 0.25, hip[1] + wl[1] * side * ext - fr[1] * (k - 1.5) * 0.25];
    const knee = [(hip[0] + foot[0]) / 2 + fr[0] * 0.25 * (1 - e.h[i] * 0.5), (hip[1] + foot[1]) / 2 + fr[1] * 0.25 * (1 - e.h[i] * 0.5)];
    PK.leg(px([hip, knee, foot]), Math.max(1, S * 0.05), { wash: Tn('rust', 0.25), seed: 40 + i }); const f = X(foot);
    if (e.h[i] < 0.4) PK.knot(f[0], f[1], Math.max(1.4, S * 0.05)); else PK.circle(f[0], f[1], Math.max(1.6, S * 0.05), { w: 1 }); }
  cl.sh.forEach((s, j) => { const t = cl.tips[j], a = Math.atan2(t[1] - s[1], t[0] - s[0]), el = [s[0] + Math.cos(a) * 0.65 + fr[0] * 0.05, s[1] + Math.sin(a) * 0.65 + fr[1] * 0.05];
    PK.tube(px([s, el, t]), [S * 0.07, S * 0.09, S * 0.11], { wash: Tn('rust', 0.3), seed: 50 + j });
    for (const o of [-1, 1]) { const q0 = X(t), q1 = X([t[0] + Math.cos(a + o * 0.5) * 0.28, t[1] + Math.sin(a + o * 0.5) * 0.28]); PK.seg(q0[0], q0[1], q1[0], q1[1], { w: Math.max(1.2, S * 0.05), seed: 60 + j * 2 + o }); } });
  const q = X(mid); PK.ball(q[0], q[1], 0.85 * S, { ry: 0.55 * S, rot: -e.th, wash: Tn('rust', 0.3), seed: 13 });
  for (const s of [-1, 1]) { const ey = X([mid[0] + fr[0] * 0.5 + wl[0] * s * 0.22, mid[1] + fr[1] * 0.5 + wl[1] * s * 0.22]); PK.knot(ey[0], ey[1], Math.max(1.4, S * 0.06)); }
}
function draw() {
  const w = world; PK = PK || Pyro.kit(ctx);
  const one = w.cs.length === 1 ? w.cs[0].at || [0, 0] : null, tz = one ? 2.6 : 1; ZOOM += (tz - ZOOM) * 0.08; S = S0 * ZOOM; O = [cv.width / 2, cv.height / 2];
  const tc = one || [0, 0]; CAM = [CAM[0] + (tc[0] - CAM[0]) * 0.08, CAM[1] + (tc[1] - CAM[1]) * 0.08];
  PK.ground(cv.width, cv.height, 3); const c0 = X([0, 0]);
  PK.wash(g => g.arc(c0[0], c0[1], R * S, 0, 2 * Math.PI), 'sea', 0.16);
  for (let k = 0; k < 9; k++) { const pts = []; for (let x = -R; x <= R; x += 0.6) { const y = -R + (k + 0.5) * 2 * R / 9 + 0.35 * Math.sin(x * 0.7 + k * 1.3 + w.t * 0.01); if (x * x + y * y < R * R) pts.push(X([x, y])); }
    if (pts.length > 1) PK.line(pts, { w: 0.8, a: 0.18, seed: k + 1, ends: false }); }
  PK.circle(c0[0], c0[1], R * S, { w: 1.6, a: 0.7, seed: 2 });
  for (const r of w.ripples) { const q = X(r); PK.circle(q[0], q[1], (0.3 + r[2] * 0.04) * S, { w: 1, a: 0.6 * (1 - r[2] / 60), seed: 3 }); }
  w.food.forEach((f, i) => { const q = X(f); PK.ball(q[0], q[1], Math.max(2.5, S * 0.18), { wash: Tn('ember', 0.55), seed: 100 + (i % 7) }); });
  for (const c of w.cs) { if (c.trail.length > 1) PK.trail(px(c.trail), { a: 0.35, w: 1.4 });
    if (c.kind === 'fish') fishDraw(c); else if (c.kind === 'octo') octoDraw(c); else crabDraw(c); }
  const ink = css('--ink'), teal = css('--teal'), ember = css('--ember');
  const mins = w.t * WC.DT / 60; document.getElementById('score').textContent = w.cs.map(c => `${{ fish: 'Fish', octo: 'Octopus', crab: 'Crab' }[c.kind]} ${mins > 0.05 ? (c.eaten / mins).toFixed(1) : '–'}`).join(' · ');
  document.getElementById('hud').textContent = `${(w.t * WC.DT).toFixed(0)} s · pond 40 m across${w.cs.length === 1 ? ' · following' : ''}`;
  const f = w.cs.find(c => c.kind === 'fish') || w.cs.find(c => c.kind === 'octo'); bctx.clearRect(0, 0, bars.width, bars.height);
  if (f && f.brain.y) { const y = f.brain.y, s = f.brain.s, n = y.length, bw = bars.width / (n + 2), H = bars.height / 2;
    bctx.fillStyle = ember; bctx.fillRect(0, H / 2, bw * 0.7, -f.brain.clockV * H / 2.4);
    for (let j = 0; j < n; j++) { const x = (j + 1.5) * bw; bctx.fillStyle = ink; bctx.fillRect(x, H / 2, bw * 0.7, -y[j] * H / 2.4); bctx.fillStyle = teal; bctx.fillRect(x, H + H / 2, bw * 0.7, -s[j] * H / 2.4); } }
}
function loop() { if (!paused) for (let k = 0; k < speed; k++) tick(); draw(); requestAnimationFrame(loop); }
cv.addEventListener('click', ev => { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1, x = ((ev.clientX - r.left) * d - O[0]) / S + CAM[0], y = -((ev.clientY - r.top) * d - O[1]) / S + CAM[1];
  if (Math.hypot(x, y) < R) { world.food.push([x, y]); if (world.food.length > 30) world.food.shift(); } });
document.querySelectorAll('[data-who]').forEach(b => b.onclick = () => { who = b.dataset.who; document.querySelectorAll('[data-who]').forEach(x => x.classList.toggle('on', x === b)); build(); });
document.querySelectorAll('[data-sp]').forEach(b => b.onclick = () => { speed = +b.dataset.sp; document.querySelectorAll('[data-sp]').forEach(x => x.classList.toggle('on', x === b)); });
document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Run' : 'Pause'; };
document.getElementById('restart').onclick = build; musSel.onchange = build; mixSel.onchange = build; waveSel.onchange = build;
// tables from the Python runs
const tb = document.querySelector('#finTable tbody'), f3 = v => v == null ? '–' : (+v).toFixed(2), f4 = v => v == null ? '–' : (+v).toFixed(3);
(RES.fins || []).forEach(r => { tb.insertAdjacentHTML('beforeend', `<tr><td>${r.name}</td><td>${r.seed}</td><td class="n">${r.rmse ? ['0.5', '1.0', '2.0', '3.0'].map(m => f4(r.rmse['rmse_m' + m])).join(' / ') : '–'}</td><td class="n">${['0.5', '1.0', '2.0', '3.0'].map(m => f3(r.course['m' + m])).join(' / ')}</td></tr>`); });
document.getElementById('finNote').textContent = RES.fin_note || '';
document.getElementById('results').innerHTML = RES.html || '';
addEventListener('resize', size); size(); build(); loop();
})();
</script>
<script src="../style/pin.js" data-pin="#pond"></script>
</body>
</html>
