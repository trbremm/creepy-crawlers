src = open('/home/claude/tent/feed.html').read(); feel = open('/home/claude/tent/feel.js').read(); s = src
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (s.count(a), a[:80]); s = s.replace(a, b); print('ok', a[:60].replace('\n', ' '))

# ---------- HTML
rep('''  <div class="dash">
  <div class="hud">''', '''  <div class="dash">
  <div class="row" style="margin-top:0"><span class="lab">Game</span><span id="games"></span></div>
  <div id="feelUI" hidden>
  <div class="hud">
    <div class="card"><span class="ct">Held</span><b id="fHeld">0</b><span id="fHeldS">of 0 objects</span></div>
    <div class="card"><span class="ct">It feels</span><b id="fGuess" style="font-size:15px">–</b><span id="fGuessS">the touch cells' guess</span></div>
    <div class="card"><span class="ct">It was</span><b id="fTruth" style="font-size:15px">–</b><span id="fTruthS">what the hand pressed in</span></div>
    <div class="card"><span class="ct">Now</span><b id="fPhase" style="font-size:15px">–</b><span id="fPhaseS"></span></div>
  </div>
  <div class="ladder" aria-label="Feel, then grab">
    <div class="rung" id="q0"><b>1 · Feel</b><span class="who">1.8 s, the arm is still · learned touch cells</span></div>
    <div class="rung" id="q1"><b>2 · Bend</b><span class="who">1 s, the hand still holds it · learned bend cell</span></div>
    <div class="rung" id="q2"><b>3 · Let go</b><span class="who">2 s, suckers off</span></div>
    <div class="rung" id="q3"><b>4 · Held?</b><span class="who">still touching, less than 10 cm down</span></div>
  </div>
  <div class="row"><span class="lab">Touch</span><span id="fsense"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="fspeed"></span></div>
  <p class="mute" id="fNote" style="font-size:14px"></p>
  </div>
  <div id="feedUI">
  <div class="hud">''')
rep('''  <div class="row"><button id="selfc" aria-pressed="true">Solid arm (no passing through itself)</button><button id="shake">Shake</button><button id="reset">Reset</button><button id="slow" aria-pressed="false">Slow motion</button></div>
  <h2>What I found offline</h2>''', '''  <div class="row"><button id="selfc" aria-pressed="true">Solid arm (no passing through itself)</button><button id="shake">Shake</button><button id="reset">Reset</button><button id="slow" aria-pressed="false">Slow motion</button></div>
  </div>
  <h2>What I found offline</h2>''')
rep('''    <summary>How it works</summary>
''', '''    <summary>How it works</summary>
    <p><b>Feel, then grab (everything the arm does is learned).</b> A hand presses an object into the hanging arm: round, square or long, 3 to 15 cm, on either side, somewhere between 0.2 and 1.2 m down. The arm has 16 segments. Each segment has 16 pressure points in a 1 cm skin (the rust dots). <b>Touch cells:</b> every segment runs the same small learned cell. It reads its own pressure points and what its two neighbours say, 90 times during the press, and the cells together answer which segment is touched, on which side, what shape and how big; they also draw what they imagine (the faint rust patch). <b>Bend cell:</b> a second learned cell, 408 numbers, also one copy per segment, gets only two things from that guess (how far below the touch this joint is, and the side) plus its own joint senses and its neighbours' messages, and sets its two muscles. It learned by copying a simple hand-written rule on arms of 8, 12 and 16 segments: joints within 40 cm below the touch curl towards the touched side, and every joint carries its own load. The two cells were never trained together. Suckers are off, so the object stays only if the hook under it holds. The hand, the skin model and the test "held" are hand-written; the touch cells' shape and size guesses are shown but not used.</p>
''')

