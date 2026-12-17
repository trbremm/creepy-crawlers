<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.gf-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
.cc-row label{min-width:6.5em}
.gf-small{font-size:13px;color:var(--mute)}
.gf-words input{width:5.5em;font:inherit;padding:.15em .4em;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
#bar{height:6px;background:var(--line);border-radius:3px;overflow:hidden;margin:.4em 0;display:none}
#bar i{display:block;height:100%;width:0;background:var(--ochre)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@ <i>zip zip zip zip bang zip zip zip zip bang</i> and has to go on. Alone it loses the beat. An organ of two rings, written the way this project's genome writes a beat, hears the words and tells the model one thing: <b>where to look back</b>. The model is not trained. It finds the word itself.</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="620" aria-label="Top: two rings of 9 and 11 cells, each with a spark and a marked entry cell. Below: the stream of words as dots, small for the base word and large for the accent; the words the model wrote are ringed, and a thread runs from the newest word back to the place the organ points at."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="arm">
            <button class="cc-btn" type="button" data-arm="bare">@@AG:fields:button@@</button>
            <button class="cc-btn on" type="button" data-arm="rings">@@AG:fields:button-2@@</button>
            <button class="cc-btn" type="button" data-arm="scrambled">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><label for="per">@@AG:fields:label-2@@</label><input id="per" type="range" min="0" max="4" step="1" value="@@AG:initial:per@@"><span id="perv">every 5 words</span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="pair"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="third"><button class="cc-btn on" type="button" data-t="0">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" data-t="1">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="play">@@AG:fields:button-6@@</button><span class="gf-small" id="mode">recorded in Python</span></div>
        <p class="gf-out" id="out"></p>
      </div>
      <p>@@AG:fields:p-3@@ <b>none</b> first: the model writes the base word for ever. Then the <b>ring organ</b>. Then swap the last accent for "moon": with the organ the model says <i>moon</i> on the beat, because it copies what it finds where it was told to look.</p>
      <div class="cc-note"><b>Honest note.</b> One model (GPT-2 small, 124 million weights, frozen). The organ is 20 cells and no trained numbers; the port is two hand choices (which blocks, how strong), picked on 5 other word pairs. On 540 fresh streams (10 word pairs, beats of 2 to 97 words, 3 starts) the model with the organ got 96.7% of whole cycles right and 4.1% without. A plain counter with 101 cells does exactly as well: the rings win only on size.</div>

      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@</p>
        <div class="cc-row"><button class="cc-btn" type="button" id="load">@@AG:fields:button-7@@</button>
          <label class="cc-btn" for="files" style="min-width:0">@@AG:fields:label-5@@</label><input id="files" type="file" multiple hidden></div>
        <div id="bar"><i></i></div>
        <p class="gf-small" id="loadmsg">@@AG:fields:p-5@@</p>
        <div id="live" hidden>
          <div class="cc-row gf-words"><label>@@AG:fields:label-6@@</label><input id="wbase" value="tick" aria-label="base word"> <input id="waccent" value="boom" aria-label="accent word"> <span class="gf-small">third: </span><input id="wthird" value="moon" aria-label="third word"></div>
          <div class="cc-row"><label for="lper">@@AG:fields:label-7@@</label><input id="lper" type="range" min="2" max="40" step="1" value="@@AG:initial:lper@@"><span id="lperv">every 7 words</span></div>
          <div class="cc-row"><label for="str">@@AG:fields:label-8@@</label><input id="str" type="range" min="0" max="20" step="1" value="@@AG:initial:str@@"><span id="strv">10</span></div>
          <div class="cc-row"><button class="cc-btn" type="button" id="liveplay">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" id="stop">@@AG:fields:button-9@@</button></div>
          <p class="gf-small">@@AG:fields:p-6@@</p>
        </div>
      </details>

      <details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
        <p><b>The organ.</b> Two rings of 9 and 11 cells with one spark each. Every word moves both sparks one cell. An accent marks where each spark stands (its entry) and sends both back to the start. The two entries together name any beat up to 99 words: walk back from now until both rings agree with their entries, and stop at the first place. That is the <a href="../volume/vernier.html">moiré door</a> of the vernier rings, read as a distance.</p>
        <p><b>The port.</b> The organ adds one number to the model's attention in blocks 8 to 11: "look at the word one beat before the one about to come". It never says which word. The model's own copying heads fetch it. That is why a swapped word is copied too.</p>
        <p><b>What did not work.</b> Telling the model only <i>when</i> ("now!") as a push on its inner state: a perfect "now" got 16% of cycles. A model can be handed an address far more easily than a feeling.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Bare model keeps a beat longer than 4 words</td><td class="fail">0% (24% at beats of 2-4)</td><td>540 streams</td></tr>
          <tr><td>With the ring organ (20 cells)</td><td class="ok">96.7% of cycles</td><td>540 streams</td></tr>
          <tr><td>Plain counter (101 cells)</td><td class="ok">the same, stream for stream</td><td>540 streams</td></tr>
          <tr><td>Scrambled entries, wrong distance, random place</td><td class="fail">about 4%</td><td>540 streams each</td></tr>
          <tr><td>Perfect "now" pushed into the stream</td><td class="fail">15.6%</td><td>540 streams</td></tr>
          <tr><td>A swapped word is copied on the beat</td><td class="ok">114 of 120</td><td>10 pairs × 4 beats × 3</td></tr>
          <tr><td>After the beat changes, right from the 2nd cycle</td><td class="ok">95-98%</td><td>8 changes × 3 × 10 pairs</td></tr>
          <tr><td>Trained adapter (LoRA, 294,912 numbers) on new words</td><td class="fail">6-13% at beats of 5-16, 0 beyond</td><td>3 seeds</td></tr>
          <tr><td>The model writes on, the organ hears it</td><td class="ok">43 of 45 cycles (none: 0)</td><td>3 pairs × 5 beats</td></tr></table>
        <p>@@AG:fields:p-7@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/graft/README.md">graft/README.md</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script type="module">
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const W = cv.width, H = cv.height, $ = (id) => document.getElementById(id);
const rec = await (await fetch('recorded.json')).json();
const RP = rec.rings[0], RQ = rec.rings[1];
const state = { arm: 'rings', per: 1, pair: 0, third: 0, steps: [], shown: 0, d: 5, timer: null, live: false, job: 0 };

// ---------------------------------------------------------------- drawing
function ring(cx, cy, r, n, spark, entry, name) {
  P.circle(cx, cy, r, { w: 1.6, seed: n });
  for (let i = 0; i < n; i++) {
    const a = -Math.PI / 2 + i / n * 2 * Math.PI, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
    P.knot(x, y, i === 0 ? 3.4 : 2.2);
    if (entry !== null && i === entry) P.circle(x, y, 9, { w: 1.3, seed: 40 + i });
    if (spark !== null && i === spark) { P.smudge(x, y, 13, 13, { tint: 'ember', a: 0.5 }); P.ball(x, y, 6, { wash: Pyro.tint('ember', 0.55) }); }
  }
  P.label(name, cx, cy + 5, { size: 15, align: 'center' });
}

function draw() {
  P.ground(W, H, 3);
  const steps = state.steps.slice(0, state.shown), last = steps[steps.length - 1], d = state.d;
  const R = last && last.rings;
  if (state.arm !== 'bare') {
    ring(150, 120, 72, RP, R ? R.a : 0, R ? R.ea : null, RP + ' cells');
    ring(370, 120, 86, RQ, R ? R.b : 0, R ? R.eb : null, RQ + ' cells');
    P.label(last && last.lag ? 'the organ holds a beat of ' + last.lag : 'the organ is listening', 500, 96, { size: 19 });
    P.label(state.arm === 'scrambled' ? 'its entries are scrambled: the distance is wrong' : 'ringed cell: where the spark stood at the last accent', 500, 124, { size: 14, a: 0.7 });
    if (last && last.lag) P.label('it tells the model: look ' + (last.lag - 1) + ' back', 500, 150, { size: 14, a: 0.7 });
  } else {
    P.label('no organ: the model is on its own', 120, 120, { size: 20 });
  }
  // the stream, wrapped so that a beat lines up in columns where it can
  const n = state.steps.length || 1, per = d <= 13 ? d * Math.max(1, Math.floor(26 / d)) : 21;
  const gap = Math.min(32, (W - 90) / per), x0 = 50, y0 = 268, rowH = Math.min(62, (H - y0 - 30) / Math.ceil(n / per));
  const at = (t) => [x0 + (t % per) * gap + gap / 2, y0 + Math.floor(t / per) * rowH];
  P.label('read', x0, y0 - 34, { size: 14, a: 0.7 });
  steps.forEach((s, t) => {
    const [x, y] = at(t);
    if (s.kind === 'base') P.knot(x, y, 2.6, s.written ? 0.95 : 0.6);
    else P.ball(x, y, 8, { wash: Pyro.tint(s.kind === 'accent' ? 'ember' : s.kind === 'third' ? 'sea' : 'ash', 0.5) });
    if (s.written) P.circle(x, y, 12.5, { w: 1.1, a: 0.75, seed: t });
    if (s.kind !== 'base' && gap > 20) P.label(s.word.trim(), x, y - 14, { size: 11, align: 'center', a: 0.8 });
  });
  const firstW = state.steps.findIndex((s) => s.written);
  if (firstW >= 0 && state.shown > firstW) { const [x, y] = at(firstW); P.label('written by the model →', Math.max(x0, x - 12), y + 26, { size: 13, a: 0.75 }); }
  if (last && last.lookAt !== null && last.lookAt !== undefined && last.lookAt >= 0) {
    const a = at(steps.length - 1), b = at(last.lookAt);
    P.thread([a[0], a[1] - 4], [b[0], b[1] - 4], { sag: -22, a: 0.85, w: 1.6 });
    P.circle(b[0], b[1], 15, { w: 1.4, seed: 9 });
  }
  if (last && last.next) {
    P.label('next word, by the model: "' + last.next.top.trim() + '"   accent ' + Math.round(last.next.pAccent * 100) + '%' +
      (last.next.pThird !== null && last.next.pThird !== undefined ? '   swapped word ' + Math.round(last.next.pThird * 100) + '%' : ''), x0, H - 18, { size: 15 });
  }
}

function verdict() {
  const d = state.d, w = state.steps.filter((s) => s.written), third = state.steps.some((s) => s.kind === 'third' && !s.written);
  if (!w.length || state.shown < state.steps.length) { $('out').textContent = ''; return; }
  let right = 0, cycles = Math.floor(w.length / d);
  for (let c = 0; c < cycles; c++) {
    let ok = true;
    for (let j = 0; j < d; j++) { const k = w[c * d + j].kind, want = j === d - 1; ok = ok && (want ? k !== 'base' && k !== 'other' : k === 'base'); }
    right += ok;
  }
  const said = w.filter((s) => s.kind === 'third').length;
  $('out').textContent = right + ' of ' + cycles + ' cycles written on the beat' + (third ? '; said the swapped word ' + said + ' time' + (said === 1 ? '' : 's') : '') + '.';
}

function play(steps, d, speed) {
  clearInterval(state.timer);
  state.steps = steps; state.d = d; state.shown = Math.min(steps.length, d * 2);
  state.timer = setInterval(() => {
    state.shown++; draw(); verdict();
    if (state.shown >= state.steps.length) clearInterval(state.timer);
  }, speed);
  draw(); verdict();
}

// ---------------------------------------------------------------- recorded runs
function recorded() {
  const pair = rec.pairs[state.pair], d = rec.periods[state.per];
  const run = rec.runs.find((r) => r.base === pair[0] && r.d === d && r.arm === state.arm && !!r.third === !!state.third)
    || rec.runs.find((r) => r.base === pair[0] && r.d === d && r.arm === 'bare' && !!r.third === !!state.third);
  $('mode').textContent = 'recorded in Python' + (state.arm === 'scrambled' && state.third ? ' (scrambled rings were not recorded with a swapped word: showing none)' : '');
  play(run.steps, d, Math.max(60, 900 / d));
}

function seg(id, key, attr, cast = (v) => v) {
  $(id).addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    for (const o of $(id).children) o.classList.toggle('on', o === b);
    state[key] = cast(b.dataset[attr]);
    if (!state.live) recorded();
  });
}
rec.pairs.forEach((p, i) => { const b = document.createElement('button'); b.className = 'cc-btn' + (i ? '' : ' on'); b.type = 'button'; b.dataset.p = i; b.textContent = p.join(' / '); $('pair').appendChild(b); });
seg('arm', 'arm', 'arm'); seg('pair', 'pair', 'p', Number); seg('third', 'third', 't', Number);
$('per').addEventListener('input', () => { state.per = +$('per').value; $('perv').textContent = 'every ' + rec.periods[state.per] + ' words'; state.live = false; recorded(); });
$('play').addEventListener('click', () => { state.live = false; recorded(); });
recorded();

