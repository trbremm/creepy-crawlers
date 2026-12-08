# multi_page.html (feel-then-grab + four arms) -> touch_page.html: adds the game "Touch school" (walk/tentcontact.py in the browser).
import os, re, sys
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + os.sep      # walk/tentacle_toy/
s = open(T + 'multi_page.html', encoding='utf8').read(); core = open(T + 'contact/contact.js', encoding='utf8').read()
core = core[:core.index("if (typeof module !== 'undefined')")]
def rep(old, new, count=1):
    global s
    assert s.count(old) >= 1, old[:90]
    s = s.replace(old, new, count)

# ---- controls
ui = '''  <div id="touchUI" hidden>
  <div class="hud">
    <div class="card"><span class="ct">In touch</span><b id="tIn">–</b><span id="tInS">of the time since the object arrived</span></div>
    <div class="card"><span class="ct">Skin on it</span><b id="tSeg">0</b><span id="tSegS">segments touching now</span></div>
    <div class="card"><span class="ct">Touches itself</span><b id="tSelf">–</b><span id="tSelfS">of the time, this session</span></div>
    <div class="card"><span class="ct">Now</span><b id="tNow" style="font-size:15px">–</b><span id="tNowS"></span></div>
  </div>
  <div class="row"><span class="lab">Lesson</span><span id="tless"></span></div>
  <div class="row"><span class="lab">Operation</span><span id="tops"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="tspeed"></span></div>
  <p class="mute" id="tNote" style="font-size:14px"></p>
  </div>
'''
rep('  <div id="feedUI">', ui + '  <div id="feedUI">')

