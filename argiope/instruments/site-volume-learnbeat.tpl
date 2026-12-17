<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.lb-readout{font-variant-numeric:tabular-nums;font-size:1.05em}
.lb-big{font-size:1.6em;font-family:Georgia,serif}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="600" aria-label="Four rings of cells. Two timer rings are reset by each tap; two clock rings flash when their sparks meet at the top. Highlighted cells are the clock's contacts."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><button class="cc-btn on" id="tap" type="button">@@AG:fields:button@@</button>
          <button class="cc-btn" id="pause" type="button">@@AG:fields:button-2@@</button><button class="cc-btn" id="step" type="button">@@AG:fields:button-3@@</button></div>
        <div class="cc-row"><label for="pair">@@AG:fields:label@@</label>
          <select id="pair"><option value="3,4">@@AG:fields:option@@</option><option value="4,5">@@AG:fields:option-2@@</option><option value="5,7" selected>@@AG:fields:option-3@@</option><option value="7,8">@@AG:fields:option-4@@</option></select></div>
        <div class="cc-row"><label for="learn">@@AG:fields:label-2@@</label>
          <select id="learn"><option value="last" selected>@@AG:fields:option-5@@</option><option value="vote">@@AG:fields:option-6@@</option></select></div>
        <div class="cc-row"><label><input id="shaky" type="checkbox"> Shaky hands</label><button class="cc-btn" id="clear" type="button">@@AG:fields:button-4@@</button></div>
        <div class="cc-row"><label for="speed">@@AG:fields:label-3@@</label><input id="speed" type="range" min="2" max="20" step="1" value="@@AG:initial:speed@@"></div>
      </div>
      <p class="lb-readout">@@AG:fields:p-3@@ <b id="heard">none yet</b> · Clock beat: <b id="beat" class="lb-big">?</b></p>
      <p class="lb-readout" id="votes" hidden>@@AG:fields:p-4@@ <b id="ngaps">0</b></p>
      <p>@@AG:fields:p-5@@</p>
      <div class="cc-note"><b>Honest note.</b> Nothing here is trained. The same circuit, built by the project's compiler, learned every gap from 1 to p×q on four ring pairs (123 of 123) and relearned every pair of old and new gaps on two pairs (544 of 544), with one spark per ring at every tick. This page runs the same rules in the browser and checks itself against 7 traces from the compiler (4 copying the last gap, 3 voting) when it loads (<span id="check">checking…</span>).</div>
      <p><b>Shaky hands</b> lands each tap up to a tick early or late. The circuit copies the last gap, so one bad tap changes the beat. Switch <b>Learn by</b> to a vote: each clock cell counts how often a gap pointed at it (the dots inside the ring), and each ring keeps its contact on its own winner. Twelve counters do the work of a 35-cell table.</p>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-6@@ <b>timer</b> rings (left) put their sparks back at the top at every tap. Between taps, where each spark sits is the time since the last tap, counted round 5 and round 7. Because 5 and 7 share no factor, the pair tells 35 moments apart with 12 cells. That is the Chinese remainder theorem, and it is the same trick as a vernier scale.</p>
        <p>@@AG:fields:p-7@@ <b>clock</b> rings (right) flash when both sparks reach the top together. Then each spark jumps to its ring's <b>contact</b>, the highlighted cell. At a tap, each clock contact is copied from where the timer's spark sits, reflected through the top. That reflection is the whole trick: a spark that starts there comes back to the top exactly one heard gap later. Copy without the reflection and the clock learns the wrong beat for every gap except 35 (and 6 and 12 on the 3-and-4 rings).</p>
        <p>@@AG:fields:p-8@@<a href="../journal/index.html">lesson L141</a>). Built from the vernier world's genome: a beat is two ring sizes plus where the spark re-enters (<a href="genome.html">Grow a pulse</a>).</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Learns every gap from one interval</td><td class="ok">123 of 123</td><td>rings 3·4, 4·5, 5·7, 7·8, exact</td></tr>
          <tr><td>Relearns any new gap, one spark kept</td><td class="ok">544 of 544</td><td>every old and new gap, 3·4 and 4·5</td></tr>
          <tr><td>Copying without the mirror</td><td class="no">only gaps p×q and p×q/2</td><td>same four pairs (control)</td></tr>
          <tr><td>Vote on each ring (p+q counters) vs a full p×q table, noise with a peak</td><td class="ok">equal: 0.98 to 1.00 after 40 taps</td><td>rings 7·8, 9·11, jitter ±1 to ±5, 10% wild taps, 3 seeds × 1000</td></tr>
          <tr><td>The same with flat noise (every error equally likely)</td><td class="no">no vote beats one tap (≈ 1/(2w+1))</td><td>same; a walking contact or a mean does better</td></tr>
          <tr><td>Wild taps</td><td class="ok">vote 1.00, mean 0.13 to 0.30</td><td>same</td></tr></table>
        <p>@@AG:fields:p-9@@<code>autobrain/dna/vote_beat.py</code>): one counter per clock cell and a winner chosen by comparing every pair of counters on the ring. It agreed with the plain vote on 1,080 of 1,080 noisy tap runs (rings 5·7 and 7·8, 3 seeds), with one spark per ring throughout. A vote never forgets: after 30 taps of an old beat, it takes about 31 taps of the new one to switch.</p>
        <table class="cc-claims"><tr><th>Behind BOLT's tap ear</th><th>Vote</th><th>Last gap</th></tr>
          <tr><td>Clock ticks of 50 ms, clean sensor</td><td class="no">0.24</td><td class="no">0.27</td></tr>
          <tr><td>Ticks of 150 ms, clean sensor</td><td class="ok">0.84</td><td>0.58</td></tr>
          <tr><td>Ticks of 150 ms, in-between sensor</td><td class="ok">0.78</td><td>0.51</td></tr>
          <tr><td>Ticks of 150 ms, worst sensor (over a third of the knocks lost)</td><td class="no">0.32</td><td class="no">0.28</td></tr></table>
        <p>@@AG:fields:p-10@@</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="learnbeat_traces.js"></script>