# ---------- script: the feel world, state and drawing
rep("const CELL = ", feel + "\nconst CELL = ")
rep("let mj, R, S = null, T = null, n = 16,", "let game = 'feed', FLD = null, FL = null, feelSpeed = 1; const FG = { sense: true, stat: { on: [0, 0, [0, 0, 0], [0, 0, 0]], off: [0, 0, [0, 0, 0], [0, 0, 0]] } };\nlet mj, R, S = null, T = null, n = 16,")
rep("function hud() {", r"""// ----- feel, then grab: the game's steps (one call = 0.02 s) and its drawing
function feelNew() { const F = FG; if (F.W) { F.W.free(); F.W = null; } F.p = FL.sample(rnd); F.pr = FL.press(F.p, rnd); F.B = FL.touchNew(); F.i = 0; F.phase = 'press'; F.G = null; F.read = null; F.skin = null; F.verdict = null; F.show = 0; }
function feelTick() { const F = FG; if (!F.p) feelNew();
  if (F.phase === 'press') { F.skin = F.pr.skin(F.i); FL.touchStep(F.B, F.skin); F.i++; if (F.i % 3 === 0 || F.i >= FL.NT) F.read = FL.touchRead(F.B, true);
    if (F.i >= FL.NT) { F.G = F.sense ? { seg: F.read.seg, side: F.read.side } : null; F.W = FL.world(F.p); F.phase = 'grab'; } }
  else if (F.phase === 'grab') { if (F.W.tick(F.G)) { const v = F.verdict = F.W.verdict(), st = F.stat[F.sense ? 'on' : 'off']; st[0]++; st[1] += v.held ? 1 : 0; st[2][F.p.shape]++; st[3][F.p.shape] += v.held ? 1 : 0; F.phase = 'show'; F.show = 70; } }
  else { F.W.tick(F.G); if (--F.show <= 0) feelNew(); }
}
function feelObj(p, cx, cz, bx, bz, alpha = 1, M = null, sc = SC) {      // the pressed object at world (cx, cz); bx, bz = its own x and z axes in the side view; M: another world-to-picture mapping (the inset)
  const seed = 400 + p.shape * 37 + (p.size * 1000 | 0), X = (u, w) => { const x = cx + u * bx[0] + w * bz[0], z = cz + u * bx[1] + w * bz[1]; return M ? M(x, z) : [px(x), pz(z)]; }; let pts = [];
  if (p.shape === 0) { for (let i = 0; i <= 28; i++) { const a = i / 28 * 6.2832; pts.push(X(p.size * Math.cos(a), p.size * Math.sin(a))); } }
  else if (p.shape === 1) { const c = Math.cos(p.rot), s2 = Math.sin(p.rot), ex = [c, -s2], ez = [s2, c], Q = (a, b) => X(p.size * (a * ex[0] + b * ez[0]), p.size * (a * ex[1] + b * ez[1])); pts = [Q(1, 1), Q(-1, 1), Q(-1, -1), Q(1, -1), Q(1, 1)]; }
  else { const ux = p.size * Math.cos(p.rot), uz = -p.size * Math.sin(p.rot), L2 = Math.hypot(ux, uz) || 1, nx = -uz / L2 * 0.5 * p.size, nz = ux / L2 * 0.5 * p.size, a0 = Math.atan2(nz, nx);
    for (let i = 0; i <= 12; i++) { const a = a0 + i / 12 * Math.PI; pts.push(X(-ux + 0.5 * p.size * Math.cos(a), -uz + 0.5 * p.size * Math.sin(a))); } for (let i = 0; i <= 12; i++) { const a = a0 + Math.PI + i / 12 * Math.PI; pts.push(X(ux + 0.5 * p.size * Math.cos(a), uz + 0.5 * p.size * Math.sin(a))); } pts.push(pts[0]); }
  g.fillStyle = `rgba(244,228,196,${0.9 * alpha})`; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
  g.save(); g.clip(); const c0 = X(0, 0), rr = (p.shape === 2 ? 1.5 : 1.42) * p.size * sc; dots(c0[0], c0[1], rr, Math.round(30 + rr * 2.2), seed, 0.7 * alpha); g.restore();
  wline(pts, 1.6, 0.9 * alpha, seed, false); const m0 = X(0, 0), m1 = X(0.6 * p.size * (p.shape === 2 ? 0.5 : 1), 0); if (p.shape === 0) wline([m0, m1], 1.1, 0.5 * alpha, seed + 3, false);
}
function drawFeel() {
  const F = FG, N = FL.N, SL = FL.SL, BZ = FL.BASEZ, p = F.p; g.drawImage(BG, 0, 0);
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  if (!p) return;
  const grab = F.phase !== 'press', Pw = grab ? F.W.points() : Array.from({ length: N + 1 }, (_, k) => [0, BZ - k * SL]), P = Pw.map(q => [px(q[0]), pz(q[1])]), rad = P.map((_, i) => (0.05 - 0.032 * Math.min(i, N - 1) / (N - 1)) * SC);
  const zc = F.pr.zc, o = grab ? F.W.obj() : { x: F.pr.xAt(Math.max(0, F.i - 1)), z: BZ - zc, ax: [1, 0], az: [0, 1] }, handOn = !grab || F.W.t < Math.round(FL.TA / FL.DTT);
  // what the touch cells imagine: a faint rust patch, 36 cm square, centred where they think the touch is
  const rd = F.read;
  // the hand: a stick with a fork, from the outside; gone after it lets go
  if (handOn) { const ext = (p.shape === 2 ? 1.5 : p.shape === 1 ? 1.42 : 1) * p.size, hx0 = o.x + p.side * (ext + 0.02), hx1 = o.x + p.side * (ext + 0.42), y = pz(o.z);
    wline([[px(hx1), y], [px(hx0 + p.side * 0.05), y]], 2.4, 0.75, 311, false); wline([[px(hx0), y - 9], [px(hx0 + p.side * 0.05), y], [px(hx0), y + 9]], 2, 0.75, 312, false); }
  feelObj(p, o.x, o.z, o.ax, o.az);
  // what the touch cells imagine, laid over the object: a rust patch, 36 cm square, centred where they think the touch is
  if (rd && rd.img && F.i > 12 && !grab) { const tx = 0, tz = BZ - (rd.seg + rd.along) * SL, cw = 0.36 / 24; g.fillStyle = 'rgba(164,67,28,.3)';
    for (let i = 0; i < 24; i++) for (let j = 0; j < 24; j++) if (rd.img[i * 24 + j] > 0) { const x = tx + rd.side * ((i + 0.5) * cw - 0.18), z = tz - ((j + 0.5) * cw - 0.18); g.fillRect(px(x) - cw * SC / 2, pz(z) - cw * SC / 2, cw * SC + 0.4, cw * SC + 0.4); } }
  tube(P, rad, { act: grab ? Array.from({ length: N }, (_, k) => [F.W.d.ctrl[k], F.W.d.ctrl[N + k]]) : null, suck: new Array(N).fill(0) });
  g.fillStyle = BURN; g.beginPath(); g.arc(P[0][0], P[0][1], 6, 0, 7); g.fill();
  // the skin: one rust dot per pressure point that is squeezed
  if (!grab && F.skin) { g.fillStyle = 'rgba(164,67,28,.9)'; for (let q = 0; q < F.skin.length; q++) if (F.skin[q] > 0.02) { g.beginPath(); g.arc(px(FL.SKX[q]), pz(BZ - FL.SKZ[q]), 1.2 + 1.3 * Math.min(3, F.skin[q]), 0, 7); g.fill(); } }
  // the guess: a rust bracket beside the segment the touch cells point at, on the side they think
  if (rd && F.i > 12 && (F.sense || !grab)) { const k = rd.seg, a = Pw[k], b = Pw[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, sgn = rd.side, off = FL.radii[k] + 0.035;
    const A = [px(a[0] + sgn * nx * off), pz(a[1] + sgn * nz * off)], B2 = [px(b[0] + sgn * nx * off), pz(b[1] + sgn * nz * off)], A0 = [px(a[0] + sgn * nx * (off - 0.02)), pz(a[1] + sgn * nz * (off - 0.02))], B0 = [px(b[0] + sgn * nx * (off - 0.02)), pz(b[1] + sgn * nz * (off - 0.02))];
    g.strokeStyle = 'rgba(164,67,28,.95)'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(A0[0], A0[1]); g.lineTo(A[0], A[1]); g.lineTo(B2[0], B2[1]); g.lineTo(B0[0], B0[1]); g.stroke(); }
  // the inset: the 36 cm square centred on the arm at the height the touch cells point at, three times larger: what they imagine (rust) over what is there
  if (rd && rd.img && F.i > 12) { const S2 = 250, ix = p.side > 0 ? 70 : W - 70 - S2, iy = 96, tx = 0, tz = BZ - (rd.seg + rd.along) * SL, k2 = S2 / 0.36;
    const M = (x, z) => [ix + (rd.side * (x - tx) + 0.18) * k2 * (p.side > 0 ? 1 : -1) + (p.side > 0 ? 0 : S2), iy + (tz - z + 0.18) * k2];   // drawn the way it lies in the big picture (not mirrored)
    g.save(); g.beginPath(); g.rect(ix, iy, S2, S2); g.fillStyle = 'rgba(244,232,205,.8)'; g.fill(); g.clip();
    const pr0 = F.pr, ox = grab ? pr0.xAt(FL.NT - 1) : o.x; feelObj(p, ox, BZ - zc, [1, 0], [0, 1], 0.75, M, k2);
    { const r0 = FL.radii[rd.seg], a0 = M(-r0, 0)[0], a1 = M(r0, 0)[0]; g.fillStyle = 'rgba(232,206,170,.95)'; g.fillRect(Math.min(a0, a1), iy, Math.abs(a1 - a0), S2); wline([[a0, iy], [a0, iy + S2]], 1.6, 0.9, 77, false); wline([[a1, iy], [a1, iy + S2]], 1.6, 0.9, 78, false); }   // the arm, seen close
    const cw = 0.36 / 24; for (let i = 0; i < 24; i++) for (let j = 0; j < 24; j++) { const v = rd.img[i * 24 + j]; if (v <= -1.5) continue; const a = 0.5 / (1 + Math.exp(-v)), q = M(tx + rd.side * ((i + 0.5) * cw - 0.18), tz - ((j + 0.5) * cw - 0.18)); g.fillStyle = `rgba(164,67,28,${a.toFixed(3)})`; g.fillRect(q[0] - cw * k2 / 2, q[1] - cw * k2 / 2, cw * k2 + 0.5, cw * k2 + 0.5); }
    g.restore(); g.strokeStyle = BURN2 + '.6)'; g.lineWidth = 1.2; g.strokeRect(ix, iy, S2, S2); g.fillStyle = BURN2 + '.85)'; g.font = 'italic 14px Georgia,serif'; g.fillText('what it imagines (rust) over what is there', ix, iy - 8); g.fillText('36 cm', ix + S2 - 44, iy + S2 + 16); }
  if (F.phase === 'show') { const v = F.verdict; g.fillStyle = v.held ? BURN2 + '.9)' : 'rgba(164,67,28,.95)'; g.font = 'italic 600 30px Georgia,serif'; g.textAlign = 'center'; g.fillText(v.held ? 'held' : v.launched ? 'flung away' : 'dropped', W / 2, pz(0.55)); g.textAlign = 'left'; }
  caption(`feel, then grab · 16 segments · learned touch cells + learned bend cell${F.sense ? '' : ' · touch sense off: the bend cell is told nothing'}${feelSpeed === 8 ? ' · fast ×8' : feelSpeed < 1 ? ' · slow motion' : ''}`);
}
const SHN = ['round', 'square', 'long'];
function feelHud() {
  const F = FG, p = F.p, st = F.stat[F.sense ? 'on' : 'off']; if (!p) return;
  $('fHeld').textContent = st[0] ? `${st[1]} (${Math.round(100 * st[1] / st[0])}%)` : '0'; $('fHeldS').textContent = `of ${st[0]} object${st[0] === 1 ? '' : 's'}${F.sense ? '' : ', touch sense off'}`;
  const rd = F.read; $('fGuess').textContent = rd && F.i > 12 ? `segment ${rd.seg + 1}, ${rd.side > 0 ? 'right' : 'left'}` : '–'; $('fGuessS').textContent = rd && F.i > 12 ? `${SHN[rd.shape]}, about ${(200 * rd.size).toFixed(0)} cm across (shape and size are not used)` : "the touch cells' guess";
  $('fTruth').textContent = `segment ${p.seg + 1}, ${p.side > 0 ? 'right' : 'left'}`; $('fTruthS').textContent = `${SHN[p.shape]}, ${(200 * p.size).toFixed(0)} cm across`;
  const na = Math.round(FL.TA / FL.DTT), ph = F.phase === 'press' ? 0 : F.phase === 'show' ? 3 : F.W.t < na ? 1 : 2; $('fPhase').textContent = ['Feeling', 'Bending', 'Let go', F.verdict && F.verdict.held ? 'Held' : 'Dropped'][ph];
  $('fPhaseS').textContent = ph === 0 ? `${(F.i * 0.02).toFixed(1)} of 1.8 s` : ph === 3 ? `ended ${(100 * Math.max(0, F.verdict.drop)).toFixed(0)} cm below where it was let go` : ph === 1 ? 'the hand still holds it' : `${F.W.nseg} segment${F.W.nseg === 1 ? '' : 's'} touching`;
  for (let i = 0; i < 4; i++) $('q' + i).classList.toggle('on', i === ph);
  const on = F.stat.on, off = F.stat.off, pc = (a, b) => b ? `${Math.round(100 * a / b)}%` : '–';
  $('fNote').textContent = `This session: with touch ${on[1]} of ${on[0]} held (round ${pc(on[3][0], on[2][0])}, square ${pc(on[3][1], on[2][1])}, long ${pc(on[3][2], on[2][2])})` + (off[0] ? `; touch sense off ${off[1]} of ${off[0]}.` : '.') + ' Rust dots: pressure points being squeezed. Rust bracket: the segment and side the touch cells point at. Rust patch and the inset: what they imagine is there.';
}
function setGame(k) { game = k; $('feelUI').hidden = k !== 'feel'; $('feedUI').hidden = k === 'feel'; $('found').textContent = k === 'feel' ? FOUND_FEEL : FOUND_FEED;
  cv.setAttribute('aria-label', k === 'feel' ? 'Pyrography-style drawing of a tentacle hanging from a cave roof: a hand presses an object into it, the tentacle feels it, then bends to hold it' : 'Pyrography-style drawing of a tentacle hanging from a cave roof, catching objects that drift past and bringing them to its mouth');
  $('status').textContent = k === 'feel' ? 'A hand presses an object into the arm. The arm feels where, then bends to hold it when the hand lets go. Both steps are learned cells; suckers are off.' : 'A tentacle on a cave roof catches what drifts past and learns live: knocking something out of reach costs points. Settings below.'; }
function hud() {""")
rep("""function loop(ts) {
  const dt = Math.min(0.1, (ts - (last || ts)) / 1000); last = ts;
  if (S) {""", """function loop(ts) {
  const dt = Math.min(0.1, (ts - (last || ts)) / 1000); last = ts;
  if (game === 'feel' && FL) {
    acc += dt * feelSpeed; let k = 0; const cap = feelSpeed === 8 ? 40 : 6; while (acc >= 0.02 && k < cap) { feelTick(); acc -= 0.02; k++; } if (k === cap) acc = 0;
    drawFeel(); feelHud();
  } else if (S) {""")
