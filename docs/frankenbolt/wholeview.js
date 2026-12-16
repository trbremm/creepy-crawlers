'use strict';
/* The board for whole.html. All behaviour comes from whole.js; this file only draws and counts. */
(() => {
  const $ = id => document.getElementById(id);
  const canvas = $('view'), ctx = canvas.getContext('2d');
  ctx.scale(2, 2);
  const W = 900, H = 620, P = Pyro.kit(ctx), tint = Pyro.tint;
  const {Whole, Lamp} = FrankenWhole, weights = TapEarWeights.hard;
  const SPAN = 48, X0 = 118, X1 = 880, DX = (X1 - X0) / SPAN;
  const NAMES = {across: 'Across the push', naive: 'Plain', blank: 'Shut the ear', subtract: 'Remember the push', offsub: 'Listen, then push', deaf: 'Numb body'};
  const st = {arm: 'naive', d: 0, self: 2, seed: 41001, ms: 110, playing: true};
  let animal, lamp, rows, knocks, followed, owed, timer, said, floor, pulses, windows, done;
  const OS = globalThis.OneStream, K = globalThis.Knocks, WAIT = 1280;

  function fresh() {
    // 'across' is the assembled animal: the push's own line taken out of the sensor, the ear schooled
    // while rolling, and the beat read from three equally spaced knocks so that words do not disturb it.
    animal = st.arm === 'across'
      ? new Whole({arm: 'naive', across: 'push', d: st.d, seed: st.seed, self: st.self, weights: RollEarWeights.across_copy29, brain: OS.READERS.lagOct()})
      : new Whole({arm: st.arm, d: st.d, seed: st.seed, self: st.self, weights});
    animal.parked = false;
    lamp = new Lamp(); rows = []; knocks = 0; followed = 0; owed = null; said = '';
    floor = []; pulses = []; windows = []; done = [];
    say('Four cells, a beat of eight ticks. Watch the row "ear said" under each push.');
    controls(); draw();
  }
  function say(s) { said = s; $('say').textContent = s; }
  function controls() {
    for (const b of document.querySelectorAll('[data-arm]')) b.classList.toggle('on', b.dataset.arm === st.arm);
    for (const b of document.querySelectorAll('[data-d]')) b.classList.toggle('on', +b.dataset.d === st.d);
    for (const b of document.querySelectorAll('[data-n]')) b.classList.toggle('on', !lamp.auto && +b.dataset.n === lamp.interval);
    for (const b of document.querySelectorAll('[data-ms]')) b.classList.toggle('on', +b.dataset.ms === st.ms);
    $('auto').classList.toggle('on', lamp.auto);
    $('pause').textContent = st.playing ? 'Pause' : 'Play';
    $('selfOut').textContent = st.self === 0 ? 'none' : '×' + st.self;
  }
  function tick() {
    const t = animal.brain.t + 1, now = t * 200, mine = floor.filter(k => k >= now && k < now + 200);
    const r = animal.tick(lamp.sample(t), mine.map(k => (k - now) / 1000));
    r.words = mine.map(k => (k - now) / 200);
    floor = floor.filter(k => k >= now + 200);
    rows.push(r); if (rows.length > SPAN) rows.shift();
    // The word ear: the same pulses, minus the ticks where the ring expected the beat, and a word needs
    // four of its five knocks with 1.28 s of silence on both sides.
    if (r.pred) windows.push([now, now + 200]);
    for (const ms of r.pulses) pulses.push({t: ms});
    pulses = pulses.filter(p => p.t > now - 14000); windows = windows.filter(w => w[1] > now - 14000);
    let order = null;
    for (const c of OS.listen({pulses}, {need: 4, closed: true, before: WAIT, after: WAIT, windows}))
      if (c.at < now + 200 && !done.some(o => o.word === c.word && Math.abs(o.start - c.start) < 1500)) {
        done.push(c); order = c.word;
        if (c.word === 'stop') animal.parked = true;
        if (c.word === 'here') animal.parked = false;
      }
    $('parked').textContent = animal.parked ? 'parked' : '';
    // A knock is followed when the ball pushes on its tick or the next.
    if (owed !== null) { followed += +(owed || r.push); owed = null; }
    if (r.beat) { knocks++; owed = r.push; }
    const beat = lamp.interval, ring = 2 * r.n;
    $('score').textContent = `${followed} of ${knocks - (owed === null ? 0 : 1)} knocks followed · knocks every ${beat} ticks · ring of ${ring}`;
    if (order) say(`Tick ${r.t}: it heard "${order}".` + (order === 'stop' ? ' The ring keeps time, the ball stays put.' : order === 'here' ? ' It pushes again.' : ''));
    else if (r.edit) say(`Tick ${r.t}: two equal gaps of ${2 * r.edit.to} ticks. The ring ${r.edit.to > r.edit.from ? 'grows' : 'shrinks'} from ${2 * r.edit.from} to ${2 * r.edit.to} without losing its pulse.`);
    else if (r.push && r.ear && !r.beat && !r.shut && !(rows.at(-2) || {}).beat) say(`Tick ${r.t}: no knock, yet the ear marks one. It heard its own push.`);
    else if (r.beat && !r.heard && r.shut) say(`Tick ${r.t}: a knock landed while the ear was shut.`);
    else if (r.beat && !r.ear && !r.shut) say(`Tick ${r.t}: a knock the ear missed.`);
    draw();
  }

  const lab = (s, x, y, o = {}) => P.label(s, x, y, {size: 15, ...o});
  function draw() {
    P.ground(W, H, 7);
    const rowY = {floor: 62, felt: 190, ear: 248, push: 300};
    lab('knocks on the floor', 10, rowY.floor + 5); lab('what it felt', 10, rowY.felt - 50);
    lab('what the ear got', 10, rowY.felt - 30, {size: 13}); lab('ear said', 10, rowY.ear + 5); lab('pushed', 10, rowY.push + 5);
    for (const y of [rowY.floor, rowY.felt, rowY.ear, rowY.push]) P.thread([X0, y + 14], [X1, y + 14], {a: .28});
    const x = i => X0 + (i + SPAN - rows.length + .5) * DX;
    const high = m => Math.min(96, 15 * Math.log2(1 + m));
    const raw = [], fed = [];
    rows.forEach((r, i) => {
      const cx = x(i);
      if (r.t % 4 === 0) { P.seg(cx - DX / 2, 36, cx - DX / 2, rowY.push + 14, {a: .1, w: .6}); lab(String(r.t), cx - DX / 2 + 2, 30, {size: 11, a: .55}); }
      for (const f of r.words || []) P.seg(cx - DX / 2 + f * DX, rowY.floor - 6, cx - DX / 2 + f * DX, rowY.floor + 12, {w: 1.3, a: .8});
      if (r.beat) { P.seg(cx, rowY.floor - 16, cx, rowY.floor + 12, {w: 2.2}); P.knot(cx, rowY.floor - 16, 3); P.smudge(cx, rowY.floor + 10, 8, 3, {a: .25}); }
      r.trace.forEach((s, k) => {
        const px = cx - DX / 2 + DX * (k + .5) / r.trace.length;
        raw.push([px, rowY.felt + 14 - high(Math.hypot(...s.v.map((c, j) => c - animal.zero[j])) / animal.unit)]);
        fed.push([px, rowY.felt + 14 - high(Math.hypot(...s.fed))]);
      });
      if (r.shut) P.hatch(cx - DX / 2 + 1, rowY.ear - 14, DX - 2, 26, {a: .5, gap: 4});
      if (r.ear) { P.circle(cx, rowY.ear, 5, {w: 1.6, a: r.shut ? .35 : .95}); if (!r.shut) P.knot(cx, rowY.ear, 2.4); }
      if (r.heard && !r.ear) P.circle(cx, rowY.ear, 5, {w: 1, a: .6});
      if (r.push) P.arrow(cx - 6, rowY.push, cx + 8, rowY.push, {w: 2});
      if (r.edit) { ctx.fillStyle = tint('ember', .22); ctx.fillRect(cx - DX / 2, 36, DX, rowY.push - 22); }
    });
    if (raw.length > 1) { ctx.fillStyle = tint('ash', .28); ctx.beginPath(); ctx.moveTo(raw[0][0], rowY.felt + 14);
      for (const p of raw) ctx.lineTo(p[0], p[1]); ctx.lineTo(raw.at(-1)[0], rowY.felt + 14); ctx.fill(); P.line(fed, {w: 1.5, a: .9}); }

    // The ring, folded as in the clock toy, and the ball on its floor.
    const body = animal.brain.ring.body, s = 46, ox = 150 - (body.length / 4 - 1) * s / 2, oy = 420;
    lab(`ring: ${2 * body.length} ticks a lap`, 30, 372);
    body.forEach((c, i) => { const n = body[(i + 1) % body.length]; P.seg(ox + c.x * s, oy + c.y * s, ox + n.x * s, oy + n.y * s, {w: 1.6, a: .7}); });
    for (const c of body) {
      if (c.v) { ctx.fillStyle = tint(c.v > 0 ? 'ember' : 'sea', .5); ctx.beginPath(); ctx.arc(ox + c.x * s, oy + c.y * s, 15, 0, 7); ctx.fill(); }
      P.circle(ox + c.x * s, oy + c.y * s, 11, {w: 1.6}); lab(c.id, ox + c.x * s, oy + c.y * s + 5, {size: 13, align: 'center'});
    }
    lab('push when the warm pulse reaches A', 30, 520, {size: 13, a: .7});
    const fx0 = 420, fx1 = 860, fy = 470, last = rows.at(-1), bx = fx0 + (fx1 - fx0) * ((last ? last.x : .32) - .3) / 2.2;
    lab('the floor', fx0, 372); P.thread([fx0 - 10, fy + 24], [fx1 + 10, fy + 24], {a: .6});
    P.stippleRect(fx0 - 10, fy + 26, fx1 - fx0 + 20, 14, {a: .3, n: 160});
    if (last && last.push) P.smudge(bx - 28 * Math.sign(last.drive || 1), fy, 16, 8, {a: .3});
    P.ball(bx, fy, 23, {});
    if (last && last.beat) for (const k of [-1, 1]) P.seg(bx + k * 34, fy + 30, bx + k * 46, fy + 40, {w: 1.6});
    if (animal.parked) lab('parked', bx, fy - 34, {size: 15, align: 'center'});
    lab(NAMES[st.arm] + (st.arm === 'deaf' ? ': its motion cannot reach its sensor' : ''), fx0, 560, {size: 14, a: .8});
  }

  function loop() { clearTimeout(timer); if (st.playing) { tick(); timer = setTimeout(loop, st.ms); } }
  document.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.arm) { st.arm = b.dataset.arm; fresh(); }
    else if (b.dataset.d) { st.d = +b.dataset.d; fresh(); }
    else if (b.dataset.say) {
      // Five knocks, said twice with a pause of 1.9 s, starting well clear of the last saying.
      const word = K.example(K.words[b.dataset.say]), start = Math.max((animal.brain.t + 1) * 200 + 1500, (floor.at(-1) || 0) + 2500);
      for (const from of [start, start + word.at(-1) + 1900]) for (const k of word) floor.push(from + k);
      say(`"${b.dataset.say}": five knocks, said twice. It answers after a silence of 1.3 s.`);
    }
    else if (b.dataset.n) { lamp.set(+b.dataset.n, animal.brain.t); say(`From now on, a knock every ${b.dataset.n} ticks.`); }
    else if (b.dataset.ms) st.ms = +b.dataset.ms;
    else if (b.id === 'auto') { fresh(); }
    else if (b.id === 'pause') st.playing = !st.playing;
    else if (b.id === 'step') { st.playing = false; tick(); }
    else if (b.id === 'again') { st.seed++; fresh(); }
    else return;
    controls(); loop();
  });
  $('self').addEventListener('change', e => { st.self = +e.target.value; fresh(); loop(); });
  fresh();
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { st.playing = false; controls(); }
  loop();
  window.wholeToy = {st, tick, get rows() { return rows; }, get animal() { return animal; }};
})();
