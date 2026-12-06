# Builds multi_page.html (feel-then-grab page + four arms from holes + the mouth) from feel_page.html, multi/core4.js and feel.js.
# Run from anywhere: python feel_ref/page_patch_multi.py ; then copy multi_page.html to web/index.html and docs/tentacle/index.html.
import os
H = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(H, '..', 'feel_page.html'), encoding='utf8').read(); core = open(os.path.join(H, '..', 'multi', 'core4.js'), encoding='utf8').read(); feel = open(os.path.join(H, '..', 'feel.js'), encoding='utf8').read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (s.count(a), a[:80]); s = s.replace(a, b); print('ok', a[:60].replace('\n', ' '))
# the touch code with the new helpers
a = s.index('// Feel, then grab (the tentacle thread'); b = s.index('\nconst CELL = ', a); s = s[:a] + feel + s[b:]; print('ok feel.js refreshed')
# the four-arm world replaces the two-arm world's place in the file (the two-arm code stays for reference of the imagination; it is no longer reachable)
a = core.index('var KINDS_H = ['); rep("\nconst CELL = ", "\n" + core[a:] + "\nconst CELL = ")
# ---------- HTML
rep('''  <div class="ladder" id="ladder" aria-label="Feeding ladder">''', '''  <div id="fourUI" hidden>
  <div class="row"><span class="lab">Grip</span><span id="grips"></span></div>
  <div class="row"><span class="lab">Operations</span><span id="opsel"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="gspeed"></span></div>
  <p class="mute" id="fourNote" style="font-size:14px"></p>
  </div>
  <div id="soloUI">
  <div class="ladder" id="ladder" aria-label="Feeding ladder">''')
rep('''  <div class="row"><span class="lab">Arms</span><span id="armsel"></span></div>
  <div class="row" id="wrow" hidden><label class="sl" style="flex:1 1 320px">Floor arm: mirrored share w <input id="wsl" type="range" min="0" max="1" step="0.05" value="0.25"><span id="wval">0.25</span></label></div>
''', '')
rep('''<button id="reset">Reset</button><button id="slow" aria-pressed="false">Slow motion</button></div>
  </div>
  <h2>What I found offline</h2>''', '''<button id="reset">Reset</button><button id="slow" aria-pressed="false">Slow motion</button></div>
  </div>
  </div>
  <h2>What I found offline</h2>''')