# found text
a = s.index("$('found').textContent = '"); b = s.index("';\n", a) + 3
old = s[a:b]; assert old.startswith("$('found').textContent = '") and old.count('\n') == 1
s = s[:a] + "const FOUND_FEED = " + old[len("$('found').textContent = "):] + """const FOUND_FEEL = 'Feel, then grab, 16 segments, suckers off, on 300 test touches that were not used in training. Run with the code of this page, the arm held 81% with its own touch guess, 88% when told the true touch, and 0 of 100 with the touch sense off (the same cells in Python: 81%, 88%, 0%; same verdict on 297 of the 300). By shape with its own guess: round 84%, square 88%, long 70%. The touch cells got the side right every time and the exact segment in 80% (a miss is almost always the next 10 cm segment). Three bend cells were trained; this is the best one. The other two hold 71% and 66% with their guesses. The hand-written rule the cell copied holds 77% when it is given a touch guess, so this cell is a little above its teacher and the other two are below it. Feeding game: ' + FOUND_FEED;
"""+ s[b:]
print('ok found text')
rep("""  const [{ default: loadMujoco }, data] = await Promise.all([import('./mujoco.js'), fetch('tent.json').then(r => r.json())]);
  R = data; mj = await loadMujoco();
  $('status').textContent = 'A tentacle on a cave roof catches what drifts past and learns live: knocking something out of reach costs points. Settings below.';
  build(); requestAnimationFrame(loop);""", """  const [{ default: loadMujoco }, data, fdata] = await Promise.all([import('./mujoco.js'), fetch('tent.json').then(r => r.json()), fetch('feel.json').then(r => r.json()).catch(() => null)]);
  R = data; FLD = fdata; mj = await loadMujoco(); if (FLD) FL = makeFeel(mj, FLD);
  const games = FL ? [['feel', 'Feel, then grab (learned cells)'], ['feed', 'Feeding (hand-written brain)']] : [['feed', 'Feeding (hand-written brain)']];
  group($('games'), games, () => game, k => { setGame(k); acc = 0; });
  group($('fsense'), [[true, 'Touch sense on'], [false, 'Off (the bend cell is told nothing)']], () => FG.sense, k => { FG.sense = k; });
  group($('fspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => feelSpeed, k => { feelSpeed = k; });
  build(); setGame(FL ? 'feel' : 'feed'); group($('games'), games, () => game, k => { setGame(k); acc = 0; }); requestAnimationFrame(loop);""")
