<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.bg-read{font-variant-numeric:tabular-nums}
.bg-ports{width:100%;border-collapse:collapse;font-size:14.5px}
.bg-ports td,.bg-ports th{padding:3px 6px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.bg-row input[type=range]{flex:1;min-width:90px}
.bg-row output{min-width:3.2em;text-align:right;font-variant-numeric:tabular-nums}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="680" aria-label="A grown fish swimming to food in a round pond, with its body plan in the corner"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="who"><button class="cc-btn on" type="button" data-v="fish">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-v="pillbug">@@AG:fields:button-2@@</button></span></div>
        <div id="fishctl">
        <div class="cc-row bg-row"><label for="pieces">@@AG:fields:label-2@@</label><input id="pieces" type="range" min="6" max="24" step="1" value="@@AG:initial:pieces@@"><output id="o_pieces"></output></div>
        <div class="cc-row bg-row"><label for="plen">@@AG:fields:label-3@@</label><input id="plen" type="range" min="0.15" max="0.4" step="0.01" value="@@AG:initial:plen@@"><output id="o_plen"></output></div>
        <div class="cc-row bg-row"><label for="fin">@@AG:fields:label-4@@</label><input id="fin" type="range" min="1" max="5" step="0.1" value="@@AG:initial:fin@@"><output id="o_fin"></output></div>
        <div class="cc-row bg-row"><label for="head">@@AG:fields:label-5@@</label><input id="head" type="range" min="0.3" max="0.9" step="0.01" value="@@AG:initial:head@@"><output id="o_head"></output></div>
        <div class="cc-row"><label>@@AG:fields:label-6@@</label>
          <span class="cc-seg" id="axis"><button class="cc-btn on" type="button" data-v="plain">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-v="mirrored">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-7@@</label>
          <span class="cc-seg" id="mode"><button class="cc-btn on" type="button" data-v="typed">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-v="rule">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-v="curve">@@AG:fields:button-7@@</button></span></div>
        </div>
        <div class="cc-row"><label>@@AG:fields:label-8@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn" type="button" data-v="0.25">@@AG:fields:button-8@@</button><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-9@@</button><button class="cc-btn" type="button" data-v="4">@@AG:fields:button-10@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-11@@</button></div>
      </div>
      <p class="bg-read" id="read"></p>
      <p>@@AG:fields:p-3@@ <b>mirrored</b>. Nothing in the description changes, yet the fish now turns away from everything it wants and starves. Switch to <b>tried at birth</b>: before it sees any food the fish swims a few seconds with its steering held left, then right, and an observer notes which way and how fast it turns. The brain's steering is set from that, sign included, and the fish eats again. Then stretch it to 24 pieces or shrink it to 6 and compare the three ways of setting the strength.</p>
      <table class="bg-ports" id="ports"></table>
      <div class="cc-note"><b>Honest note.</b> The brain is the shelf fish (clock ring, wave chain, nerve cord, seeing ring; frozen parts, nothing trained here), built as long as the body. It is not yet the compiler's own board: that board has no browser runtime. The glue at each joint is one handwritten line. The fish has no sense of its own turning, so the birth trial is read by an outside observer. One pond type, one kind of water; the best-of-8 row was tuned on 4 ponds and a birth trial beat it, so it is no true ceiling. The pillbug's plan is drawn but its brain does not run here.</div>
      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <div id="found"><p>@@AG:fields:p-4@@</p></div>
      </details>
      <details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
        <p>@@AG:fields:p-5@@ <a href="../autobrain/">body card</a> says what the animal senses, does and needs. A small shape block adds the geometry the card does not hold: head, piece length, tail fin, legs per segment, where feelers reach. One grower turns the two into a plan: pieces, joints, legs, and every element of every sense and muscle placed on the body. The water body, the walker and this drawing are all read from the plan. Grown from their own numbers, the fish and the pillbug equal the hand-made bodies exactly.</p>
        <p>@@AG:fields:p-6@@</p>
        <p>@@AG:fields:p-7@@ <code>docs/bodygen/grow.js</code>, <code>brain.js</code>, <code>draw.js</code>; checks <code>node bodygen/check.cjs</code>; the comparison <code>sh bodygen/run.sh</code>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="runtime.js"></script>
<script src="grow.js"></script>
<script src="brain.js"></script>
<script src="draw.js"></script>
<script>
(function () {
'use strict';
const cv = document.getElementById('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = cv.width, H = cv.height;
const WC = WATER.WC, G = GENOMES, MIX = { clock: 'wave_invert_s2', wave: 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: 'bearing_s1', steer: 'steer_s1' };
const TYPED = G.fish.card.numbers.steer_gain, AMP = G.fish.card.numbers.wave_amp;
const S = { who: 'fish', pieces: 12, plen: 0.25, fin: 3, head: 0.5, axis: 'plain', mode: 'typed', speed: 1, paused: false };
const q = new URLSearchParams(location.search);
for (const k of ['pieces', 'plen', 'fin', 'head']) if (q.has(k)) S[k] = +q.get(k);
for (const k of ['axis', 'mode', 'who']) if (q.has(k)) S[k] = q.get(k);
let plan, body, brain, food, rnd, eaten = 0, ticks = 0, trail = [], effect = null, gain = TYPED, REF = null, pill = null, acc = 0;

function genome() {
  const card = JSON.parse(JSON.stringify(G.fish.card)); card.body.segments = S.pieces; card.actions.bends.size = S.pieces;
  const shape = JSON.parse(JSON.stringify(G.fish.shape)); shape.head = { length: S.head, width: S.head / 2 }; shape.spine = { piece_length: S.plen, tail_fin: S.fin, axis: S.axis };
  return { card, shape };
}
const make = (g, gn) => [BodyGen.waterBody(BodyGen.grow(g.card, g.shape), WATER), new BodyBrain.GenomeBrain(g.card, MIX, { amp: AMP, gain: gn })];
function regrow() {
  const g = genome(); plan = BodyGen.grow(g.card, g.shape);
  if (!REF) REF = BodyBrain.probe(() => make({ card: G.fish.card, shape: G.fish.shape }, TYPED));
  effect = BodyBrain.probe(() => make(g, TYPED));
  gain = S.mode === 'typed' ? TYPED : S.mode === 'rule' ? TYPED * 12 / S.pieces : BodyBrain.calibrate(gn => make(g, gn), TYPED, 'rate', REF.rate).gain;
  [body, brain] = make(g, gain); rnd = BodyBrain.mulberry32(5000); body.reset(0, 0, rnd() * 2 * Math.PI); food = BodyBrain.newFood(rnd, WC.NFOOD, WC.R_ARENA);
  eaten = 0; ticks = 0; trail = []; plan.ports.actions.bends.effect = { what: 'turn per second for one unit of steer', at_typed_strength: effect.rate, sign: Math.sign(effect.rate) };
  ports(); window.BODYGEN_STATE = { plan, gain, effect, REF, problems: plan.problems, fit: BodyGen.match(plan.ports, brain.ports) };
}
function tick() {
  const eye = SEEBUG.ringEyes(body.noseWorld(), body.th, food, brain.neye); body.step([brain.step(eye)]); ticks++;
  const n = body.noseWorld();
  for (let i = 0; i < food.length; i++) if (Math.hypot(food[i][0] - n[0], food[i][1] - n[1]) < WC.EAT) { eaten++; food[i] = BodyBrain.newFood(rnd, 1, WC.R_ARENA)[0]; }
  const r = Math.hypot(body.x, body.y); if (r > WC.R_ARENA) { body.x *= WC.R_ARENA / r; body.y *= WC.R_ARENA / r; }
  if (ticks % 2 === 0) { trail.push([body.x, body.y]); if (trail.length > 160) trail.shift(); }
  window.BODYGEN_STATE.eaten = eaten; window.BODYGEN_STATE.ticks = ticks;
}
const K = 30; let cam = [0, 0];
const sc = p => [W / 2 + 60 + K * (p[0] - cam[0]), H / 2 - K * (p[1] - cam[1])];
function drawFish() {
  if (ticks < 2) cam = [body.x, body.y];
  cam = [cam[0] + 0.08 * (body.x - cam[0]), cam[1] + 0.08 * (body.y - cam[1])];
  P.ground(W, H, 7);
  const step = 5 * K, o = sc([0, 0]); P.grid(0, 0, W, H, step, { offx: ((o[0] % step) + step) % step, offy: ((o[1] % step) + step) % step, a: 0.13 });
  P.circle(o[0], o[1], WC.R_ARENA * K + 6, { a: 0.4, w: 1.4, seed: 5 });
  for (const f of food) { const p = sc(f); if (p[0] > -20 && p[0] < W + 20 && p[1] > -20 && p[1] < H + 20) P.ball(p[0], p[1], 9, { wash: Pyro.tint('moss', 0.55), seed: Math.round(f[0] * 31 + f[1] * 17) }); }
  if (trail.length > 2) P.trail(trail.map(sc), { a: 0.4, w: 2.4 });
  BodyDraw.drawPlan(P, plan, { x: sc([body.x, body.y])[0], y: sc([body.x, body.y])[1], th: body.th, bends: body.bends[0].map((v, k) => v * plan.joints[k].axis) }, { scale: K, seed: 3 });
  // the plan at rest, with its ports
  const pw = 236, ph = 150; P.plate(10, H - ph - 10, pw, ph, {});
  const len = S.head + S.pieces * S.plen, k2 = Math.min((pw - 40) / len, 60);
  BodyDraw.drawPlan(P, plan, { x: 10 + pw - 22 - S.head / 2 * k2, y: H - ph / 2 - 2, th: 0 }, { scale: k2, ports: true, seed: 11 });
  P.label('the plan: ' + S.pieces + ' joints, ' + brain.neye + ' eyes', 20, H - ph + 8, { size: 13 });
  P.label(eaten + ' eaten in ' + (ticks * WC.DT).toFixed(0) + ' s', W - 16, 26, { size: 17, align: 'right' });
}
function drawPill() {
  P.ground(W, H, 9);
  if (!pill) pill = BodyGen.grow(G.pillbug.card, G.pillbug.shape);
  const t = performance.now() / 1000, legs = pill.limbs.map((L, i) => 0.45 * Math.sin(2 * Math.PI * t / 1.6 - Math.floor(i / 2) * 0.9 + (i % 2) * Math.PI));
  BodyDraw.drawPlan(P, pill, { x: W * 0.3, y: H / 2, th: 0, legs }, { scale: 36, ports: true, seed: 21 });
  P.label('pillbug, grown from its card: 7 segments, 14 legs, 4 whiskers, 2 feeler tips', W / 2, 34, { size: 17, align: 'center' });
  P.label('hips equal the hand-made walker exactly; legs swing here for show, no brain runs', W / 2, H - 26, { size: 14, align: 'center' });
}
function ports() {
  const rows = ['<tr><th>Port</th><th>Carries</th><th>Range</th><th>What one unit does</th></tr>'], p = S.who === 'fish' ? plan : (pill = pill || BodyGen.grow(G.pillbug.card, G.pillbug.shape));
  for (const dir of ['senses', 'actions']) for (const [k, v] of Object.entries(p.ports[dir])) {
    let eff = '<span style="color:var(--mute)">words only</span>';
    if (S.who === 'fish' && k === 'bends') eff = `one unit of steer turns it ${effect.rate.toFixed(2)} per second at the typed strength (card fish: ${REF.rate.toFixed(2)})`;
    rows.push(`<tr><td>${dir === 'senses' ? 'sense' : 'muscle'} <b>${k}</b></td><td>${v.code} of ${v.size}</td><td>${v.range[0]} to ${v.range[1]}</td><td>${eff}</td></tr>`);
  }
  document.getElementById('ports').innerHTML = rows.join('');
  const fit = S.who === 'fish' ? BodyGen.match(plan.ports, brain.ports) : [];
  document.getElementById('read').innerHTML = S.who === 'fish'
    ? `Steering strength in use: <b>${gain.toFixed(3)}</b> (card: ${TYPED}). Body and brain ports ${fit.length ? 'do not fit: ' + fit.join('; ') : 'fit'}.`
    : `The pillbug's ${Object.keys(p.ports.senses).length} senses and ${Object.keys(p.ports.actions).length} muscle ports, placed on ${p.mounts.length} spots of the grown body.`;
}
function frame() {
  if (S.who === 'fish') { if (!S.paused) { acc += S.speed * 0.9; while (acc >= 1) { tick(); acc -= 1; } } drawFish(); } else drawPill();
  requestAnimationFrame(frame);
}
function seg(id, key, num, grow) { const box = document.getElementById(id); box.querySelectorAll('button').forEach(b => { b.classList.toggle('on', b.dataset.v === String(S[key]));
  b.onclick = () => { S[key] = num ? +b.dataset.v : b.dataset.v; box.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); if (grow) regrow(); if (key === 'who') { document.getElementById('fishctl').style.display = S.who === 'fish' ? '' : 'none'; ports(); } }; }); }
seg('who', 'who'); seg('axis', 'axis', false, true); seg('mode', 'mode', false, true); seg('speed', 'speed', true);
for (const k of ['pieces', 'plen', 'fin', 'head']) { const el = document.getElementById(k), out = document.getElementById('o_' + k); el.value = S[k]; out.textContent = S[k];
  el.oninput = () => { out.textContent = el.value; }; el.onchange = () => { S[k] = +el.value; regrow(); }; }
document.getElementById('pause').onclick = e => { S.paused = !S.paused; e.target.textContent = S.paused ? 'Run' : 'Pause'; };
document.getElementById('fishctl').style.display = S.who === 'fish' ? '' : 'none';
regrow();
const R = window.BODYGEN_RESULT;
if (R) { const s = R.summary, f = a => s[a].mean.toFixed(1), n = R.bodies.length;
  document.getElementById('found').innerHTML = `<table class="cc-claims"><tr><th>Steering strength set by</th><th>Food per day</th><th>Bodies at least as good as typed</th></tr>` +
    [['typed', 'typed on the card (0.12)'], ['rule', 'rule: 0.12 × 12 ÷ pieces'], ['rate', 'birth trial, same turn per second'], ['curve', 'birth trial, same bend per metre'], ['shuffled', 'another body\'s trial (control)'], ['tuned', 'best of 8 strengths by food (tuned)'], ['mirror_typed', 'mirrored joints, typed'], ['mirror_curve', 'mirrored joints, birth trial']]
      .map(([a, t]) => `<tr><td>${t}</td><td>${f(a)}</td><td>${s[a].bodies_at_least_typed} of ${n}</td></tr>`).join('') + `</table><p>Food eaten in a 60-second day, mean over ${n} grown bodies (6 to 24 pieces), 3 brain mixes and 8 fresh ponds each. The strength typed for one body lost only about 6% against the best we found, so the size of the number is forgiving. The sign is not: a body built mirrored ate 0.3 a day until it tried itself. The rule that seemed obvious (more joints, less bend each) made long fish worse; long bodies needed more steering, not less. Five of our eight predictions held. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/2259-procedural-bodies-the-sign-is-the-port-s.md">Read the entry</a>.</p>`; }
window.BODYGEN_TEST = { S, regrow, tick, get state() { return { eaten, ticks, gain, effect, REF }; } };
frame();
})();
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