// ---------------------------------------------------------------- the real model, in this page
const REPO = 'https://huggingface.co/openai-community/gpt2/resolve/';
const REVS = ['607a30d783dfa663caf39e06633721c8d4cfcd7e', 'main'];       // a pinned revision first, then the newest
let worker = null;

async function get(name, onPart) {
  const cache = 'caches' in self ? await caches.open('creepy-crawlers-gpt2').catch(() => null) : null;
  for (const rev of REVS) {
    const url = (window.GRAFT_SOURCE || REPO + rev + '/') + name;
    let res = cache && await cache.match(url);
    if (!res) {
      try { res = await fetch(url); } catch (e) { continue; }
      if (!res.ok) continue;
      if (cache && name !== 'model.safetensors') cache.put(url, res.clone()).catch(() => {});
      else if (cache) { const copy = res.clone(); cache.put(url, copy).catch(() => {}); }
    }
    const total = +res.headers.get('content-length') || 0;
    if (!onPart || !res.body || !total) return res.arrayBuffer();
    const buf = new Uint8Array(total), reader = res.body.getReader();
    for (let got = 0; ;) { const { done, value } = await reader.read(); if (done) break; buf.set(value, got); got += value.length; onPart(got / total); }
    return buf.buffer;
  }
  throw new Error('could not fetch ' + name);
}

