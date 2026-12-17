<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A spider that spins an orb web from small parts: the shelf eye walks it out along each radius, a new KEEP part lays the spiral by feeling the turn before.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:clamp(16px,4vw,40px) max(4vw,16px) 80px}
h1,h2{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15}
h1{font-size:clamp(30px,5vw,44px);margin:0 0 10px}
h2{font-size:clamp(21px,3vw,27px);margin:30px 0 8px}
p{margin:0 0 12px;max-width:68ch}
a{color:var(--acc)}
.num{font:600 13px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin-bottom:6px}
.lede{font-size:19px;max-width:62ch}
.mute{color:var(--mute)}.small{font-size:14.5px}
.stage{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px}
.fig{background:#efe2c8;border:1px solid var(--line);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px;min-height:440px;color:#2b1d12}
.fig .cvbox{position:relative;flex:1;min-height:300px}
.fig canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.ctl{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:13.5px}
.ctl button{font:600 13.5px system-ui;padding:5px 10px;border-radius:8px;border:1px solid #cdbb9c;background:#fbf6ec;color:#2b1d12;cursor:pointer}
.ctl button.on{background:#7a3b1e;color:#fbf6ec;border-color:#7a3b1e}
.ctl label{display:inline-flex;gap:4px;align-items:center}
.status{font:13.5px/1.4 ui-monospace,Consolas,monospace;color:#5a4330;height:2.8em;overflow:hidden;flex:none}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start;height:calc(100vh - 20px);max-height:680px}}
table{border-collapse:collapse;margin:10px 0 14px;font-size:14.5px}
th,td{padding:5px 10px 5px 0;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--mute);background:var(--panel);font-size:15px;max-width:68ch}
ul{max-width:68ch;padding-left:20px}
code{font:0.9em ui-monospace,Consolas,monospace}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:14.5px;color:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<div class="wrap">
<p class="num">@@AG:fields:p@@</p>
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p-2@@ <b>KEEP</b>, lays the sticky spiral by feeling the turn before with two legs. Nobody draws the web: it is what is left behind when these skills run one after another.</p>

<div class="stage">
<div class="fig" id="fig">
      <div data-material="Eyes and steering">Follow the eyes, then the spiral keeper.</div>
  <div class="ctl">
    <button id="new">@@AG:fields:button@@</button><button id="pause">@@AG:fields:button-2@@</button>
    <span>Speed</span><button data-sp="1">@@AG:fields:button-3@@</button><button data-sp="4" class="on">@@AG:fields:button-4@@</button><button data-sp="20">@@AG:fields:button-5@@</button><button data-sp="400">@@AG:fields:button-6@@</button>
  </div>
  <div class="ctl" id="keepers"><span>Spiral by</span><button data-k="hand">@@AG:fields:button-7@@</button></div>
  <div class="ctl"><label>@@AG:fields:label@@ <input id="d0" type="range" min="0.3" max="0.7" step="0.05" value="@@AG:initial:d0@@"><span id="d0v">0.45 m</span></label>
    <label><input id="showwalk" type="checkbox"> walked path</label></div>
  <div class="cvbox" id="cvbox"><canvas id="cv"></canvas></div>
  <div class="status" id="status"></div>
</div>

<div>
<h2 style="margin-top:0">@@AG:fields:h2@@</h2>
<ul>
<li><b>Radii.</b> At the hub the spider picks the widest gap between the radii it has laid and puts a "light" far out that way. The <b>shelf eye and steer</b> (a ring of 12 identical slices with its mirror image, then a steer part, from the <a href="../vision/">vision schools</a>) walk it there, unchanged. At the frame it glues the thread, turns round and walks home with the same eye, now seeing the hub as the light. It stops when no gap is wider than 36°.</li>
<li><b>Capture spiral.</b> From the frame, hub on its left, the spider keeps a fixed spacing from the thread on its right: the frame on the first lap, the turn before after that. Two right legs reach out 1.2 m (side and front-right) and say how close the thread is. <b>KEEP</b> turns those two touches into a steer. Running it on its own trail makes a spiral: no one tells it to spiral.</li>
<li><b>Taut threads.</b> The thread is not the walked path. A radius is pulled straight from hub to frame; the spiral is glued wherever the walk crosses a radius and pulled straight between glue points. Tick "walked path" to see the wobbly walk under the neat web.</li>
</ul>
<p class="small mute">@@AG:fields:p-3@@<a href="../style/owner_pyrography_spider_and_moth.jpg">the board</a>). The legs are drawn, not simulated: the body is a moving point that turns and walks.</p>

<h2>@@AG:fields:h2-2@@</h2>
<table>
<tr><th>Job</th><th>Part</th><th>Where from</th></tr>
<tr><td>walk to a light (out along a radius, home to the hub)</td><td>eye ring (bearing) + steer</td><td>shelf, unchanged (vision thread)</td></tr>
<tr><td>keep a spacing from a thread on the right</td><td><b>KEEP</b> cell, field port, averaged links</td><td><b>new school</b>: seed 3 on the shelf, 1 of 3 (<code>spider/keep_school.py</code>)</td></tr>
<tr><td>which gap next; turn round at the frame; when to switch skills</td><td>hand rules</td><td><b>GAP</b> was tried on 9 December and failed (below); the hand pick stays</td></tr>
<tr><td>feelers, glue, taut threads</td><td>the world</td><td><code>spider/web.py</code></td></tr>
</table>

<h2>@@AG:fields:h2-3@@</h2>
<div id="results">
<p><b>The bar:</b> the hand rule KEEP was taught from builds 10 of 10 good webs on 10 fresh frames (16 radii each, widest gap 24–27°, 5.3–7.4 laps, spacing 0.48–0.51 m for an asked 0.45 m, no crossings). A <b>good web</b> reaches the hub (≥ 4 laps), never crosses itself, and no two turns come closer than 0.2 m. A part goes on the shelf at ≥ 9 of 10.</p>
<table>
<tr><th>KEEP school</th><th>seeds</th><th>good webs, 1× density</th><th>½×</th><th>2×</th><th>3×</th></tr>
<tr><td>averaged links, density ½×–3× from the start</td><td>3</td><td>2, 8, 2</td><td>0, 2, 1</td><td>0, 5, 0</td><td>1, 6, 0</td></tr>
<tr><td>same, practising with the teacher's hand on the wheel</td><td>4</td><td>1, 5, 2, 1</td><td>0–2</td><td>0–3</td><td>0–3</td></tr>
<tr><td>same, a bigger cell</td><td>2</td><td>6, 2</td><td>3, 1</td><td>3, 1</td><td>3, 1</td></tr>
<tr><td>summed links, one density (control, breaks the rule)</td><td>2</td><td><b>10, 10</b></td><td>–</td><td>–</td><td>–</td></tr>
<tr><td><b>density 1 first, then 1×–3×</b></td><td>3</td><td>2, 8, <b>10</b></td><td>0, 2, 3</td><td>0, 5, <b>9</b></td><td>0, 6, 7</td></tr>
</table>
<p>@@AG:fields:p-4@@ <b>seed 3 is on the shelf</b> (10 of 10, and 9 of 10 at double density). Seed 1 failed every recipe. Pick the keepers above to see each one build.</p>
</div>

<div class="honest"><b>What went wrong on the way.</b> The first version let the shelf eye see "emptiness" directly: each column as bright as the gap in its direction. With two equal gaps either side of a radius, the eye's arrow points between them, which is straight at the radius already there. It laid 29 to 63 radii in bundles. Committing to one gap per trip (one light) fixed it; the pick of the gap is now a hand rule.</div>

<h2>@@AG:fields:h2-4@@</h2>
<ul>
<li><b>KEEP</b> is a general skill: hold a spacing from a line on one side. The same part could follow a wall, keep a lane beside a trail, or wrap the tentacle round a post at a distance.</li>
<li><b>GAP</b> (tried 9 December, <b>failed</b>, 0 of 8 parts): a ring on the hub's touch that lights only the middle of the widest gap. Rings built from port columns learned only "emptiness" (every far column lit). The vision eye's ring part could tell the wider of two or three gaps (1–4° error), but with many near-equal gaps it lit several, its arrow pointed between them, and the webs bundled: 24–52 radii, very uneven, against 16 even ones by the hand pick (10 fresh frames). Schooling the bare skill, "light just one of several equal peaks" (CHOOSE), failed too (0 of 4). It is the same skill the antennae's commit lacks: choosing between equals. Next tries: a ring whose shape is a bistable switch, or letting the body choose (turn at the hub until the first gap wider than a mark). Log 2026-12-09 07:47 and 08:50.</li>
<li><b>Prey on the web</b> (later): the finished web is a skin. A moth lands, the threads shake, the drum skin's heat kernel on the web's own graph says where, and the eye walks the spider there.</li>
</ul>
<footer>Code: <code>spider/web.py</code> (world, hand rules), <code>spider/keep_school.py</code>, <code>spider/keep_eval.py</code>, <code>spider/export_js.py</code>; this page runs the same parts in JavaScript (<code>engine.js</code>, <code>spider.js</code>; <code>check.js</code> matches Python's run to within 1 mm over a whole web, 5 mm for the summed control, same glue points). Log: 2026-12-08 23:39, 2026-12-09 00:04 and 00:44.</footer>
</div>
</div>
</div>

<script src="../style/pyro.js"></script>
<script src="engine.js"></script>
<script src="spider.js"></script>
<script src="parts.js"></script>
<script>
(function () {
  const parts = window.SpiderParts; SPIDER.load(parts);
  const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), st = document.getElementById('status');
  let seed = 1, keeper = 'keep_c13_avg_s3', speed = 4, paused = false, sp = null, D0 = 0.45, showWalk = false, legT = 0;
  const kbox = document.getElementById('keepers');
  (parts.keep_order || []).forEach(n => { const b = document.createElement('button'); b.dataset.k = n; b.textContent = parts.keep_meta[n].label; if (n === keeper) b.classList.add('on'); kbox.appendChild(b); });
  function reset() { sp = new SPIDER.Spider({ frame: SPIDER.frame(seed), th0: (seed * 2.399) % (2 * Math.PI), keeper, D0 }); }
  kbox.addEventListener('click', e => { const k = e.target.dataset.k; if (!k) return; keeper = k; kbox.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === e.target)); reset(); });
  document.querySelectorAll('[data-sp]').forEach(b => b.onclick = () => { speed = +b.dataset.sp; document.querySelectorAll('[data-sp]').forEach(x => x.classList.toggle('on', x === b)); });
  document.getElementById('new').onclick = () => { seed++; reset(); };
  document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Play' : 'Pause'; };
  document.getElementById('d0').oninput = e => { D0 = +e.target.value; document.getElementById('d0v').textContent = D0.toFixed(2) + ' m'; if (keeper === 'hand') reset(); };
  document.getElementById('showwalk').onchange = e => { showWalk = e.target.checked; };
  reset();

  function size() { const r = cv.parentNode.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); }
  new ResizeObserver(size).observe(cv.parentNode);   // observe the box, not the canvas: a canvas's own pixel size feeds back into its layout (12-09 flicker) size();
  const K = Pyro.kit(ctx);
  function draw() {
    const W = cv.width, H = cv.height, d = devicePixelRatio || 1; ctx.clearRect(0, 0, W, H); K.ground(W, H, 3);
    const sc = Math.min(W, H) / 14.5, ox = W / 2, oy = H / 2, Q = p => [ox + p[0] * sc, oy - p[1] * sc];
    // frame: a heavy burnt line, knots at the anchors
    K.line(sp.F.map(Q), { w: 2.2 * d, a: 0.95, seed: 4, ends: false }); sp.F.forEach(p => { const q = Q(p); K.knot(q[0], q[1], 2.6 * d); });
    if (showWalk) for (const w of sp.walks.concat([sp.walk])) if (w.length > 1) K.line(w.map(Q), { w: 0.9 * d, a: 0.25, seed: 9, ends: false, wob: 0.4 });
    // radii: thin burnt strokes, straight (pulled taut)
    sp.rsegs.forEach((r, i) => K.seg(...Q([r[0], r[1]]), ...Q([r[2], r[3]]), { w: 1.1 * d, a: 0.85, seed: 20 + i, ends: false, step: 14 * d }));
    // spiral: sagging threads between glue points, a knot at each glue point
    const A = sp.anch;
    for (let i = 0; i + 1 < A.length; i++) K.thread(Q(A[i]), Q(A[i + 1]), { w: 1.05 * d, a: 0.8, sag: 1.2 * d, seed: i });
    if (sp.mode === 'spiral' && A.length) K.thread(Q(A[A.length - 1]), Q(sp.p), { w: 1.05 * d, a: 0.6, sag: 0.6 * d });
    else if (sp.mode === 'out' || sp.mode === 'toframe') K.thread([ox, oy], Q(sp.p), { w: 1 * d, a: 0.55, sag: 0 });
    for (const a of A) { const q = Q(a); K.knot(q[0], q[1], 1.1 * d, 0.8); }
    // feelers while spinning: a touch is a soft ember smudge where the leg tip meets the thread
    if (sp.mode === 'spiral') { const C = SPIDER.consts;
      C.FEEL_ANG.forEach((a, i) => { const L = (1 - sp.f[i]) * C.LMAX, e = Q([sp.p[0] + L * Math.cos(sp.th + a), sp.p[1] + L * Math.sin(sp.th + a)]), p = Q(sp.p);
        K.line([p, e], { w: 0.9 * d, a: sp.f[i] > 0 ? 0.75 : 0.25, seed: 60 + i, ends: false, wob: 0.3 });
        if (sp.f[i] > 0) K.smudge(e[0], e[1], 6 * d, 6 * d, { tint: 'ember', a: 0.55 }); }); }
    drawSpider(...Q(sp.p), -sp.th, sc, d);
    // the eye ring while walking radii: each column's brightness as a soft wash
    if (sp.eye && sp.mode !== 'spiral' && sp.mode !== 'done') { const N = sp.eye.length, cx = W - 50 * d, cy = 50 * d, R = 30 * d;
      K.plate(cx - 44 * d, cy - 44 * d, 88 * d, 88 * d); K.circle(cx, cy, R, { w: 1 * d, a: 0.45, seed: 8 });
      for (let k = 0; k < N; k++) { const a = -(sp.th + 2 * Math.PI * k / N), v = Math.max(0, Math.min(1, sp.eye[k])), x = cx + R * Math.cos(a), y = cy + R * Math.sin(a);
        K.smudge(x, y, 8 * d, 8 * d, { tint: 'ember', a: 0.1 + 0.7 * v }); K.circle(x, y, 3.2 * d, { w: 0.8 * d, a: 0.6, seed: k }); }
      K.label('eye', cx, cy + 4 * d, { size: 12 * d, align: 'center' }); }
  }
  function drawSpider(x, y, ang, sc, d) {
    const s = Math.max(8 * d, sc * 0.3), c = Math.cos(ang), sn = Math.sin(ang), T = (u, v) => [x + u * c - v * sn, y + u * sn + v * c];
    const LEG = [0.55, 1.15, 1.95, 2.5];                                               // leg angles from the head, radians
    for (let side = -1; side <= 1; side += 2) for (let i = 0; i < 4; i++) {           // legs: outlined tubes, knots at the joints, stepping with the walk
      const ph = legT + i * Math.PI / 2 + (side > 0 ? Math.PI : 0), a = LEG[i] + 0.18 * Math.sin(ph), lift = 0.15 * Math.max(0, Math.cos(ph));
      const hip = [s * 0.25, side * s * 0.2], knee = [hip[0] + Math.cos(a) * s * 1.3, side * (s * 0.2 + Math.sin(a) * s * 1.3)];
      const foot = [knee[0] + Math.cos(a + (i < 2 ? -0.5 : 0.5)) * s * (1.5 - lift), side * (Math.abs(knee[1]) + Math.sin(a + (i < 2 ? -0.5 : 0.5)) * s * (1.5 - lift))];
      K.leg([T(...hip), T(...knee), T(...foot)], Math.max(1, 0.09 * s), { seed: 70 + i + 4 * (side + 1) }); }
    const ab = T(-s * 0.9, 0), ce = T(s * 0.25, 0);
    K.ball(ab[0], ab[1], s * 0.95, { ry: s * 0.75, rot: ang, seed: 5 });
    K.ball(ce[0], ce[1], s * 0.5, { ry: s * 0.42, rot: ang, seed: 6, wash: Pyro.tint('rust', 0.25) });
    for (const [ex, ey] of [[0.55, 0.12], [0.55, -0.12], [0.45, 0.24], [0.45, -0.24]]) { const e = T(s * ex, s * ey); K.knot(e[0], e[1], Math.max(1, 0.07 * s)); }
  }
  const names = { out: 'walking out along a new radius (shelf eye + steer)', home: 'walking home to the hub (shelf eye + steer)', toframe: 'going to the frame to start the spiral', spiral: 'laying the spiral', done: 'web finished', stuck: 'stuck (gave up after 30,000 ticks)' };
  function status() { const k = keeper === 'hand' ? 'hand rule' : parts.keep_meta[keeper].label;
    let laps = 0; if (sp.anch.length > 2) { let a0 = Math.atan2(sp.anch[0][1], sp.anch[0][0]), tot = 0; for (let i = 1; i < sp.anch.length; i++) { const a1 = Math.atan2(sp.anch[i][1], sp.anch[i][0]); let da = a1 - a0; da = ((da + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; tot += da; a0 = a1; } laps = tot / (2 * Math.PI); }
    st.textContent = `frame ${seed} · tick ${sp.t} · ${names[sp.mode]}${sp.mode === 'spiral' ? ' by ' + k : ''}\nradii ${sp.rsegs.length} · glue points ${Math.max(0, sp.anch.length - 1)} · laps ${laps.toFixed(1)}`; st.style.whiteSpace = 'pre'; }
  function loop() {
    if (!paused) { const t0 = performance.now(); for (let i = 0; i < speed; i++) { if (!sp.step()) break; legT += 0.45 * (1 - 0.7 * Math.abs(sp.s)); if (performance.now() - t0 > 25) break; } }
    draw(); status(); requestAnimationFrame(loop);
  }
  loop();
})();
</script>
<script src="../style/pin.js" data-pin="#cvbox"></script>
</body>
</html>
