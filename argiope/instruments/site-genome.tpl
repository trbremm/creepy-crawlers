<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="One list of every word a creature's genome may use, and a judge that flips each word and reads back what the brain became. Flip a word yourself.">
<style>
.g-pick{display:flex;flex-wrap:wrap;gap:6px}
#word{max-width:100%;font:inherit;padding:4px 6px}
#means{font-style:italic}
.g-rule td:first-child{white-space:nowrap;font-weight:600}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="Left: the words of the chosen animal's genome, one mark each. Right: what its grown brain says back before and after the chosen word is flipped."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label><span class="g-pick" id="pick"></span></div>
        <div class="cc-row"><label for="word">@@AG:fields:label-2@@</label><select id="word"></select></div>
      </div>
      <p id="means"></p>
      <p id="what"></p>
      <p><b>Try this.</b> On the fish, flip <i>numbers.beat_ticks</i>: the brain says the new beat back, so the word means the same to the program that grows and the one that reads. Flip <i>body.mirror</i>: nothing changes, so nothing checked shows that the word means anything. On the grasshopper, read the last words of what its brain says back: a whole sentence sits where the name of a sense should be.</p>
      <div class="cc-note"><b>Honest note.</b> Nothing here runs an animal. The judge grows the list of brain lines from the genome and compares texts; it is exact (no chance, no seeds). It covers one program, the designer. A word that passes every check can still be the wrong word for an animal: six of nine animals do not fit the core at all.</div>
      <details class="cc-more-text" id="bud-test"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-3@@</p>
        <p>@@AG:fields:p-4@@</p>
      </details>
      <details class="cc-more-text" open><summary>@@AG:fields:summary-2@@</summary>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Rests on</th></tr>
          <tr><td>Keys the ten genome cards write that any program reads</td><td class="no">47 of 316</td><td>the designer run on every card with its reads recorded</td></tr>
          <tr><td>Broken cards the judge refuses</td><td class="ok">13 of 13</td><td>the same 13 the format checker refused, now on every pull request</td></tr>
          <tr><td>Cards that are well formed and say the wrong thing: refused by form</td><td class="no">0 of 3</td><td>flee instead of approach, a beat twice as slow, left and right swapped</td></tr>
          <tr><td>The same three: what the brain says back is different</td><td class="ok">3 of 3</td><td>two change the sentence, one only the port's sign text</td></tr>
          <tr><td>Words that make a distinction when flipped alone</td><td class="ok">38 of 41</td><td>343 flips on five cards; the three silent ones are named</td></tr>
          <tr><td>Words the brain states back, so two programs agree on them</td><td>16 of 41</td><td>the other 25 rest on one reader</td></tr>
          <tr><td>Words of the old format that only the fish uses</td><td>8</td><td>now on trial until a second swimmer</td></tr>
          <tr><td>A request and its beat gene name the same number</td><td class="ok">0 of 211 wrong genes kept</td><td>35 held-out requests; 12 right ones need a person because the beat is computed, not named</td></tr>
        </table>
        <p><b>How a word earns its place.</b> It gets a row in the list (type, unit, what it changes). A program reads it. Flipping it changes the brain. Cards that do not use it grow what they grew before. No animal grows a line its hand-wired brain lacks. That makes a word <i>on trial</i>. For the <i>core</i> it also needs a rival run with the old words only, two animals that use it, and one of them written by someone who had not read the brain it should grow.</p>
        <p><b>Three kinds of sure.</b> That a card is well formed can be proved. That a word means one thing can be tested, by flipping it. That a card says what its writer meant cannot be read off the card at all: it needs the intent stated a second time, and the brain's own sentence held against it.</p>
        <p id="pending"></p>
        <p>@@AG:fields:p-5@@ <code>python genome/check.py</code>, then <code>python genome/check.py --admit arrive</code>. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/genome/SPEC.md">The language spec</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/genome/words.json">every word</a> · <a href="../bestiary/genomes.html">The bestiary as genomes</a> · <a href="../autobrain/">The designer</a> · <a href="../bodygen/">Grown bodies</a></p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script src="data.js"></script>
<script>
const D = window.GENOME_LANGUAGE, cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const W = cv.width, H = cv.height;
const KIND_TINT = { envelope: 'ash', body: 'ochre', port: 'plum', need: 'rust', number: 'sea', cause: 'moss', rhythm: 'ember', belief: 'clay' };
let cur = 0, pickFlip = 0;
const show = v => typeof v === 'string' ? v : JSON.stringify(v);
const clip = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;

function wrap(text, x, y, width, size, a) {           // plain word wrap for a sentence on the board
  g.font = size + 'px sans-serif'; let line = '', n = 0;
  for (const w of text.split(' ')) { if (g.measureText(line + w).width > width && line) { P.label(line.trim(), x, y + n * (size + 6), { size, a }); line = ''; n++; if (n > 6) break; } line += w + ' '; }
  if (n <= 6) P.label(line.trim(), x, y + n * (size + 6), { size, a });
  return y + (n + 1) * (size + 6);
}

