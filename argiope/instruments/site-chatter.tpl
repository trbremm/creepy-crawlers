<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.ch-dict { border-collapse: collapse; font-size: .9rem; margin: .4rem 0; }
.ch-dict td, .ch-dict th { padding: .15rem .45rem; border-bottom: 1px solid var(--line); text-align: center; }
.ch-stats { display: grid; grid-template-columns: auto 1fr 1fr; gap: .1rem .8rem; font-size: .92rem; margin: .4rem 0; }
.ch-stats b { font-weight: 600; }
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
    <div class="cc-stage"><canvas id="stage" width="900" height="600" aria-label="Two balls in a box with four corners, and the shared air showing their sounds adding up"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="chan">
            <button class="cc-btn" type="button" data-ch="relay">@@AG:fields:button@@</button><button class="cc-btn on" type="button" data-ch="air">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-ch="copy">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-ch="alone">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="voice"><button class="cc-btn on" type="button" data-p="8">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-p="2">@@AG:fields:button-6@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn on" type="button" data-s="1">@@AG:fields:button-7@@</button><button class="cc-btn" type="button" data-s="200">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" data-s="2000">@@AG:fields:button-9@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-10@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <button class="cc-btn" type="button" id="cut" aria-pressed="false">@@AG:fields:button-11@@</button>
          <button class="cc-btn" type="button" id="shuffle" aria-pressed="false">@@AG:fields:button-12@@</button>
          <button class="cc-btn" type="button" id="reset">@@AG:fields:button-13@@</button></div>
      </div>
      <div class="ch-stats" id="stats"></div>
      <table class="ch-dict" id="dict"></table>
      <p>@@AG:fields:p-3@@ <b>very fast</b> for a few seconds, then <b>watch</b>. The table is their dictionary: what each says for each corner it senses. Then cut the air, or swap in sounds from older rounds: if the sounds mean something, feeding falls to one in four.</p>
      <p>@@AG:fields:p-4@@ <b>private wire</b> with <b>shared air</b>. In the air one ball usually ends up understanding and the other stays half deaf. Now press <b>air + own voice known</b>: each ball hears the air through the memory of what it just said.</p>
      <div class="cc-note"><b>Honest note.</b> Simulated twins only, nothing on the real floor yet. This page runs the bare organ; the grown version inside Spark and Yang is in the report below. Each brain is a small organ of points with place fields and one reward rule (no backprop, no language model). Rolling to the chosen corner is a fixed steer. Numbers below: 8 seeds per arm.</div>
      <p id="pressure-brain"><b>Would you pay for a second look?</b> Two pulses squeeze a shared space. A local brain learns to compare their strength through the moving walls. Cross two pressure patterns to make a slow fringe, or slide the junction sideways to shorten a wall. Does the pupil still ask for a second look? <a href="../journal/#d2026-12-18-voronoi">See what changed</a>. <a href="https://github.com/trbremm/creepy-crawlers/tree/codex/gauss-pressure/gauss">Run the pressure brain locally</a>.</p>
      <p id="gauss-pressure"><b>Can a silent neighbour feel a squeeze?</b> In a separate local experiment five spring clusters share movable walls. A pulse next door can weaken your own pulse, then make a later one stronger. <a href="https://github.com/trbremm/creepy-crawlers/blob/codex/gauss-pressure/log/2026-12-18/2225-gauss-pressure.md">Try changing the walls</a>.</p>
      <p id="gauss-school"><b>Did the starting point matter?</b> Gauss has two measurements to spend. Gauss can pay to check two more sockets. Swap just those two and see why the first reading can fool him. <a href="https://github.com/trbremm/creepy-crawlers/tree/main/gauss">Run the paired simulations locally</a> or see <a href="../journal/#gauss-school">where the pupils disagreed with the gauge</a>.</p>
      <p id="darwin-school"><b>Can Darwin repair one branch and leave the other alone?</b> A pulse can reach either end of a little fork. On some forks both ends share a wire. Darwin can try one switch on a spare before proposing a change. <a href="https://github.com/trbremm/creepy-crawlers/tree/main/council/darwin">Run the local experiment</a> or see <a href="../journal/#darwin-school">what fooled him</a>.</p>
      <p id="darwin-ring"><b>Where will the next copy land?</b> In a separate HighLife experiment, two copies can both land in the path of the next strike. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-17/2300-darwin-ring.md">Follow the two patterns through four strikes</a>.</p>
      <p id="mendel-school"><b>When is a second opinion worth it?</b> In a separate lab, Mendel can pay Cajal to inspect a fork before changing a switch. When the outer branches look alike, Mendel can try a change on a spare. What if the spare is mounted backwards? <a href="https://github.com/trbremm/creepy-crawlers/tree/codex/cajal-school-1217/mendel">Run the mirror experiment locally</a>.</p>
      <p id="cajal-school"><b>Can silence fool a listener?</b> In a separate experiment, Cajal learns which of two probes can reveal a broken connection. Swap the cables and the first pupil keeps trying the familiar socket. A second pupil learns to switch sides as the answers come back. <a href="https://github.com/trbremm/creepy-crawlers/tree/codex/cajal-school-1217/cajal">Break several branches and watch Cajal decide when to stop measuring</a> or read the <a href="../journal/#cajal-school">first results</a>.</p>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p><b>Need makes the code, not interference.</b> With no need (each sees its own food) the listener's choice carries 0.00 bits about the sound, in 8 of 8 seeds. Their babble keeps a little accent (about 0.5 bits), but nobody listens.</p>
        <p><b>Interference makes understanding lopsided.</b> 8 pitches, 2 ticks, 150,000 rounds: on a private wire both balls are fed 99% or more in 8 of 8 seeds; in shared air in 0 of 8, and in 6 of 8 one ball understands while the other is fed about 75%. Often the speaker has merged two meanings into one sound.</p>
        <p><b>Knowing your own voice rescues it.</b> Same air, but the ear is read through the memory of one's own last sound: 6 of 8 seeds. With 2 opposite pitches over 4 ticks: private wire 8 of 8, air 3 of 8, air + own voice 8 of 8. It is the same trick the rolling ball needed to hear knocks over its own pushes.</p>
        <p><b>They did not invent turn-taking or interference-proof words.</b> An ideal listener reads the codes born on a private wire almost as well through the shared air (97.8%) as codes born in the air (94.2%). The air made them say less, not say it cleverer.</p>
        <table class="cc-claims"><tr><th>Arm (8 seeds each)</th><th>Both fed ≥ 95%</th><th>Cut / swapped sounds</th></tr>
          <tr><td>private wire, 8 pitches</td><td class="ok">8 of 8</td><td>25% / 25%</td></tr>
          <tr><td>shared air, 8 pitches</td><td class="fail">0 of 8</td><td>25% / 25%</td></tr>
          <tr><td>air + own voice known</td><td class="ok">6 of 8</td><td>25% / 25%</td></tr>
          <tr><td>shared air, 2 pitches, 4 ticks</td><td class="fail">3 of 8</td><td>25% / 25%</td></tr>
          <tr><td>air + own voice, 2 pitches, 4 ticks</td><td class="ok">8 of 8</td><td>25% / 25%</td></tr>
          <tr><td>grown onto Spark and Yang, private relay (3 seeds)</td><td class="ok">3 of 3</td><td>25% / 24–53%</td></tr>
          <tr><td>grown onto Spark and Yang, shared air</td><td class="fail">0 of 3</td><td>25% / 25–32%</td></tr>
          <tr><td>grown onto Spark and Yang, air + own voice</td><td class="ok">2 of 3</td><td>26% / 23–34%</td></tr></table>
        <p><b>The same inside Spark and Yang.</b> Mendel grew this organ onto both founders' own living volumes, and Pandora ran it offline with a restart halfway through each life. The answers came out the same. One surprise: on the private relay, scrambling the pitches but keeping the timing left one pair fed about half the time, because their words use silence. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/frankenbolt-air/README.md">Report</a>.</p>
        <p>@@AG:fields:p-5@@ <code>docs/chatter/chatter.mjs</code> (the organ, used by this page and the runner), <code>chatter/run.mjs</code>, <code>chatter/decode.mjs</code>. Lab notes: <a href="../journal/">journal</a>, 2026-12-16.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script type="module">
