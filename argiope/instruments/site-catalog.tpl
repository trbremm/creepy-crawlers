<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Every trained part of the volumetric-networks project on a shelf: each drawn from the places its school left for its points, with a price card giving what it does, its key numbers and how many seeds are ready.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fffdf8,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);
  --wood:light-dark(#d9b98c,#5a4128);--wood2:light-dark(#c49a68,#46321f);--burn:light-dark(#5b3418,#f0d9b5);--wall:light-dark(#efe7d8,#1b1712);--ok:light-dark(#2f6b3a,#7fc08a);--bad:light-dark(#8e2f25,#e8877b)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1340px;margin:0 auto;padding:clamp(16px,4vw,44px) max(3vw,14px) 80px}
h1,h2{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15;text-wrap:balance}
h1{font-size:clamp(28px,4.6vw,44px);margin:0 0 10px}
p{margin:0 0 12px;max-width:76ch}
a{color:var(--acc)}
.lede{font-size:18px;max-width:72ch}
.mute{color:var(--mute)} .small{font-size:14px}
.back{font-size:14px;margin-bottom:18px;display:inline-block}

/* how to read a drawing */
.key{display:flex;flex-wrap:wrap;gap:8px 26px;align-items:center;margin:18px 0 8px;font-size:14px;color:var(--mute)}
.key svg{vertical-align:middle;margin-right:6px}

/* the shelf unit */
.unit{margin:26px 0 0;background:var(--wall);border:1px solid var(--line);border-radius:6px;padding:4px clamp(8px,2vw,22px) 18px;
  box-shadow:inset 0 0 0 6px color-mix(in srgb,var(--wood2) 55%,transparent)}
.sign{display:inline-block;margin:16px 0 0;padding:3px 14px 4px;background:var(--wood);color:var(--burn);border:1.5px solid var(--burn);border-radius:3px;
  font:600 17px/1.3 Georgia,serif;letter-spacing:.02em}
.sign + .note{margin:6px 0 0;font-size:14px;color:var(--mute);max-width:90ch}
.row{display:flex;flex-wrap:wrap;align-items:flex-start;margin-top:8px}
.prod{display:flex;flex-direction:column;flex:1 0 auto;min-width:250px;max-width:100%}
.items{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:center;gap:4px 10px;min-height:96px;padding:14px 6px 0;
  border-bottom:9px solid var(--wood);box-shadow:0 5px 0 -1px var(--wood2),0 9px 8px -4px rgba(0,0,0,.28)}
.item{display:flex;flex-direction:column;align-items:center;transition:transform .15s}
.item:hover{transform:translateY(-3px)}
.item svg{display:block;overflow:visible}
.item .sd{font-size:10.5px;color:var(--mute);line-height:1;margin:2px 0 3px;font-variant-numeric:tabular-nums}
.item.no{opacity:.34}
.item.no .sd::after{content:" ✗"}
/* the price card hangs from the shelf's front edge */
.card{position:relative;margin:7px 8px 14px;max-width:360px;align-self:center;width:calc(100% - 16px);padding:8px 10px 9px;background:var(--panel);border:1px solid var(--line);border-top:3px solid var(--acc);
  border-radius:2px 2px 5px 5px;font-size:13.5px;line-height:1.38;box-shadow:0 2px 4px rgba(0,0,0,.08)}
.card::before{content:"";position:absolute;top:-10px;left:50%;width:22px;height:7px;margin-left:-11px;background:var(--wood2);border-radius:2px 2px 0 0}
.card .top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.card b.nm{font:600 16px/1.2 Georgia,serif}
.card .kind{display:block;font-size:11.5px;color:var(--mute);text-transform:uppercase;letter-spacing:.06em;margin-top:2px}
.price{text-align:right;white-space:nowrap;line-height:1}
.price b{font:700 24px/1 Georgia,serif;font-variant-numeric:tabular-nums}
.price span{display:block;font-size:10.5px;color:var(--mute);margin-top:2px}
.card .what{margin:6px 0 4px}
.card .nums{margin:0 0 6px;color:var(--mute)}
.card .foot{display:flex;justify-content:space-between;gap:8px;align-items:center;border-top:1px dashed var(--line);padding-top:5px;font-size:12.5px}
.stock{font-weight:600;white-space:nowrap}
.stock.full{color:var(--ok)} .stock.low{color:var(--acc)} .stock.none{color:var(--bad)}
.stock i{font-style:normal;letter-spacing:1px}
.card code{font-size:11.5px;color:var(--mute);overflow-wrap:anywhere}
.prod.order .items{justify-content:center;align-items:center;color:var(--mute);font:italic 14px Georgia,serif}
.honest{margin:20px 0 0;padding:10px 14px;border-left:3px solid var(--mute);background:var(--panel);font-size:14.5px;max-width:86ch}
.bench .benchgrid{display:grid;grid-template-columns:minmax(300px,520px) 1fr;gap:18px 28px;margin-top:12px;align-items:start}
@media (max-width:860px){.bench .benchgrid{grid-template-columns:1fr}}
#twfig{position:sticky;top:12px;background:var(--panel);border:1px solid var(--line);border-radius:6px;width:100%;aspect-ratio:520/380;min-width:260px}
#twfig.cc-pinned{width:340px;height:249px}
#twc{display:block;width:100%;height:100%}
.ctl{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px 18px;margin:8px 0 10px;font-size:14.5px}
.ctl label{display:flex;align-items:center;gap:8px}
.ctl input[type=range]{flex:1}
.ctl output{font-variant-numeric:tabular-nums;min-width:3.2em;text-align:right}
.ctl .chk{grid-column:1/-1}
.readout{font:15px/1.5 ui-monospace,Menlo,Consolas,monospace;font-variant-numeric:tabular-nums;background:var(--panel);border:1px solid var(--line);padding:6px 10px;border-radius:4px;max-width:none}
footer{margin-top:44px;font-size:13.5px;color:var(--mute)}

/* drawing marks */
.pt{fill:var(--ink)}
.fd{fill:none;stroke:var(--acc);stroke-width:1.1}
.net{fill:none;stroke:var(--mute);stroke-width:1.1;stroke-dasharray:3 2.5}
.nett{font:10px system-ui;fill:var(--mute);text-anchor:middle}
.seam{stroke:var(--acc);stroke-width:2.2;stroke-linecap:round}
.dots{font:13px Georgia,serif;fill:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<div class="wrap">
<a class="back" href="../method/">the method</a> <span class="mute small">·</span> <a class="back" href="../bestiary/">what the parts make →</a>
<h1>@@AG:fields:h1@@</h1>
<p><a href="../volume/branch.html#prompt"><b>Hive byte scanner</b></a> · One radial cell reads a byte and its previous state, then chooses a new state and a write command. All three starts packed 4,608 questions each without a misplaced byte. The tape advances on each copy.</p>
<p><a href="../volume/branch.html"><b>Hive reader and branch</b></a> · Two radial cells, each with 72 learned numbers and three passing seeds. One carries agreement across name bits. The other passes the matching value or a whole dialogue branch. With the first branch checkpoint, all three readers found the right line on 3,168 structured queries each.</p>
<p><a href="../volume/rhythm.html">Fly rhythm reader</a> · held for verification. All three seeds passed the standard flight. Scrambled flashes drew all three away.</p>
<p><a href="frankenstein/index.html">DrFrankenstein capability shelves</a></p>
<p class="lede">@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@ <a href="../memory/#capacitor-volume">capacitor</a>, <a href="../method/#curve-fit">line and quadratic fitters</a>, or <a href="../memory/#trained-reflex">schooled reflex</a>. Their port and density tests are still ahead.</p>
<section><h3>@@AG:fields:h3@@</h3>
<p>@@AG:fields:p-3@@</p>
<p><a href="../bolt/">Try it on BOLT</a> · <a href="calibration/paired-response.js">Scalar reference module</a></p></section>
<p>@@AG:fields:p-4@@ <a href="../volume/comparison.html">comparison school</a> uses existing field adders and shows the sampled points and socket layouts for greater-than, equality and stable sorting.</p>
<p>@@AG:fields:p-5@@</p>

<div class="key" aria-label="How to read a drawing">
  <span><svg width="46" height="30" viewBox="0 0 46 30" aria-hidden="true" id="keyP"></svg>a slice of the part: 16 points at their learned places, seen along the body</span>
  <span><svg width="20" height="30" viewBox="0 0 20 30" aria-hidden="true" id="keyF"></svg>a field slice: the standard port, 16 points at even angles, written from outside</span>
  <span><svg width="36" height="30" viewBox="0 0 36 30" aria-hidden="true"><rect x="4" y="5" width="28" height="20" rx="4" class="net"/><text x="18" y="18.5" class="nett">net</text></svg>not a volume: a small ordinary network, no places to draw</span>
</div>

<div id="shelves"></div>
<section id="retinal-onset" class="unit">
<div class="sign">Seeing a flash · two frames</div>
<p class="note">@@AG:fields:p-6@@</p>
</section>
<section id="cadence" class="unit">
<div class="sign">Fly cadence · three gaps of memory</div>
<p class="note">@@AG:fields:p-7@@</p>
<p class="note">@@AG:fields:p-8@@</p>
</section>

<section id="bench" class="unit bench">
<div class="sign">On the bench: a·b·c by two turns</div>
<div class="benchgrid">
<div id="twfig"><canvas id="twc" aria-label="Two dials and a trace: the number a turned twice, once by b's angle and once by c's"></canvas></div>
<div class="benchtext">
      <div data-material="Angle cells">Hold b still, then reverse its sign.</div>
<p>@@AG:fields:p-9@@ <b>number-to-angle</b> parts from the shelf, running here in your browser with their trained weights. Each reads one number through its field slice and points its arrow at angle arccos of that number. A <b>twist join</b> turned by that arrow multiplies whatever crosses it: the arrow (a, 0) turned by arccos b comes out with x = a·b. Turned again by arccos c, it gives a·b·c. Nothing in the chain is trained to multiply; the turn does it.</p>
<p>@@AG:fields:p-10@@ <a href="../fly/#rejoin">Replay the flight comparison</a>.</p>
<div class="ctl">
 <label>@@AG:fields:label@@ <input type="range" id="twa" min="-1" max="1" step="0.01" value="@@AG:initial:twa@@"><output id="twav"></output></label>
 <label>@@AG:fields:label-2@@ <input type="range" id="twb" min="-1" max="1" step="0.01" value="@@AG:initial:twb@@"><output id="twbv"></output></label>
 <label>@@AG:fields:label-3@@ <input type="range" id="twcc" min="-1" max="1" step="0.01" value="@@AG:initial:twcc@@"><output id="twcv"></output></label>
 <label class="chk"><input type="checkbox" id="tww"> let b and c drift on their own (slow sines)</label>
 <label>@@AG:fields:label-4@@ <select id="tws1"></select></label>
 <label>@@AG:fields:label-5@@ <select id="tws2"></select></label>
</div>
<p class="readout" id="twout"></p>
<p class="small mute">@@AG:fields:p-11@@<code>node docs/catalog/twist_check.js</code>). What it cannot do: divide. Near b = 0 the arrow points straight up and the product vanishes; 1/b would need a stretch, not a turn.</p>
</div></div>
</section>

<p class="honest"><b>What is not on the shelves.</b> The spheres (opposite point, halfway circle) have their points fixed by the sphere, so there are no learned places to draw; their datasheets are in <a href="https://github.com/trbremm/creepy-crawlers/blob/main/PARTS.md">PARTS.md</a>. The older units, many trained on Game of Life, and the known <em>reactions</em> between units (copy, transplant, overlay, mirror, pair) are on the <a href="table.html">periodic table</a>, kept as history.</p>

<footer>Points from <code>library/parts/</code>, <code>ribbon/runs/</code>, <code>ribbon/tree/runs/</code> and <code>tm/runs/</code>, read by <code>python docs/catalog/build.py</code> into <code>shelf_points.js</code>. Card numbers from each part's <code>.json</code> in the library and from the log (<code>log/2026-12-08/</code>: 10:34, 12:09, 12:41, 13:14; tentacle 07:22, 10:35; Turing machine 07:39, 10:36; trees LOG 05:45). The bench runs <code>twist.js</code> with weights from <code>python library/export_twistdemo.py</code>. Shelves made 8 December 2026.</footer>
</div>

<script src="shelf_points.js"></script>
<script>
const NS = 'http://www.w3.org/2000/svg';
const PT = SHELF_POINTS;

// ---- drawing: one slice is a ring of points seen along the body axis (an ellipse, the near side a little larger)
function slice(g, cx, cy, p, R, sc = 1) {
  let s = '';
  const idx = p.r.map((_, k) => k).sort((a, b) => Math.cos(p.th[a]) - Math.cos(p.th[b]));     // far points first
  for (const k of idx) {
    const u = Math.cos(p.th[k]), v = Math.sin(p.th[k]), r = p.r[k];
    const x = cx + (p.z[k] - 0.5) * 13 * sc + u * r * R * 0.72, y = cy - v * r * R;
    s += `<circle class="pt" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${((1.25 + 0.45 * (u + 1)) * sc).toFixed(2)}" opacity="${(0.55 + 0.45 * (u + 1) / 2).toFixed(2)}"/>`;
  }
  return s;
}
function field(cx, cy, R, sc = 1) {
  let s = '';
  for (let k = 0; k < 16; k++) { const th = 2 * Math.PI * k / 16, u = Math.cos(th);
    s += `<circle class="fd" cx="${(cx + u * 0.6 * R * 0.72).toFixed(1)}" cy="${(cy - Math.sin(th) * 0.6 * R).toFixed(1)}" r="${(1.5 * sc).toFixed(2)}"/>`; }
  return s;
}
const mirror = p => ({...p, th: p.th.map(t => Math.PI - t)});
const flip = p => ({...p, th: p.th.map(t => -t)});

// a strip of slots: 'F' field slice, 'P' the part; more = '…' after it
function strip(p, slots, more) {
  const dx = 30, R = 19, W = slots.length * dx + (more ? 12 : 0) + 4, H = 46, cy = 23;
  let s = '';
  [...slots].forEach((c, i) => { const cx = 15 + i * dx; s += c === 'F' ? field(cx, cy, R) : slice(null, cx, cy, p, R); });
  if (more) s += `<text class="dots" x="${15 + slots.length * dx - 6}" y="${cy + 4}">…</text>`;
  return [W, H, s];
}
// slices closed into a loop (wrap adder, seamed loop, eye ring)
function loop(p, n, opt = {}) {
  const W = opt.W || 112, H = opt.H || 74, cx = W / 2, cy = H / 2, A = W / 2 - 13, B = H / 2 - 12; let s = '';
  const order = Array.from({length: n}, (_, i) => i).sort((a, b) => Math.sin(2 * Math.PI * a / n) - Math.sin(2 * Math.PI * b / n));
  for (const i of order) { const a = 2 * Math.PI * i / n, q = opt.mirror && Math.cos(a) > 0 ? mirror(p) : p;
    s += slice(null, cx + A * Math.cos(a), cy + B * Math.sin(a) * (opt.round ? 1 : 0.9), q, 9, 0.62); }
  if (opt.seam) s += `<line class="seam" x1="${cx}" y1="${cy - B - 9}" x2="${cx}" y2="${cy - B + 8}"/>`;
  return [W, H, s];
}
// a binary tree of node motifs, root at the top, three levels down to 8 leaves; twisted edges mirror the subtree below them
function tree(p, twisted) {
  const W = 104, H = 62; let s = '';
  for (let d = 0; d < 3; d++) for (let i = 0; i < 2 ** d; i++) {
    const x = W * (i + 0.5) / 2 ** d, y = 12 + d * 19, sc = 15 * 0.8 ** d;
    let tw = false; if (twisted) for (let e = d, j = i; e > 0; e--, j >>= 1) if (twisted.includes(`${e}.${j}`)) tw = !tw;
    const q = tw ? flip(p) : p;
    for (let k = 0; k < q.r.length; k++) s += `<circle class="pt" cx="${(x + q.r[k] * sc * Math.cos(q.th[k])).toFixed(1)}" cy="${(y + q.r[k] * sc * Math.sin(q.th[k]) * 0.8).toFixed(1)}" r="${(1.7 * 0.9 ** d).toFixed(2)}"/>`;
    if (twisted && twisted.includes(`${d}.${i}`)) s += `<line class="seam" x1="${x - 4}" y1="${y - 10}" x2="${x + 4}" y2="${y - 10}"/>`;
  }
  return [W, H, s];
}
// tentacle parts: a ring of 16 points at learned angles beside the net that drives it; the bend net reads a clean field ring
function touch(p) { const R = 17; let s = `<rect x="2" y="8" width="26" height="30" rx="4" class="net"/><text x="15" y="26" class="nett">net</text>`;
  for (const th of p.th) { const u = Math.cos(th); s += `<circle class="pt" cx="${(46 + u * 0.8 * R * 0.45).toFixed(1)}" cy="${(23 - Math.sin(th) * 0.8 * R).toFixed(1)}" r="${(1.25 + 0.45 * (u + 1)).toFixed(2)}"/>`; }
  return [60, 46, s]; }
function bend() { return [62, 46, field(12, 23, 17) + `<rect x="26" y="8" width="32" height="30" rx="4" class="net"/><text x="42" y="26" class="nett">net</text>`]; }

const DRAW = {
  chain: p => strip(p, 'FPP', true), cell3: p => strip(p, 'FPP'), cellFPF: p => strip(p, 'FPF'), leg: p => strip(p, 'FPPF'),
  pair: p => strip(p, 'PP'), open: p => strip(p, 'PPP', true), wrap: p => loop(p, 12), seam: p => loop(p, 12, {seam: 1}),
  eyes: p => loop(p, 8, {mirror: 1, round: 1, W: 84, H: 80}), or: p => tree(p), twist: p => tree(p, ['1.1', '2.1']),
  touch, bend, bitring: p => loop(p, 6),
};

// ---- the stock. key: file prefix in shelf_points.js; seeds; ok: ready seeds where the library json does not say (older parts)
const SHELVES = [
 ['Body and legs', 'Parts on the field port: each reads arrows from field slices and writes its own; any seed joins any other.', [
  {key: 'wave_body_s', seeds: [1, 2, 3], draw: 'chain', name: 'Wave, body', kind: 'chain part',
   what: 'Passes the body\'s travelling wave on from slice to slice, one tick per slice.',
   nums: 'Follows all 12 trained slices and 24 untrained, 3 of 3. At 96 slices alone it fades (26–30% followed); with a field port every 6 slices, 94–100%. Superseded by the averaged wave below: at 2× and 3× density these follow only 0–8% (summed) or 33–100% (averaged without retraining).', code: 'ribbon/fieldport.py'},
  {key: 'wave_body_avg_s', seeds: [1, 2, 3], draw: 'chain', name: 'Wave, body, averaged', kind: 'chain part · averaged links',
   what: 'The same job, schooled with links averaged over neighbours and a new point density in every batch (½× to 3×). Only seed 2 is on the shelf.',
   nums: 'Seed 2 follows every test, 96 slices alone included (100%; the old parts 26–30%), and 100% at 2× and 3× density. Seeds 1 and 3 fall short with ports at 96 slices (15%, 24%), so they are held back.', code: 'library/school.py JOB=wave_body AVG=1'},
  {key: 'wave_invert_s', seeds: [1, 2, 3], draw: 'chain', name: 'Wave, inverting', kind: 'chain part · the clock',
   what: 'Passes the wave on turned over. A ring of n of them is the clock: a steady sine of period 2n.',
   nums: 'Seeds 2 and 3 follow all 12 slices (seed 2: 94% of 96 alone); seed 1 never learned it. The library bugs run on this clock.', code: 'ribbon/fieldport.py'},
  {key: 'relay_s', seeds: [1, 2, 3], draw: 'chain', name: 'Cord relay', kind: 'chain part',
   what: 'Carries the steer line down the body: each slice repeats the one before it, one tick later, steady values too.',
   nums: '12 and 24 slices followed in 3 of 3 (seed 3: 92% at 24). 96 alone: 23–36%; with a join every 4 slices: 100, 100, 51%. Superseded by the averaged relay below: at 2× and 3× density these follow 8–33% of slices.', code: 'library/school.py JOB=relay'},
  {key: 'relay_avg_s', seeds: [1, 2, 3], draw: 'chain', name: 'Cord relay, averaged', kind: 'chain part · averaged links',
   what: 'The same job with averaged links, schooled at mixed density. Only seed 3 is on the shelf.',
   nums: 'Seed 3 follows 12 slices (100%), 24 (96%), 96 with a join every 4 (66%), and 100% of 12 slices at 2× and 3× density. Seed 2 drops to 26% on the 96-slice board with joins, seed 1 misses its bar (92%). In the bug they eat as much as the old ones (15.35 a minute both).', code: 'library/school.py JOB=relay AVG=1'},
  {key: 'wave_body_field_s', seeds: [1, 2, 3], draw: 'chain', name: 'Wave, body, field part', kind: 'chain · field part · averaged links',
   what: 'The body wave again, but the part is a field: place and drive are smooth functions of the angle, sampled afresh at any density, so thinning never deletes a neuron.',
   nums: '12 slices followed 94–100% at ½× (the averaged chain 50–56%), 100% at ¾×–3×, 3 of 3. In the fish it changes nothing: 18.9–28.8 food a minute against 20.7–30.9 for the averaged chain (36 fresh worlds per density); the fish\'s ½× loss is in its fin cells.', code: 'library/school.py FIELD=1 JOB=wave_body'},
  {key: 'frelay_L1H3_s', seeds: [1, 2, 3, 4], draw: 'chain', name: 'Cord relay, field part', kind: 'chain · field part · averaged links',
   what: 'The cord relay as a field part.',
   nums: 'At ½× 86–100% of 12 slices in seeds 1, 3, 4 (42% in seed 2; averaged relay 61–83%), but 83–100% at 1× against 92–100%: not on the shelf. In the fish it costs food at ½× (21.2 against 26.1).', code: 'library/field_school.py JOB=relay'},
  {key: 'follow_chain_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Leaky follower (FOLLOW)', kind: 'cell · averaged links · schooled as a chain of 6',
   what: 'Each joint of a long body eases its own bend toward its leading neighbour\'s (out += (in − out)/5). Turning by bending: the bend travels back along the body.',
   nums: 'Seed 3: in the bend board as good as the hand follow-the-leader rule (12 segments 17.6 / 16.3 food head / tail first, 16 segments 18.2 / 15.9; hand 17.2 / 15.0, 18.3 / 16.8). Seeds 1, 2 coil 16-segment bodies tail first. In the critters toy.', code: 'library/follow_school.py CHAIN=6'},
  {key: 'leg_s', seeds: [1, 2, 3, 4, 5, 6], draw: 'leg', name: 'Leg', kind: 'cell, one per leg',
   what: 'Makes a leg\'s swing and lift from the wave and steer it hears, and from its own angle and lift. Right legs read through a half turn.',
   nums: 'Walks straight in 3 of 6 seeds (100, 108, 71% of the teacher), turns in 1 of 6 (seed 3: 89%). The weak part: in a bug it halves the food, 7.1 against 15.6 a minute with the old legs.', code: 'library/school.py JOB=leg'},
  {key: 'fin_es_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Fin', kind: 'cell, one per joint · averaged links',
   what: 'Turns the wave and steer a swimmer\'s joint hears into its bend. Schooled on the hand glue, then fine-tuned in the water (careful ES) with the shelf\'s clock, wave and cord frozen. The fish has 8, the octopus 48.',
   nums: 'Ready 3 of 3: on fresh courses 9–19% faster than the hand glue at 1×–3× density (4.26–4.56 m/s against 3.76–4.13). In the pond the fish eats 29–33 a minute, the octopus 12.6–13.2 (hand glue 11.5–12.1).', code: 'water/finschool.py'},
  {key: 'fin_sup_field_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Fin, field part (teacher stage)', kind: 'cell · field part · averaged links',
   what: 'The fin cell as a field part, schooled on the hand glue only.',
   nums: 'Error 0.04 at ½× (old fin 0.14–0.27), 0.03–0.05 at 1×–3×. In the pond as good as the old fin before evolution (18–21 food a minute against 21). Evolved on the heading course it swims faster but eats less in the pond (17–25 against 28–29), so the fish keeps the old fins.', code: 'water/finschool.py FIELD=1'},
  {key: 'angle_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Angle', kind: 'cell · for the twist join',
   what: 'Writes a gain as a turn: from the steer s, the arrow at angle arccos(g), g = 1 − 1.5·max(0, s). A join turned by that arrow multiplies the wave by g.',
   nums: 'Gain within RMSE 0.05 in 2 of 3 seeds (0.050, 0.046); seed 1 at 0.63. Joined into the twisted-leg bug of the critters toy.', code: 'library/school.py JOB=angle'},
  {key: 'nangle_s', seeds: [1, 2, 3, 4, 5, 6], draw: 'cell3', name: 'Number to angle', kind: 'cell · general twist control',
   what: 'Writes any number b in [−1, 1] as a turn: the arrow at angle arccos(b), one tick late. A twist join turned by it multiplies by b, and two in a row make a·b·c: <a href="#bench">try it below</a>.',
   nums: 'cos of the angle within RMSE 0.05 of b in 5 of 6 seeds (0.031–0.043; seed 3 at 0.054). As a multiplier a·b: RMSE 0.019–0.033 in 6 of 6; chained a·b·c: 0.016–0.022, all 25 pairs of ready seeds. Superseded by the averaged seed 2 below.', code: 'library/school.py JOB=nangle'},
  {key: 'nangle_avg3x_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Number to angle, averaged', kind: 'cell · averaged links',
   what: 'The same job with averaged links, schooled at mixed density for 6,000 steps (3× the old school).',
   nums: 'Seed 2: 0.042, inside the old range, and 0.05 at 2× and 3× density. Seeds 1 and 3 miss the 0.05 bar (0.055, 0.127). With 2,000 steps 0 of 3 made it.', code: 'library/school.py JOB=nangle AVG=1 STEPS=6000'},
  {key: 'mult_s', seeds: [1, 2, 3], draw: 'cellFPF', name: 'Flat multiplier', kind: 'cell · kept as a failure',
   what: 'Tried to make a·b from two field slices with tanh units alone, no twist.',
   nums: 'RMSE 0.36, 0.38, 0.10 against a·b (bar 0.10): 0 of 3; where |a| and |b| are both above 0.8, 0.28–0.94. The twist above does the job 3 to 19 times better.', code: 'library/school.py JOB=mult'},
 ]],
 ['Senses and steering', 'Seek, keep and antenna are field-port cells. Bearing and steer come from the vision thread: older ribbon parts with trained input gains and read-outs, whose output still crosses as a field-port arrow.', [
  {key: 'seek_v3_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Seek', kind: 'cell · version 3',
   what: 'Turns towards food: from a left and a right eye, a steer value.',
   nums: 'RMSE 0.078, 0.081, 0.090 against its teacher one tick late (bar 0.10): 3 of 3. With old legs, a library bug eats 15.6 a minute (hand rules 13.8). Versions 1 and 2 are superseded. Averaged retrains (9 tries, up to 12,000 steps) reach only 0.107–0.14 and halve the bug\'s food (10.0 a minute), so these stay.', code: 'library/school.py JOB=seek'},
  {key: 'keep_c13_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Keep a spacing (KEEP)', kind: 'cell · averaged links',
   what: 'Holds a fixed spacing from a thread on its right, from two feelers. Run on its own trail it lays an orb web\'s capture spiral.',
   nums: 'Seed 3: 10 of 10 good webs on fresh frames, 9 of 10 at double density, 7 at triple. Seed 2: 8 of 10; seed 1 fails. Schooled at density 1 first, then 1×–3×; from ½× at the start 0 of 9 averaged seeds passed, while summed links at one density pass 2 of 2.', code: 'spider/keep_school.py MSV=1,2,3 CURR=1500', link: '../spider/'},
  {key: 'antenna_v3_s', seeds: [1, 2, 3], draw: 'cellFPF', name: 'Antenna', kind: 'cell · version 3',
   what: 'Turns away from the touched side, left when both feelers touch, and passes the steer on otherwise.',
   nums: 'RMSE 0.141, 0.111, 0.121 one tick late: none under the 0.10 bar, and versions 1 and 2 none either. In the wood-pile arena it raises food from 4.0 to 5.6–7.3 (64 days each); the scanning board below does 10.8–12.6.', code: 'library/school.py JOB=antenna'},
  {key: 'hold_d97_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Hold', kind: 'cell · mirror pair · averaged links',
   what: 'Keeps a fading memory of a signal: each tick the larger of the new value and 0.97 × the held one. In the antenna board it holds the touch.',
   nums: 'RMSE 0.084 and 0.087 one tick late (bar 0.10) in seeds 2 and 3, 0.103 in seed 1; 0.087–0.12 at 2× and 3× density, weak at ½×. Trained on made-up signals only.', code: 'library/commit.py JOB=hold'},
  {key: 'override_avg_s', seeds: [1, 2, 3], draw: 'cellFPF', name: 'Override', kind: 'cell · mirror pair · averaged links',
   what: 'Lets a held turn take over from the steer, then hands it back: clip(steer + 2 × turn). A priority switch for any two steers.',
   nums: 'RMSE 0.079, 0.099, 0.071 one tick late: 3 of 3; 0.08–0.12 at 2× and 3× density. A product version, (1 − |turn|) steer + turn, missed (0.17): sums suit a volume, products do not.', code: 'library/commit.py JOB=override'},
  {key: 'commit_big8k_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Commit (not ready)', kind: 'cell · mirror pair · failed school',
   what: 'Should pick a side at the first touch and keep turning that way while the touch lasts, then let go. The antenna board still uses a hand rule for it.',
   nums: 'RMSE 0.30–0.34 in 3 of 3 (8,000 steps; 11 designs tried, none under 0.30). Parts learn to hold a side forever but not to let go, nor to ignore a side that flips. A ring memory bit is the next try.', code: 'library/commit.py JOB=commit HELD=1 CLAY=big'},
  {key: 'bearing_s', seeds: [1, 2, 3], draw: 'eyes', name: 'Bearing', kind: 'eye ring · mirror-paired',
   what: 'From the brightness seen round a ring of eyes, an arrow pointing at the light. The right half is the left half reflected.',
   nums: 'Ring of 8, one light: median error 3°, all within 45°, 3 of 3. A ring of 6 fails (37–124°). In the seeing bug: 13.45 a minute at 4 segments, 10.8 at 8, the best bug at 8 so far (16 seed mixes).', code: 'vision/bearing.py'},
  {key: 'steer_s', seeds: [1, 2, 3], draw: 'pair', name: 'Steer', kind: 'two slices',
   what: 'Turns the eye ring\'s arrow into a steer value for the cord.',
   nums: 'Turns the right way 95–96% of the time, 3 of 3; RMSE 0.37–0.38 (it is judged by the bug, not by exactness).', code: 'vision/steer.py'},
 ]],
 ['Flight', 'The fruit fly\'s parts. Five copies of the arrow adder, joined at the field port with half-turn seams, are the whole flight brain; the normalizer cleans the eye\'s arrow and the loom cell brakes for landing.', [
  {key: 'sum_avg_s', seeds: [1, 2, 3], draw: 'cellFPF', name: 'Arrow adder', kind: 'cell · averaged links',
   what: 'Adds two arrows: inputs in the two end slices, the middle slice\'s arrow is a + b one tick later. A half-turn seam on the second join makes it a − b.',
   nums: 'Within 0.03–0.05 at 1× and 0.04–0.07 at 2×–3× density (2 of 3 seeds under the 0.06 bar; seed 3 at 0.066 at 3×), 0.09–0.19 at ½×. In the fly: 18.7–21.2 fruit per 20 s against 23.7 for the hand controller.', code: 'fly/sumcell.py'},

  {key: 'fsum_L1H3_s', seeds: [1, 2, 3], draw: 'cellFPF', name: 'Arrow adder, field part', kind: 'cell · field part · averaged links',
   what: 'The arrow adder as a field: the same job, but any density is a fresh sample of the same part.',
   nums: 'RMSE 0.05–0.08 at ½×, 0.03–0.04 at ¾×–3× (seed 2 misses ½× by 0.004). Fly with perfect eyes at ½×: 21.5–24.0 fruit against 8.5–12.8. Biped: walks at ½× (95–100% up against 19–71%) but falls a little more at 1× (5 of 105 against 1), so the biped keeps the adder above.', code: 'library/field_school.py JOB=sum'},
  {key: 'norm_e05_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Normalizer', kind: 'cell · averaged links',
   what: 'Makes an arrow unit length and keeps its direction, one tick late. Put after the eye, it replaces the sleep probe\'s gain.',
   nums: 'Direction within 1.6–4.0°, length 0.9–1.08 at 1×–3×, but RMSE 0.18–0.29 against its 0.08 bar (0 of 3). In the fly it works in 3 of 3: 24.8–28.3 fruit per 20 s at 1×, above the sleep-probed eye in 9 of 9 cells; the fly toy\'s default.', code: 'fly/normcell.py'},
  {key: 'loom_avg_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Loom', kind: 'cell · averaged links',
   what: 'Hears the eye rings\' brightness against the far background and says how much cruise speed to keep: all of it beyond 10 cm, none at 1 cm. The fly\'s landing brake.',
   nums: 'RMSE 0.075–0.080 at 1× (bar 0.08, missed narrowly), 0.28–0.39 at ½×. In flight 8.2–9.8 soft landings per 20 s (exact brake 10), 3 of 3.', code: 'fly/loomcell.py'},
 ]],
 ['Grasshopper', 'The grasshopper\'s one new part. It sits at the end of a peering chain made of shelf parts (bearing eye, relay as a delay line, arrow adder) and turns the parallax of a swaying head into a jump distance.', [
  {key: 'range_avg_v3_s', seeds: [1, 2, 3, 4], draw: 'cell3', name: 'Range from parallax', kind: 'cell · averaged links',
   what: 'Hears the rectified parallax (now minus half a sway ago) and holds a distance of 2–10 m as its middle slice\'s arrow. Seed k stands on eye seed k (seed 4 on eye 2).',
   nums: 'Seed 1: median error 0.32–0.45 m at 1×–2× (90% within 0.8–1.2 m); seed 3 at 1× only; seed 2 stuck, seed 4 weak; none holds at 3× upstream or ½×. In the pond at 1×: 9.6–10.5 leaves per 90 s against 10.0 with the true distance (3 seeds × 10 worlds).', code: 'hopper/range_school.py'},
 ]],
 ['Memory', 'The first memory parts. The shelf relay closed into a ring is already a bit (and a clock with a half-turn seam); this part is the bit that any write can set; the habituating rings forget on purpose.', [
  {key: 'bit_ring_b4_s', seeds: [1, 2], draw: 'bitring', name: 'Ring bit', kind: 'ring · mirror pair · averaged links',
   what: 'One write slice inside a ring of part slices. A write of two ticks or more sets every slice to its sign (±0.8); the ring keeps it, and weak flickers on the write line are ignored.',
   nums: 'Seed 2: sign right 98.6–100% at 1×–3× density, rings of 3–16 slices (trained on 3–6), holds 60–400 ticks; every row still right after 3,000 ticks with flicker. Seed 1: flickers flip it at 2×–3× with 3 slices. ½× fails. 6 fresh starts did not reach the bar.', code: 'memory/bitschool.py'},
  {key: 'habit_links_s', seeds: [1, 2, 3], draw: 'bitring', name: 'Habituating touch ring', kind: 'ring · plastic links',
   what: 'A startle ring whose links change with their own traffic (the first plastic links): the startle to the same touch at the same place fades with repeats and comes back after a rest; a new kind or a new place still startles.',
   nums: 'Tenth touch 0.16–0.19 of the first; other kind, same place 0.90–0.94; other place 0.89–0.97; after an 80-tick rest 0.71–0.75 (24 runs per setting, rings of 12–24, ½×–3×). Used by the reversing bug to stretch its back-ups where it keeps failing.', code: 'neurons/habit_school.py'},
  {key: 'habit_world_t300_cb6_s', seeds: [1, 2, 3], draw: 'bitring', name: 'Habituation taught by the world', kind: 'ring · plastic links · taught by consequences',
   what: 'The same ring, but the link rule is taught by what happens after each touch, not by a target curve: harmless repeats fade, touches that matter keep their startle.',
   nums: 'Ready 3 of 3; see the habituation page for the rule following the world.', code: 'neurons/habit_school.py'},
 ]],
 ['Choosing', 'The first decision parts. The gates read the drives (hunger and fatigue, now counted by the two-way chain; fear from the hold cell; a held rest bit) and each gives one gate that mixes shelf skills.', [
  {key: 'gate_flee_es_v2_s', seeds: [1, 2, 3, 4], draw: 'cellFPF', name: 'Flee gate', kind: 'cell · averaged links · ES on the outcome',
   what: 'Fields (hunger, fatigue) and (fear, held); the middle slice\'s arrow x is g_flee. The board turns from forage to flee by it: steer = forage + g_flee (flee − forage).',
   nums: 'Schooled on a hand rule: RMSE 0.03–0.05 at 1×. With the rest gate in the meadow: 5.5–8.9 points a day at 1×, above the summed blend (4.6–5.6) at 1×–3× in 4 of 4 seeds; 80–97% of the hand rule.', code: 'decide/select_school.py'},
  {key: 'gate_rest_es_v2_s', seeds: [1, 2, 3, 4], draw: 'cellFPF', name: 'Rest gate', kind: 'cell · averaged links · ES on the outcome',
   what: 'The same port; the middle slice\'s arrow x is g_rest, and the bug\'s speed is 1 − g_rest.',
   nums: 'The weak half: RMSE 0.10–0.13 at 1× (0 of 4 met the bar); the trained bugs starve more often than with the hand rule (0.20–0.37 vs 0.16–0.25 a day).', code: 'decide/es_select.py'},
  {key: 'effort_lp94_s', seeds: [1, 2, 3], draw: 'cell3', name: 'Effort (slow low-pass)', kind: 'cell · field part · averaged links',
   what: 'The biped\'s body-layer memory of how hard the walk is: a unit-gain low-pass (time constant about 16 ticks of 50 ms) of the slope it feels plus the speed it lacks. Its arrow x is the effort E: the board leans into a hill and steps shorter when E is up, leans back and steps longer (a brake) when E is down.',
   nums: 'Low-pass RMSE .02–.05 at ½×–3× in seeds 1 and 3 (seed 2 .058 at ½×, ready at 1×–3×); compresses its top to about 0.4 of 0.5, fixed by a calibration probe. In the biped on shelf adders at 1×–3×: 5° ramp climbed at 0.36–0.57 m/s against 0.01 with no effort; 8° descent braked from 1.2 to 0.8–0.9 m/s (4 fresh worlds × 2 loads × 3 seeds per cell).', code: 'biped/effort_cell.py'},
  {key: 'twoway_s', seeds: [1, 2, 3], draw: 'chain', name: 'Two-way relay (drive counter)', kind: 'chain part · averaged links · runs both ways',
   what: 'A relay that shifts one slice per tick either way: forward as it is, backward with the links\' direction term flipped (the same points seen end for end). 16 slices holding a run of full arrows make an up/down counter: hunger and fatigue are counted with it, not read from the body.',
   nums: 'Counter level within 2.5–4% (RMSE) at 1×–3×, 16 and 24 slices, 3 of 3 seeds; ½× 5–14% (fails). The shelf relay and its mirror: 13–17%. In the meadow the counted drives score like the body\'s numbers at 1×–3× (−0.1 points on average, 21 boards, 256 fresh worlds each). As a tape of arbitrary values it is still loose (RMSE 0.2).', code: 'library/twoway.py'},
 ]],
 ['Tentacle', 'Parts that meet at the tentacle\'s field ring: 16 points per segment whose arrow says where along the arm and on which side it was touched. They are small ordinary networks around that ring, not volume slices.', [
  {key: 'tentacle_touch_s', seeds: [1, 2, 3], draw: 'touch', name: 'Touch, 8 segments', kind: 'sender',
   what: 'Feels the skin and writes the touch onto the ring: a spot along the arm, signed by the side.',
   nums: 'Spot within 10 cm 91–92%, side right 97–99%, 3 of 3. Any of them joins any bend part: 9 of 9 pairs.', code: 'walk/tentfield.py'},
  {key: 'tentacle_touch_n16_s', seeds: [1, 2, 3], draw: 'touch', name: 'Touch, 16 segments', kind: 'sender',
   what: 'The same job, schooled on a 16-segment arm.',
   nums: 'At 16 segments: spot within 10 cm 94–95%, side 99.8%. At 24 untrained: 96–97%, 3 of 3.', code: 'walk/tentfield.py'},
  {key: 'tentacle_bend_s', seeds: [1, 2, 3], draw: 'bend', name: 'Bend', kind: 'receiver',
   what: 'Reads the clean ring and drives its joint\'s muscle pair, curling the arm under the touched spot.',
   nums: 'Holds the object 72–81% of tries on 16 segments; 85–92% when the touch arrives 0.4 s late. With no touch it holds nothing (0%).', code: 'walk/tentfield.py'},
 ]],
 ['Older stock: own ports', 'Ribbon parts from before the part library. Each joins only through its own port (labelled port, slice-to-slice wiring, tree edges), not the field port yet.', [
  {key: 'adder_s', seeds: [1, 2, 3], ok: [2, 3], draw: 'open', name: 'Adder, open chain', kind: 'chain · labelled port',
   what: 'Adds two numbers bit by bit; the carry travels down the chain.',
   nums: 'Trained at 8 bits. With the subtractor, random boards ≥ .9 exact in 40/40 at 16 and 32 bits, 39/40 at 64. Seed 1 did not learn with the label term.', code: 'ribbon/board.py LABEL=1'},
  {key: 'sub_s', seeds: [1, 2, 3], ok: [2, 3], draw: 'open', name: 'Subtractor', kind: 'chain · labelled port',
   what: 'Subtracts bit by bit; the borrow travels down the chain.', nums: 'As the adder, and joins it on random boards.', code: 'ribbon/board.py LABEL=1'},
  {key: 'wrap_s', seeds: [1, 2, 3], ok: [1, 2, 3], draw: 'wrap', name: 'Wrap adder', kind: 'loop',
   what: 'Bits on a loop: the carry goes round, so it adds modulo 2ⁿ − 1.', nums: 'Trained at 8 bits, exact at 128, 3 of 3.', code: 'ribbon/modadd.py'},
  {key: 'seamloop_s', seeds: [1, 2, 3], ok: [1, 2, 3], draw: 'seam', name: 'Seamed loop', kind: 'loop with a half-turn seam',
   what: 'The same loop with a seam that turns the carry over: modulo 2ⁿ + 1. Several seams multiply out.', nums: 'Any position and number of seams, 3 of 3 per seam kind.', code: 'ribbon/twistadd.py'},
  {key: 'ortree_s', seeds: [1, 2, 3], ok: [1, 2, 3], draw: 'or', name: 'OR tree', kind: 'curved tree · node motif',
   what: 'Every node says whether any leaf below it is on. One motif of 8 points repeats at every node, smaller towards the leaves.', nums: 'Trained at 8 leaves, exact at 128, 3 of 3. Flat trees crowd and fail.', code: 'ribbon/tree/treevol.py'},
  {key: 'twisttree_s', seeds: [1, 2, 3, 4, 5, 6, 7, 8, 9], ok: [2, 5, 6, 7, 8], draw: 'twist', name: 'OR + twist tree', kind: 'curved tree · mirror pairs',
   what: 'A twisted branch (the subtree mirrored, marked by a stroke) is a NOT, so the tree\'s shape is the circuit.', nums: 'Every node right ≥ .95 at 8 leaves in 5 of 9 seeds; the failing seeds are one family, visible by step 1,000. Best: .97 at 16 leaves.', code: 'ribbon/tree/twisttree.py'},
  {key: 'tmtick_s', seeds: [1, 2, 3], ok: [1, 2, 3], draw: 'open', name: 'Turing-machine tick', kind: 'one slice per tape cell',
   what: 'One step of a counter machine on every cell at once; the tape is the read-out fed back.', nums: 'Exact for 20,000 ticks at 4–64 bits, 9 of 9 (3 arms × 3 seeds; arm a drawn).', code: 'tm/tm.py'},
  {key: 'tape_s', seeds: [1, 2, 3], ok: [1, 3], draw: 'open', name: 'Tape ribbon', kind: 'memory ribbon',
   what: 'Holds a symbol per slice and takes a write when told to.', nums: '0 wrong in 200 writes, holds 16,000 steps, in 2 of 3 seeds (seed 2: 43% wrong).', code: 'tm/tmrib.py PART=tape'},
  {key: 'head_s', seeds: [1, 2, 3], ok: [1], draw: 'open', name: 'Head ribbon', kind: 'wired slice to slice to the tape',
   what: 'A bump that walks the tape, reads, and asks for writes.', nums: 'With a good tape: an exact counter for 16,369 ticks at 64 bits, 1 of 3 seeds. Breaks at noise 0.05 (phantom heads).', code: 'tm/tmrib.py PART=head'},
 ]],
];

function seedSvg(e, draw, k = 1) {
  const [W, H, inner] = DRAW[draw](e);
  return `<svg width="${(W * k).toFixed(0)}" height="${(H * k).toFixed(0)}" viewBox="0 0 ${W} ${H}" role="img" class="pyro">${inner}</svg>`;
}
function product(P) {
  const ok = P.ok || P.seeds.filter(s => PT[P.key + s] && PT[P.key + s].ready);
  const n = PT[P.key + P.seeds[0]].n;
  let items = '';
  for (const s of P.seeds) {
    const e = PT[P.key + s]; if (!e) continue; const good = ok.includes(s);
    items += `<div class="item${good ? '' : ' no'}" title="${P.name}, seed ${s}: ${good ? 'ready' : 'did not pass the bar'}">${seedSvg(e, P.draw, P.seeds.length > 6 ? 0.62 : P.seeds.length > 3 ? 0.75 : 1)}<span class="sd">s${s}</span></div>`;
  }
  const cls = ok.length === P.seeds.length ? 'full' : ok.length ? 'low' : 'none';
  const pips = P.seeds.map(s => ok.includes(s) ? '●' : '○').join('');
  return `<div class="prod"><div class="items">${items}</div>
   <div class="card"><div class="top"><div><b class="nm">${P.name}</b><span class="kind">${P.kind}</span></div>
     <div class="price"><b>${n.toLocaleString('en')}</b><span>learned numbers</span></div></div>
   <p class="what">${P.what}</p><p class="nums">${P.nums}</p>
   <div class="foot"><span class="stock ${cls}">ready ${ok.length} of ${P.seeds.length} <i>${pips}</i></span><code>${P.code}</code></div></div></div>`;
}
let html = '';
for (const [title, note, prods] of SHELVES) html += `<section class="unit"><div class="sign">${title}</div><p class="note">${note}</p><div class="row">${prods.map(product).join('')}</div></section>`;
document.getElementById('shelves').innerHTML = html;
// the key's two small drawings
document.getElementById('keyP').innerHTML = slice(null, 23, 15, PT.seek_v3_s1, 13);
document.getElementById('keyF').innerHTML = field(10, 15, 13);
</script>
<script src="../style/pyro.js"></script>
<script src="twist_parts.js"></script>
<script src="twist.js"></script>
<script>
// The bench: two number-to-angle parts and two twist joins, one tick per frame (about 25 a second).
(function () {
  const $ = id => document.getElementById(id), seeds = Object.keys(TWIST.parts);
  for (const [id, d] of [['tws1', 0], ['tws2', 1]]) { const sel = $(id);
    seeds.forEach(n => { const o = document.createElement('option'); o.value = n; o.textContent = 'seed ' + n.split('_s')[1]; sel.appendChild(o); }); sel.selectedIndex = d; }
  let g1, g2, ab = 0, abc = 0, t = 0, hist = [], ins = [];
  const reset = () => { g1 = new TWISTJS.NAngle($('tws1').value); g2 = new TWISTJS.NAngle($('tws2').value); };
  reset(); $('tws1').onchange = $('tws2').onchange = reset;
  const val = id => +$(id).value;
  const cv = $('twc'), ctx = cv.getContext('2d'), css = getComputedStyle(document.documentElement);
  const col = n => css.getPropertyValue(n).trim() || '#888';
  const PK = Pyro.kit(ctx), INK = Pyro.ink;   // the bench is drawn in the owner's pyrography style (docs/style/pyro.js)
  function tick() {
    let a = val('twa'), b = val('twb'), c = val('twcc');
    if ($('tww').checked) { b = 0.95 * Math.sin(t / 37); c = 0.95 * Math.cos(t / 23); $('twb').value = b; $('twcc').value = c; }
    ins.push([a, b, c]); if (ins.length > 3) ins.shift();
    const aPrev = ins.length > 1 ? ins[ins.length - 2][0] : a;   // a waits one tick to meet b's angle, as in the Python
    const u1 = g1.step(b), u2 = g2.step(c);
    const abNew = TWISTJS.turn([aPrev, 0], u1)[0], abcNew = TWISTJS.turn([ab, 0], u2)[0];
    const abIn = ab; ab = abNew; abc = abcNew;
    const exact = ins.length > 2 ? ins[0][0] * ins[0][1] * ins[1][2] : a * b * c;   // a[t-2]·b[t-2]·c[t-1]
    hist.push([abc, exact]); if (hist.length > 240) hist.shift(); t++;
    return { a, b, c, u1, u2, aPrev, abIn, exact };
  }
  function dial(x0, y0, R, inArrow, u, label, inName, outName) {
    PK.circle(x0, y0, R, { w: 1.2, a: 0.55, seed: x0 }); PK.thread([x0 - R - 6, y0], [x0 + R + 6, y0], { a: 0.4, sag: 0 });
    const ph = Math.atan2(u[1], u[0]), m = Math.hypot(u[0], u[1]);
    ctx.strokeStyle = Pyro.tint('ember', 0.8); ctx.lineWidth = 1.4; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.arc(x0, y0, R * 0.32, 0, -ph, ph > 0); ctx.stroke(); ctx.setLineDash([]);
    arrow(x0, y0, x0 + R * m * Math.cos(ph), y0 - R * m * Math.sin(ph), Pyro.tint('ember', 0.5), 1.4);
    arrow(x0, y0, x0 + R * inArrow, y0, INK(0.45), 3);
    const o = TWISTJS.turn([inArrow, 0], u), ox = x0 + R * o[0], oy = y0 - R * o[1];
    arrow(x0, y0, ox, oy, INK(0.92), 3);
    ctx.setLineDash([2, 3]); PK.thread([ox, oy], [ox, y0], { a: 0.6, sag: 0 }); ctx.setLineDash([]);
    PK.ball(ox, y0, 4.5, { seed: 3, wash: Pyro.tint('moss', 0.6), n: 8 });
    PK.label(label, x0, y0 + R + 18, { align: 'center', size: 12, a: 0.7 }); PK.label(`in: ${inName}   out (green): ${outName}`, x0, y0 - R - 8, { align: 'center', size: 12, a: 0.7 });
  }
  function arrow(x0, y0, x1, y1, c, w) {
    if (Math.hypot(x1 - x0, y1 - y0) < 3) { PK.knot(x0, y0, w * 0.7); return; }
    PK.arrow(x0, y0, x1, y1, { col: c, w, head: 5 + w * 1.5, seed: Math.round(w * 10) });
  }
  function draw(s) {
    const W = cv.clientWidth, H = cv.clientHeight, dpr = window.devicePixelRatio || 1;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    ctx.setTransform(dpr * W / 520, 0, 0, dpr * H / 380, 0, 0); ctx.clearRect(0, 0, 520, 380); PK.ground(520, 380, 8);
    dial(130, 118, 84, s.aPrev, s.u1, `turned by arccos b  (b = ${s.b.toFixed(2)})`, 'a', 'a·b');
    dial(390, 118, 84, s.abIn, s.u2, `turned by arccos c  (c = ${s.c.toFixed(2)})`, 'a·b', 'a·b·c');
    // trace: a burnt line over a pale smear of the exact value
    const x0 = 30, x1 = 505, y0 = 300, A = 58;
    PK.line([[x0, y0 - A], [x1, y0 - A], [x1, y0 + A], [x0, y0 + A]], { close: true, w: 1, a: 0.4, seed: 4 }); PK.thread([x0, y0], [x1, y0], { a: 0.3, sag: 0 });
    PK.label('1', x0 - 4, y0 - A + 9, { align: 'right', size: 11, a: 0.6 }); PK.label('−1', x0 - 4, y0 + A, { align: 'right', size: 11, a: 0.6 }); PK.label('0', x0 - 4, y0 + 4, { align: 'right', size: 11, a: 0.6 });
    const pts = k => hist.map((h, i) => [x1 - (hist.length - 1 - i) * (x1 - x0) / 239, y0 - A * h[k]]);
    if (hist.length > 1) { PK.line(pts(1), { w: 5, col: Pyro.tint('ochre', 0.35), ends: false, wob: 0 }); PK.line(pts(0), { w: 1.6, a: 0.9, ends: false, seed: 6, wob: 0.2 }); }
    PK.label('a·b·c from the two turns (dark) and exact (wide pale), last 240 ticks', x0, y0 + A + 16, { size: 12, a: 0.7 });
  }
  const errs = [];
  function frame() {
    const s = tick();
    if (t > 12) { errs.push((abc - s.exact) ** 2); if (errs.length > 240) errs.shift(); }   /* the parts start from rest: skip their first 12 ticks, as the Python test does */
    draw(s);
    $('twav').textContent = s.a.toFixed(2); $('twbv').textContent = s.b.toFixed(2); $('twcv').textContent = s.c.toFixed(2);
    $('twout').innerHTML = `a·b·c by the turns <b>${abc.toFixed(3)}</b> &nbsp; exact ${s.exact.toFixed(3)} &nbsp; off by ${(abc - s.exact).toFixed(3)}<br>` +
      `RMSE over the last ${errs.length} ticks: ${errs.length ? Math.sqrt(errs.reduce((x, y) => x + y, 0) / errs.length).toFixed(3) : "–"} &nbsp; (tick ${t})`;
  }
  setInterval(frame, 40);
})();
</script>
<script src="../style/pin.js" data-pin="#twfig"></script>
</body>
</html>
