<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Two new words for the genome: what moves what in the body, and a state to keep. The brain is that chain read backwards. Cut a link and watch which brain lines stop growing.">
<style>
.g-pick{display:flex;flex-wrap:wrap;gap:6px}
#sentence{font-style:italic}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="Left: the chosen animal's senses and muscles joined by threads that say what moves what. Right: every line of its hand-wired brain, filled in where the chain grew it back."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label><span class="g-pick" id="pick"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg"><button class="cc-btn on" type="button" id="chain">@@AG:fields:button@@</button><button class="cc-btn" type="button" id="flat">@@AG:fields:button-2@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="mend">@@AG:fields:button-3@@</button></div>
      </div>
      <p id="sentence"></p>
      <p id="count"></p>
      <p><b>Try this.</b> On the fly, click the two knots on the threads under <i>halt</i> (how fast it tips). No muscle can answer a tip any more, so the lines for leaning, levelling and steadying stop growing. In the air, losing the rate sense is the difference between no crash and 96 crashes.</p>
      <div class="cc-note"><b>Honest note.</b> The lines on the right are plans, compared as lists. Only the fly was also built and flown, and its numbers (how strongly each link pulls) were copied from the hand-wired fly, not found. The rule was written by someone who had read all six hand-wired brains; only the chains were written blind, by six readers who saw the body and nothing else. One reader per animal.</div>
      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Rests on</th></tr>
          <tr><td>Fly: brain lines grown back from the chain</td><td class="ok">7 of 13, and 3 more with the same wiring under another verb; nothing grown that the fly lacks</td><td>one blind chain; exact comparison</td></tr>
          <tr><td>Fly: the grown plan becomes the same board as the hand-wired one</td><td class="ok">same 5 adders and 2 feeds; equal outputs over 200 ticks</td><td>the compiler builds both; 2 grown links had no number and stayed unwired</td></tr>
          <tr><td>Fly in the air, grown chain against hand board</td><td class="ok">251 fruit and 0 crashes each, equal in all 10 rooms</td><td>10 rooms of 20 s, exact adders, perfect eye</td></tr>
          <tr><td>The same fly with the rate link cut</td><td class="fail">193 fruit, 96 crashes (best retuned: 231 and 8, or 209 and 0)</td><td>same 10 rooms, 4 strengths</td></tr>
          <tr><td>Tilt and its rate in the wrong order</td><td class="">251 fruit, 0 crashes: no harm</td><td>same 10 rooms; I predicted a crash</td></tr>
          <tr><td>All six animals: brain lines grown back</td><td class="">from 5 to 17 of 89 (28 counting same wiring, other verb)</td><td>six blind chains, one reader each</td></tr>
          <tr><td>Lines grown that match nothing in the animal</td><td class="fail">37</td><td>mostly on the human, the tentacle and BOLT</td></tr>
          <tr><td>Without the chain (each need writes straight to its muscles)</td><td class="">14 of 89: nearly as many</td><td>outside the fly the chain adds little</td></tr>
        </table>
        <p><b>What it means.</b> The fly's brain is a stack of corrections, and that stack is the body's own chain of causes turned round. A reader who never saw the brain wrote the chain from the body, and the brain came back. What the chain adds is the senses no need ever names: nobody "needs" a tipping rate, but the fly crashes without it. The order of the rungs did not matter in the air.</p>
        <p>@@AG:fields:p-3@@</p>
        <p>@@AG:fields:p-4@@ <code>python autobrain/causal/regrow.py</code>, <code>fly_board.py</code>, <code>fly_live.py</code>. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/autobrain/causal/README.md">Write-up</a> · <a href="../bestiary/genomes.html">The bestiary as genomes</a> · <a href="./">The designer</a> · <a href="../fly/">The fly</a></p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="chain-data.js"></script>