# ---- the game
game = r'''
// ----- touch school (owner, 2026-12-06/07): no eye, no clock, no teacher; one shared cell per segment feels its joint, the pressure on its two sides and its neighbours
''' + core + r'''
let CT = null, touchSpeed = 1;
const TG = { W: null, C: null, p: null, t: 0, wait: 0, lesson: 'wrap', mirror: false, suckOn: false, tin: [0, 0], sess: { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }, rs: 12345 };
const TLES = { push: { halo: 0, tugx: 0, aim: false, T: 4, name: 'Push' }, wrap: { halo: 0.10, tugx: 0, aim: false, T: 4.5, name: 'Wrap' }, grab: { halo: 0.10, tugx: 8, aim: false, T: 6, name: 'Grab' }, deliver: { halo: 0.10, tugx: 0, aim: true, T: 6, name: 'Deliver' } };
function touchRnd() { TG.rs = (TG.rs * 1664525 + 1013904223) >>> 0; return TG.rs / 4294967296; }
function touchNew() {
  const G = TG, L = TLES[G.lesson], u = (a, b) => a + (b - a) * touchRnd(); if (G.W) { G.W.free(); G.W = null; }
  G.p = { shape: Math.floor(touchRnd() * 3) % 3, size: u(0.03, 0.12), rot: u(0, Math.PI), side: touchRnd() < 0.5 ? 1 : -1, d0: u(0.25, 0.4), v: u(0.3, 0.5), u: u(0.3, 0.95), vz: u(-0.1, 0.1), tug_f: u(0.3, 0.6), tug_a: u(-1, 1), tgt_r: u(0.5, 1.2), tgt_a: u(-1.2, 1.2) };
  G.W = CT.world(16, G.p, { halo: L.halo, tugx: L.tugx, aim: L.aim }); G.C = CT.cell(G.lesson, 16, { mirror: G.mirror }); G.t = 0; G.wait = 0; G.tin = [0, 0]; G.sess.obj++;
}
function touchTick() {
  const G = TG, L = TLES[G.lesson]; if (!G.W || G.wait > 40) touchNew();
  if (G.t >= Math.round(L.T / 0.02)) { G.wait++; return; }
  const a = G.C.act(G.W), k = G.W.step(a.aR, a.aL, G.suckOn ? new Array(16).fill(1) : a.suck); G.t++;
  if (G.t > G.W.tArr) { G.tin[1]++; if (k > 0) G.tin[0]++; G.sess.ticks++; if (G.W.nself > 0) G.sess.self++; G.sess.tn++; if (k > 0) G.sess.tin++; }
}
function drawTouch() {
  const G = TG, Wd = G.W, p = G.p, L = TLES[G.lesson]; g.drawImage(BG, 0, 0);
  // its own view: the arm comes out of a hole in the back wall, with open water all round (2.9 m tall, the hole 1.25 m from the top)
  const SCT = Hh / 2.9, TX = x => W / 2 + x * SCT, TZ = z => (3.45 - z) * SCT, M = (x, z) => [TX(x), TZ(z)];
  if (!Wd) return;
  const N = 16, Pw = Wd.points(), P = Pw.map(q => [TX(q[0]), TZ(q[1])]), rad = P.map((_, i) => (0.05 - 0.032 * Math.min(i, N - 1) / (N - 1)) * SCT), o = Wd.obj(), bx = [Math.cos(o.rot), -Math.sin(o.rot)], bz = [Math.sin(o.rot), Math.cos(o.rot)];
  const ext = (p.shape === 2 ? 1.5 : p.shape === 1 ? 1.42 : 1) * p.size;
  if (L.halo > 0) {      // the touch-through layer: a pale ring the skin can feel through (drawn as a circle, roughly)
    g.save(); g.beginPath(); g.arc(TX(o.x), TZ(o.z), (ext + L.halo) * SCT, 0, 7); g.fillStyle = 'rgba(164,67,28,.07)'; g.fill(); g.setLineDash([5, 6]); g.strokeStyle = 'rgba(164,67,28,.45)'; g.lineWidth = 1.2; g.stroke(); g.restore(); }
  if (L.aim) { const tx = TX(Wd.tgt[0]), ty = TZ(Wd.tgt[1]); wline([[tx - 11, ty - 11], [tx + 11, ty + 11]], 2.2, 0.9, 71, false); wline([[tx - 11, ty + 11], [tx + 11, ty - 11]], 2.2, 0.9, 72, false); g.fillStyle = BURN2 + '.8)'; g.font = 'italic 14px Georgia,serif'; g.fillText('target', tx + 15, ty + 5); }
  feelObj(p, o.x, o.z, bx, bz, 1, M, SCT);
  if (Wd.tugOn) { const a = p.tug_a, dx = p.side * Math.cos(a), dz = Math.sin(a), x0 = o.x + dx * (ext + 0.03), z0 = o.z + dz * (ext + 0.03), x1 = x0 + dx * 0.22, z1 = z0 + dz * 0.22, nx = -dz, nz = dx;      // the tug: an arrow
    wline([M(x0, z0), M(x1, z1)], 2.2, 0.8, 81, false); wline([M(x1 - dx * 0.05 + nx * 0.035, z1 - dz * 0.05 + nz * 0.035), M(x1, z1), M(x1 - dx * 0.05 - nx * 0.035, z1 - dz * 0.05 - nz * 0.035)], 2, 0.8, 82, false); }
  holeInk(P[0][0], P[0][1]);
  tube(P, rad, { act: Array.from({ length: N }, (_, k) => [Wd.d.ctrl[k], Wd.d.ctrl[N + k]]), suck: Wd.suck.map(v => v > 0.3 ? 1 : 0) });
  // what the skin feels: a rust dot beside each segment, on the side it feels, larger for more pressure (real touch or the layer)
  g.fillStyle = 'rgba(164,67,28,.9)';
  for (let k = 0; k < N; k++) for (let sd = 0; sd < 2; sd++) { const v = Wd.pin[k][sd]; if (v < 0.03) continue; const a = Pw[k], b = Pw[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, sg2 = sd === 0 ? 1 : -1, off = 0.05 - 0.032 * k / (N - 1) + 0.022;
    // side 0 is the segment's own +x; for a segment hanging straight down that is world +x
    const nx = -dz / l, nz = dx / l; g.beginPath(); g.arc(TX((a[0] + b[0]) / 2 + sg2 * nx * off), TZ((a[1] + b[1]) / 2 + sg2 * nz * off), 1 + 2.6 * v, 0, 7); g.fill(); }
  caption(`touch school · 16 segments in water · ${L.name.toLowerCase()} cell${G.mirror ? ' · touch mirrored' : ''}${G.suckOn ? ' · suckers on' : ''}${touchSpeed === 8 ? ' · fast ×8' : touchSpeed < 1 ? ' · slow motion' : ''}`);
}
function touchHud() {
  const G = TG, Wd = G.W, L = TLES[G.lesson]; if (!Wd) return; const pc = (a, b) => b ? Math.round(100 * a / b) + '%' : '–';
  $('tIn').textContent = pc(G.tin[0], G.tin[1]); $('tInS').textContent = `this object · ${pc(G.sess.tin, G.sess.tn)} over ${G.sess.obj} object${G.sess.obj === 1 ? '' : 's'}`;
  $('tSeg').textContent = String(Wd.tsegs.length); $('tSelf').textContent = pc(G.sess.self, G.sess.ticks);
  const ph = !Wd.touched ? 'Drifting in' : Wd.tugOn ? 'Tugged away' : 'Touched'; $('tNow').textContent = ph;
  $('tNowS').textContent = !Wd.touched ? 'a stream carries it to the arm' : Wd.tugOn ? `a stream pulls it with ${(8 * G.p.tug_f).toFixed(1)} N` : L.aim ? `${(100 * Math.hypot(Wd.obj().x - Wd.tgt[0], Wd.obj().z - Wd.tgt[1])).toFixed(0)} cm from the target` : 'the object is free';
  $('tNote').textContent = TNOTE[G.lesson] + ' Rust dots: what each segment feels, on the side it feels it.' + (L.halo > 0 ? ' Pale ring: the layer the skin can feel through.' : '');
}
'''
rep('// ----- four arms from holes in the back wall', game + '// ----- four arms from holes in the back wall')

