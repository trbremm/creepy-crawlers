'use strict';
// The live floor for onestream.html. Every decision goes through
// OneStream (onestream.js), the code the experiment ran.
(() => {
  const O = OneStream, $ = id => document.getElementById(id);
  const cv = $('board'), ctx = cv.getContext('2d');
  ctx.scale(2, 2);
  const P = Pyro.kit(ctx), W = 900, H = 600, TICK = O.TICK, SPAN = 8000;
  const R = O.rng(20261213), {words} = O.vocabulary();
  const world = {pulses: [], sayings: [], beats: [], ticks: 1e9};
  const body = new Franken.World('position');
  body.brain = O.READERS.lagOct();
  body.parked = false;
  let t = 0, rows = [], queue = [], nextBeat = 0, beat = 8, speed = 1, paused = false, last = null;
  let lastPulse = -1e9, emitted = new Set(), shown = [], asked = 0, right = 0, wrong = 0, frame = null;

  function utter(word, start) {
    const w = words.find(x => x.label === word), knocks = [start], k = world.sayings.length;
    for (let i = 1; i < w.off.length; i++) knocks.push(knocks[i - 1] + Math.max(130, w.off[i] - w.off[i - 1] + R.normal(0, 30)));
    world.sayings.push({word, start, end: knocks.at(-1), knocks, heard: [], done: false});
    for (const x of knocks) queue.push({t: x, src: 'word', say: k});
    return knocks.at(-1);
  }
  function say(word) {
    const now = (t + 1) * TICK + 40, busy = Math.max(now, ...world.sayings.map(s => s.end + 1500));
    const end = utter(word, busy);
    if ($('twice').checked) utter(word, end + 2000);
    world.sayings.at(-1).closes = true;
    for (const s of world.sayings.slice($('twice').checked ? -2 : -1)) s.request = asked;
    asked++;
  }
  function tick() {
    const a = t * TICK, b = a + TICK;
    if (beat && t >= nextBeat) { queue.push({t: a + TICK / 2 + R.normal(0, 30), src: 'beat'}); world.beats.push({tick: t}); nextBeat = t + beat; }
    queue.sort((x, y) => x.t - y.t);
    let heard = false;
    while (queue.length && queue[0].t < b) {
      const p = queue.shift();
      if ($('lossy').checked && R.uniform() < .05) { p.lost = true; continue; }
      if (p.t - lastPulse < 120) continue;
      lastPulse = p.t; world.pulses.push(p); heard = true;
    }
    const r = body.tick(heard);
    rows.push({t, pred: r.pred, n: r.n});
    if (rows.length > 80) rows.shift();
    while (world.pulses.length && world.pulses[0].t < b - 12000) world.pulses.shift();
    for (const c of O.EARS[$('ear').value](world, rows, TICK)) {
      const key = c.word + '|' + Math.round(c.at / 100);
      if (c.at >= b || c.at < b - 3000 || emitted.has(key)) continue;
      emitted.add(key);
      if (c.word === 'stop') body.parked = true;
      if (c.word === 'here') body.parked = false;
      const n = new Map();
      for (const q of c.used) if (q.src === 'word') n.set(q.say, (n.get(q.say) || 0) + 1);
      const top = [...n].sort((x, y) => y[1] - x[1])[0], s = top && top[1] >= 2 ? world.sayings[top[0]] : null;
      const ok = !!s && s.word === c.word;
      if (ok) { if (!shown.some(e => e.request === s.request && e.ok)) right++; } else wrong++;
      shown.unshift({at: c.at, word: c.word, ok, request: s?.request, said: s?.word});
      shown.length = Math.min(shown.length, 5);
    }
    last = r; t++;
    report();
  }
  function report() {
    $('tally').textContent = asked ? `Asked ${asked} · obeyed ${right} · wrong commands ${wrong}` : 'Say stop, then here.';
    $('log').innerHTML = shown.map(e => `<li><b>${(e.at / 1000).toFixed(1)} s</b><span>heard “${e.word}”${e.ok ? '' : e.said ? ` while you said “${e.said}”` : ' and nobody said it'}</span></li>`).join('');
  }
  function draw(now) {
    P.ground(W, H, 7);
    const x = ms => 60 + (W - 90) * (1 - (now - ms) / SPAN), y1 = 92, y2 = 204;
    P.label('The floor', 24, 40, {size: 21, bold: true});
    P.label('What the word ear is left with', 24, 160, {size: 21, bold: true});
    const ear = $('ear').value, masked = ['forecastLong', 'forecast', 'softHitSure', 'soft100'].includes(ear);
    const wins = masked ? O.masks(world, rows, 'forecast', TICK) : [];
    for (const [a, b] of O.masks(world, rows, 'forecast', TICK)) {
      if (b < now - SPAN || a > now) continue;
      P.wash(g => g.rect(x(a), y1 - 30, x(b) - x(a), masked ? y2 - y1 + 60 : 60), 'moss', .22);
    }
    P.seg(40, y1, W - 20, y1, {a: .45}); P.seg(40, y2, W - 20, y2, {a: .45});
    for (const p of world.pulses) {
      if (p.t < now - SPAN || p.t > now) continue;
      P.ball(x(p.t), y1, 9, p.src === 'word' ? {wash: Pyro.tint('ember', .75)} : {});
      if (ear === 'supplied' ? p.src === 'word' : !wins.some(([a, b]) => p.t >= a && p.t < b)) P.ball(x(p.t), y2, 9, {wash: Pyro.tint('ochre', .5)});
    }
    for (const e of shown) if (e.at > now - SPAN) {
      P.seg(x(e.at), y2 + 16, x(e.at), y2 + 44, {w: 2});
      P.label('“' + e.word + '”', x(e.at), y2 + 66, {size: 20, bold: true, align: 'center'});
    }
    P.label('now', W - 30, y2 + 96, {size: 15, align: 'right'});
    // the ring
    const ring = body.brain.ring.body, cx = 150, cy = 420;
    P.label('The ring keeps the beat', 24, 330, {size: 21, bold: true});
    ring.forEach((c, i) => {
      const d = ring[(i + 1) % ring.length];
      P.seg(cx - 60 + c.x * 44, cy - 22 + c.y * 44, cx - 60 + d.x * 44, cy - 22 + d.y * 44, {w: 2});
    });
    for (const c of ring) P.ball(cx - 60 + c.x * 44, cy - 22 + c.y * 44, 13, c.v ? {wash: Pyro.tint(c.v > 0 ? 'ember' : 'sea', .8)} : {});
    P.label(ring.length * 2 * TICK / 1000 + ' s between pushes', 24, 500, {size: 17});
    // the ball
    const bx = 380 + 460 * ((last ? last.x : .32) - .32) / 2.1, by = 430;
    P.label(body.parked ? 'Stopped' : 'Rolling with the beat', 380, 330, {size: 21, bold: true});
    P.thread([370, by + 34], [W - 30, by + 34]);
    if (last && last.drive) P.smudge(bx - 30 * Math.sign(last.drive), by, 22, 12);
    P.ball(bx, by, 30, {wash: Pyro.tint(body.parked ? 'ash' : 'clay', .45)});
  }
  let acc = 0, prev = null;
  function loop(ms) {
    if (prev !== null && !paused) {
      acc += Math.min(250, ms - prev) * speed;
      while (acc >= TICK) { tick(); acc -= TICK; }
    }
    prev = ms;
    draw(t * TICK + (paused ? 0 : acc));
    frame = requestAnimationFrame(loop);
  }
  function seg(id, key, fn) {
    $(id).onclick = e => {
      const b = e.target.closest('button'); if (!b) return;
      for (const o of $(id).children) o.classList.toggle('on', o === b);
      fn(+b.dataset[key]);
    };
  }
  seg('beat', 'beat', v => { beat = v; nextBeat = Math.max(nextBeat, t + 1); if (v) nextBeat = Math.min(nextBeat, (world.beats.at(-1)?.tick ?? t) + v); nextBeat = Math.max(nextBeat, t + 1); });
  seg('speed', 'speed', v => speed = v);
  for (const b of document.querySelectorAll('[data-say]')) b.onclick = () => say(b.dataset.say);
  $('pause').onclick = () => { paused = !paused; $('pause').textContent = paused ? 'Play' : 'Pause'; };
  // for checks: step without the clock
  window.Floor = {tick, say, state: () => ({t, parked: body.parked, n: body.brain.ring.body.length, asked, right, wrong, shown, pulses: world.pulses.length}), draw: () => draw(t * TICK)};
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { paused = true; $('pause').textContent = 'Play'; }
  frame = requestAnimationFrame(loop);
})();