<script src="chain.js"></script>
<script>
const DATA = window.CHAIN_DATA.creatures;
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const W = cv.width, H = cv.height;
let cur = DATA.findIndex(c => c.name === 'fly'), flat = false, cut = new Set(), knots = [];

function overlayNow(c) {                                   // the overlay with the cut links taken out
  const mv = {};
  for (const s in c.overlay.moved_by) mv[s] = c.overlay.moved_by[s].filter(x => !cut.has(s + '<' + x.by));
  return { moved_by: mv, needs: c.overlay.needs };
}
function served(c) { return c.base_lines ? c.overlay.needs.filter(x => x.approach === true && x.sensed_by === 'eyes').map(x => x.what) : []; }

function layout(c) {                                       // muscles at the bottom, each sense above what moves it
  const mv = c.overlay.moved_by, acts = c.card.actions, lvl = {};
  const depth = (s, seen) => { if (acts.includes(s)) return 0; if (s in lvl) return lvl[s]; if (seen.includes(s)) return 0;
    const ms = (mv[s] || []).map(x => depth(x.by, seen.concat([s]))); return ms.length ? 1 + Math.max(...ms) : 1; };
  const names = new Set(); for (const s in mv) { names.add(s); mv[s].forEach(x => names.add(x.by)); }
  for (const s of names) lvl[s] = depth(s, []);
  const top = Math.max(1, ...Object.values(lvl)), rows = {};
  for (const s of names) (rows[lvl[s]] = rows[lvl[s]] || []).push(s);
  const pos = {};
  for (const l in rows) rows[l].forEach((s, i) => { pos[s] = [40 + 480 * (i + 0.5) / rows[l].length, 590 - 500 * l / top + (i % 2) * 16]; });
  return pos;
}

