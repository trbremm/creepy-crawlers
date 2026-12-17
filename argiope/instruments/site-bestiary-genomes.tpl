<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Nine creatures written as genomes, grown back and compared with the brains a person wired: which grow back, which do not, and what the genome has no word for.">
<style>
.g-pick{display:flex;flex-wrap:wrap;gap:6px}
.g-say{margin:10px 0 0;padding-left:20px}
.g-say li{margin:0 0 4px}
.g-kind{font-size:12.5px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--mute)}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="The chosen animal's genome on the left, its beat in the middle, and on the right every line of its hand-wired brain, filled in where the genome grew it back"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label><span class="g-pick" id="pick"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg"><button class="cc-btn on" type="button" id="true">@@AG:fields:button@@</button><button class="cc-btn" type="button" id="bent">@@AG:fields:button-2@@</button></span></div>
      </div>
      <p id="sentence"></p>
      <p id="count"></p>
      <p><b>Try this.</b> Pick the fish, then BOLT. Then press <i>bent to fit the format</i> on BOLT: the rolling ball is rewritten with the only words the format has, and the designer gives it a swimming wave.</p>
      <div id="says"></div>
      <div class="cc-note"><b>Honest note.</b> Nothing here runs an animal. The comparison is between two lists of brain lines, and it is exact (no chance, no seeds). The fish, the library bug and the pillbug are the three animals the designer's rules were written on. The other six were each read by one reader, who wrote the body first and the brain second; nobody has checked those readings a second time. Only the fish goes all the way from genome to a running board.</div>
      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Rests on</th></tr>
          <tr><td>The format accepts the six new animals as they truly are</td><td class="no">0 of 6</td><td>the format's own checker; it also refuses the pillbug card it was extended for</td></tr>
          <tr><td>Hand-wired brain lines grown back, six new animals</td><td class="no">5 of 89</td><td>all 5 are the grasshopper's walking, copied from the library bug</td></tr>
          <tr><td>The same after bending every animal into the format's words</td><td class="no">5 of 89, plus 15 organs no animal has</td><td>89 forced changes, fixed rules</td></tr>
          <tr><td>The brain lines use verbs the designer already knows</td><td class="ok">63 of 89</td><td>so the missing part is not a list of verbs</td></tr>
          <tr><td>Beats the pulse gene cannot say, written as two small rings instead</td><td class="ok">5 of 5 replay exactly</td><td>5, 50, 72 and 380 ticks; exact engine</td></tr>
        </table>
        <p><b>What the genome cannot say, in every one of the six:</b></p>
        <ul class="g-say">
          <li><b>A need that is a state to keep.</b> Stay upright, fly level, keep the thread 45 cm to the right, hold a speed. The format only knows "go toward a thing" and "keep away from a thing".</li>
          <li><b>Order.</b> Face, then peer, then charge, then jump. Radii first, then the spiral. Reach, grip, carry. Three animals need a sequence and the format has no "then".</li>
          <li><b>A sense that means something only when the animal moves.</b> The grasshopper's eye tells distance only while it sways. BOLT's ear points only when two places are compared. The spider reads thread it laid itself.</li>
          <li><b>More than one clock.</b> A slow sway beside a fast step, senses that each arrive late by their own amount, a stride that touch restarts.</li>
          <li><b>A body that is not a row of segments with a head in front.</b> A ball, a wing pair, an arm fixed at its root, a trunk on two legs.</li>
        </ul>
        <p>@@AG:fields:p-3@@</p>
        <p>@@AG:fields:p-4@@ <code>python bestiary/grow.py</code>. Files: <code>bestiary/genomes/</code>, <code>autobrain/bodies/</code>. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/bestiary/README.md">Write-up</a> · <a href="./">The bestiary of parts</a> · <a href="../autobrain/">The designer</a> · <a href="../volume/genome.html">Grow a pulse</a> · <a href="../volume/vernier.html">Two rings and a door</a></p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="genomes.js"></script>
<script>
const DATA = window.BESTIARY_GENOMES.creatures;
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const W = cv.width, H = cv.height;
let cur = 0, bent = false;
const SHORT = { fish: 'fish', libbug: 'library bug', pillbug: 'pillbug', hopper: 'grasshopper', spider: 'spider', fly: 'fly', bolt: 'BOLT', biped: 'human', tentacle: 'tentacle' };
const KIND_TINT = { 'needs': 'rust', 'time': 'sea', 'body plan': 'ochre', 'senses and actions': 'plum', 'numbers': 'ash', 'other': 'ash' };