# ---- texts
notes = '''const TNOTE = {
  push: 'Lesson 1. The only reward was time in touch. The arm found pushing: after the first touch it swings after the object and shoves it ahead. Try Mirror with Suckers: the same cell then pulls.',
  wrap: 'The object has a layer the skin can feel through, weak at its edge and full at the surface; every segment was rewarded for how deep it is in it, and charged for touching its own arm. The arm found wrapping, with no teacher.',
  grab: 'School 1. The cell also sets its own suckers. One second after the first touch a stream tugs the object away; the reward was still skin on the object over time.',
  deliver: 'School 2. Every segment is told where the target lies from the object. The reward was the object ending close to the target, with the arm no longer touching it.' };
const FOUND_TOUCH = 'Touch school, 16 segments in water. One shared cell per segment (209 to 281 numbers) feels its joint angle and speed, the pressure on its two sides and two message channels to each neighbour; no eye, no clock, no place on the arm, no teacher. Training: evolution; tests: 100 new objects; two training runs per lesson, the page shows one. Push (rewarded for contact time only): in touch 94% of the time after the object arrives; a limp arm 0 to 2%. Wrap (a 10 cm touch-through layer round the object, felt and rewarded per segment): 3.7 segments on the object at once, in touch 95%, touching its own arm 24% of the time (the other run: 2.2 segments, 93%, 21%). Grab (the cell sets its suckers; a tug of 2.4 to 4.8 N): in touch 97% during the tug, where the wrap alone had 81% (the other run: 92% against 90%). Deliver (every segment is told where the target lies from the object; rewarded for the object ending close to it with the arm off it): the object starts 63 cm from the target and ends 25 cm from it on average; within 15 cm and let go for 57 of 100 objects (the other run: ends at 18 cm, 37 of 100; a limp arm: 68 cm, 3 of 100). Mirror test, no training: told the touch is on the other side and with suckers on, the pushing cell pulls the object 79 to 83 cm the other way (2 cells); without suckers it just backs away. With no layer at all the wrap survived in 1 of 2 runs (not shown here). The page runs the same code as the school: positions agree to under 0.001 mm on 16 reference episodes, and the deliver lesson gives the same verdict on 100 of 100 test objects.';
'''
rep("const FOUND_FEED = ", notes + "const FOUND_FEED = ")