function draw() {
  const c = DATA[cur], pos = layout(c), acts = c.card.actions;
  const grown = Chain.grow(c.card, overlayNow(c), flat, served(c)).lines;
  const base = c.hand.map((h, i) => c.before[i] === 2 ? h : null).filter(Boolean);      // lines the older designer already grew
  const m = Chain.match(base.concat(grown), c.hand, c.card);
  P.ground(W, H, 4);
  P.label('what moves what (click a knot to cut)', 280, 30, { size: 17, align: 'center' });
  knots = [];
  const entry = new Set(c.overlay.needs.map(n => n.keep || (n.approach === true ? n.sensed_by : null)).filter(Boolean));
  let k = 0;
  for (const s in c.overlay.moved_by) for (const x of c.overlay.moved_by[s]) {
    const a = pos[s], b = pos[x.by], id = s + '<' + x.by, off = cut.has(id);
    const mx = (a[0] + b[0]) / 2 + ((k % 3) - 1) * 6, my = (a[1] + b[1]) / 2;
    if (!off) { P.thread([a[0], a[1]], [b[0], b[1]], { sag: 6, a: 0.75, seed: 10 + k }); P.knot(mx, my, 4.2); }
    else { P.seg(a[0], a[1], b[0], b[1], { w: 0.6, a: 0.18, seed: 10 + k }); P.circle(mx, my, 5, { w: 1, a: 0.6, seed: k }); }
    knots.push([mx, my, id]); k++;
  }
  for (const s in pos) { const [x, y] = pos[s], isAct = acts.includes(s);
    if (entry.has(s)) P.smudge(x, y, 20, 14, { tint: 'ember', a: 0.55 });
    if (isAct) P.ball(x, y, 9, { seed: s.length, wash: Pyro.tint("clay", 0.5) });
    else P.circle(x, y, 9, { seed: s.length + 3, w: 1.4 });
    P.label(s.replace(/_/g, ' '), x, y - 15, { size: 13, align: 'center' }); }
  P.smudge(40, 622, 10, 8, { tint: 'ember', a: 0.6 }); P.label('a need enters here', 56, 627, { size: 12, a: 0.75 });
  P.ball(190, 622, 6, { seed: 2, wash: Pyro.tint('clay', 0.5) }); P.label('muscle', 202, 627, { size: 12, a: 0.75 });
  P.circle(270, 622, 6, { seed: 3 }); P.label('sense', 282, 627, { size: 12, a: 0.75 });
  P.arrow(535, 300, 575, 300, { w: 1.4 });
  P.label('the brain a person wired', 740, 30, { size: 17, align: 'center' });
  const n = c.hand.length, step = Math.min(30, 470 / n);
  c.hand.forEach((h, i) => { const y = 64 + i * step, mk = m.marks[i];
    if (mk === 2) P.ball(596, y, 8, { seed: 70 + i, wash: Pyro.tint('moss', 0.55) });
    else if (mk === 1) { P.circle(596, y, 8, { seed: 70 + i, w: 1.4 }); P.smudge(596, y, 8, 8, { tint: 'ochre', a: 0.5 }); }
    else P.circle(596, y, 7, { seed: 70 + i, w: 1, a: 0.5 });
    P.label(h.does.replace(/_/g, ' ') + '  ·  ' + h.want.split('/').slice(2).join(' ').replace(/_/g, ' '), 614, y + 5, { size: Math.min(14, step * 0.55), a: mk ? 0.95 : 0.55 }); });
  const yb = 64 + n * step + 22, extra = m.unmatched.length;
  if (extra) { P.smudge(596, yb, 9, 9, { tint: 'rust', a: 0.7 }); P.label(extra + ' grown lines match nothing in this animal', 614, yb + 5, { size: 13 }); }
  P.ball(596, 612, 6, { seed: 1, wash: Pyro.tint('moss', 0.55) }); P.label('grown back', 608, 617, { size: 12, a: 0.75 });
  P.circle(700, 612, 6, { seed: 2 }); P.smudge(700, 612, 6, 6, { tint: 'ochre', a: 0.5 }); P.label('same wiring, other verb', 712, 617, { size: 12, a: 0.75 });
  document.getElementById('sentence').textContent = 'The ' + c.title + '. ' + c.sentence;
  const full = m.marks.filter(x => x === 2).length, wire = m.marks.filter(x => x === 1).length;
  document.getElementById('count').textContent = 'Grown back: ' + full + ' of ' + n + ' brain lines' + (wire ? ', ' + wire + ' more with the same wiring under another verb' : '') +
    (extra ? ', and ' + extra + ' lines the animal does not have' : '') + (cut.size ? '. Links cut: ' + cut.size : '') + '. Its reader listed ' + c.cannot_say + ' things the two words cannot say.';
}

cv.addEventListener('click', e => { const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width, y = (e.clientY - r.top) * H / r.height;
  let best = null, bd = 16 * 16; for (const [kx, ky, id] of knots) { const d = (kx - x) ** 2 + (ky - y) ** 2; if (d < bd) { bd = d; best = id; } }
  if (best) { cut.has(best) ? cut.delete(best) : cut.add(best); draw(); } });
const pick = document.getElementById('pick');
DATA.forEach((c, i) => { const b = document.createElement('button'); b.className = 'cc-btn' + (i === cur ? ' on' : ''); b.type = 'button'; b.textContent = c.title;
  b.onclick = () => { cur = i; cut = new Set(); [...pick.children].forEach((x, j) => x.classList.toggle('on', j === i)); draw(); }; pick.appendChild(b); });
const bc = document.getElementById('chain'), bf = document.getElementById('flat');
bc.onclick = () => { flat = false; bc.classList.add('on'); bf.classList.remove('on'); draw(); };
bf.onclick = () => { flat = true; bf.classList.add('on'); bc.classList.remove('on'); draw(); };
document.getElementById('mend').onclick = () => { cut = new Set(); draw(); };
window.__chain = { state: () => ({ cur, flat, cut: [...cut], knots }), draw };
draw();
</script>
</body>
</html>