import * as C from './chatter.mjs';
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
let channel = 'air', phases = 8, speed = 1, paused = false, cut = false, shuffle = false, seed = 1;
let pair, rng, hist, anim = null, last = null, frame = 0;
function reset() {
  C.setVoices(phases); C.setTicks(2);
  pair = C.makePair(seed++, channel); rng = pair.rng; hist = []; anim = null; last = null; frame = 0;
}
function play() {
  const w = C.randomWorld(rng);
  let forced;
  if (shuffle && hist.length > 50) { const o = hist[Math.floor(rng() * hist.length)]; forced = { yin: o.yinSays, yang: o.yangSays }; }
  const r = C.round(pair, w, rng, { learn: !cut && !shuffle, cut, forced });
  hist.push(r); if (hist.length > 600) hist.shift();
  return r;
}
const corners = [[110, 110], [490, 110], [490, 490], [110, 490]];
function sym(s) { return s === C.SIL ? '·' : String(s + 1); }
function drawArena(r, t) {
  P.ground(cv.width, cv.height);
  P.line([[60, 60], [540, 60], [540, 540], [60, 540]], { close: true, w: 2, seed: 2 });
  corners.forEach(([x, y], i) => {
    const ox = x < 300 ? -1 : 1, oy = y < 300 ? -1 : 1;
    if (r && i === r.world.light) { g.fillStyle = Pyro.tint('ochre', .28); g.beginPath(); g.arc(x, y, 62, 0, 7); g.fill(); P.label('light', x - 34 * ox, y - 30 * oy + 6, { size: 20, align: 'center' }); }
    if (r && i === r.world.warm) { P.hatch(x - 30, y - 30, 60, 60, { a: .35 }); g.fillStyle = Pyro.tint('rust', .18); g.fillRect(x - 30, y - 30, 60, 60); P.label('warm', x - 34 * ox, y + 34 * oy + 6, { size: 20, align: 'center' }); }
    P.circle(x, y, 6); P.label(String(i + 1), x + 22 * ox, y + 22 * oy + 6, { size: 18, align: 'center' });
  });
  // balls: talk at the centre, then roll
  let yin = [260, 300], yang = [340, 300];
  if (r && t > 2) {
    const k = Math.min(1, (t - 2) / 1.5), e = k * k * (3 - 2 * k);
    const a = corners[r.yinGoes], b = corners[r.yangGoes];
    yin = [yin[0] + (a[0] - yin[0] + 12) * e, yin[1] + (a[1] - yin[1] - 12) * e];
    yang = [yang[0] + (b[0] - yang[0] - 12) * e, yang[1] + (b[1] - yang[1] + 12) * e];
  }
  P.ball(yin[0], yin[1], 20, { wash: 'plum' }); P.label('Yin', yin[0], yin[1] + 42, { size: 20, align: 'center' });
  P.ball(yang[0], yang[1], 20, { wash: 'moss' }); P.label('Yang', yang[0], yang[1] + 42, { size: 20, align: 'center' });
  if (r && t >= 3.5) {
    if (r.fedYin) P.label('fed', yin[0], yin[1] - 28, { size: 20, align: 'center' });
    if (r.fedYang) P.label('fed', yang[0], yang[1] - 28, { size: 20, align: 'center' });
  }
  if (r && t < 2.2) { // what each says, as a bubble
    const tk = Math.min(1, Math.floor(t));
    P.label(r.yinSays[tk] === C.SIL ? 'quiet' : 'says ' + sym(r.yinSays[tk]), yin[0] - 70, yin[1] - 34, { size: 20 });
    P.label(r.yangSays[tk] === C.SIL ? 'quiet' : 'says ' + sym(r.yangSays[tk]), yang[0] - 10, yang[1] - 34, { size: 20 });
  }
}
function drawAir(r, t) {
  const cx = 735, cy = 250, s = 66;
  P.label('the air', cx, 60, { size: 26, align: 'center' });
  P.label(channel === 'relay' ? 'each hears only the other' : channel === 'alone' ? 'no need to listen' : 'both waves add', cx, 88, { size: 17, align: 'center' });
  P.thread([cx - 2.3 * s, cy], [cx + 2.3 * s, cy]); P.thread([cx, cy - 2.3 * s], [cx, cy + 2.3 * s]);
  P.circle(cx, cy, s, { a: .35 });
  for (let k = 0; k < C.P; k++) { const [x, y] = C.phasor(k); P.label(String(k + 1), cx + 1.22 * s * x, cy - 1.25 * s * y + 6, { size: 17, align: 'center' }); }
  if (!r) return;
  const tk = Math.min(1, Math.floor(t)), a = r.air[tk];
  const pa = C.phasor(a.yin), pb = C.phasor(a.yang);
  if (!cut) {
    g.save(); g.strokeStyle = Pyro.tint('plum', .8); g.lineWidth = 3; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + s * pa[0], cy - s * pa[1]); g.stroke();
    g.strokeStyle = Pyro.tint('sea', .8); g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + s * pb[0], cy - s * pb[1]); g.stroke(); g.restore();
  }
  const zy = a.zYin, zg = a.zYang;
  P.stipple(cx + s * zg[0], cy - s * zg[1], 7); P.label('Yang hears', cx + s * zg[0] + 9, cy - s * zg[1] - 8, { size: 16 });
  P.stipple(cx + s * zy[0], cy - s * zy[1], 7); P.label('Yin hears', cx + s * zy[0] + 9, cy - s * zy[1] + 18, { size: 16 });
  P.label('tick ' + (tk + 1) + ' of 2', cx, cy + 2.6 * s, { size: 17, align: 'center' });
  // feeding history strip
  const n = Math.min(120, hist.length), x0 = 620, y0 = 505;
  P.label('last rounds: Yin above, Yang below', x0, y0 - 28, { size: 16 }); P.label('burnt = fed', x0, y0 - 8, { size: 16 });
  for (let i = 0; i < n; i++) {
    const h = hist[hist.length - n + i];
    g.fillStyle = h.fedYin ? Pyro.ink(.7) : Pyro.ink(.08); g.fillRect(x0 + i * 2.2, y0, 1.8, 14);
    g.fillStyle = h.fedYang ? Pyro.ink(.7) : Pyro.ink(.08); g.fillRect(x0 + i * 2.2, y0 + 18, 1.8, 14);
  }
}
function stats() {
  const recent = hist.slice(-500); if (!recent.length) return;
  const S = C.summarize(recent), pc = x => Math.round(100 * x) + '%';
  document.getElementById('stats').innerHTML =
    `<span></span><b>Yin</b><b>Yang</b>` +
    `<span>fed (last ${recent.length})</span><span>${pc(S.fedYin)}</span><span>${pc(S.fedYang)}</span>` +
    `<span>sound tells what it sensed</span><span>${S.miYinSpeaks.toFixed(2)} bits</span><span>${S.miYangSpeaks.toFixed(2)} bits</span>` +
    `<span>choice follows the partner</span><span>${S.miYinHears.toFixed(2)} bits</span><span>${S.miYangHears.toFixed(2)} bits</span>`;
  // dictionary: most likely sound sequence per sensed corner
  const best = (o) => { const rows = []; for (let c = 0; c < C.K; c++) { const seq = []; for (let t = 0; t < C.T; t++) { const b = (c * C.T + t) * C.V; let m = 0; for (let j = 1; j < C.V; j++) if (o.wv[b + j] > o.wv[b + m]) m = j; seq.push(sym(m)); } rows.push(seq.join(' ')); } return rows; };
  const a = best(pair.yin), b = best(pair.yang);
  document.getElementById('dict').innerHTML = `<tr><th>senses corner</th><th>1</th><th>2</th><th>3</th><th>4</th></tr>` +
    `<tr><td>Yin says</td>${a.map(x => `<td>${x}</td>`).join('')}</tr><tr><td>Yang says</td>${b.map(x => `<td>${x}</td>`).join('')}</tr>`;
}
function tick() {
  if (!paused) {
    if (speed > 1) { for (let i = 0; i < speed; i++) last = play(); frame = 300; }
    else { if (!last || frame > 300) { last = play(); frame = 0; } frame += 1; }
  }
  const t = speed > 1 ? 4 : frame / 60;
  drawArena(last, t); drawAir(last, t);
  if (frame % 15 === 0 || speed > 1) stats();
  requestAnimationFrame(tick);
}
function seg(id, attr, fn) {
  const box = document.getElementById(id);
  box.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; box.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); fn(b.dataset[attr]); });
}
seg('chan', 'ch', v => { channel = v; reset(); });
seg('voice', 'p', v => { phases = +v; reset(); });
seg('speed', 's', v => { speed = +v; frame = 0; });
document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Go on' : 'Pause'; };
const toggle = (id, set) => { const b = document.getElementById(id); b.onclick = () => { const v = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', v); b.classList.toggle('on', v); set(v); }; };
toggle('cut', v => cut = v); toggle('shuffle', v => shuffle = v);
document.getElementById('reset').onclick = reset;
reset(); tick();
</script>
</body>
</html>