function boot(weights, vocab, merges) {
  worker = new Worker('worker.js', { type: 'module' });
  worker.onmessage = (e) => {
    const m = e.data;
    if (m.type === 'ready') { $('loadmsg').textContent = 'The model is in this page. Everything below runs here, on your machine.'; $('live').hidden = false; $('bar').style.display = 'none'; window.GRAFT_READY = true; }
    if (m.type === 'error') { $('out').textContent = m.message; $('loadmsg').textContent = m.message; }
    if (m.type === 'step' && m.id === state.job) { state.steps.push(m); state.shown = state.steps.length; draw(); }
    if (m.type === 'done' && m.id === state.job) { verdict(); window.GRAFT_DONE = state.job; }
  };
  worker.postMessage({ type: 'load', weights, vocab, merges }, [weights]);
}

$('load').addEventListener('click', async () => {
  try {
    $('bar').style.display = 'block'; $('loadmsg').textContent = 'Fetching the tokenizer…';
    const dec = new TextDecoder();
    const vocab = JSON.parse(dec.decode(await get('vocab.json'))), merges = dec.decode(await get('merges.txt'));
    $('loadmsg').textContent = 'Fetching the model (about 550 MB)…';
    const weights = await get('model.safetensors', (f) => { $('bar').firstElementChild.style.width = (f * 100).toFixed(1) + '%'; });
    $('loadmsg').textContent = 'Unpacking…';
    boot(weights, vocab, merges);
  } catch (err) { $('loadmsg').textContent = 'That did not work (' + err.message + '). You can pick the three files instead.'; }
});
$('files').addEventListener('change', async (e) => {
  const by = {}; for (const f of e.target.files) by[f.name] = f;
  if (!by['model.safetensors'] || !by['vocab.json'] || !by['merges.txt']) { $('loadmsg').textContent = 'Pick all three: model.safetensors, vocab.json, merges.txt.'; return; }
  $('loadmsg').textContent = 'Reading the files…';
  boot(await by['model.safetensors'].arrayBuffer(), JSON.parse(await by['vocab.json'].text()), await by['merges.txt'].text());
});
$('lper').addEventListener('input', () => { $('lperv').textContent = 'every ' + $('lper').value + ' words'; });
$('str').addEventListener('input', () => { $('strv').textContent = $('str').value; });
$('liveplay').addEventListener('click', () => {
  if (!worker) return;
  clearInterval(state.timer);
  state.live = true; state.job++; state.steps = []; state.shown = 0; state.d = +$('lper').value;
  $('mode').textContent = 'live in this page'; $('out').textContent = '';
  worker.postMessage({ type: 'run', id: state.job, base: $('wbase').value, accent: $('waccent').value, third: state.third ? $('wthird').value : null,
    d: state.d, arm: state.arm, strength: +$('str').value, scramble: rec.scramble, promptCycles: 3, writeCycles: 3 });
});
$('stop').addEventListener('click', () => { if (worker) worker.postMessage({ type: 'stop' }); state.job++; });
</script>
</body>
</html>