# ---- game switch
rep("$('feelUI').hidden = k !== 'feel'; $('feedUI').hidden = k === 'feel';", "$('feelUI').hidden = k !== 'feel'; $('touchUI').hidden = k !== 'touch'; $('feedUI').hidden = k === 'feel' || k === 'touch';")
rep("$('found').textContent = k === 'feel' ? FOUND_FEEL :", "$('found').textContent = k === 'touch' ? FOUND_TOUCH : k === 'feel' ? FOUND_FEEL :")
rep("cv.setAttribute('aria-label', k === 'feel' ?", "cv.setAttribute('aria-label', k === 'touch' ? 'Pyrography-style drawing of a tentacle hanging in water: an object drifts into it and the tentacle pushes it, wraps round it or holds it against a pull, by touch alone' : k === 'feel' ?")

# ---- loop
rep("  if (game === 'feel' && FL) {", "  if (game === 'touch' && CT) {\n    acc += dt * touchSpeed; let k = 0; const cap = touchSpeed === 8 ? 24 : 6; while (acc >= 0.02 && k < cap) { touchTick(); acc -= 0.02; k++; } if (k === cap) acc = 0;\n    drawTouch(); touchHud();\n  } else if (game === 'feel' && FL) {")

# ---- loading
rep("fetch('feel.json').then(r => r.json()).catch(() => null)]);", "fetch('feel.json').then(r => r.json()).catch(() => null), fetch('contact.json').then(r => r.json()).catch(() => null)]);")
rep("const [{ default: loadMujoco }, data, fdata] = await Promise.all(", "const [{ default: loadMujoco }, data, fdata, cdata] = await Promise.all(")
rep("mj = await loadMujoco(); if (FLD) FL = makeFeel(mj, FLD);", "mj = await loadMujoco(); if (FLD) FL = makeFeel(mj, FLD); if (cdata) CT = makeContact(mj, cdata);")
rep("  group($('games'), games, () => game, k => { setGame(k); acc = 0; });\n", "  if (CT) games.unshift(['touch', 'Touch school (learned cells)']);\n  group($('games'), games, () => game, k => { setGame(k); acc = 0; });\n")
rep("  build(); setGame(FL ? 'feel' : 'feed');", "  if (CT) { const les = Object.keys(TLES).filter(k => cdata.cells[k]).map(k => [k, TLES[k].name]); if (!cdata.cells[TG.lesson]) TG.lesson = les[0][0];\n    group($('tless'), les, () => TG.lesson, k => { TG.lesson = k; TG.sess = { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }; touchNew(); });\n    const topsUI = () => { const el = $('tops'); el.innerHTML = ''; for (const [label, get, set] of [['Mirror the touch', () => TG.mirror, v => { TG.mirror = v; }], ['Suckers on', () => TG.suckOn, v => { TG.suckOn = v; }]]) { const b = document.createElement('button'); b.textContent = label; b.setAttribute('aria-pressed', String(get())); b.onclick = () => { set(!get()); TG.sess = { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }; touchNew(); topsUI(); }; el.appendChild(b); } }; topsUI();\n    group($('tspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => touchSpeed, k => { touchSpeed = k; }); }\n  build(); setGame(CT ? 'touch' : FL ? 'feel' : 'feed');")
open(T + 'touch_page.html', 'w', encoding='utf8', newline='\n').write(s); print('touch_page.html', len(s))
