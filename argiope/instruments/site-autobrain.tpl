<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.ab-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
.cc-row label{min-width:9em}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="590" aria-label="Left: the fish's body card (an eye at the head, twelve joints, a need for food). Right: the brain the designer wrote, as four boxes (head, body, cord, joints) with the shelf part chosen for each line. A pulse runs down the cord to the tail."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="port"><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-v="0">@@AG:fields:button-2@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="range"><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-v="0">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="share"><button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-v="0">@@AG:fields:button-6@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="shelf"><button class="cc-btn on" type="button" data-v="low">@@AG:fields:button-7@@</button><button class="cc-btn" type="button" data-v="best">@@AG:fields:button-8@@</button></span></div>
        <p class="ab-out" id="out"></p>
      </div>
      <p>@@AG:fields:p-3@@ <b>Parts must fit</b>: a part has to read what the part before it writes. <b>Range adapters</b>: a want bigger than a part was trained on is scaled down before it and back up after it. <b>Fewest hand parts</b>: two wants share one nerve only when that adds no hand-written decoders.</p>
      <div class="cc-note"><b>Honest note.</b> One body (the fish), and the rules were learned mostly on this fish, so this is in-sample. The compiler ran every check exactly: no learning, density 1×. On the library bug, a body the rules had not seen, they recovered nothing until three general rules were added; then 5 of 6 lines.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@<code>autobrain/design.py</code>) reads a <b>body card</b>: senses and actions, with their shape, range, sign and place on the body; needs; and seven numbers that no rule can work out (the beat, the body's gains, how hard to hurry, the food level). From these it writes the two middle layers of the compiler's ladder: a <b>wants sheet</b> (what each line senses, does and acts on, with test cases) and a <b>capability plan</b> (which shelf part or named hand rule serves each line). The compiler's own tools then lower the plan to wiring and rerun every test case.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Want lines match the hand sheet (function and wiring)</td><td class="ok">8 of 8; ports 9 of 9</td><td>1 body</td></tr>
          <tr><td>Plan matches the hand two-cord plan</td><td class="ok">5 of 8 (the other 3 differ only by seed)</td><td>1 body</td></tr>
          <tr><td>Lowered plan passes the hand sheet's test cases</td><td class="ok">5 pass, 0 fail, 3 not runnable (same as the hand plan)</td><td>exact replay</td></tr>
          <tr><td>Without "parts must fit"</td><td class="no">picks a part that reads two eyes and turns the wrong way</td><td>1 body</td></tr>
          <tr><td>The designer's own test bands on the hand board</td><td class="no">4 pass, 1 fail (one joint overshoots: .506 against .50)</td><td>exact replay</td></tr>
          <tr><td>Wrong builds killed by the test cases</td><td id="mut">hand sheet 17 of 21; generated 13 of 21 (its 4 misses sit on the one line whose band fails the correct board)</td><td>standard mutants of the two-cord board</td></tr>
          <tr><td>A body the rules never saw (the library bug)</td><td class="no">0 of 6 lines with the fish rules; 5 of 6 after adding 3 general rules (the leg twist, found by the arena search, is missing)</td><td>1 body</td></tr>
          <tr><td>A small language model reads part ports (40 descriptions)</td><td>no examples: 2-4 of 32 fully right, and its misreads left the fish without a body wave; 8 examples: 16-17 of 32, same plans as the text parser</td><td>1 model, 2 prompts</td></tr>
          <tr><td>The compiler's DNA (a body card) checked by a real checker (CUE)</td><td class="ok">13 of 13 broken cards refused with the field named (the designer stopped on 3, built from 10 anyway); 3 well-formed cards with the wrong meaning pass, as predicted</td><td>2 bodies, mutants by the schema's author</td></tr>
          <tr><td>Plain words to the pulse genome (genome-fold) by a small trained model</td><td>24-28 of 35 held-out requests right (old rule: 4); 7-9 of 50 became a wrong but tidy genome that the checker and grower passed</td><td>3 seeds, 50 requests</td></tr>
          <tr><td>A live ring changes beat by moving a contact</td><td class="ok">one pulse kept at every switch moment when the contact moves while the docking cell holds the pulse; random moments lost or doubled it</td><td>3 ring pairs + 2 controls, exact</td></tr>
          <tr><td>Predicted time from steer to the tail</td><td class="ok">12 ticks predicted, 12 measured (deadline 15)</td><td>exact replay</td></tr></table>
        <p>@@AG:fields:p-5@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/autobrain/README.md">autobrain/README.md</a>. Lessons used: L03, L05, L08, L50, L60, L61, L71, L72, L80, L97, L98, L100, L101, L102.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script>
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g), W = cv.width, H = cv.height;
const S = { port: '1', range: '1', share: '1', shelf: 'low' };
for (const id of Object.keys(S)) {
  const seg = document.getElementById(id);
  seg.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
    seg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); S[id] = b.dataset.v; });
}
// the plan the designer writes, per switch setting (autobrain/out/fish.*.plan.json and the --no-port-match run)
function plan() {
  const best = S.shelf === 'best';
  const p = {
    locate: { part: 'bearing_s1', ok: true },
    turn: S.port === '1' ? { part: 'steer_s1', ok: true } : { part: 'seek_v3_s1', ok: false, why: 'reads two eyes; + means left' },
    vigour: { part: 'threshold (hand rule)', hand: true },
    clock: { part: best ? 'ring of 7 x wave_invert_field_s1' : 'ring of 7 x wave_invert_s2', todo: best },
    wave: { part: best ? '12 x wave_body_field_H1q_s1' : '12 x wave_body_avg_s2', todo: best },
    cord: { part: best ? '12 x relay_avg_s3' : '12 x relay_avg_s2', todo: best },
    bend: { part: 'gain, product, add (hand rules)', hand: true },
  };
  return p;
}
function box(x, y, w, h, title, wash) {
  P.wash(c => c.rect(x, y, w, h), wash, 0.18); P.plate(x, y, w, h, { fill: 'rgba(0,0,0,0)' });
  P.label(title, x + 8, y + 18, { size: 15, bold: true });
}
function line(x, y, name, item) {
  P.label(name, x, y, { size: 15 });
  const col = item.ok === false ? Pyro.tint('rust', .95) : undefined;
  P.label(item.part, x + 95, y, { size: 15, col, a: item.hand ? .55 : .9 });
  if (item.ok === false) P.label('wrong: ' + item.why, x + 95, y + 16, { size: 14, col });
  if (item.todo) P.label("export it first", x + 95, y + 16, { size: 13, a: .55 });
}
let t0 = performance.now();
function draw(now) {
  const p = plan(), tick = Math.floor((now - t0) / 120) % 28;
  P.ground(W, H);
  // body card: a fish of 12 joints with an eye at the head
  P.label('body card', 30, 40, { size: 17, bold: true });
  const pts = []; for (let k = 0; k <= 12; k++) { const x = 60 + k * 20, ph = (now / 500) - k * 0.39; pts.push([x, 150 + 10 * Math.sin(ph) * k / 12]); }
  P.tube(pts, pts.map((_, k) => 16 - k * 0.8));
  for (let k = 1; k <= 12; k++) P.knot(pts[k][0], pts[k][1]);
  P.ball(pts[0][0], pts[0][1], 6, { wash: 'sea' });
  P.label('eye: 12 directions, food 0..1', 30, 205, { size: 14 });
  P.label('bends: 12 joints, -1..1', 30, 226, { size: 14 });
  P.label('needs: food (approach; hurry while seen)', 30, 246, { size: 14 });
  P.label('numbers: beat 16, wave 0.4, lean 0.12,', 30, 266, { size: 14, a: .6 });
  P.label('cruise 0.4, full 1.0, steer max 1.5', 30, 284, { size: 14, a: .6 });
  P.arrow(330, 160, 380, 160, { w: 1.6 });
  // the designed brain
  box(390, 30, 490, 120, 'head', 'sea');
  line(405, 70, 'locate', p.locate); line(405, 100, 'turn', p.turn); line(405, 130, 'hurry', p.vigour);
  box(390, 165, 490, 85, 'body', 'moss');
  line(405, 205, 'clock', p.clock); line(405, 232, 'wave', p.wave);
  const shared = S.share === '0';
  box(390, 265, 490, 140, shared ? 'cord (one shared nerve)' : 'cord (one nerve per want)', 'ochre');
  if (shared) {
    line(405, 305, 'steer+hurry', { part: '12 x wrelay_avg_s2 (wave relay)' });
    P.label('+ a decoder at each joint: 4 hand rules x 12', 405, 330, { size: 14, col: Pyro.tint('rust', .9) });
  } else {
    line(405, 305, 'steer', p.cord); line(405, 337, 'hurry', p.cord);
    if (S.range === '1') P.label('scaled 1/2 in, 2 out: trained on |x| <= 1, wants reach 1.5', 405, 370, { size: 14, a: .7 });
    else P.label('no adapter: full hurry 1.0 arrives as 0.70 (measured)', 405, 370, { size: 14, col: Pyro.tint('rust', .9) });
  }
  // a pulse running down the cord, one joint per tick
  const y0 = 392; for (let k = 0; k < 12; k++) P.circle(410 + k * 36, y0, 4, { seed: k });
  const at = Math.min(tick, 11);
  if (tick < 20) P.ball(410 + at * 36, y0, 6, { wash: 'ember' });
  P.label(`tick ${Math.min(tick, 19)}${tick >= 12 && tick < 20 ? ': tail reached at 12, deadline 15' : ''}`, 690, 380, { size: 13, a: .6 });
  box(390, 420, 490, 70, 'each joint', 'clay');
  line(405, 460, 'bend', p.bend);
  // verdict
  const bad = S.port === '0' || S.range === '0';
  const txt = S.port === '0' ? 'The turn line got a part that reads two eyes and turns the wrong way.'
    : S.range === '0' ? 'Full hurry reaches the joints at 0.70: the relay was never trained that high.'
    : shared ? 'One nerve for both wants: it works, but adds 48 hand-written decoder steps.'
    : S.shelf === 'best' ? 'Better parts, but none is exported as a chain yet: 4 work orders for the compiler.'
    : 'Same wiring as the hand design (8 of 8 lines; 3 parts differ only by seed). The same 5 test cases pass.';
  P.label(txt, 30, 560, { size: 15, col: bad ? Pyro.tint('rust', .95) : undefined });
  document.getElementById('out').textContent = txt;
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script>
</body>
</html>