<script>
(() => {
  // Same rules as autobrain/dna/learn_beat.py (engine descriptor), in plain arrays.
  function World(p, q) {
    const one = n => { const a = new Array(n).fill(0); a[0] = 1; return a; };
    const W = { p, q, TA: one(p), TB: one(q), CA: one(p), CB: one(q), EA: 0, EB: 0, t: 0, flash: false,
                lastTap: null, heard: null, vote: false, VA: new Array(p).fill(0), VB: new Array(q).fill(0), n: 0 };
    const argmax = a => a.indexOf(Math.max(...a));
    W.step = (tap) => {
      const ia = W.TA.indexOf(1), ib = W.TB.indexOf(1);
      if (tap) {
        const ha = (p - ia) % p, hb = (q - ib) % q;
        if (!W.vote) { W.EA = ha; W.EB = hb; }
        else if (W.lastTap !== null) { W.VA[ha]++; W.VB[hb]++; W.n++; W.EA = argmax(W.VA); W.EB = argmax(W.VB); }
        else if (W.n === 0) { W.EA = ha; W.EB = hb; }
      }
      const fire = tap || (W.CA[0] && W.CB[0]);
      W.flash = !!fire;
      if (fire) { W.CA = new Array(p).fill(0); W.CB = new Array(q).fill(0); W.CA[W.EA] = 1; W.CB[W.EB] = 1; }
      if (tap) { W.TA = one(p); W.TB = one(q); if (W.lastTap !== null) W.heard = W.t - W.lastTap; W.lastTap = W.t; }
      const rot = a => [a[a.length - 1]].concat(a.slice(0, -1));
      W.TA = rot(W.TA); W.TB = rot(W.TB); W.CA = rot(W.CA); W.CB = rot(W.CB);
      W.t++;
      return W.flash;
    };
    return W;
  }
  // self-check against the compiler's traces
  let pass = 0;
  for (const c of window.LEARNBEAT_TRACES) {
    const w = World(c.p, c.q), f = [];
    for (let t = 0; t < c.ticks; t++) if (w.step(c.taps.includes(t))) f.push(t);
    if (JSON.stringify(f) === JSON.stringify(c.flashes)) pass++;
  }
  for (const c of window.LEARNBEAT_VOTE_TRACES) {
    const w = World(c.p, c.q), f = []; w.vote = true;
    for (let t = 0; t < c.ticks; t++) if (w.step(c.taps.includes(t))) f.push(t);
    if (JSON.stringify(f) === JSON.stringify(c.flashes)) pass++;
  }
  const total = window.LEARNBEAT_TRACES.length + window.LEARNBEAT_VOTE_TRACES.length;
  document.getElementById('check').textContent = `${pass} of ${total} match`;

  const cv = document.getElementById('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx);
  let w, pending = false, due = [], paused = false, acc = 0, glow = 0, flashes = [];
  const reset = () => { const [p, q] = document.getElementById('pair').value.split(',').map(Number); w = World(p, q); w.vote = document.getElementById('learn').value === 'vote'; flashes = []; due = []; draw(); };
  const clockBeat = () => { for (let b = 1; b <= w.p * w.q; b++) if ((w.p - b % w.p) % w.p === w.EA && (w.q - b % w.q) % w.q === w.EB) return b; return null; };
  const ringAt = (cx, cy, R, n, cells, entry, label, votes) => {
    P.label(label, cx, cy + R + 34, { size: 15, align: 'center' });
    for (let i = 0; i < n; i++) {
      const a = -Math.PI / 2 + 2 * Math.PI * i / n, x = cx + R * Math.cos(a), y = cy + R * Math.sin(a);
      P.ball(x, y, 13, { seed: i + n * 7, wash: i === entry ? Pyro.tint('moss', .55) : null });
      if (votes) for (let k = 0; k < Math.min(votes[i], 4); k++) P.knot(cx + (R - 22 - 6 * k) * Math.cos(a), cy + (R - 22 - 6 * k) * Math.sin(a), 2.5);
      if (cells[i]) { P.smudge(x, y, 14, 14, { tint: "ember" }); P.ball(x, y, 7, { seed: 99 + i, wash: Pyro.tint('ember', .8) }); }
    }
    P.label('top', cx, cy - R - 24, { size: 12, align: 'center' });
  };
  function draw() {
    P.ground(cv.width, cv.height);
    P.label('timer: reset by every tap', 225, 40, { size: 17, align: 'center' });
    P.label('clock: flashes when both sparks meet at the top', 675, 40, { size: 17, align: 'center' });
    ringAt(115, 220, 65, w.p, w.TA, -1, `${w.p} cells`);
    ringAt(315, 220, 85, w.q, w.TB, -1, `${w.q} cells`);
    ringAt(585, 220, 65, w.p, w.CA, w.EA, `${w.p} cells`, w.vote ? w.VA : null);
    ringAt(785, 220, 85, w.q, w.CB, w.EB, `${w.q} cells`, w.vote ? w.VB : null);
    // lamp
    P.ball(675, 440, 34, { seed: 5, wash: glow > 0 ? Pyro.tint('ochre', .4 + .5 * glow) : null });
    P.label('lamp', 675, 495, { size: 14, align: 'center' });
    // flash timeline
    const y0 = 560, x0 = 60, x1 = 840, span = 120;
    P.thread([x0, y0], [x1, y0]);
    for (const f of flashes) { const x = x1 - (w.t - f) * (x1 - x0) / span; if (x >= x0) P.knot(x, y0, 4); }
    P.label(`tick ${w.t}`, x1, y0 - 14, { size: 12, align: 'right' });
  }
  function tick() {
    if (pending) { pending = false; const r = Math.random(), o = r < .5 ? 0 : r < .75 ? -1 : 1;
      due.push(document.getElementById('shaky').checked ? w.t + 1 + o : w.t); }
    const tap = due.includes(w.t); due = due.filter(d => d > w.t);
    if (w.step(tap)) { flashes.push(w.t - 1); glow = 1; }
    document.getElementById('heard').textContent = w.heard === null ? 'none yet' : `${w.heard} ticks`;
    const b = w.heard === null ? null : clockBeat();
    document.getElementById('beat').textContent = b === null ? '?' : `every ${b} ticks`;
    document.getElementById('votes').hidden = !w.vote; document.getElementById('ngaps').textContent = w.n;
  }
  let last = performance.now();
  function frame(now) {
    const rate = +document.getElementById('speed').value;
    if (!paused) { acc += (now - last) / 1000 * rate; while (acc >= 1) { tick(); acc -= 1; } }
    glow = Math.max(0, glow - (now - last) / 400); last = now; draw(); requestAnimationFrame(frame);
  }
  document.getElementById('tap').onclick = () => { pending = true; };
  document.addEventListener('keydown', e => { if (e.code === 'Space' && e.target === document.body) { e.preventDefault(); pending = true; } });
  document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Run' : 'Pause'; };
  document.getElementById('step').onclick = () => { tick(); draw(); };
  document.getElementById('pair').onchange = reset;
  document.getElementById('learn').onchange = reset;
  document.getElementById('clear').onclick = () => { w.VA.fill(0); w.VB.fill(0); w.n = 0; };
  reset(); requestAnimationFrame(frame);
})();
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
