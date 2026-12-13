/* "Was that me?": the rolling ball, its accelerometer and two tap ears, live.
   The body and sensor are Skin and the planar twin of whole.js. The old ear was schooled on a ball
   that never moves (sphero/tapear.py); the new ears were schooled while rolling (sphero/rollear.py)
   and also receive the motor command. Nothing here is replayed: knocks, pushes and the two body
   sliders change what the sensor reads next. */
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), Ear = TapEar;
  const {Skin} = FrankenWhole, {createTwin} = FrankenParts;
  const STEP = .005, G = 9.81, SPAN = 4, W = cv.width, H = cv.height;
  const median = xs => { const s = xs.slice().sort((a, b) => a - b), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
  let S, playing = !matchMedia('(prefers-reduced-motion: reduce)').matches, seed = 52001, carry = 0, last = null;

  function reset() {
    const skin = new Skin(0, seed++, {self: +$('self').value, rumble: .03, lift: +$('lift').value});
    S = {skin, twin: createTwin({start: [.6, .825]}), dir: 1, pushUntil: -1, nextAuto: 1.2, nextKnock: 2.1,
      rows: [], knocks: [], pushes: [], ears: [], tally: {pushes: 0, knocks: 0}};
    const quiet = advance(1, false);
    const zero = [0, 1, 2].map(j => median(quiet.map(r => r.v[j])));
    const unit = Math.max(1e-4, median(quiet.map(r => Math.hypot(...r.v.map((c, j) => c - zero[j])))));
    Object.assign(S, {zero, unit, prev: null});
    S.ears = [{name: 'Old ear', weights: TapEarWeights.hard, told: false}, {name: 'New ear', weights: RollEarWeights[$('ear').value], told: true}]
      .map(e => ({...e, step: Ear.stream(e.weights, Ear.sphere(16, 716)), above: false, lastPulse: -9, pulses: [], own: 0, heard: 0}));
    feed(quiet);
    // the babble ear first feels two silent pushes of this body
    if ($('ear').value.startsWith('babble')) for (let n = 0; n < 2; n++) { S.pushUntil = S.skin.t + .2; feed(advance(1.6, true)); }
    S.start = S.skin.t; S.nextAuto = S.start + 1.2; S.nextKnock = S.start + 2.1;
    S.rows = []; S.pushes = []; S.tally = {pushes: 0, knocks: 0};
    for (const e of S.ears) { e.pulses = []; e.own = e.heard = 0; }
  }
  // body and sensor for `seconds`; returns sensor rows {t, v, cmd}
  function advance(seconds, quietly) {
    const out = [];
    for (let k = Math.round(seconds / STEP); k > 0; k--) {
      const x = S.twin.observe().position[0];
      if (x > 2.42) S.dir = -1;
      if (x < .38) S.dir = 1;
      const pushing = S.skin.t < S.pushUntil;
      const v0 = S.twin.snapshot().robot.velocity[0];
      S.twin.step({speed: pushing ? .72 : 0, heading: S.dir > 0 ? 0 : Math.PI});
      const v1 = S.twin.snapshot().robot.velocity[0];
      for (const r of S.skin.advance(STEP, S.dir * (v1 - v0) / STEP / G, Math.abs(v1))) out.push({t: r.t, v: r.v, cmd: pushing ? 1 : 0});
    }
    return out;
  }
  function feed(rows) {
    const copy = $('copy').checked;
    for (const r of rows) {
      const v = r.v.map((c, j) => (c - S.zero[j]) / S.unit), dt = S.prev === null ? .02 : r.t - S.prev;
      S.prev = r.t;
      S.rows.push({t: r.t, nose: v[0], up: v[2]});
      for (const e of S.ears) {
        const p = e.step(v, dt, null, e.told && copy ? r.cmd : 0);
        if (p > .5 && !e.above && r.t - e.lastPulse >= .12) {
          e.lastPulse = r.t;
          const knock = S.knocks.some(k => r.t - k >= -.05 && r.t - k <= .2), mine = S.pushes.some(q => r.t - q >= -.05 && r.t - q <= .7);
          e.pulses.push({t: r.t, knock});
          if (knock) e.heard++; else if (mine) e.own++;
        }
        e.above = p > .5;
      }
    }
    const from = S.skin.t - SPAN - .5;
    S.rows = S.rows.filter(r => r.t > from);
  }
  function knock() { S.knocks.push(S.skin.t + .02); S.skin.knock(S.skin.t + .02); S.tally.knocks++; }
  function push() { if (S.skin.t < S.pushUntil + .4) return; S.pushUntil = S.skin.t + .2; S.pushes.push(S.skin.t); S.tally.pushes++; }

  function frame(now) {
    if (last !== null && playing) {
      carry += Math.min(.1, (now - last) / 1000) * +$('speed').value;
      const n = Math.floor(carry / .02);
      carry -= n * .02;
      for (let k = 0; k < n; k++) {
        S.skin.self = +$('self').value; S.skin.lift = +$('lift').value;
        if ($('auto').checked) {
          if (S.skin.t >= S.nextAuto) { push(); S.nextAuto = S.skin.t + 1.6; }
          if (S.skin.t >= S.nextKnock) { knock(); S.nextKnock = S.skin.t + [1.6, 1.6, 2.3, .9][Math.floor(Math.random() * 4)]; }
        }
        feed(advance(.02));
      }
    }
    last = now;
    draw();
    requestAnimationFrame(frame);
  }

  function draw() {
    P.ground(W, H, 4);
    const t1 = S.skin.t, t0 = t1 - SPAN, X = t => 150 + (t - t0) / SPAN * (W - 180);
    const lab = (s, x, y, size = 21) => P.label(s, x, y, {size, bold: true});
    // the ball on its floor
    const bx = 60 + (S.twin.observe().position[0] - .3) / 2.2 * (W - 120), by = 92, pushing = t1 < S.pushUntil + .15;
    if (pushing) P.smudge(bx - S.dir * 34, by + 4, 30, 13, {a: .28});
    P.ball(bx, by, 30, {wash: Pyro.tint('ash', .3)});
    for (const s of [-1, 1]) P.knot(bx + s * 10 + S.dir * 4, by - 3, 4);
    P.seg(30, by + 33, W - 30, by + 33, {w: 3});
    for (let j = 0; j < 42; j++) P.seg(36 + j * 20, by + 38, 30 + j * 20, by + 46, {a: .5});
    // push spans and knock marks over every row
    for (const q of S.pushes) if (q + .2 > t0) {
      const a = Math.max(150, X(q)), b = Math.max(150, X(q + .2));
      P.wash(g => g.rect(a, 160, b - a, H - 190), 'ash', .22);
    }
    for (const k of S.knocks) if (k > t0) { const x = X(k); P.seg(x, 166, x, H - 34, {a: .3}); P.ball(x, 166, 6, {wash: Pyro.tint('ember', .9)}); }
    // sensor traces, squashed like the ear squashes them
    const squash = v => Math.asinh(v / 2) / Math.asinh(120);
    [['Nose', 'nose', 222], ['Up', 'up', 318]].forEach(([name, key, y]) => {
      lab(name, 24, y + 6);
      P.seg(150, y, W - 30, y, {a: .25});
      const pts = S.rows.filter(r => r.t > t0).map(r => [X(r.t), y - 40 * Math.max(-1, Math.min(1, squash(r[key])))]);
      if (pts.length > 1) P.line(pts, {w: 1.6});
    });
    // what each ear said
    S.ears.forEach((e, i) => {
      const y = 420 + i * 78;
      lab(e.name, 24, y + 6);
      P.seg(150, y, W - 30, y, {a: .25});
      for (const p of e.pulses) if (p.t > t0) P.ball(X(p.t), y, 13, {wash: Pyro.tint(p.knock ? 'moss' : 'rust', .85)});
      P.label(`${e.heard} of ${S.tally.knocks} knocks · took ${e.own} of ${S.tally.pushes} own pushes for a knock`, 150, y + 34, {size: 17});
    });
    $('pause').textContent = playing ? 'Pause' : 'Play';
    $('selfText').textContent = (+$('self').value).toFixed(1) + '×';
    $('liftText').textContent = Math.round(100 * +$('lift').value) + '%';
  }

  $('knock').onclick = knock;
  $('push').onclick = push;
  $('both').onclick = () => { push(); knock(); };
  $('pause').onclick = () => { playing = !playing; };
  $('ear').onchange = $('again').onclick = reset;
  reset();
  requestAnimationFrame(frame);
  globalThis.RollEarToy = {state: () => S, knock, push, step: seconds => feed(advance(seconds))};
})();
