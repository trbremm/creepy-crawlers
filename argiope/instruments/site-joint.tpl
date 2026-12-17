<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.jn-seg{display:flex;flex-wrap:wrap;gap:6px}
.jn-chain{border-collapse:collapse;width:100%;font-size:14.5px;margin:8px 0 4px}
.jn-chain td,.jn-chain th{padding:4px 6px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.jn-chain th{color:var(--mute);font-weight:600;white-space:nowrap}
.jn-bad{color:var(--ember);font-weight:600}
.jn-lost{color:var(--mute);font-style:italic}
.jn-read{font-variant-numeric:tabular-nums}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="680" aria-label="A fish in open water with food crumbs and one dark pursuer; two bars show how hard each wish pulls on its steering"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label><span class="jn-seg" id="intent"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label><span class="jn-seg" id="tissue"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="seam"><button class="cc-btn on" type="button" data-v="seam">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-v="straight">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-v="muted">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn" type="button" data-v="0.25">@@AG:fields:button-4@@</button><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-v="4">@@AG:fields:button-6@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-7@@</button><button class="cc-btn" type="button" id="again">@@AG:fields:button-8@@</button></div>
      </div>
      <p class="jn-read" id="read"></p>
      <table class="jn-chain" id="chain"></table>
      <p>@@AG:fields:p-3@@ <b>flees both</b>, with <b>widely spaced nerves and strong signals</b>. The reader gets one gene wrong, and the fish swims straight at the hunter. Nothing after the reader can know: the genes are well formed, the card passes its checks, the brain is wired exactly as the card says.</p>
      <p>@@AG:fields:p-4@@</p>
      <div class="cc-note"><b>Honest note.</b> Only the 16 sentence pairs saved from the reader's test run here (free typing needs the language model). The fish's body, its beat and its gains come from the fish's card, not from the sentence. The seeing heads on this page are the compiled board's frozen parts and match it to 0.00001 on 160 frames; the nerve cord behind them is the simpler shelf cord, so this fish is caught a little more often than the compiled one. Adding the two wishes and clipping the sum is one handwritten line.</div>
      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <div id="found"></div>
      </details>
      <details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
        <p>@@AG:fields:p-5@@<a href="../volume/reread.html">A sentence takes root</a>). In the other, a <a href="../autobrain/">body card</a> lists what an animal senses, does and needs, and a compiler wires a brain from it (<a href="../bodygen/">Grow a body</a>). This page is the joint between them.</p>
        <p>@@AG:fields:p-6@@</p>
        <p>@@AG:fields:p-7@@ <code>joint/translate.py</code>, <code>joint/board.py</code>, <code>joint/life.py</code>; this page <code>docs/joint/joint.js</code>; check <code>node joint/check.cjs</code>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../bodygen/runtime.js"></script>
