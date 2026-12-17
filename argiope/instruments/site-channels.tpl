<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Can two wants share one path in a volume? Yes, if their carriers are perpendicular. A depth check of the Pascal phase-offset lead: what holds, what explains it, and where a learned shelf relay breaks it.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:22px}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;height:min(86vh,760px);min-height:420px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:15px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 12px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
label.sl{display:grid;grid-template-columns:9em 1fr 3.5em;gap:8px;align-items:center;font-size:15px}
input[type=range]{width:100%;accent-color:var(--ember)}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:24px;line-height:1.15}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px;margin:8px 0}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.text{max-width:78ch}
li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}li.ok::marker{content:'✓  '}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <b>reframed</b>). The sharing works because the two carriers are perpendicular. The Pascal fan plays no part. Only the saturation leaks, and a one-line formula predicts by how much. On a learned shelf relay the shared channel holds over 4 slices at ½× to 3× for 3 of 3 seeds. Over 12 slices it holds for 1 of 3.</p></details>

  <div class="stage">
    <div class="fig" id="fig"><canvas id="cv" aria-label="Top: a ring of 24 points carrying the sum of two wants on two carriers, and the two wants read back. Bottom: leakage against the angle between the carriers."></canvas></div>
    <div class="side">
      <div class="row" role="group" aria-label="Where the second carrier is offset">
        <button id="mSpace" class="on">@@AG:fields:button@@</button><button id="mBoth">@@AG:fields:button-2@@</button>
      </div>
      <label class="sl">@@AG:fields:label@@ <input type="range" id="ang" min="0" max="90" step="1" value="@@AG:initial:ang@@"><span id="angv">90°</span></label>
      <label class="sl">@@AG:fields:label-2@@ <input type="range" id="wa" min="-1" max="1" step="0.05" value="@@AG:initial:wa@@"><span id="wav">0.70</span></label>
      <label class="sl">@@AG:fields:label-3@@ <input type="range" id="wb" min="-1" max="1" step="0.05" value="@@AG:initial:wb@@"><span id="wbv">-0.40</span></label>
      <div class="readout">
        <div class="big" id="rd">…</div>
        <p class="note" id="rdn"></p>
      </div>
      <p class="note">@@AG:fields:p-3@@ <code>modes.py</code> in your browser: tanh, a fixed [1,2,1] spread, tanh again. Then it projects onto each carrier over eight ticks. "Leak" is how far the read-back of a want moves when the other want is added. Below, the burnt line is the formula for a path with no saturation. The knots are measured with the tanh, on 256 random pairs.</p>
    </div>
  </div>

  <div class="text">
  <h2>@@AG:fields:h2@@</h2>
  <ul>
    <li class="ok"><b>The lead reproduces exactly.</b> A rerun of <code>modes.py</code>, <code>sweep.py</code> and <code>verify.py</code> at main 50c961f8 gives the same scores to 2×10⁻⁷. Relay leakage: no offset .533, spatial .061, temporal .062, both .036.</li>
    <li class="ok"><b>It holds on fresh inputs at every density.</b> 3 new input draws × 3 counter checkpoints × 5 jittered placements give 45 runs per cell. Both offsets pass 45/45 at ½×, 1×, 2× and 3×. Spatial alone passes 45/45 everywhere, temporal alone 41/45 at ½× and 45/45 elsewhere. No offset passes 0/45.</li>
    <li class="ok"><b>The controls fail as they should.</b> Same carrier: 0 of 180 runs pass, and the choice is a coin toss. An offset that changes every window and is unknown to the receiver leaks .19, and the choice drops to 79%. A receiver off by 20° in both directions leaks as much as the saturation does (.055).</li>
  </ul>

  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-4@@ <b>perpendicular</b>: a quarter turn apart in space, in time, or both. A path that passes signals through unchanged would separate them exactly, at any offset that is a quarter turn.</p>
  <p>@@AG:fields:p-5@@</p>

  <h2>@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-6@@</p>
  <div class="scroll"><table>
    <thead><tr><th>Path</th><th class="n">Slices</th><th class="n">Carrier 8 ticks</th><th class="n">16 ticks</th><th class="n">32 ticks</th></tr></thead>
    <tbody>
      <tr><td>cord relay, seeds 1 / 2 / 3</td><td class="n">4</td><td class="n">9, 12, 10 / 12 each</td><td class="n">12 / 12 all</td><td class="n">12 / 12 all</td></tr>
      <tr><td>cord relay seed 2</td><td class="n">12</td><td class="n">0 / 11</td><td class="n">10 / 12</td><td class="n">11 / 12</td></tr>
      <tr><td>cord relay seeds 1, 3</td><td class="n">12</td><td class="n">0, 0 / 5, 6</td><td class="n">0, 0 / 11, 11</td><td class="n">3, 0 / 11, 12</td></tr>
      <tr><td>field relay seeds 1, 3</td><td class="n">4</td><td class="n">10, 4 / 12, 12</td><td class="n">12 / 12 both</td><td class="n">12 / 12 both</td></tr>
      <tr><td>field relay seeds 2, 4</td><td class="n">4</td><td class="n">0 / 0</td><td class="n">0 / 11, 6</td><td class="n">8, 0 / 12, 4</td></tr>
      <tr><td>field relays, all 4 seeds</td><td class="n">12</td><td class="n">0 / 0</td><td class="n">0 / 0</td><td class="n">0 / 0</td></tr>
    </tbody>
  </table></div>
  <ul>
    <li class="ok">A short cord (4 slices) carries both wants at ½× to 3× for all three seeds when the carrier is 16 ticks or slower. Mean leak at 1× is .021 at 16 ticks and .016 at 32.</li>
    <li class="mix">A long cord (12 slices) carries the pair for seed 2 only. Seeds 1 and 3 pass alone but not shared. Their distortion grows along the chain and mixes the two carriers.</li>
    <li class="fail">Field relays carry no oscillation over 12 slices, even alone (0 of 144). They were schooled to hold steps, and holding a level is not carrying a wave. This failure is in the path, not in the sharing.</li>
  </ul>

  <h2 id="wave">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-7@@<code>wrelay_avg</code>, 4 seeds, the same port, density-averaged links, ½× to 3× in every batch). It still relays the steer line. On the 12-slice cord, all four now carry the shared pair at 1× to 3× (35/36 runs with a 16-tick carrier, 36/36 with 32 ticks, against 9/27 and 12/27 for the shelf relays). ½× and the fast 8-tick carrier stay weak.</p>
  <p>@@AG:fields:p-8@@</p>
  <div class="scroll"><table>
    <thead><tr><th>Cord</th><th class="n">½×</th><th class="n">1×</th><th class="n">2×</th><th class="n">3×</th></tr></thead>
    <tbody>
      <tr><td>two separate cords (the ideal)</td><td class="n">23.1</td><td class="n">28.9</td><td class="n">30.5</td><td class="n">27.0</td></tr>
      <tr><td><b>one wave-relay cord, shared</b></td><td class="n"><b>24.5</b></td><td class="n"><b>29.5</b></td><td class="n"><b>28.4</b></td><td class="n"><b>28.8</b></td></tr>
      <tr><td>one shelf cord, shared</td><td class="n">21.9</td><td class="n">19.5</td><td class="n">21.9</td><td class="n">22.7</td></tr>
      <tr><td>one cord, same carrier (control)</td><td class="n">0.0</td><td class="n">0.2</td><td class="n">0.0</td><td class="n">0.2</td></tr>
    </tbody>
  </table></div>
  <p class="note">@@AG:fields:p-9@@</p>

  <h2 id="when">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-10@@</p>
  <div class="scroll"><table>
    <thead><tr><th>Wants on one cord</th><th class="n">1</th><th class="n">2</th><th class="n">4</th><th class="n">6</th><th class="n">8</th><th class="n">12</th></tr></thead>
    <tbody>
      <tr><td>wave relay, 1×–3×</td><td class="n">18/18</td><td class="n">18/18</td><td class="n">18/18</td><td class="n">18/18</td><td class="n"><b>18/18</b></td><td class="n">16/18</td></tr>
      <tr><td>wave relay, ½×</td><td class="n">6/6</td><td class="n">6/6</td><td class="n">6/6</td><td class="n">4/6</td><td class="n">3/6</td><td class="n">2/6</td></tr>
      <tr><td>shelf relay, 1×–3×</td><td class="n">18/18</td><td class="n">18/18</td><td class="n">18/18</td><td class="n">10/18</td><td class="n">7/18</td><td class="n">2/18</td></tr>
    </tbody>
  </table></div>
  <p>@@AG:fields:p-11@@ <b>Rule of thumb:</b> merge slow wants that travel far to few readers alongside a clock, like drives and moods sent to every segment. Keep fast commands that every joint must follow on their own line, like steering, gait and stance. Animals split it the same way. Hormones and modulators reach everywhere slowly, and motor nerves run point to point. This result gives one reason for that split: shared wiring is cheap, but it caps how fast each message can change.</p>

  <h2>@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-12@@</p>
  <p class="note">@@AG:fields:p-13@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0235-pascal-phase-offsets-verified-as-reframed.md">result log</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0219-prediction-for-verifying-pascal-phase-offsets.md">predictions</a> · <a href="https://github.com/trbremm/creepy-crawlers/tree/main/fly/rhythm_handoff/depth">code and raw results</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/2339-spatial-and-temporal-staggering-through-a.md">Codex's lead</a>.</p>
  </div>