a = s.index('    <p><b>Two arms: roof and floor (learned cells).</b>'); b = s.index('\n', a) + 1
s = s[:a] + '''    <p><b>Four arms from holes (learned cells, changed by operations).</b> Four 16-segment arms come out of holes in the back wall, in water, and feed one mouth in the centre. Each arm lies at its own depth, so the arms pass over and under each other and cannot knot; all of them touch the food. Every arm runs the same learned reach cell (196 numbers, one copy per segment). It was trained only to curl one way, hanging in air, on 8 segments. Nothing was retrained for this; three operations were applied. <b>Reflect:</b> for a target on its other side the same numbers are used mirrored (angle, speed and sideways error negated, the two muscles swapped). <b>Re-anchor:</b> the root joint has no limit, and the root muscle's rest angle creeps after the joint, so the arm can face any way round its hole; the cell is told its root angle from that rest. <b>Replay:</b> when an arm touches something, one reading of its skin is played to the touch cells as if it were a whole trained press, and they say which segment and which side (the rust bracket). With "felt hook" on, the bend cell then curls the arm below the touch round the object, while the reach cell above the touch carries it. Who goes for which object (the nearest free pair first), the sucker reflex and the stream are hand-written.</p>
''' + s[b:]; print('ok how-it-works paragraph')
# ---------- script
rep("let game = 'feed', FLD = null, FL = null, feelSpeed = 1;", "let game = 'feed', FLD = null, FL = null, feelSpeed = 1, grip = 'wrap', opRef = true, opAnc = true; const HOLES = [[-0.95, 1.9], [0.95, 1.9], [-0.95, 0.78], [0.95, 0.78]];")
a = s.index("  if (duo) S = makeTwo(mj, R, 8,"); b = s.index('\n', a)
s = s[:a] + "  if (duo) S = makeHoles(mj, R, 16, { armSpec: HOLES.map(h => ({ x: h[0], z: h[1], brain: 'cell' })), water: true, shapes: true, policy: 'claim', mouth: [0, 1.33], cell: { p: Float64Array.from(CELL.p), v: CELL.v }, feel: FL, touch: FL ? grip : 'reflex', ops: { reflect: opRef, anchor: opAnc } });" + s[b:]; print('ok build')
rep("for (let k = 0; k < (duo ? 16 : dims === 3 ? 2 * n : n); k++) S.d.qvel[k] += (rnd() * 2 - 1) * 4; };", "for (let k = 0; k < (duo ? 64 : dims === 3 ? 2 * n : n); k++) S.d.qvel[k] += (rnd() * 2 - 1) * 4; };")
a = s.index("group($('armsel'), "); b = s.index('\n', a) + 1; s = s[:a] + s[b:]; a = s.index("$('wsl').oninput = "); b = s.index('\n', a) + 1; s = s[:a] + s[b:]; print('ok arm selector removed')
rep("      if (train && brain === 'hand' && T.tick(S)) {", "      if (!duo && train && brain === 'hand' && T.tick(S)) {")
rep("    if (duo) drawDuo(); else if (dims === 3) draw3(); else draw(); hud(); trainHud(); spark();", "    if (duo) { drawHoles(); hud(); fourHud(); } else { if (dims === 3) draw3(); else draw(); hud(); trainHud(); spark(); }")
rep("function hud() {", r"""// ----- four arms from holes in the back wall
function holeInk(x, y) {      // a dark opening with a hatched rim
  g.fillStyle = 'rgba(38,22,10,.93)'; g.beginPath(); g.ellipse(x, y, 0.1 * SC, 0.086 * SC, 0, 0, 7); g.fill();
  g.strokeStyle = BURN2 + '.55)'; g.lineWidth = 1; for (let i = 0; i < 30; i++) { const a = i / 30 * 6.283 + hn(i + x) * 0.2, r1 = 0.1 * SC, r2 = r1 + 3 + hn(i * 3 + y) * 8; g.beginPath(); g.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1 * 0.86); g.lineTo(x + Math.cos(a) * r2, y + Math.sin(a) * r2 * 0.86); g.stroke(); }
  g.fillStyle = BURN2 + '.35)'; for (let j = 0; j < 40; j++) { const a = hn(j * 3.7 + x) * 6.283, r = 0.1 * SC + 6 + hn(j * 5.1 + y) * 14; g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.86, 1.2, 1.2); }
}
function drawHoles() {
  g.drawImage(BG, 0, 0);
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  const fz = pz(0.4); wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, fz + Math.sin(i * 2.3) * 1.5]), 1.8, 0.9, 9, false);
  g.fillStyle = BURN2 + '.45)'; for (let j = 0; j < 260; j++) { const x = hn(j * 3) * W, y = fz + 3 + Math.pow(hn(j * 7), 1.6) * (Hh - fz - 3); g.fillRect(x, y, 1.2, 1.2); }
  mouthInk(px(S.MOUTH[0]), pz(S.MOUTH[1]), 1, S.arms.some(A => A.held >= 0), 1.5);
  for (const A of S.arms) holeInk(px(A.piv[0]), pz(A.piv[1]));
  const N = S.n, held = new Set(S.arms.filter(A => A.held >= 0).map(A => A.held));
  const ball = b => { if (b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 4; j++) wline([[px(b.x + dd * (b.r + 0.03 + j * 0.05)), pz(b.z) + (j - 1.5) * 3], [px(b.x + dd * (b.r + 0.06 + j * 0.05)), pz(b.z) + (j - 1.5) * 3]], 1.2, 0.45 - j * 0.08, 70 + j, false); } inkObj(b, px(b.x), pz(b.z), SC, [b.ax[0], -b.ax[1]]); };
  const arm = (A, depth) => { const P = A.P.map(p => [px(p[0]), pz(p[1])]), rad = P.map((_, i) => (0.05 - 0.03 * Math.min(i, N - 1) / (N - 1)) * SC), off = 5 + 4 * depth;
    g.strokeStyle = BURN2 + '.11)'; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = 2 * rad[5]; g.beginPath(); P.forEach((p, i) => { const u = Math.min(1, i / 5), x = p[0] + off * 0.7 * u, y = p[1] + off * u; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();   // its shadow on the wall: it stands off the wall, more the nearer it is to us
    if (A.held >= 0 && S.ball[A.held].on) ball(S.ball[A.held]);
    tube(P, rad, { act: A.act, suck: A.suck });
    if (A.held >= 0 && A.G) { const k = A.G.seg, a = A.P[k], b = A.P[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l * A.G.side, nz = dx / l * A.G.side, o1 = 0.075, o0 = 0.055;   // where it feels the object: the touch cells' segment and side
      g.strokeStyle = 'rgba(164,67,28,.95)'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(px(a[0] + nx * o0), pz(a[1] + nz * o0)); g.lineTo(px(a[0] + nx * o1), pz(a[1] + nz * o1)); g.lineTo(px(b[0] + nx * o1), pz(b[1] + nz * o1)); g.lineTo(px(b[0] + nx * o0), pz(b[1] + nz * o0)); g.stroke(); } };
  arm(S.arms[0], 0); arm(S.arms[1], 1);
  for (let i = 0; i < S.ball.length; i++) if (S.ball[i].on && !held.has(i)) ball(S.ball[i]);
  arm(S.arms[2], 2); arm(S.arms[3], 3);
  waterInk(); lostInk();
  caption(`water · four arms from holes in the back wall, each at its own depth · learned reach cell${opRef || opAnc ? ' with ' + [opRef ? 'reflect' : '', opAnc ? 're-anchor' : ''].filter(Boolean).join(' + ') : ', as trained'} · ${S.touchMode === 'wrap' ? 'sucker reflex + felt hook' : S.touchMode === 'hook' ? 'felt hook only' : 'sucker reflex'}${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''}`);
}
function fourHud() { const T2 = S.touchStat, ok = T2.n - T2.noskin, pc = v => ok ? Math.round(100 * v / ok) + '%' : '–';
  $('fourNote').textContent = `This session: ${S.arms.reduce((a, A) => a + A.catches, 0)} first touches, ${S.slipped || 0} slipped off again, ${S.eaten} eaten.` + (S.touchMode !== 'reflex' ? ` Touch cells at ${ok} touches: side right ${pc(T2.side)}, segment within one ${pc(T2.near)}.` : '') + ' Rust bracket: where an arm feels what it holds.'; }
function hud() {""")
a = s.index("function setGame(k) {"); b = s.index("// ----- four arms from holes in the back wall", a)
s = s[:a] + """function setGame(k) { const was = duo; game = k; duo = k === 'four'; $('feelUI').hidden = k !== 'feel'; $('feedUI').hidden = k === 'feel'; $('soloUI').hidden = k === 'four'; $('fourUI').hidden = k !== 'four'; $('found').textContent = k === 'feel' ? FOUND_FEEL : k === 'four' ? FOUND_FOUR : FOUND_FEED;
  if (was !== duo && mj) { newTuner(); build(); }
  cv.setAttribute('aria-label', k === 'feel' ? 'Pyrography-style drawing of a tentacle hanging from a cave roof: a hand presses an object into it, the tentacle feels it, then bends to hold it' : k === 'four' ? 'Pyrography-style drawing of four tentacles coming out of holes in the back wall, catching objects that drift past and bringing them to a mouth in the centre' : 'Pyrography-style drawing of a tentacle hanging from a cave roof, catching objects that drift past and bringing them to its mouth');
  $('status').textContent = k === 'feel' ? 'A hand presses an object into the arm. The arm feels where, then bends to hold it when the hand lets go. Both steps are learned cells; suckers are off.' : k === 'four' ? 'Four arms come out of holes in the back wall and feed the mouth in the centre. Learned cells, changed by operations, nothing retrained.' : 'A tentacle on a cave roof catches what drifts past and learns live: knocking something out of reach costs points. Settings below.'; }
""" + s[b:]; print('ok setGame')
rep("const games = FL ? [['feel', 'Feel, then grab (learned cells)'], ['feed', 'Feeding (hand-written brain)']] : [['feed', 'Feeding (hand-written brain)']];", "const games = FL ? [['feel', 'Feel, then grab (learned cells)'], ['four', 'Four arms from holes (learned cells)'], ['feed', 'Feeding (hand-written brain)']] : [['four', 'Four arms from holes (learned cells)'], ['feed', 'Feeding (hand-written brain)']];\n  group($('grips'), FL ? [['wrap', 'Sucker reflex + felt hook'], ['reflex', 'Sucker reflex only'], ['hook', 'Felt hook only']] : [['reflex', 'Sucker reflex only']], () => FL ? grip : 'reflex', k => { grip = k; build(); });\n  const opsUI = () => { const el = $('opsel'); el.innerHTML = ''; for (const [k, label, get, set] of [['r', 'Reflect', () => opRef, v => { opRef = v; }], ['a', 'Re-anchoring root (full turn)', () => opAnc, v => { opAnc = v; }]]) { const b = document.createElement('button'); b.textContent = label; b.setAttribute('aria-pressed', String(get())); b.onclick = () => { set(!get()); build(); opsUI(); }; el.appendChild(b); } }; opsUI();\n  group($('gspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => fast ? 8 : slow ? 0.25 : 1, k => { fast = k === 8; slow = k === 0.25; $('fast').setAttribute('aria-pressed', String(fast)); $('slow').setAttribute('aria-pressed', String(slow)); });")
rep("const FOUND_FEEL = ", "const FOUND_FOUR = 'Four arms from holes, 16 segments each, in water; games of 60 s; 3 runs of 6 games for each line. Balls eaten per game: the reach cell as trained 5.7, 6.2, 5.0; with the reflect operation only 5.0, 5.2, 4.7; with the re-anchoring root only 6.0, 7.8, 4.3; with both 7.8, 7.3, 5.7; with both and the felt hook 8.8, 8.0, 3.5; with the felt hook and no suckers 0, 0, 0. The old two-arm mode (roof and floor, 8 segments) ate 7.3, 7.7, 5.2. So the two operations together add about one ball a game, the felt hook adds nothing on top of the suckers and cannot hold anything without them, and four arms eat no more than two did: the arms touch 65 to 80 objects a game and 55 to 66 of them slip off again at once. Reaching alone, one arm, 24 targets all round the hole, three target orders: as trained it took 1.4 to 2.2 s to get within 30 cm and never got there for 4 to 8 targets; with reflect 0.8 to 0.9 s and none missed; with both 0.7 to 0.9 s and none missed. Its final error stays near 20 cm with or without the operations. Touch in the live game (one skin reading replayed to the touch cells, on a curved moving arm, with rods, boxes and big balls they never met): side right in 95 to 97% and segment within one in 96 to 98% of about 390 touches per run. Read live without the replay the same cells know the side only after 0.4 to 0.8 s of contact. Why the hook fails here: in training a hand held the object for a second while the hook closed; in the stream the first touch knocks the object away before the hook is round it.';\nconst FOUND_FEEL = ")

