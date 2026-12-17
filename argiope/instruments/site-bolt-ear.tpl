<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png">
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:17px/1.45 Georgia,serif;margin:0}
main{width:min(1100px,94%);margin:1.2rem auto 3rem}
h1,h2,p{margin:0 0 .65rem}
h1{font-size:clamp(2rem,6vw,3.4rem);line-height:1.04;margin-top:1rem}
h2{font-weight:normal;font-size:1.45rem;margin-top:1.1rem}
nav,a{color:var(--acc)}
.columns{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:1.2em;align-items:start;margin-top:1em}
.stage{position:sticky;top:10px;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:12px}
section.text{min-width:0}
canvas{display:block;width:100%;height:auto;border-radius:10px}
.row{display:flex;align-items:center;gap:.45rem;flex-wrap:wrap;margin:.5em 0;font:15px/1.4 system-ui,sans-serif}
button,select,input{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--dim);border-radius:8px;padding:.35em .6em;min-height:40px}
button{cursor:pointer}
button:hover,button.primary{color:var(--panel);background:var(--ink)}
input[type=range]{accent-color:var(--ember);min-height:0;padding:0;flex:1;min-width:140px}
output{font:15px/1.4 system-ui,sans-serif;font-variant-numeric:tabular-nums}
#verdict{display:block;min-height:3em}
.small{font:14px/1.42 system-ui,sans-serif;color:var(--dim)}
table{border-collapse:collapse;font:14px/1.35 system-ui,sans-serif;font-variant-numeric:tabular-nums;width:100%;margin:.4em 0 .8em}
th,td{padding:4px 6px;border-bottom:1px solid var(--line);text-align:right}
th:first-child,td:first-child{text-align:left}
td.good{color:var(--acc);font-weight:600}
.note{border-left:3px solid var(--ember);padding:.2em .8em;margin:.8em 0}
@media(max-width:860px){.columns{grid-template-columns:1fr}.stage{position:static}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<nav><a href="index.html">BOLT twin</a> &nbsp;·&nbsp; <a href="taps.html">The little sandworm</a> &nbsp;·&nbsp; <a href="senses.html">Sensor bench</a> · <a href="listen-twice.html">Listen twice</a></nav>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@ <b>follow</b>, two spaced knocks mean <b>stop</b>. Which ear survives a slow, noisy, wobbly sensor: one schooled on the clean sensor, one schooled on the worst sensor first (the toddler principle), or one schooled across the whole range?</p>
<p class="small">@@AG:fields:p-2@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/FLOOR_TRIALS.md">Floor-trial protocol</a></p>
<div class="columns">
<div class="stage" id="stage">
<canvas id="trace" width="1040" height="620" aria-label="Accelerometer deviation in the ball's own noise units over 4.2 seconds, with the true knocks and the pulses each ear heard"></canvas>
<div class="row"><label for="d">@@AG:fields:label@@</label><span class="small">clean</span><input id="d" type="range" min="0" max="1" step="0.05" value="@@AG:initial:d@@"><span class="small">toddler</span><output id="dval">d = 1.00</output></div>
<div class="row"><label>@@AG:fields:label-2@@ <select id="kind"><option value="quick">@@AG:fields:option@@</option><option value="spaced">@@AG:fields:option-2@@</option><option value="single">@@AG:fields:option-3@@</option><option value="quiet">@@AG:fields:option-4@@</option><option value="step">@@AG:fields:option-5@@</option><option value="hum">@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-3@@ <select id="points"><option>@@AG:fields:option-7@@</option><option selected>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option><option>@@AG:fields:option-10@@</option></select></label>
<button id="again" class="primary">@@AG:fields:button@@</button></div>
<output id="verdict" role="status"></output>
<div class="row"><label class="small">@@AG:fields:label-4@@ <input id="file" type="file" accept=".jsonl,.ndjson,.txt"></label></div>
</div>
<section class="text">
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@ <b>clean sensor</b> (d = 0: a reading every 20 ms, tiny noise, sharp knocks) to a <b>toddler sensor</b> (d = 1: a reading every 100 ms, twice the noise, late and missing readings, drift, a tilted ball, knocks a quarter as strong, and a ball that rocks on its contact after each knock). At 100 ms the sharp ring of a knock falls between readings; only the slow rock is left to hear.</p>
<p>@@AG:fields:p-4@@ <b>field over directions</b>: every point on a sphere hears the shake along its own direction, in units of the ball's own quiet noise (measured in the first, quiet second), runs the same small rule and averages its neighbours. The same ear runs with 8, 16, 32 or 48 points. A fixed rhythm rule turns its pulses into follow or stop; a learned rhythm reader (or a whole tap language) can later take its place at that port.</p>
<h2>@@AG:fields:h2-2@@ <span class="small" id="resultnote">(fresh twin worlds, 40 recordings per kind and level, 3 seeds per ear)</span></h2>
<div id="results"></div>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@ <code>python sphero/tapear.py place quiet.jsonl taps.jsonl</code>. Open a recording above to see what these frozen ears hear in it.</p>
</section>
</div>
</main>
<script src="../style/pyro.js"></script>
<script src="taps.js"></script>
<script src="tapear.js"></script>
<script src="tapear-weights.js"></script>
<script src="ear-results.js"></script>
<script>
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const ctx = $('trace').getContext('2d'), P = Pyro.kit(ctx);
  ctx.scale(2, 2);
  const W = 520, H = 310;
  let seed = 1, current = null;
  const EARS = [['hard', 'toddler-schooled ear', 'ember'], ['mix', 'range-schooled ear', 'moss'], ['easy', 'clean-schooled ear', 'sea']];

  function run(rows, taps, want) {
    const out = {};
    for (const [name] of EARS) out[name] = TapEar.listen(TapEarWeights[name], rows, +$('points').value, 716);
    let js;
    try { js = TapLab.analyze(rows.map(r => ({t: r.t, x: r.x, y: r.y, z: r.z}))); } catch (e) { js = {peaks: [], goal: 'listen'}; }
    current = {rows, taps, out, js, want};
    draw();
  }
  function draw() {
    const {rows, taps, out, js} = current;
    P.ground(W, H);
    const t0 = rows[0].t, span = Math.max(4.2, rows.at(-1).t - t0);
    const X = t => 40 + 465 * (t - t0) / span;
    const mag = out.hard.magnitude, top = Math.asinh(Math.max(8, ...mag) / 2);
    const Y = v => 130 - 100 * Math.asinh(v / 2) / top;
    P.thread(40, Y(0), 505, Y(0));
    ctx.font = '12px Georgia'; ctx.fillStyle = '#5a3a22';
    ctx.fillText('own-noise units', 42, 22);
    for (const v of [5, 50]) if (Math.asinh(v / 2) < top) { P.thread(36, Y(v), 505, Y(v)); ctx.fillText(String(v), 14, Y(v) + 4); }
    ctx.fillRect(X(t0 + 1), 130, 1, 5); ctx.fillText('← quiet second', X(t0 + 1) + 4, 142);
    ctx.beginPath(); rows.forEach((r, i) => ctx.lineTo(X(r.t), Y(mag[i]))); ctx.lineWidth = 1.4; ctx.strokeStyle = '#3a2210'; ctx.stroke();
    const lanes = [['knocks', taps || [], 'clay'], ...EARS.map(([n, label, tint]) => [label, out[n].pulses, tint]), ['taps.js', js.peaks.map(p => p.t + t0), 'ash']];
    lanes.forEach(([label, times, tint], i) => {
      const y = 204 + 20 * i;
      P.thread(40, y, 505, y);
      ctx.fillStyle = '#4a2c16'; ctx.fillText(label, 42, y - 7);
      for (const t of times) { P.smudge(X(t), y, 9, 9, {tint}); P.circle(X(t), y, 4.5); }
    });
    // each ear's 'a knock just arrived' (0 to 1)
    ctx.fillStyle = '#4a2c16'; ctx.fillText('ears: knock?', 42, 158); P.thread(40, 186, 505, 186);
    EARS.forEach(([n, , tint]) => {
      ctx.beginPath(); rows.forEach((r, i) => ctx.lineTo(X(r.t), 186 - 26 * out[n].p[i]));
      ctx.strokeStyle = Pyro.tint(tint, .9); ctx.lineWidth = 1.6; ctx.stroke();
    });
    ctx.fillStyle = '#4a2c16'; ctx.fillText('0 s', 36, 300); ctx.fillText(span.toFixed(1) + ' s', 482, 300);
    const want = current.want;
    const say = (label, goal) => `${label}: ${goal}${want ? (goal === want ? ' ✓' : ' ✗') : ''}`;
    $('verdict').textContent = [say('toddler-schooled', out.hard.goal), say('range-schooled', out.mix.goal), say('clean-schooled', out.easy.goal), say('taps.js', js.goal)].join('  ·  ') +
      (want ? `   (should be ${want})` : '   (real recording: compare with the knocks you wrote down)');
  }
  function fresh() {
    const d = +$('d').value, kind = $('kind').value;
    $('dval').textContent = 'd = ' + d.toFixed(2);
    const rec = TapEar.record(kind, d, seed++);
    const t0 = rec.rows[0].t - rec.rows[0].true_t;
    run(rec.rows, rec.taps.map(t => t + t0), rec.goal);
  }
  $('again').onclick = fresh; $('d').oninput = () => $('dval').textContent = 'd = ' + (+$('d').value).toFixed(2);
  $('d').onchange = fresh; $('kind').onchange = fresh;
  $('points').onchange = () => current && run(current.rows, current.taps, current.want);
  $('file').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try { run(TapLab.parse(await f.text()), null, null); }
    catch (err) { $('verdict').textContent = err.message; }
  };
  if (window.TapEarResults) $('results').innerHTML = TapEarResults.html;
  fresh();
})();
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