function strand(x, y0, y1, n, label, seed) {            // a bundle of the genome: n knots on a sagging thread
  P.label(label, x, y0 - 16, { size: 15, align: 'center' });
  P.tube([[x, y0], [x + 3, (y0 + y1) / 2], [x, y1]], 5, { seed });
  for (let i = 0; i < n; i++) { const y = y0 + (y1 - y0) * (i + 0.5) / n; P.seg(x - 16, y, x + 16, y, { w: 1.3, seed: seed + i }); P.knot(x - 16, y, 2.4); P.knot(x + 16, y, 2.4); }
  P.label(String(n), x, y1 + 22, { size: 14, align: 'center', a: 0.7 });
}

function ring(cx, cy, r, n, seed, seam) {
  P.circle(cx, cy, r, { seed, w: 1.3 });
  for (let i = 0; i < n; i++) { const t = -Math.PI / 2 + 6.2832 * i / n; P.knot(cx + r * Math.cos(t), cy + r * Math.sin(t), n > 24 ? 1.6 : 2.6); }
  if (seam) { const t = -Math.PI / 2 + 3.1416 / n; P.seg(cx + (r - 9) * Math.cos(t), cy + (r - 9) * Math.sin(t), cx + (r + 9) * Math.cos(t), cy + (r + 9) * Math.sin(t), { w: 2.2 }); }
}

