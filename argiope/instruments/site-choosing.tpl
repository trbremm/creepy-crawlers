<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.ch-read { font-variant-numeric: tabular-nums; }
.ch-read b { font-weight: 600; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="560" aria-label="Candidates drawn at their exam error, the judge's noisy view beside each, the judge's pick and the true best marked"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label for="tau">@@AG:fields:label@@</label><input id="tau" type="range" min="0.2" max="6" step="0.1" value="@@AG:initial:tau@@"></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="worlds"><button class="cc-btn on" type="button" data-k="1">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-k="2">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-k="4">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-k="8">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label for="n">@@AG:fields:label-3@@</label><input id="n" type="range" min="2" max="20" step="1" value="@@AG:initial:n@@"></div>
        <div class="cc-row"><button class="cc-btn" id="one" type="button">@@AG:fields:button-5@@</button><button class="cc-btn" id="many" type="button">@@AG:fields:button-6@@</button><button class="cc-btn" id="reset" type="button">@@AG:fields:button-7@@</button></div>
      </div>
      <p class="ch-read" id="read"></p>
      <p>@@AG:fields:p-3@@</p>
      <div class="cc-note"><b>Honest note.</b> The judge's noise (1.87 mm/s² for one world, smaller with more worlds) was fitted on 32 training worlds of the motion designers. On 1,536 frozen recursive searches with fresh worlds, re-judging the top 3 on 3 more worlds cut the gap from 0.416 to 0.324 mm/s² (the law predicted a bigger cut). The same law showed that breeding the designers was nearly blind; judging each on 16 children instead of 1 won in 23 of 32 lines. In memory I first blamed individuality: each life seemed to want its own recipe. That was wrong. Split in time, a creature's own judge lost to the hive's pick (1.91 against 1.01 mm/s²), so memory follows the same noise law.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Re-judging finalists closes part of the gap (motion)</td><td class="ok">0.416 → 0.324 mm/s², 7 of 8 lines</td><td>1,536 frozen sets, 8 fresh exam worlds</td></tr>
          <tr><td>Law orders six budget policies (uniform search)</td><td class="ok">6 of 6 in order</td><td>2,000 sets each, fresh worlds</td></tr>
          <tr><td>A second life fixes memory</td><td class="fail">worse, ×1.27 to ×1.34</td><td>3 lives, 6 orders, 5 arms</td></tr>
          <tr><td>Breeding designers on 16 children instead of 1 (motion)</td><td class="ok">23 of 32 lines better, 85% of the gap to uniform closed</td><td>32 lines, 12 fresh worlds × 8 seeds</td></tr>
          <tr><td>A creature picks better from its own life (Hive 3.0 menu)</td><td class="fail">worse: 1.91 against 1.01 mm/s²</td><td>3 lives split in time, 6 orders + 768 sets</td></tr></table>
        <p>@@AG:fields:p-5@@ <code>choosing/</code> in the repository (<code>python choosing/test.py --verify</code>). Notebook: <a href="../journal/#choosing">journal, 16 December</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script>
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const W = cv.width, H = cv.height, S1 = 1.87;
const $ = id => document.getElementById(id);
let k = 1, set = null, tally = { n: 0, found: 0, chosen: 0, hit: 0 };
const gauss = () => { let u = 0, v = 0; while (!u) u = Math.random(); v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
function draw1() {
  const tau = +$('tau').value, n = +$('n').value, s = S1 / Math.sqrt(k);
  const t = Array.from({ length: n }, () => 10 + tau * gauss());
  const d = t.map(x => x + s * gauss());
  const pick = d.indexOf(Math.min(...d)), best = t.indexOf(Math.min(...t));
  const mean = t.reduce((a, b) => a + b, 0) / n;
  tally.n++; tally.found += mean - t[best]; tally.chosen += mean - t[pick]; tally.hit += pick === best;
  return { t, d, pick, best, tau, s };
}
function law(tau, s) { return tau / Math.sqrt(tau * tau + s * s); }
function render() {
  P.ground(W, H);
  if (!set) return;
  const { t, d, pick, best } = set, n = t.length;
  const all = t.concat(d), lo = Math.min(...all) - 0.5, hi = Math.max(...all) + 0.5;
  const y = v => 70 + (v - lo) / (hi - lo) * (H - 150);
  const x = i => 90 + (i + 0.5) * (W - 140) / n;
  P.thread([70, 50], [70, H - 60], { a: 0.35 });
  P.label('better', 22, 64, { size: 15 }); P.label('worse', 22, H - 66, { size: 15 });
  for (let i = 0; i < n; i++) {
    P.seg(x(i), y(t[i]), x(i) + 18, y(d[i]), { a: 0.25, w: 0.8 });
    P.smudge(x(i) + 18, y(d[i]), 7, 7, { tint: 'ash', a: 0.45 });
    P.ball(x(i), y(t[i]), 11, { seed: i + 1, wash: i === best ? Pyro.tint('moss', 0.45) : (i === pick ? Pyro.tint('ember', 0.5) : undefined) });
    if (i === best) P.circle(x(i), y(t[i]), 17, { a: 0.6, seed: 99 });
  }
  P.arrow(x(pick), y(t[pick]) - 48, x(pick), y(t[pick]) - 16, { a: 0.85 });
  P.label('judge keeps', x(pick), y(t[pick]) - 54, { size: 15, align: 'center' });
  P.label('balls: exam error · smudges: what the judge sees', W / 2, H - 22, { size: 15, align: 'center' });
}
function readout() {
  const tau = +$('tau').value, s = S1 / Math.sqrt(k);
  if (!tally.n) { $('read').innerHTML = 'Draw a set to start the tally.'; return; }
  const kept = tally.chosen / tally.found;
  $('read').innerHTML = `${tally.n} sets · best picked <b>${Math.round(100 * tally.hit / tally.n)}%</b> · share of the found gain that was chosen <b>${(100 * kept).toFixed(0)}%</b> (law: ${(100 * law(tau, s)).toFixed(0)}%)`;
}
function go(m) { for (let i = 0; i < m; i++) set = draw1(); render(); readout(); }
$('one').onclick = () => go(1); $('many').onclick = () => go(500);
$('reset').onclick = () => { tally = { n: 0, found: 0, chosen: 0, hit: 0 }; readout(); };
for (const id of ['tau', 'n']) $(id).oninput = () => { tally = { n: 0, found: 0, chosen: 0, hit: 0 }; go(1); };
document.querySelectorAll('#worlds button').forEach(b => b.onclick = () => {
  document.querySelectorAll('#worlds button').forEach(x => x.classList.toggle('on', x === b));
  k = +b.dataset.k; tally = { n: 0, found: 0, chosen: 0, hit: 0 }; go(1);
});
go(1);
</script>
</body>
</html>