<script src="../bodygen/grow.js"></script>
<script src="../bodygen/brain.js"></script>
<script src="../bodygen/draw.js"></script>
<script src="data.js"></script>
<script src="joint.js"></script>
<script>
(function () {
'use strict';
const cv = document.getElementById('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = cv.width, H = cv.height;
const D = JOINT_DATA, G = GENOMES, WC = WATER.WC, stock = G.fish.card;
const NUM = { amp: stock.numbers.wave_amp, gain: stock.numbers.steer_gain, vigour: stock.numbers.vigour };
const INTENTS = [...new Set(D.reads.map(r => r.intent))], TISSUES = [...new Set(D.reads.map(r => r.tissue))];
const S = { intent: 0, tissue: 3, seam: 'seam', speed: 1, paused: false, seed: 5000 };
const q = new URLSearchParams(location.search);
for (const k of ['intent', 'tissue', 'seed']) if (q.has(k)) S[k] = +q.get(k);
if (q.has('seam')) S.seam = q.get('seam');
let plan, pond, read, tr, trail = [], htrail = [], acc = 0, cam = [0, 0], rest = 0;
const words = b => [b[0] === '0' ? 'toward food' : 'away from food', b[1] === '0' ? 'toward the hunter' : 'away from the hunter'];

function build() {
  read = D.reads.find(r => r.intent === INTENTS[S.intent] && r.tissue === TISSUES[S.tissue]);
  tr = Joint.card(read.read, stock); plan = BodyGen.grow(stock, G.fish.shape);
  const seam = tr.card.needs.map(n => n.approach ? 1 : -1);
  if (S.seam === 'straight') seam[1] = 1; if (S.seam === 'muted') seam[1] = 0;
  const brain = new Joint.OrganBrain(tr.card, NUM, seam);
  pond = new Joint.Pond(BodyGen.waterBody(plan, WATER), brain, S.seed); trail = []; htrail = []; rest = 0; cam = [0, 0];
  chain(); window.JOINT_STATE = { read, card: tr.card, lost: tr.lost, seam, pond };
}
function chain() {
  const a = read.asked, r = read.read, w = words(r), wa = words(a), rows = [];
  const gene = (k, txt) => a[k] === r[k] ? txt : `<span class="jn-bad">${txt} (misread)</span>`;
  rows.push(`<tr><th>You asked</th><td>${read.intent}. ${read.tissue}.</td></tr>`);
  rows.push(`<tr><th>The reader wrote</th><td><b>${r}</b>: ${gene(0, w[0])}, ${gene(1, w[1])}; ` +
    D.tissue.map((t, k) => gene(2 + k, `${t[0]} ${r[2 + k] === '1' ? t[2] : t[1]}`)).join(', ') + `</td></tr>`);
  rows.push(`<tr><th>The card says</th><td>` + tr.card.needs.map(n => `need: <b>${n.approach ? 'approach' : 'avoid'}</b> the ${n.what}, seen by ${n.sensed_by.replace('_', ' ')}`).join('<br>') + `</td></tr>`);
  rows.push(`<tr><th>No place on the card</th><td class="jn-lost">` + tr.lost.map(l => `${l.field} = ${l.value}`).join(', ') + `</td></tr>`);
  const bud = D.bank[r];
  rows.push(`<tr><th>In the reader's own world</th><td>these genes grow ${bud[2]} nerve links; the forager survives ${bud[0]} of 32 chases and eats ${bud[1]} meals` +
    (a !== r ? `. What you asked for (${a}) would survive ${D.bank[a][0]} and eat ${D.bank[a][1]}` : '') + `.</td></tr>`);
  document.getElementById('chain').innerHTML = rows.join('');
}
const K = 26;
const sc = p => [W / 2 + K * (p[0] - cam[0]), H / 2 - K * (p[1] - cam[1])];
function draw() {
  const b = pond.body; cam = [cam[0] + 0.08 * (b.x - cam[0]), cam[1] + 0.08 * (b.y - cam[1])];
  P.ground(W, H, 7);
  const step = 5 * K, o = sc([0, 0]); P.grid(0, 0, W, H, step, { offx: ((o[0] % step) + step) % step, offy: ((o[1] % step) + step) % step, a: 0.13 });
  for (const f of pond.food) { const p = sc(f); if (p[0] > -20 && p[0] < W + 20 && p[1] > -20 && p[1] < H + 20) P.ball(p[0], p[1], 8, { wash: Pyro.tint('moss', 0.55), seed: Math.round(f[0] * 31 + f[1] * 17) }); }
  if (trail.length > 2) P.trail(trail.map(sc), { a: 0.4, w: 2.4 });
  if (htrail.length > 2) P.trail(htrail.map(sc), { a: 0.3, w: 3.2 });
  const hp = sc(pond.hunter); P.smudge(hp[0], hp[1], 26, 26, { a: 0.35 }); P.ball(hp[0], hp[1], 15, { wash: Pyro.tint('plum', 0.75), seed: 9 }); P.label('hunter', hp[0], hp[1] - 24, { size: 13, align: 'center' });
  const fp = sc([b.x, b.y]);
  BodyDraw.drawPlan(P, plan, { x: fp[0], y: fp[1], th: b.th, bends: b.bends[0].map((v, k) => v * plan.joints[k].axis) }, { scale: K, seed: 3 });
  // the two wishes pulling on the steering
  const bx = W - 120, by = 70, br = pond.brain; P.plate(W - 250, 14, 236, 118, {});
  P.label('each wish pulls the steering', W - 240, 34, { size: 13 });
  [['food', 'moss'], ['hunter', 'plum']].forEach(([name, tint], k) => { const v = br.seam[k] * br.so[k], y = by + 26 * k, len = Math.max(-80, Math.min(80, v * 55));
    P.label(name, W - 240, y + 4, { size: 13 }); P.seg(bx - 80, y, bx + 80, y, { a: 0.25, w: 1, ends: false }); P.seg(bx, y - 7, bx, y + 7, { a: 0.5, w: 1.2, ends: false });
    if (Math.abs(len) > 2) { ctx.fillStyle = Pyro.tint(tint, 0.6); ctx.fillRect(Math.min(bx, bx + len), y - 5, Math.abs(len), 10); P.seg(bx, y, bx + len, y, { w: 2, ends: false }); } });
  P.label(pond.meals + ' eaten in ' + (pond.t * WC.DT).toFixed(0) + ' s', 16, 26, { size: 17 });
  if (!pond.alive) P.label('caught after ' + (pond.t * WC.DT).toFixed(1) + ' s', W / 2, H / 2 - 70, { size: 24, align: 'center' });
}
function tick() {
  pond.step(); if (pond.t % 2 === 0) { trail.push([pond.body.x, pond.body.y]); if (trail.length > 160) trail.shift(); htrail.push(pond.hunter.slice()); if (htrail.length > 60) htrail.shift(); }
  if (!pond.alive || pond.t >= Joint.POND.SECS / WC.DT) { rest++; if (rest > 150) { S.seed++; build(); } }
}
function status() {
  const w = words(read.read);
  document.getElementById('read').innerHTML = `This fish steers <b>${w[0]}</b> and <b>${S.seam === 'muted' ? 'cannot see the hunter' : S.seam === 'straight' && read.read[1] === '1' ? 'toward the hunter (seam left out)' : w[1]}</b>. ` +
    (pond.alive ? `Alive, ${pond.meals} meals, hunter ${Math.hypot(pond.body.x - pond.hunter[0], pond.body.y - pond.hunter[1]).toFixed(0)} m away.` : `Caught after ${(pond.t * WC.DT).toFixed(1)} s with ${pond.meals} meals. A new pond follows.`);
}
let n = 0;
function frame() { if (!S.paused) { acc += S.speed * 0.9; while (acc >= 1) { tick(); acc -= 1; } } draw(); if (n++ % 10 === 0) status(); requestAnimationFrame(frame); }
function seg(id, key, num, rebuild) { const box = document.getElementById(id); box.querySelectorAll('button').forEach(b => { b.classList.toggle('on', b.dataset.v === String(S[key]));
  b.onclick = () => { S[key] = num ? +b.dataset.v : b.dataset.v; box.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); if (rebuild) build(); }; }); }
function fill(id, list, key) { document.getElementById(id).innerHTML = list.map((t, i) => `<button class="cc-btn" type="button" data-v="${i}">${t}</button>`).join(''); seg(id, key, true, true); }
fill('intent', INTENTS, 'intent'); fill('tissue', TISSUES, 'tissue'); seg('seam', 'seam', false, true); seg('speed', 'speed', true);
document.getElementById('pause').onclick = e => { S.paused = !S.paused; e.target.textContent = S.paused ? 'Run' : 'Pause'; };
document.getElementById('again').onclick = () => { S.seed++; build(); };
build();
const L = D.life, row = (k, name) => `<tr><td>${name}</td><td class="${L[k].alive > L[k].worlds / 2 ? 'ok' : 'fail'}">${L[k].alive} of ${L[k].worlds}</td><td>${L[k].meals}</td></tr>`;
const whole = D.reads.filter(r => r.asked === r.read).length, cardok = D.reads.filter(r => r.asked.slice(0, 2) === r.read.slice(0, 2)).length;
document.getElementById('found').innerHTML =
  `<p>The compiled brain in 16 ponds of 30 seconds each, one hunter per pond (one run each; nothing trained or tuned):</p>
  <table class="cc-claims"><tr><th>Fish</th><th>Alive</th><th>Meals</th></tr>` +
  row('seek food, flee hunter', 'seeks food, flees the hunter') + row('seek both', 'seeks both') + row('flee food, seek hunter', 'flees food, seeks the hunter') + row('flee both', 'flees both') +
  row('hunter organ muted', 'seeks food, hunter eye cut') + row('no hunter in the pond', 'seeks food, no hunter at all') +
  row('faint signals (eye x0.84)', 'seeks food, flees; faint signals') + row('strong signals (eye x1.16)', 'seeks food, flees; strong signals') + `</table>
  <p>The four wishes come out in the same order as in the reader's own forager world: fleeing the hunter is what keeps both animals alive, and seeking food is what feeds them. Fleeing costs this fish half its food (169 meals against 320 with no hunter).</p>
  <p>Of the six genes, the card has a place for two. Over all 64 recipes those two carry 85% of who survives in the forager world and 64% of the meals. But among the 16 recipes that ask for the same sensible animal, the four nerve genes alone move survival from 1 to 32 of 32 chases. The card cannot say any of that, and this fish does not need it: its seeing head is a finished part, and making its signals fainter or stronger changed its meals by 2% and 8%.</p>
  <p>Of the ${D.reads.length} sentence pairs here the reader wrote all six genes right for ${whole}, and the two the card keeps for ${cardok}. On the full test of 32 it is 10 and 22. So the hand-over hides the reader's nerve mistakes, and lets every mistake about the wish through.</p>`;
frame();
})();
</script>
</body>
</html>