function draw() {
  const c = DATA[cur], res = bent ? c.bent : c.as_written;
  P.ground(W, H, 3);
  // left: the genome's text
  P.label('the genome', 150, 34, { size: 19, align: 'center' });
  strand(70, 100, 330, c.senses, 'senses', 2);
  strand(150, 100, 330, c.needs, 'needs', 5);
  strand(230, 100, 330, c.actions, 'actions', 8);
  P.label(c.numbers + ' typed numbers', 150, 392, { size: 14, align: 'center', a: 0.75 });
  // what it cannot say, one hollow mark per entry, washed by kind
  const say = bent ? c.bends : c.cannot_say;
  P.label(bent ? say.length + ' forced changes' : (say.length ? say.length + ' things it has no word for' : 'nothing left unsaid'), 150, 432, { size: 15, align: 'center' });
  say.forEach((s, i) => { const x = 46 + (i % 9) * 26, y = 462 + Math.floor(i / 9) * 26;
    if (!bent) P.smudge(x, y, 10, 10, { tint: KIND_TINT[s.kind] || 'ash', a: 0.5 });
    P.circle(x, y, 7, { seed: 30 + i, w: 1.1, a: bent ? 0.9 : 0.7 }); if (bent) { P.seg(x - 5, y - 5, x + 5, y + 5, { w: 1.2 }); } });
  if (!bent && say.length) { let x = 30; for (const k of ['needs', 'time', 'body plan', 'senses and actions']) { P.smudge(x + 6, 560, 8, 8, { tint: KIND_TINT[k], a: 0.6 }); P.label(k, x + 18, 565, { size: 12, a: 0.75 }); x += k.length * 6.6 + 36; } }
  // middle: the beats
  P.label('its beat', 420, 34, { size: 19, align: 'center' });
  c.beats.forEach((b, i) => { const cy = 150 + i * 230;
    if (b.gene === 'none') { P.label('no rhythm of its own', 420, cy, { size: 14, align: 'center', a: 0.7 }); return; }
    if (b.gene === 'pulse') { ring(420, cy, 46, b.cells, 40 + i, b.sign < 0); P.label(b.ticks + ' ticks: one folded ring of ' + b.cells, 420, cy + 78, { size: 13, align: 'center' }); }
    else { const p = b.pitches[0], q = b.pitches[1], r1 = 20 + Math.min(26, p), r2 = 20 + Math.min(30, q);
      ring(420 - r1, cy, r1, p, 50 + i); ring(420 + r2, cy, r2, q, 60 + i); P.smudge(420, cy, 9, 9, { tint: 'ember', a: 0.7 });
      P.label(b.ticks + ' ticks: rings of ' + p + ' and ' + q, 420, cy + 78, { size: 13, align: 'center' });
      P.label('the pulse gene cannot say it (' + b.why + ')', 420, cy + 96, { size: 12, align: 'center', a: 0.7 }); }
    if (b.what !== 'beat_ticks') P.label(b.what, 420, cy - 70, { size: 13, align: 'center', a: 0.75 }); });
  P.arrow(280, 250, 330, 250, { w: 1.4 }); P.arrow(520, 250, 570, 250, { w: 1.4 });
  // right: the hand-wired brain, line by line
  P.label('the brain a person wired', 735, 34, { size: 19, align: 'center' });
  const n = c.lines.length, step = Math.min(30, 440 / n), marks = res.marks || c.lines.map(() => 0);
  c.lines.forEach((ln, i) => { const y = 70 + i * step, m = marks[i];
    if (m === 2) { P.ball(600, y, 8, { seed: 70 + i, wash: Pyro.tint('moss', 0.55) }); }
    else if (m === 1) { P.circle(600, y, 8, { seed: 70 + i, w: 1.4 }); P.smudge(600, y, 8, 8, { tint: 'ochre', a: 0.5 }); }
    else { P.circle(600, y, 7, { seed: 70 + i, w: 1, a: ln.known ? 0.75 : 0.4 }); }
    P.label(ln.verb.replace(/_/g, ' ') + '  ·  ' + ln.where.replace(/_/g, ' '), 618, y + 5, { size: Math.min(14, step * 0.55), a: m ? 0.95 : (ln.known ? 0.7 : 0.45) }); });
  const yb = 70 + n * step + 14;
  if (res.stopped) P.label('the designer stops: it has no rule for this body', 600, yb + 6, { size: 13, a: 0.8 });
  (res.extra_verbs || []).forEach((v, i) => { P.smudge(600, yb + 8 + i * 22, 9, 9, { tint: 'rust', a: 0.7 }); P.label('grown, but the animal has no ' + v.replace(/_/g, ' '), 618, yb + 13 + i * 22, { size: 13 }); });
  // key
  P.ball(36, 612, 6, { seed: 1, wash: Pyro.tint('moss', 0.55) }); P.label('grown back', 48, 617, { size: 12, a: 0.75 });
  P.circle(140, 612, 6, { seed: 2 }); P.smudge(140, 612, 6, 6, { tint: 'ochre', a: 0.5 }); P.label('same job, other wiring', 152, 617, { size: 12, a: 0.75 });
  // text beside
  document.getElementById('sentence').textContent = c.title + '. ' + c.sentence;
  const ex = res.exact || 0, bv = (res.by_verb || 0) - ex;
  document.getElementById('count').textContent = res.stopped
    ? 'Grown back: 0 of ' + n + ' brain lines. The designer has no rule that starts on this body.'
    : 'Grown back: ' + ex + ' of ' + n + ' brain lines exactly' + (bv > 0 ? ', ' + bv + ' more with the same job but other wiring' : '') + (res.extra ? ', and ' + res.extra + ' the animal does not have' : '') + '.';
  const box = document.getElementById('says'); box.textContent = '';
  if (say.length) { const h = document.createElement('p'); h.innerHTML = bent ? '<b>What had to be changed to fit:</b>' : '<b>What this genome has no word for:</b>'; box.appendChild(h);
    const ul = document.createElement('ul'); ul.className = 'g-say';
    say.slice(0, 8).forEach(s => { const li = document.createElement('li'); li.textContent = bent ? s.field + ': ' + String(s.was) + ' becomes ' + String(s.now) : s.true; if (!bent) { const k = document.createElement('span'); k.className = 'g-kind'; k.textContent = s.kind + '  '; li.prepend(k); } ul.appendChild(li); });
    if (say.length > 8) { const li = document.createElement('li'); li.textContent = 'and ' + (say.length - 8) + ' more (see the card file)'; ul.appendChild(li); }
    box.appendChild(ul); }
}

const pick = document.getElementById('pick');
DATA.forEach((c, i) => { const b = document.createElement('button'); b.className = 'cc-btn' + (i ? '' : ' on'); b.type = 'button'; b.textContent = SHORT[c.name] || c.name;
  b.onclick = () => { cur = i; [...pick.children].forEach((x, j) => x.classList.toggle('on', j === i)); draw(); }; pick.appendChild(b); });
const bt = document.getElementById('true'), bb = document.getElementById('bent');
bt.onclick = () => { bent = false; bt.classList.add('on'); bb.classList.remove('on'); draw(); };
bb.onclick = () => { bent = true; bb.classList.add('on'); bt.classList.remove('on'); draw(); };
draw();
</script>
</body>
</html>