</div>
</section>
<script src="../style/pyro.js"></script>
<script>
(() => {
  'use strict';
  const MEAS = {"space_lin": [[0, 0.5653], [10, 0.5567], [20, 0.5312], [30, 0.4895], [45, 0.3997], [60, 0.2826], [75, 0.1463], [90, 0.0]], "space_tanh": [[0, 0.5487], [10, 0.5398], [20, 0.5135], [30, 0.4713], [45, 0.3824], [60, 0.2707], [75, 0.1468], [90, 0.0552]], "both_lin": [[0, 0.5653], [10, 0.5482], [20, 0.4991], [30, 0.4239], [45, 0.2826], [60, 0.1413], [75, 0.0379], [90, 0.0]], "both_tanh": [[0, 0.5487], [10, 0.531], [20, 0.4807], [30, 0.4054], [45, 0.2676], [60, 0.1344], [75, 0.0434], [90, 0.0229]]};
  const T = 8, X = 24;
  const $ = id => document.getElementById(id);
  const cv = $('cv'), ctx = cv.getContext('2d');
  let both = false;
  // carriers: c1 = cos x cos t; c2 = cos(x - s th) cos(t - q th)
  const carrier = (k, th) => { const s = k ? th : 0, q = (k && both) ? th : 0, c = [];
    for (let t = 0; t < T; t++) { const r = []; for (let x = 0; x < X; x++) r.push(Math.cos(x * Math.PI / 12 - s) * Math.cos(t * Math.PI / 4 - q)); c.push(r); } return c; };
  // Codex's tree (modes.py, as verify.py writes it): tanh, [1,2,1]/4 at +-2 half-columns, tanh, every second column
  const tree = f => f.map(row => { const y = row.map(Math.tanh), o = [];
    for (let x = 0; x < X; x += 2) o.push(Math.tanh((y[(x + 2) % X] + 2 * y[x] + y[(x + X - 2) % X]) / 4)); return o; });
  const readBack = (frames, c, scale) => { let s = 0; const r = tree(frames);
    for (let t = 0; t < T; t++) for (let i = 0; i < 12; i++) s += r[t][i] * c[t][2 * i]; return s / 12 / T / scale; };
  const calib = c => { const r = tree(c); let s = 0; for (let t = 0; t < T; t++) for (let i = 0; i < 12; i++) s += r[t][i] * c[t][2 * i]; return s / (T * 12); };
  const mix = (a, b, c1, c2) => c1.map((row, t) => row.map((v, x) => a * v + b * c2[t][x]));
  function state() {
    const th = (+$('ang').value) * Math.PI / 180, a = +$('wa').value, b = +$('wb').value;
    const c1 = carrier(0, th), c2 = carrier(1, th), s1 = calib(c1), s2 = calib(c2);
    const pa = readBack(mix(a, b, c1, c2), c1, s1), pb = readBack(mix(a, b, c1, c2), c2, s2);
    const oa = readBack(mix(a, 0, c1, c2), c1, s1), ob = readBack(mix(0, b, c1, c2), c2, s2);
    return { th, a, b, c1, c2, pa, pb, oa, ob };
  }
  let S = null, tick = 0, last = 0;
  function draw(now) {
    const r = cv.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1), W = r.width, H = r.height;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const P = Pyro.kit(ctx); P.ground(W, H);
    if (!S) S = state();
    // ring, top left
    const cx = W * 0.3, cy = H * 0.27, R = Math.min(W * 0.2, H * 0.17), amp = R * 0.32;
    const tt = tick % T, f = tick - Math.floor(tick), t0 = Math.floor(tt), t1 = (t0 + 1) % T;
    const val = (c, x) => c[t0][x] * (1 - f) + c[t1][x] * f;
    const ringPts = g => { const pts = []; for (let i = 0; i <= 96; i++) { const x = i / 4, xi = Math.floor(x) % X, xj = (xi + 1) % X, u = x - Math.floor(x);
      const v = g(xi) * (1 - u) + g(xj) * u, ang = x * Math.PI / 12 - Math.PI / 2; pts.push([cx + (R + amp * v) * Math.cos(ang), cy + (R + amp * v) * Math.sin(ang)]); } return pts; };
    P.circle(cx, cy, R, { a: 0.25, w: 0.8, seed: 3 });
    P.line(ringPts(x => S.a * val(S.c1, x)), { col: Pyro.tint('ember', 0.75), w: 1.4, ends: false, seed: 5 });
    P.line(ringPts(x => S.b * val(S.c2, x)), { col: Pyro.tint('sea', 0.75), w: 1.4, ends: false, seed: 6 });
    P.line(ringPts(x => S.a * val(S.c1, x) + S.b * val(S.c2, x)), { w: 2, a: 0.92, ends: false, seed: 7 });
    for (let x = 0; x < X; x++) { const ang = x * Math.PI / 12 - Math.PI / 2, v = S.a * val(S.c1, x) + S.b * val(S.c2, x);
      P.knot(cx + (R + amp * v) * Math.cos(ang), cy + (R + amp * v) * Math.sin(ang), 1.8); }
    P.label('one shared ring, tick ' + (t0 + 1) + ' of 8', cx, cy + R + amp + 26, { align: 'center', size: 13 });
    // read-back bars, top right
    const bx = W * 0.62, bw = W * 0.32, by = H * 0.1, bh = H * 0.3, zero = by + bh / 2, sc = bh / 2.2;
    P.seg(bx, zero, bx + bw, zero, { a: 0.4, w: 1 });
    P.label('read back', bx + bw / 2, by - 4, { align: 'center', size: 14, bold: true });
    const bar = (i, want, got, alone, tint, name) => { const x = bx + bw * (0.12 + i * 0.5), w = bw * 0.26;
      P.wash(g => g.rect(x, Math.min(zero, zero - got * sc), w, Math.abs(got * sc)), tint, 0.45);
      P.line([[x, zero - got * sc], [x + w, zero - got * sc]], { w: 2, seed: 20 + i });
      P.line([[x - 4, zero - want * sc], [x + w + 4, zero - want * sc]], { w: 1, a: 0.6, seed: 30 + i });
      P.label(name, x + w / 2, by + bh + 16, { align: 'center', size: 13 });
      P.label('true ' + want.toFixed(2), x + w / 2, by + bh + 32, { align: 'center', size: 12, a: 0.7 }); };
    bar(0, S.a, S.pa, S.oa, 'ember', 'want A'); bar(1, S.b, S.pb, S.ob, 'sea', 'want B');
    // leak against angle, bottom
    const gx = W * 0.12, gy = H * 0.58, gw = W * 0.8, gh = H * 0.32, mx = .6;
    P.grid(gx, gy, gw, gh, gw / 6, { a: 0.12 });
    P.seg(gx, gy + gh, gx + gw, gy + gh, { w: 1.2 }); P.seg(gx, gy, gx, gy + gh, { w: 1.2 });
    const X_ = d => gx + gw * d / 90, Y_ = v => gy + gh - gh * v / mx;
    const key = both ? 'both' : 'space', lin = [];
    for (let d = 0; d <= 90; d += 2) { const c = Math.cos(d * Math.PI / 180); lin.push([X_(d), Y_(.5653 * (both ? c * c : Math.abs(c)))]); }
    P.line(lin, { w: 1.6, a: 0.8, seed: 9 });
    for (const [d, v] of MEAS[key + '_tanh']) P.ball(X_(d), Y_(v), 4.2, { seed: d, wash: 'ember' });
    const cur = +$('ang').value; P.seg(X_(cur), gy, X_(cur), gy + gh, { a: 0.45, w: 1 });
    P.label('leak (RMS, 256 random pairs)', gx + 4, gy - 8, { size: 13 });
    P.label('angle between the carriers', gx + gw / 2, gy + gh + 30, { align: 'center', size: 13 });
    for (const d of [0, 30, 60, 90]) P.label(d + '°', X_(d), gy + gh + 15, { align: 'center', size: 12, a: 0.7 });
    for (const v of [0, .2, .4, .6]) P.label(v.toFixed(1), gx - 6, Y_(v) + 4, { align: 'right', size: 12, a: 0.7 });
    P.label(both ? 'line: 0.565 cos²θ (no saturation)' : 'line: 0.565 |cos θ| (no saturation)', gx + gw - 4, gy + 16, { align: 'right', size: 12 });
    P.label('knots: measured with tanh', gx + gw - 4, gy + 32, { align: 'right', size: 12 });
    if (!document.hidden && !matchMedia('(prefers-reduced-motion: reduce)').matches) { if (last) tick += Math.min(0.1, (now - last) / 1000) * 3; last = now; requestAnimationFrame(draw); }
  }
  function update() {
    S = state();
    $('angv').textContent = $('ang').value + '°'; $('wav').textContent = (+$('wa').value).toFixed(2); $('wbv').textContent = (+$('wb').value).toFixed(2);
    const la = S.pa - S.oa, lb = S.pb - S.ob;
    $('rd').textContent = `A reads ${S.pa.toFixed(2)}, B reads ${S.pb.toFixed(2)}`;
    $('rdn').textContent = `Leak of B into A: ${la >= 0 ? '+' : ''}${la.toFixed(3)}; of A into B: ${lb >= 0 ? '+' : ''}${lb.toFixed(3)}. ` +
      (+$('ang').value === 90 ? (both ? 'A quarter turn in space and in time: only the saturation leaks, a third as much as one offset at small wants.' : 'A quarter turn in space: perpendicular carriers, so only the saturation leaks.')
        : +$('ang').value === 0 ? 'No offset: the two carriers are the same, so the receiver cannot tell the wants apart.' : 'Short of a quarter turn the carriers lean on each other and the wants mix.');
    if (matchMedia('(prefers-reduced-motion: reduce)').matches || document.hidden) draw(0);
  }
  for (const id of ['ang', 'wa', 'wb']) $(id).addEventListener('input', update);
  $('mSpace').onclick = () => { both = false; $('mSpace').classList.add('on'); $('mBoth').classList.remove('on'); update(); };
  $('mBoth').onclick = () => { both = true; $('mBoth').classList.add('on'); $('mSpace').classList.remove('on'); update(); };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { last = 0; requestAnimationFrame(draw); } });
  update(); requestAnimationFrame(draw);
})();
</script>
<script src="../style/pin.js" data-pin="#fig"></script>
</body>
</html>