# ---------- the mouth: a round maw with a ring of teeth, breathing, opening for a carried object and biting when it eats (owner, 2026-12-06: "improve the mouth design and add a simple animation")
a0 = s.index("function mouthInk(x, y, sc, on) {"); b0 = s.index("\n}\n", a0) + 3
s = s[:a0] + r"""const MAWS = new Map();
function mouthInk(x, y, sc, on, big = 1.2) {     // on: something is being carried to it; big: drawn size only (the eating circle stays 20 cm)
  const now = performance.now() / 1000, key = Math.round(x / 4) + ':' + Math.round(y / 4); let M = MAWS.get(key); if (!M) { M = { open: 0.3, bite: -9, eaten: S ? S.eaten : 0, t: now }; MAWS.set(key, M); if (MAWS.size > 12) MAWS.delete(MAWS.keys().next().value); }
  const dt = Math.min(0.1, Math.max(0, now - M.t)); M.t = now; if (S) { if (S.eaten > M.eaten) M.bite = now; M.eaten = S.eaten; }
  M.open += ((on ? 0.9 : 0.3) - M.open) * Math.min(1, dt * 5);                          // it opens wide while food is on its way
  const bt = now - M.bite; let op = M.open, sq = 1;                                     // the bite: snap shut in 0.1 s, spring open again with a wobble
  if (bt < 0.7) { if (bt < 0.1) { op = M.open * (1 - bt / 0.1); sq = 1 - 0.1 * bt / 0.1; } else { const u = bt - 0.1; op = M.open * Math.min(1, u / 0.25) * (1 + 0.3 * Math.sin(u * 16) * Math.exp(-u * 7)); sq = 0.9 + 0.1 * Math.min(1, u / 0.2); } }
  const R = 31 * sc * big * (1 + 0.035 * Math.sin(now * 1.7)) * sq, rin = R * 0.8, rth = R * (0.2 + 0.5 * op), rtip = Math.max(R * 0.05, rth - R * 0.24), seed = 600;
  const lipR = a => R * (1 + 0.05 * Math.sin(3 * a + 1) + 0.03 * Math.sin(7 * a + 2.3));
  // folds in the wall round it
  g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let i = 0; i < 36; i++) { const a = i / 36 * 6.283 + hn(i * 5 + 1) * 0.15, r1 = lipR(a) + 2, r2 = r1 + 4 + hn(i * 3 + 2) * 9 * sc; g.beginPath(); g.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.lineTo(x + Math.cos(a + 0.06) * r2, y + Math.sin(a + 0.06) * r2); g.stroke(); }
  // the lip
  const lip = []; for (let i = 0; i <= 44; i++) { const a = i / 44 * 6.283; lip.push([x + Math.cos(a) * lipR(a), y + Math.sin(a) * lipR(a)]); }
  g.fillStyle = '#e4c99c'; g.beginPath(); lip.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
  g.fillStyle = BURN2 + '.6)'; for (let j = 0; j < 70; j++) { const a = 0.2 + hn(j * 3.1 + seed) * 2.4, r = rin + (R - rin) * Math.pow(hn(j * 7.7 + seed), 0.7); g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r, 1.2, 1.2); }   // stipple on the lower right of the lip
  wline(lip, 1.8, 0.92, seed + 1, false);
  // gum and throat
  g.fillStyle = 'rgba(150,92,54,.6)'; g.beginPath(); g.arc(x, y, rin, 0, 7); g.fill();
  g.fillStyle = 'rgba(36,20,9,.95)'; g.beginPath(); g.arc(x, y, rth, 0, 7); g.fill();
  g.strokeStyle = 'rgba(120,70,40,.5)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, rth * 0.55, 0.4, 3.6); g.stroke();
  g.strokeStyle = BURN2 + '.8)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, rin, 0, 7); g.stroke();
  // a ring of teeth: long and short in turn, swaying a little; their tips meet when it bites
  const NT2 = 12; for (let i = 0; i < NT2; i++) { const a = i / NT2 * 6.283 + 0.05 * Math.sin(now * 0.9 + i * 1.3), hw = 0.17, long = i % 2 === 0, rt = long ? rtip : rin - (rin - rtip) * 0.62;
    g.fillStyle = '#f5e8c8'; g.strokeStyle = BURN2 + '.85)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x + Math.cos(a - hw) * rin, y + Math.sin(a - hw) * rin); g.quadraticCurveTo(x + Math.cos(a - hw * 0.25) * (rin + rt) / 2, y + Math.sin(a - hw * 0.25) * (rin + rt) / 2, x + Math.cos(a) * rt, y + Math.sin(a) * rt); g.quadraticCurveTo(x + Math.cos(a + hw * 0.25) * (rin + rt) / 2, y + Math.sin(a + hw * 0.25) * (rin + rt) / 2, x + Math.cos(a + hw) * rin, y + Math.sin(a + hw) * rin); g.closePath(); g.fill(); g.stroke(); }
  // crumbs fly out after a bite
  if (bt < 0.7) { g.fillStyle = BURN2 + (0.8 * (1 - bt / 0.7)).toFixed(2) + ')'; for (let j = 0; j < 7; j++) { const a = hn(j * 9.1 + Math.floor(M.bite * 10)) * 6.283, r = R * (0.5 + 2.2 * bt) * (0.7 + 0.6 * hn(j * 4.3)); g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r + 30 * bt * bt, 2.1 * sc, 0, 7); g.fill(); } }
  g.strokeStyle = BURN2 + (on ? '.6)' : '.22)'); g.setLineDash([2, 5]); g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, 0.2 * (sc * SC), 0, 7); g.stroke(); g.setLineDash([]);
}
""" + s[b0:]; print('ok mouth')
open(os.path.join(H, '..', 'multi_page.html'), 'w', encoding='utf8', newline='\n').write(s)

