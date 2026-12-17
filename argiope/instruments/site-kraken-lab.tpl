<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#stage { width: 100%; height: auto; display: block; border-radius: 6px; }
.kr-read { font-variant-numeric: tabular-nums; }
.kr-read b { font-weight: 600; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p><a href="./">Return to the free mantle</a>. This comparison uses prescribed joint angles and a hand-built hunt.</p><p class="cc-lede">@@AG:fields:p-2@@</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="The kraken in its lagoon, seen from above, with shrimp"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn" data-v="0.5" type="button">@@AG:fields:button@@</button><button class="cc-btn on" data-v="1" type="button">@@AG:fields:button-2@@</button><button class="cc-btn" data-v="4" type="button">@@AG:fields:button-3@@</button></span>
          <button class="cc-btn" id="pause" type="button">@@AG:fields:button-4@@</button><button class="cc-btn" id="again" type="button">@@AG:fields:button-5@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="axis"><button class="cc-btn on" data-v="plain" type="button">@@AG:fields:button-6@@</button><button class="cc-btn" data-v="mirrored" type="button">@@AG:fields:button-7@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="sign"><button class="cc-btn on" data-v="felt" type="button">@@AG:fields:button-8@@</button><button class="cc-btn" data-v="typed" type="button">@@AG:fields:button-9@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="fetch"><button class="cc-btn on" data-v="elbow" type="button">@@AG:fields:button-10@@</button><button class="cc-btn" data-v="coil" type="button">@@AG:fields:button-11@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label>
          <span class="cc-seg" id="water"><button class="cc-btn on" data-v="mass" type="button">@@AG:fields:button-12@@</button><button class="cc-btn" data-v="drag" type="button">@@AG:fields:button-13@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-6@@</label>
          <span class="cc-seg" id="cuts"><button class="cc-btn" data-v="eye" type="button">@@AG:fields:button-14@@</button><button class="cc-btn" data-v="statocyst" type="button">@@AG:fields:button-15@@</button><button class="cc-btn" data-v="reflex" type="button">@@AG:fields:button-16@@</button><button class="cc-btn" data-v="cord" type="button">@@AG:fields:button-17@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-7@@</label>
          <span class="cc-seg" id="mix"><button class="cc-btn on" data-v="1" type="button">@@AG:fields:button-18@@</button><button class="cc-btn" data-v="2" type="button">@@AG:fields:button-19@@</button><button class="cc-btn" data-v="3" type="button">@@AG:fields:button-20@@</button></span></div>
      </div>
      <p class="kr-read" id="read"></p>
      <p>@@AG:fields:p-3@@ <b>mirror the funnel</b>. Nothing else changes, yet the kraken still hunts, because at birth it jets with the funnel turned one way, then the other, and keeps whichever way its balance organ felt the body turn. Now switch the sign to <b>typed by us</b>: it keeps the sign that was right for the other body and swims in circles away from every shrimp. Then try <b>coil</b> and watch grips far out on an arm never reach the mouth.</p>
      <div class="cc-note"><b>Honest note.</b> Simulated water and body; 3 eye seeds × 10 fresh lagoons per row below. It eats only about two shrimp a minute: most shrimp dart away while it closes in, and approach is the weak link. The sucker reflex, the elbow latch and the birth-trial arithmetic are still hand-written scaffolds.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p><b>Body.</b> Grown from its <a href="https://github.com/trbremm/creepy-crawlers/blob/main/autobrain/bodies/kraken.body.json">body card</a> and <a href="https://github.com/trbremm/creepy-crawlers/blob/main/kraken/kraken.shape.json">shape</a>: a three-piece mantle, a crown of eight arms of eight pieces fanned over the front, a funnel behind the mouth. The card leaves the funnel's sign blank on purpose.</p>
        <p><b>Water.</b> The drag of the <a href="../water/index.html">water creatures</a> on every piece, plus mass: the kraken coasts between squeezes. The old drag-only water stops dead the moment the push stops, which rewards streamlining for free.</p>
        <p><b>Brain.</b> The mantle's rhythm is a pulse ring grown from the words "Flash every 16 ticks" (the same ring the grown pillbug walks with). The eyes are the shelf eye ring and steer parts. Each arm runs a shelf relay cord from its root; when a sucker holds, a second cord starts at the grip and runs back. Where the two meet, the arm folds: an elbow halfway, as real octopuses fetch food (Sumbre and colleagues, 2005). Hunger and sight raise the squeeze.</p>
        <p><b>Pandora.</b> The owner's words went in as they were; Pandora wrote the wants sheet from the card, named a supplier for every line, had Mendel read the genome (refusing a typed funnel sign), ran the creature in a process with no language model, and filed what is still open. <a href="../journal/index.html">Journal</a>.</p>
        <table class="cc-claims" id="claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr></table>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script src="../bodygen/runtime.js"></script>
<script src="kraken.js"></script>
<script src="genome.js"></script>
<script>
(function () {
  const K = window.KRAKEN, G = window.KRAKEN_GENOME, cv = document.getElementById('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx);
  const genome = Object.assign({}, G.genome);
  const opt = { speed: 1, axis: 'plain', sign: 'felt', fetch: 'elbow', water: 'mass', cuts: {}, mix: 1, seed: 5000 };
  let lag = null, paused = false, acc = 0, trail = [], typedBelief = null, flash = [];
  const mix = i => ({ bearing: `bearing_s${i}`, steer: `steer_s${i}`, cord: genome.grip.cord });
  function make(axis, belief) {
    const sh = JSON.parse(JSON.stringify(G.shape)); sh.funnel.axis = axis; const plan = K.grow(G.card, sh);
    const g = JSON.parse(JSON.stringify(genome)); g.grip.fetch = opt.fetch; g.ring = genome.ring;
    const body = new K.Body(plan, { inertia: opt.water === 'mass', jetN: g.jet.newtons, funnelMax: g.funnel.max_rad });
    return [body, new K.Brain(g, plan, mix(opt.mix), { cut: Object.assign({}, opt.cuts), belief })];
  }
  function typed() {      // the sign a plain newborn felt: what a person would type into the genome after building one body
    const [b, br] = make('plain', null), L = new K.Lagoon(b, br, 1, { genome: br.g }); for (let t = 0; t < br.g.funnel.trial.ticks; t++) L.step();
    return Object.assign({}, br.belief, { from: 'typed' });
  }
  function start() {
    typedBelief = typed(); const [b, br] = make(opt.axis, opt.sign === 'typed' ? typedBelief : null);
    lag = new K.Lagoon(b, br, opt.seed, { genome: br.g }); trail = []; flash = [];
  }
  const seg = (id, key, cast = v => v) => document.querySelectorAll(`#${id} .cc-btn`).forEach(btn => btn.addEventListener('click', () => {
    document.querySelectorAll(`#${id} .cc-btn`).forEach(x => x.classList.toggle('on', x === btn)); opt[key] = cast(btn.dataset.v); if (key !== 'speed') start(); }));
  seg('speed', 'speed', Number); seg('axis', 'axis'); seg('sign', 'sign'); seg('fetch', 'fetch'); seg('water', 'water'); seg('mix', 'mix', Number);
  document.querySelectorAll('#cuts .cc-btn').forEach(btn => btn.addEventListener('click', () => { const v = btn.dataset.v; opt.cuts[v] = !opt.cuts[v]; btn.classList.toggle('on', !!opt.cuts[v]); start(); }));
  document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Run' : 'Pause'; };
  document.getElementById('again').onclick = () => { opt.seed++; start(); };

  // claims from the saved result (kraken/results/first.json)
  if (G.result) { const S = G.result.summary, n = G.result.worlds.length * G.result.mixes.length, T = document.getElementById('claims');
    const row = (c, r, ok) => { const tr = document.createElement('tr'); tr.innerHTML = `<td>${c}</td><td class="${ok ? 'ok' : 'fail'}">${r}</td><td>${n} days</td>`; T.appendChild(tr); };
    row('Eats shrimp (per minute)', S.full.eaten.toFixed(1), true);
    row('Mirrored funnel, sign felt at birth', `${S.mirrored_trial.eaten.toFixed(1)} (felt + ${S.mirrored_trial.trial_signs['1'] || 0}/${n})`, true);
    row('Mirrored funnel, sign typed', S.mirrored_typed.eaten.toFixed(2), false);
    row('Balance organ cut', S.statocyst_cut.eaten.toFixed(1), false);
    row('Eaten per grip: elbow vs coil', `${S.full.eaten_per_grab.toFixed(2)} vs ${S.coil.eaten_per_grab.toFixed(2)}`, true);
    row('Restart from saved sign', S.restart.eaten.toFixed(1), true);
    row('Old drag-only water', `${S.drag_only.eaten.toFixed(1)} (coasting costs speed)`, true); }

  const SC = 72;          // pixels per metre
  function draw() {
    const W = cv.width, H = cv.height, b = lag.body, cx = b.x, cy = b.y;
    const X = p => W / 2 + (p[0] - cx) * SC, Y = p => H / 2 - (p[1] - cy) * SC;
    P.ground(W, H);
    for (let gx = Math.floor((cx - W / 2 / SC) / 2) * 2; gx < cx + W / 2 / SC; gx += 2) P.thread([X([gx, 0]), 0], [X([gx, 0]), H], { a: 0.1, sag: 0, seed: gx });
    for (let gy = Math.floor((cy - H / 2 / SC) / 2) * 2; gy < cy + H / 2 / SC; gy += 2) P.thread([0, Y([0, gy])], [W, Y([0, gy])], { a: 0.1, sag: 2, seed: gy + 50 });
    P.circle(X([0, 0]), Y([0, 0]), K.KC.R * SC, { a: 0.5, w: 2, seed: 9 });
    if (trail.length > 1) P.trail(trail.map(p => [X(p), Y(p)]), { a: 0.35, w: 2 });
    for (const f of flash) P.smudge(X(f.p), Y(f.p), 18 * f.a, 18 * f.a, { tint: 'ochre', a: 0.5 * f.a });
    for (const s of lag.prey) { const x = X(s.p), y = Y(s.p); if (x < -20 || x > W + 20 || y < -20 || y > H + 20) continue;
      const a = -s.h; P.ball(x, y, 5, { ry: 3, rot: a, wash: Pyro.tint(s.held ? 'ember' : 'clay', 0.45), seed: 3 });
      P.seg(x + 5 * Math.cos(a), y + 5 * Math.sin(a), x + 11 * Math.cos(a - 0.4), y + 11 * Math.sin(a - 0.4), { w: 0.7, a: 0.6 });
      P.seg(x + 5 * Math.cos(a), y + 5 * Math.sin(a), x + 11 * Math.cos(a + 0.4), y + 11 * Math.sin(a + 0.4), { w: 0.7, a: 0.6 }); }
    // jet: a smudge out of the funnel while the mantle squeezes
    const br = lag.brain, F = b.plan.funnel, al = F.axis * br.u * b.funnelMax, fw = b.world(F.at), dir = b.th + Math.PI + al;
    if (br.jet > 0) P.smudge(X(fw) + 30 * Math.cos(dir), Y(fw) - 30 * Math.sin(dir), 34 * br.jet, 12 * br.jet, { rot: -dir, tint: 'sea', a: 0.45 });
    // arms (tapering tubes), suckers that hold glow
    const pts = lag.pts || b.armPoints();
    pts.forEach((arm, i) => { const q = arm.map(p => [X(p), Y(p)]), r = q.map((_, k) => 6.5 - 4.5 * k / (q.length - 1));
      const held = lag.sense && lag.sense.held[i] > 0; P.tube(q, r, { seed: 20 + i, wash: held ? Pyro.tint('ember', 0.35) : null });
      const f = br.fetch && br.fetch[i]; if (f && f.elbow !== null && f.elbow !== undefined) P.knot(q[f.elbow][0], q[f.elbow][1], 4, 0.9); });
    // mantle
    const M = b.plan.mantleShape, mc = b.world([-(M.gap + M.length / 2), 0]), sq = br.jet > 0 ? 0.85 : 1;
    P.ball(X(mc), Y(mc), M.length / 2 * SC, { ry: M.width / 2 * SC * sq, rot: -b.th, wash: Pyro.tint('plum', 0.25), seed: 7 });
    const eyeL = b.world([-0.06, 0.12]), eyeR = b.world([-0.06, -0.12]); P.ball(X(eyeL), Y(eyeL), 4, { seed: 8 }); P.ball(X(eyeR), Y(eyeR), 4, { seed: 9 });
    P.knot(X(b.mouth()), Y(b.mouth()), 3);
    // inset: balance organ and funnel
    P.plate(16, 16, 196, 92); P.label('balance organ', 28, 38, { size: 13 });
    const w = Math.max(-1, Math.min(1, b.w / 1.0)); P.seg(114, 52, 114 + 80 * w, 52, { w: 4, a: 0.8 }); P.knot(114, 52, 2.5);
    P.label(br.belief ? `funnel sign ${br.belief.sign > 0 ? '+' : br.belief.sign < 0 ? '−' : '0'} (${br.belief.from === 'typed' ? 'typed' : 'felt'})` : `trying the funnel… ${br.t}/${br.g.funnel.trial.ticks}`, 28, 76, { size: 13 });
    P.label(`energy ${(lag.energy * 100).toFixed(0)}%`, 28, 96, { size: 12 });
  }
  function readout() {
    const r = lag, t = r.t * K.KC.DT;
    document.getElementById('read').innerHTML = `<b>${r.eaten}</b> shrimp eaten in ${t.toFixed(0)} s · ${r.grabs} held · ${r.darts} darted away`;
  }
  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (!paused) { acc += dt * opt.speed; while (acc >= K.KC.DT) { lag.step(); acc -= K.KC.DT; if (lag.justAte) flash.push({ p: lag.justAte, a: 1 });
      if (lag.t % 5 === 0) { trail.push([lag.body.x, lag.body.y]); if (trail.length > 160) trail.shift(); } }
      flash.forEach(f => f.a *= 0.97); flash = flash.filter(f => f.a > 0.05); }
    draw(); readout(); requestAnimationFrame(frame);
  }
  start(); requestAnimationFrame(frame);
})();
</script>
</body>
</html>