function draw() {
  const A = D.animals[cur], F = A.flips[pickFlip];
  P.ground(W, H, 3);
  // left: the genome's words, one mark each; filled = core, ringed = on trial
  P.label('the ' + A.title + "'s genome", 170, 34, { size: 19, align: 'center' });
  const rows = Math.ceil(A.words.length / 2), step = Math.min(26, 420 / rows);
  A.words.forEach((w, i) => { const col = i < rows ? 0 : 1, x = 34 + col * 172, y = 70 + (i % rows) * step, on = F && F.path === w.path;
    if (on) P.smudge(x + 60, y, 78, 11, { tint: 'ember', a: 0.55 });
    if (w.status === 'core') P.ball(x, y, 6, { seed: 10 + i, wash: Pyro.tint(KIND_TINT[w.kind] || 'ash', 0.6) });
    else { P.circle(x, y, 6, { seed: 10 + i, w: 1.1 }); P.smudge(x, y, 6, 6, { tint: KIND_TINT[w.kind] || 'ash', a: 0.4 }); }
    P.label(clip(w.path.replace('senses.*.', 'sense ').replace('actions.*.', 'action ').replace('needs[].', 'need ').replace('numbers.', '').replace('body.', ''), 21), x + 13, y + 4, { size: 14, a: on ? 1 : 0.8 }); });
  const ym = 70 + rows * step + 26;
  if (A.margin) { P.label(A.margin + ' more keys on this card are no word: no program reads them', 30, ym, { size: 14, a: 0.75 });
    for (let i = 0; i < Math.min(A.margin, 56); i++) P.circle(36 + (i % 28) * 11, ym + 16 + Math.floor(i / 28) * 11, 3, { seed: 200 + i, w: 0.8, a: 0.45 }); }
  else P.label('every key on this card is a word of the language', 30, ym, { size: 14, a: 0.75 });
  P.ball(36, 600, 6, { seed: 1, wash: Pyro.tint('ochre', 0.6) }); P.label('core', 48, 604, { size: 12, a: 0.75 });
  P.circle(96, 600, 6, { seed: 2, w: 1.1 }); P.label('on trial', 108, 604, { size: 12, a: 0.75 });
  let kx = 170; for (const k of ['body', 'port', 'need', 'number']) { P.smudge(kx, 600, 7, 7, { tint: KIND_TINT[k], a: 0.6 }); P.label(k, kx + 11, 604, { size: 12, a: 0.75 }); kx += 30 + k.length * 6.5; }
  // right: what the grown brain says back
  P.label('what its grown brain says back', 640, 34, { size: 19, align: 'center' });
  P.plate(400, 56, 470, 150, { seed: 3 });
  P.label('as written', 416, 80, { size: 14, a: 0.7 });
  wrap(A.said, 416, 106, 440, 17, 0.95);
  if (!F) return;
  P.arrow(640, 214, 640, 262, { w: 1.5 });
  P.label('flip  ' + clip(F.label, 30), 654, 232, { size: 15 });
  P.label(clip(show(F.was), 26) + '   becomes   ' + clip(show(F.now), 26), 654, 252, { size: 14, a: 0.8 });
  const refused = F.result.startsWith('refused'), stopped = F.result.startsWith('the designer stops'), same = F.result.startsWith('same sheet');
  P.plate(400, 272, 470, 190, { seed: 4 });
  P.smudge(424, 296, 9, 9, { tint: refused || stopped ? 'rust' : same ? 'ash' : 'moss', a: 0.7 });
  P.label(refused ? 'the judge refuses the card' : stopped ? 'the designer cannot go on' : same ? 'nothing changes' : 'the brain changes', 442, 301, { size: 16 });
  const body = refused ? F.result.replace('refused by the judge: ', '') : stopped ? F.result.replace('the designer stops: ', '') : F.result.replace('same sheet. ', '');
  wrap(body, 416, 332, 440, 17, 0.95);
  const gd = A.golden;
  P.label('this genome grows ' + gd.lines + ' brain lines; ' + gd.exact + ' are lines of its hand-wired brain' + (gd.phantoms ? ', ' + gd.phantoms + ' it does not have' : ''), 400, 496, { size: 14, a: 0.8 });
  P.label('the judge keeps that count: a new word may not raise the last number', 400, 518, { size: 14, a: 0.65 });
}

function fill() {
  const A = D.animals[cur], sel = document.getElementById('word'); sel.textContent = '';
  A.flips.forEach((f, i) => { const o = document.createElement('option'); o.value = i; o.textContent = f.label + '  (' + D.words[f.path].status + ')'; sel.appendChild(o); });
  const start = A.flips.findIndex(f => f.path === 'numbers.beat_ticks'); pickFlip = start < 0 ? 0 : start; sel.value = pickFlip; tell();
}
function tell() {
  const A = D.animals[cur], F = A.flips[pickFlip], w = D.words[F.path];
  document.getElementById('means').textContent = A.sentence;
  document.getElementById('what').innerHTML = '<b>' + F.label + '</b> (' + w.kind + ', ' + w.status + '). ' + w.means + (w.lacks ? ' <i>Still lacks:</i> ' + w.lacks + '.' : '');
  draw();
}
const pick = document.getElementById('pick');
D.animals.forEach((a, i) => { const b = document.createElement('button'); b.className = 'cc-btn' + (i ? '' : ' on'); b.type = 'button'; b.textContent = a.title;
  b.onclick = () => { cur = i; [...pick.children].forEach((x, j) => x.classList.toggle('on', j === i)); fill(); }; pick.appendChild(b); });
document.getElementById('word').onchange = e => { pickFlip = +e.target.value; tell(); };
document.getElementById('pending').innerHTML = '<b>Words waiting at the door.</b> ' + D.pending.map(p => '<i>' + p.word + '</i>: ' + p.verdict + '. Lacks: ' + p.lacks + '.').join(' ');
fill();
</script>
</body>
</html>
