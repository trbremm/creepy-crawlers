<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.gr-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
.cc-row label{min-width:7.5em}
.cc-seg{flex-wrap:wrap}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@ <i>did</i> and settling toward it (a kind of sleep) keeps more. In a live bug the two tie, and what matters is a check the brain makes on itself: carry what it learned only if it learned something, then practise.</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="560" aria-label="Left: one ring of the part, each point with a burnt tick as long as its learned gain; new points are hollow. Right: the ring's output arrow while the input turns once, against the faint target loop."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="part"><button class="cc-btn" type="button" data-v="0">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-v="1">@@AG:fields:button-2@@</button><button class="cc-btn on" type="button" data-v="2">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-v="3">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" data-v="4">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="skill"><button class="cc-btn on" type="button" data-v="0.5">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-v="1">@@AG:fields:button-7@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="stage-sel"><button class="cc-btn" type="button" data-v="small">@@AG:fields:button-8@@</button><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-9@@</button><button class="cc-btn" type="button" data-v="2">@@AG:fields:button-10@@</button><button class="cc-btn" type="button" data-v="shrink">@@AG:fields:button-11@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label><span class="cc-seg" id="arm"></span></div>
        <p class="gr-out" id="out"></p>
        <p id="sweep" style="font-size:13px;color:var(--mute)"></p>
      </div>
      <p><b>Try first:</b> seek, a new skill, grown 1x. Step through <i>its genome only</i> (the skill is gone: the loop no longer follows the faint target), <i>its gains</i> (each old point keeps its setting, new points take their neighbours'), and <i>sleep on its past self</i>. The skill is a squash: the output loop should be a flattened ellipse, like a sensor that went weak in one direction. Sleep brings the loop back onto the target.</p>
      <p>@@AG:fields:p-3@@ <i>nothing new</i>. Now the small brain had only learned to make up for being sparse. Carrying its gains into the grown brain makes it <i>worse</i> than its genome, so the right thing is to forget them. The brain can tell which case it is in by itself (see below).</p>
      <div class="cc-note"><b>Honest note.</b> These are isolated shelf parts on replayed inputs, not a live creature. "Learning" and "sleep" are offline fits of one gain per point. The page draws one lineage per part, exported from Python (<code>library/export_grow_js.py</code>). The isolated table rests on 5 parts × 6 lineages; the live rows on 2 bugs × 10 worlds. Each test uses one chosen body change.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p><b>Growing is free; keeping is not.</b> A part made as a field (its wiring is a smooth rule over angle) works at any density, so new points need no new rule. But what it learned while small sits partly in point-by-point fixes for being small. Those fixes go wrong once the points change.</p>
        <p><b>On isolated parts, behaviour survives better than settings.</b> Copying the learned settings keeps 58-74% of a new skill, and keeping only their smooth shape keeps 41-52%. Replaying what the small self did and settling toward it keeps 84-93%. That costs no teacher, only the brain's own past. Pruning the same way keeps 98-99%. In the live bug, though, copying and sleeping each kept about two thirds of a leg's skill.</p>
        <p><b>Only copy yourself if you learned something.</b> The brain compares its learned behaviour and its plain small genome with its grown genome. If what it learned sits farther from the grown genome than its plain small genome does, it learned something real, so it sleeps on itself. Otherwise it starts from the genome. Then it practises a little. In the live bug, this check plus 15 practice steps matched learning from scratch at the new size, in a weak body and in a normal one. Every fixed rule lost in one of them.</p>
        <table class="cc-claims"><tr><th>After growing ½x → 1x (2x)</th><th>New skill kept</th><th>Nothing new</th></tr>
          <tr><td>its gains, copied point by point</td><td>.65-.74 (.58-.60)</td><td class="fail">−.41-.20 (−.78 to −.52)</td></tr>
          <tr><td>the smooth field of its gains</td><td>.47-.52 (.41-.46)</td><td class="fail">−.45-.21 (−.82 to −.81)</td></tr>
          <tr><td>sleep on its past self</td><td class="ok">.88-.93 (.84-.90)</td><td>.39-.67 (.26-.28)</td></tr>
          <tr><td>genome + 15 practice steps</td><td>.75-.79 (.72-.78)</td><td class="ok">.87-.88 (.83-.85)</td></tr>
          <tr><td>its own check, then 15 practice steps</td><td class="ok">.97-.98 (.95-.97)</td><td class="ok">.87-.88 (.83-.85)</td></tr>
          <tr><td colspan="3"><b>Live bug</b> (leg grows ½x → 1x, food per day, bugs A · C, 10 worlds)</td></tr>
          <tr><td>weak muscles: genome / copied gains / sleep</td><td colspan="2">5.6 · 6.1 / 8.4 · 8.8 / 8.4 · 8.5</td></tr>
          <tr><td>weak muscles: its own check + practice (learned at 1x)</td><td colspan="2" class="ok">10.1 · 9.2 (10.1 · 10.0)</td></tr>
          <tr><td>normal body: its own check + practice (learned at 1x)</td><td colspan="2" class="ok">13.0 · 12.8 (13.5 · 13.2)</td></tr>
          <tr><td>normal body: copied gains + practice</td><td colspan="2" class="fail">11.9 · 11.1</td></tr>
          <tr><td><b>pruned 1x → ½x</b>: gains kept / sleep on past self</td><td>.71-.72 / <span class="ok">.98-.99</span></td><td>.01-.16 / <span class="ok">.98</span></td></tr>
        </table>
        <p>@@AG:fields:p-4@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/library/GROWING.md">library/GROWING.md</a>. Related: <a href="transformers.html">remembering in a travelling wave</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="growing_data.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script>
'use strict';
const $ = id => document.getElementById(id), D = window.GROW_DATA;
const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = 900, H = 560;
cv.width = 2 * W; cv.height = 2 * H; ctx.scale(2, 2);
const PARTS = ['frelay_L1H3_s3', 'wave_invert_field_s3', 'seek_v3_field_s1', 'nangle_field_s1', 'angle_field_s1'];
const ARMS = {
  small: [['genome', 'its genome only'], ['learned', 'what it learned']],
  grown: [['genome', 'its genome only'], ['keep', 'its gains'], ['smooth', 'smooth field of gains'], ['sleep', 'sleep on past self'], ['sleep_practice', 'sleep + practice'], ['practice', 'practice only'], ['relearn', 'learned at this size']],
  shrink: [['keep', 'its gains'], ['sleep', 'sleep on past self'], ['past', 'its 1x past self']] };
const st = { part: 2, kappa: 0.5, stage: '1', arm: 'sleep', t: 0 };
const kind = () => st.stage === 'small' ? 'small' : st.stage === 'shrink' ? 'shrink' : 'grown';
const cas = () => D.cases.find(c => c.part === PARTS[st.part] && c.kappa === st.kappa);
function rec(c, arm) {
  if (st.stage === 'small') return c.sizes['0.5'][arm];
  if (st.stage === 'shrink') return c.shrink[arm];
  return c.sizes[st.stage][arm];
}
const err = (tr, tg) => tr.reduce((s, v, i) => s + (v[0] - tg[i][0]) ** 2 + (v[1] - tg[i][1]) ** 2, 0) / tr.length / 2;

function armButtons() {
  const box = $('arm'), list = ARMS[kind()];
  if (!list.some(a => a[0] === st.arm)) st.arm = list[list.length > 3 ? 3 : 1][0];
  box.innerHTML = list.map(([k, t]) => `<button class="cc-btn${k === st.arm ? ' on' : ''}" type="button" data-v="${k}">${t}</button>`).join('');
  box.querySelectorAll('button').forEach(b => b.onclick = () => { st.arm = b.dataset.v; armButtons(); draw(); });
}

function draw() {
  const c = cas(), r = rec(c, st.arm), tg = c.target;
  P.ground(W, H, 5);
  // left: the ring of the part's last slice
  const cx = 215, cy = 300, R = 120, n = r.pts.length;
  P.label('one ring of the part', cx, 46, { size: 15, bold: true, align: 'center' });
  P.label(`${n} points · tick length = learned gain`, cx, 70, { size: 13, align: 'center' });
  P.circle(cx, cy, R, { w: .8, a: .3, seed: 3 });
  P.circle(cx, cy, R + 55, { w: .5, a: .15, seed: 4 });
  const stride = st.stage === '1' ? 2 : st.stage === '2' ? 4 : 1;
  r.pts.forEach(([th, g], i) => {
    const x = cx + R * Math.cos(th), y = cy + R * Math.sin(th), L = Math.max(-40, Math.min(110, 55 * g));
    if (Math.abs(g - 1) > 0.02) P.wash(gg => gg.arc(x + 0.5 * L * Math.cos(th), y + 0.5 * L * Math.sin(th), 7, 0, 7), g > 1 ? 'ember' : 'sea', .25);
    P.seg(x, y, cx + (R + L) * Math.cos(th), cy + (R + L) * Math.sin(th), { w: 2, a: .85, seed: i });
    const old = i % stride === 0;
    if (old) P.knot(x, y, 4, .9); else P.circle(x, y, 4, { w: 1.1, a: .8, seed: i + 9 });
  });
  P.label('outer faint ring: gain 1 (the genome)', cx, cy + R + 85, { size: 13, align: 'center' });
  if (stride > 1) P.label('filled: old points · hollow: grown', cx, cy + R + 104, { size: 13, align: 'center' });
  // right: the output arrow while the input turns once
  const ox = 640, oy = 300, all = tg.concat(r.trace), mx = Math.max(...all.map(v => Math.hypot(v[0], v[1]))), S = 190 / (mx || 1);
  P.label('what the ring says while the input turns once', ox, 46, { size: 15, bold: true, align: 'center' });
  P.thread([ox - 210, oy], [ox + 210, oy], { a: .25 }); P.thread([ox, oy - 210], [ox, oy + 210], { a: .25 });
  P.curve(tg.map(v => [ox + S * v[0], oy + S * v[1]]), { close: true, w: 6, a: .13, wob: 0 });
  P.curve(r.trace.map(v => [ox + S * v[0], oy + S * v[1]]), { close: true, w: 1.7, a: .9, seed: 7 });
  const k = Math.floor(st.t) % r.trace.length, v = r.trace[k];
  P.arrow(ox, oy, ox + S * v[0], oy + S * v[1], { w: 2.2 });
  P.label('wide faint loop: the target', ox + 90, oy + 228, { size: 13 });
  // numbers: this lineage's test (fresh slow inputs, Python), then this one drawn sweep
  const TK = { genome: 'reset', keep: 'keep', smooth: 'smooth', sleep: 'sleep_self', sleep_practice: 'sleep_self_then_task', practice: 'reset_then_task', relearn: 'relearn', past: 'past_1x' };
  const tkey = st.stage === 'small' ? null : st.stage === 'shrink' ? 'shrink_half' : `grow_${st.stage}x`;
  let s = '';
  if (tkey && c.test) {
    const d = c.test[tkey], a = TK[st.arm], kept = (d.reset - d[a]) / (d.reset - d.relearn);
    s = a === 'past_1x' ? `Its 1x past self, on test inputs: error ${d[a].toFixed(4)}.` : `On test inputs, this lineage keeps ${kept.toFixed(2)} of the skill (0 = genome only, 1 = learned at this size).`;
  } else if (c.test) {
    s = 'The small brain, before it grows.';
  }
  $('out').textContent = s;
  const big = st.stage === 'small' ? c.sizes['0.5'] : st.stage === 'shrink' ? null : c.sizes[st.stage];
  let w = `Error on the drawn sweep: ${err(r.trace, tg).toFixed(4)}`;
  if (big) w += ` (genome only ${err(big.genome.trace, tg).toFixed(4)}, ${big.relearn ? 'learned at this size' : 'learned'} ${err((big.relearn || big.learned).trace, tg).toFixed(4)})`;
  else w += ` (its 1x past self ${err(c.shrink.past.trace, tg).toFixed(4)})`;
  $('sweep').textContent = w + '. The sweep (one steady turn of the input) is not what the parts practised on, so the drawing can disagree with the test, most for the relay.';
}

const seg = (id, fn) => $(id).querySelectorAll('button').forEach(bt => bt.onclick = () => { $(id).querySelectorAll('button').forEach(x => x.classList.remove('on')); bt.classList.add('on'); fn(bt.dataset.v); armButtons(); draw(); });
seg('part', v => st.part = +v);
seg('skill', v => st.kappa = +v);
seg('stage-sel', v => st.stage = v);
armButtons(); draw();
setInterval(() => { st.t += 0.5; draw(); }, 60);
</script>
</body>
</html>