open('/home/claude/tent/feel_page.html', 'w').write(s); open('/home/claude/tent/webfeel/index.html', 'w').write(s) if False else None

# curves
src2 = open('/home/claude/tent/feel_page.html').read()
a = src2.index("function tube(P, rad, opt = {}) {"); b = src2.index("function mouthInk(", a)
tube = r"""function tube(P, rad, opt = {}) {   // the tentacle: an outlined tube drawn as a smooth curve through its joints (owner, 2026-12-06: "render with curves instead of lines"), knots at the joints, stippled shadow side, hatching where a muscle pulls
  const N = P.length, SUB = 6, pt = i => i < 0 ? [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]] : i >= N ? [2 * P[N - 1][0] - P[N - 2][0], 2 * P[N - 1][1] - P[N - 2][1]] : P[i];
  const at = (k, u) => {      // the point a share u along segment k of the curve: [x, y, normal x, normal y, radius, tangent x, tangent y]
    const p0 = pt(k - 1), p1 = pt(k), p2 = pt(k + 1), p3 = pt(k + 2), o = [0, 0, 0, 0, 0, 0, 0];
    for (let c = 0; c < 2; c++) { const A = -p0[c] + p2[c], B = 2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c], C = -p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]; o[c] = 0.5 * (2 * p1[c] + A * u + B * u * u + C * u * u * u); o[5 + c] = 0.5 * (A + 2 * B * u + 3 * C * u * u); }
    const l = Math.hypot(o[5], o[6]) || 1; o[2] = -o[6] / l; o[3] = o[5] / l; o[4] = rad[k] + (rad[Math.min(N - 1, k + 1)] - rad[k]) * u; return o; };
  const Lft = [], Rgt = [];
  for (let k = 0; k < N - 1; k++) for (let j = 0; j < SUB + (k === N - 2 ? 1 : 0); j++) { const q = at(k, j / SUB); Lft.push([q[0] + q[2] * q[4], q[1] + q[3] * q[4]]); Rgt.push([q[0] - q[2] * q[4], q[1] - q[3] * q[4]]); }
  g.fillStyle = opt.fill || 'rgba(232,206,170,.95)'; g.beginPath(); Lft.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = Rgt.length - 1; i >= 0; i--) g.lineTo(Rgt[i][0], Rgt[i][1]); g.closePath(); g.fill();
  // stipple: the side facing away from the light (upper left) gets the dots
  for (let k = 0; k < N - 1; k++) { const mid = at(k, 0.5), shadeSide = (mid[2] * -0.6 + mid[3] * -0.8) > 0 ? -1 : 1;
    g.fillStyle = BURN2 + '.7)';
    for (let j = 0; j < 48; j++) { const u = hn(k * 97 + j), v = Math.pow(hn(k * 53 + j * 3), 0.6); if (hn(k * 11 + j * 7) > v) continue; const s = shadeSide * v * 0.95, q = at(k, u);
      g.fillRect(q[0] + q[2] * q[4] * s, q[1] + q[3] * q[4] * s, 1.25, 1.25); }
    { const cnt = 4; g.strokeStyle = BURN2 + '.35)'; g.lineWidth = 0.9;   // a light hatch along the shadow side, always
      for (let j = 0; j < cnt; j++) { const q = at(k, (j + 0.25) / cnt), ex = q[0] + q[2] * q[4] * shadeSide, ey = q[1] + q[3] * q[4] * shadeSide;
        g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - q[2] * q[4] * shadeSide * 0.4 + q[5] * 0.08, ey - q[3] * q[4] * shadeSide * 0.4 + q[6] * 0.08); g.stroke(); } }
    if (opt.act && opt.act[k]) {   // hatching: short burnt strokes from the edge of the pulling side, more when it pulls harder
      for (const [side, val] of [[1, opt.act[k][0]], [-1, opt.act[k][1]]]) { const cnt = Math.round(val * 6); g.strokeStyle = BURN2 + (0.35 + 0.5 * val) + ')'; g.lineWidth = 1;
        for (let j = 0; j < cnt; j++) { const q = at(k, (j + 0.5) / cnt), ex = q[0] + q[2] * q[4] * side, ey = q[1] + q[3] * q[4] * side;
          g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - q[2] * q[4] * side * 0.55 + q[5] * 0.04, ey - q[3] * q[4] * side * 0.55 + q[6] * 0.04); g.stroke(); } } }
  }
  wline(Lft, 1.6, 0.92, 11); wline(Rgt, 1.6, 0.92, 23);
  for (let i = 1; i < N - 1; i++) { const q = at(i, 0), a = [q[0] + q[2] * q[4], q[1] + q[3] * q[4]], b2 = [q[0] - q[2] * q[4], q[1] - q[3] * q[4]]; wline([a, [q[0] + q[5] * 0.03, q[1] + q[6] * 0.03], b2], 1, 0.45, 40 + i, false); g.fillStyle = BURN2 + '.9)'; g.beginPath(); g.arc(a[0], a[1], 1.6, 0, 7); g.arc(b2[0], b2[1], 1.6, 0, 7); g.fill(); }
  g.strokeStyle = BURN2 + '.92)'; g.lineWidth = 1.6; g.beginPath(); g.arc(P[N - 1][0], P[N - 1][1], rad[N - 1], 0, 7); g.stroke();
  if (opt.suck) for (let k = 0; k < N - 1; k++) { if (k < (N - 1) >> 1) continue; const q = at(k, 0.5), m = [q[0] - q[2] * q[4] * 0.55, q[1] - q[3] * q[4] * 0.55];
    g.strokeStyle = BURN2 + '.8)'; g.lineWidth = 1; g.beginPath(); g.arc(m[0], m[1], Math.max(1.6, q[4] * 0.28), 0, 7); g.stroke(); if (opt.suck[k]) { g.fillStyle = BURN2 + '.85)'; g.fill(); } }
}
"""
src2 = src2[:a] + tube + src2[b:]
open('/home/claude/tent/feel_page.html', 'w').write(src2); print('ok curves')
