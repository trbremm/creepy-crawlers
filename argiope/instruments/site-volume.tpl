<!doctype html>
<html lang="en">
<head>
<link rel="icon" href="../volume/slits.svg">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
  :root { color-scheme: light dark; --bg:#f0e2c6; --ink:#3a2415; --dim:#7b5a3e; --line:#d6bf99; --panel:#f7ecd6; }
  @media (prefers-color-scheme: dark) { :root { --bg:#1a120c; --ink:#f1dfc0; --dim:#bfa17e; --line:#4a3626; --panel:#241911; } }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.45 system-ui, sans-serif; }
  main { max-width:1100px; margin:0 auto; padding:20px 16px 48px; }
  h1 { font-size:22px; margin:0 0 4px; } h2 { font-size:15px; margin:18px 0 6px; } p { margin:6px 0; } .dim { color:var(--dim); } a { color:inherit; }
  .row { display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; margin:12px 0; }
  select, button { font:inherit; color:var(--ink); background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:5px 9px; }
  label { display:flex; gap:6px; align-items:center; max-width:100%; }
  #vol { min-width:0; }
  .stage { display:grid; grid-template-columns: 1fr 300px; gap:14px; }
  @media (max-width:820px) { .stage { grid-template-columns:1fr; } }
  canvas { background:var(--panel); border:1px solid var(--line); border-radius:8px; width:100%; display:block; touch-action:none; }
  #view { aspect-ratio: 4 / 3; cursor:grab; } #cross { aspect-ratio: 1 / 1; } #curve { aspect-ratio: 3 / 2; }
  .legend { display:flex; flex-wrap:wrap; gap:4px 14px; font-size:13px; color:var(--dim); margin-top:6px; }
  .scale { display:flex; align-items:center; gap:8px; font-size:13px; color:var(--dim); margin-top:6px; }
  .scale i { flex:1; height:10px; border-radius:5px; background:linear-gradient(90deg,#2f6fb7,#c4aa80,#c8452f); }
  #facts { font-size:14px; }
  .grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap:10px; }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:6px; cursor:pointer; }
  .card.on { outline:2px solid var(--ink); }
  .card canvas { border:0; aspect-ratio:1/1; } .card div { font-size:12px; color:var(--dim); line-height:1.3; margin-top:3px; }
@media(min-width:821px){.stage > div:first-child{position:sticky;top:10px;align-self:start}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
  <h1>@@AG:fields:h1@@</h1>
  <p><a href="router.html">Replay the downward tree router</a></p>
  <p><a href="windows.html">The light trap</a> · slide the stripes until a match and a miss give the same reading.</p>
  <p><a href="moire.html">Play the listening tree</a> · steer 128 leaves with two rhythms.</p>
  <p><a href="zeta.html">Compare zeta loops and hold arms</a></p>
  <p><a href="memory-tiers.html">Replay the fast, delay and hold tiers</a></p>
  <p><a href="zeta.html">Loop layouts</a> · <a href="memory-tiers.html">Memory tiers and write gates</a></p>
  <p><a href="rhythm.html">Three gaps in memory</a> · shuffle the flashes that steer a fly.</p>
  <p><a href="router.html">Replay the downward tree router</a></p>
  <p><a href="moire.html">Play the listening tree</a> · move a firefly and watch the rhythms lock and release.</p>
  <p class="dim">@@AG:fields:p@@ <b>points, not wires</b>. Each point is a neuron at a place that training chose. Nothing says which point talks to which: how strongly two points act on each other is read off <b>one curve shared by the whole volume</b>, from how far apart they are (right), plus, in most of these volumes, a part that depends on whether the other point lies up or down the axis. Move a point and its neighbours change. Here the volume is a loop of slices, 16 points per slice, one slice per bit, as in the wrap-round adders. Drag to turn.</p>
  <p class="dim">@@AG:fields:p-2@@ <b>ports</b>, where one volume's activity is read by the next; there are no wires there either. The <a href="../bestiary/">bestiary</a> draws each working join, and <a href="seams.html">how seams work</a> runs these weights live. Older pages, kept as history: <a href="lattice.html">early lattice volumes</a> · <a href="passes.html">clustering passes</a>.</p>

  <div class="row">
    <label>@@AG:fields:label@@ <select id="vol"></select></label>
    <label>@@AG:fields:label-2@@ <select id="what">
      <option value="ro">@@AG:fields:option@@</option>
      <option value="ga">@@AG:fields:option-2@@</option>
      <option value="gb">@@AG:fields:option-3@@</option>
      <option value="bias">@@AG:fields:option-4@@</option>
      <option value="pull">@@AG:fields:option-5@@</option>
    </select></label>
    <label>@@AG:fields:label-3@@ <select id="nsl"><option>@@AG:fields:option-6@@</option><option selected>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></label>
    <label><input type="checkbox" id="links"> strength lines</label>
    <label><input type="checkbox" id="start"> where they started</label>
  </div>

  <div class="stage">
    <div>
      <canvas id="view" width="1100" height="825"></canvas>
      <div class="scale"><span id="lo">negative</span><i></i><span id="hi">positive</span></div>
      <div class="legend"><span>Strength lines (off at first) are not wires: each shows what the shared curve gives two nearby points at their distance. Red: one excites the other. Blue: it quietens the other. Thicker = stronger.</span><span id="seamnote"></span></div>
    </div>
    <div>
      <p id="facts"></p>
<div data-material="A single slice">Try loading twice, waiting and reversing.</div><div data-receiver="Selected property at each of the sixteen sites, scaled by magnitude."></div>
      <h2>@@AG:fields:h2@@</h2>
      <canvas id="cross" width="600" height="600"></canvas>
      <p class="dim" style="font-size:13px">@@AG:fields:p-3@@</p>
      <h2>@@AG:fields:h2-2@@</h2>
      <canvas id="curve" width="600" height="400"></canvas>
      <p class="dim" style="font-size:13px">@@AG:fields:p-4@@</p>
    </div>
  </div>

  <h2>@@AG:fields:h2-3@@</h2>
  <p class="dim">@@AG:fields:p-5@@</p>
  <div class="grid" id="grid"></div>
  <p class="dim" style="margin-top:16px">@@AG:fields:p-6@@ <code>ribbon/</code> (other clone: wrap-around addition; this laptop: inverted carry, 2026-12-07). The drawing shows stored numbers. The receiver uses the selected property to load a live slice.</p>
</main>

<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="ribbon_data.js"></script>
<script>
(function () {
  var R = window.RIBBON, $ = function (id) { return document.getElementById(id); };
  if (!R) { $("facts").textContent = "The data file was not found beside this page."; return; }
  var V = R.volumes, C = R.const, view = $("view"), ctx = view.getContext("2d"), cur = null, yaw = -0.7, pitch = 1.1, drag = null;
  var GEO = { cyl_loop: "looping cylinder", cyl_open: "open cylinder", torus: "bent torus" }, SEAM = { none: "", seam_half: ", half-turn seam", seam_mirror: ", mirror seam" };
  function css(n) { return PYRO_INK[n] || getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }   // canvases are drawn on the wood board in burnt ink (docs/style/pyro.js), in light and dark mode
  var PYRO_INK = { "--ink": "#3a2210", "--line": "rgba(58,34,16,.3)", "--dim": "rgba(58,34,16,.65)", "--panel": "rgba(58,34,16,.85)" };
  function col(v) { v = Math.max(-1, Math.min(1, v)); var a = v < 0 ? [47, 111, 183] : [200, 69, 47], g = [196, 170, 128], k = Math.abs(v); return "rgb(" + [0, 1, 2].map(function (i) { return Math.round(g[i] + (a[i] - g[i]) * k); }).join(",") + ")"; }
  function band(d, k) { var w = Math.max(0, 1 - (d / C.REACH) * (d / C.REACH)); w *= w; var q = (d - C.CENTRES[k]) / C.BW; return w * Math.exp(-q * q); }
  function curveB(v, d) { var s = 0; for (var k = 0; k < 4; k++) s += v.B[k] * band(d, k); return s; }
  function curveG(v, d) { var s = 0; for (var k = 0; k < 4; k++) s += v.G[k] * band(d, k); return s; }
  function title(v) { return (v.task === "wrap" ? "Wrap-around addition" : "Inverted carry") + ", " + GEO[v.geo] + SEAM[v.seam] + (v.axis ? "" : ", distance only") + (v.label ? ", " + v.label : ", seed " + v.seed); }
  function pts(v, n, start) {             // all neurons of n slices; slices after the seam (between slice 1 and 2) drawn turned or mirrored
    var out = [], seamAt = v.seam === "none" ? 99 : Math.floor(n / 2);
    for (var t = 0; t < n; t++) for (var i = 0; i < C.K; i++) {
      var r = start ? v.r0[i] : v.r[i], th = start ? v.th0[i] : v.th[i], z = start ? v.z0[i] : v.z[i];
      if (t >= seamAt) th = v.seam === "seam_half" ? th + Math.PI : -th;
      out.push({ x: r * Math.cos(th), y: r * Math.sin(th), z: t + z, i: i, t: t });
    }
    return out;
  }
  function links(v, P) {
    var L = [];
    for (var a = 0; a < P.length; a++) for (var b = a + 1; b < P.length; b++) {
      var dx = P[b].x - P[a].x, dy = P[b].y - P[a].y, dz = P[b].z - P[a].z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d >= C.REACH || d < 1e-6) continue;
      var s = curveB(v, d) + (v.axis ? curveG(v, d) * dz / d : 0);           // what b sends to a (the up-or-down part flips sign the other way)
      L.push({ a: a, b: b, s: s, s2: curveB(v, d) - (v.axis ? curveG(v, d) * dz / d : 0) });
    }
    return L;
  }
  function value(v, i, what, pull) { return what === "pull" ? pull[i] : v[what][i]; }
  function scaleOf(v, what, pull) { var m = 1e-9; for (var i = 0; i < C.K; i++) m = Math.max(m, Math.abs(value(v, i, what, pull))); return m; }
  function pulls(v) {                     // for each of the 16 neurons: summed |strength| of everything that acts on it in a long volume (middle slice)
    var P = pts(v, 5, false).filter(function (p) { return true; }), out = [];
    for (var i = 0; i < C.K; i++) {
      var me = P[2 * C.K + i], s = 0;
      P.forEach(function (o) { var dx = o.x - me.x, dy = o.y - me.y, dz = o.z - me.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d > 1e-6 && d < C.REACH) s += Math.abs(curveB(v, d) + (v.axis ? curveG(v, d) * dz / d : 0)); });
      out.push(s);
    }
    var m = Math.max.apply(null, out); return out.map(function (x) { return x / m * 2 - 1; });
  }
  function proj(p, n) {
    var x = p.x, y = p.y, z = p.z - n / 2, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x1 = x * cy - z * sy, z1 = x * sy + z * cy, y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp, s = view.width / (n + 2.6);
    return [view.width / 2 + x1 * s, view.height / 2 - y2 * s, z2, s];
  }
  function draw() {
    if (!cur) return; var v = cur, n = +$("nsl").value, what = $("what").value, W = view.width, H = view.height, ink = css("--ink");
    var pull = pulls(v), sc = scaleOf(v, what, pull), P = pts(v, n, false), Q = P.map(function (p) { return proj(p, n); });
  HyperReceiver.sample(()=>Array.from({length:C.K},(_,i)=>value(v,i,what,pull)/sc),()=>pts(v,1,false));
    ctx.clearRect(0, 0, W, H); ctx.drawImage(Pyro.board(W, H), 0, 0);
    for (var t = 0; t <= n; t++) {                    // slice boundaries as rings
      ctx.strokeStyle = css("--line"); ctx.lineWidth = 1.2; ctx.beginPath();
      for (var a = 0; a <= 48; a++) { var q = proj({ x: Math.cos(a / 48 * 6.2832), y: Math.sin(a / 48 * 6.2832), z: t }, n); if (a) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
      if (v.seam !== "none" && t === Math.floor(n / 2)) { ctx.strokeStyle = "rgba(180,70,26,.9)"; ctx.lineWidth = 3; }
      ctx.stroke();
    }
    if ($("start").checked) {
      var S = pts(v, n, true).map(function (p) { return proj(p, n); });
      ctx.strokeStyle = ink; ctx.globalAlpha = 0.35; ctx.lineWidth = 1;
      S.forEach(function (s, k) { ctx.beginPath(); ctx.moveTo(s[0], s[1]); ctx.lineTo(Q[k][0], Q[k][1]); ctx.stroke(); ctx.beginPath(); ctx.arc(s[0], s[1], 3, 0, 6.2832); ctx.fillStyle = ink; ctx.fill(); });
      ctx.globalAlpha = 1;
    }
    if ($("links").checked) {
      var L = links(v, P), m = 1e-9; L.forEach(function (l) { m = Math.max(m, Math.abs(l.s), Math.abs(l.s2)); });
      L.forEach(function (l) {
        var s = (l.s + l.s2) / 2, k = Math.abs(s) / m; if (k < 0.08) return;
        ctx.strokeStyle = s > 0 ? "#c8452f" : "#2f6fb7"; ctx.globalAlpha = 0.15 + 0.6 * k; ctx.lineWidth = 0.5 + 3.5 * k;
        ctx.beginPath(); ctx.moveTo(Q[l.a][0], Q[l.a][1]); ctx.lineTo(Q[l.b][0], Q[l.b][1]); ctx.stroke();
      });
      ctx.globalAlpha = 1;
    }
    var order = Q.map(function (_, k) { return k; }).sort(function (a, b) { return Q[a][2] - Q[b][2]; }), r = Q[0][3] * 0.075;
    order.forEach(function (k) { var p = P[k]; ctx.beginPath(); ctx.arc(Q[k][0], Q[k][1], r, 0, 6.2832); ctx.fillStyle = col(value(v, p.i, what, pull) / sc); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = css("--panel"); ctx.stroke(); Pyro.kit(ctx).stipple(Q[k][0], Q[k][1], r * 0.9, { seed: k * 13, n: Math.round(8 + r * 1.6), a: 0.55 }); });
    $("lo").textContent = what === "pull" ? "weakly" : "negative"; $("hi").textContent = what === "pull" ? "strongly" : "positive";
    $("seamnote").textContent = v.seam === "none" ? "" : "Burnt red ring: the seam. The slices after it are drawn " + (v.seam === "seam_half" ? "turned by half a turn" : "mirrored") + ", which is how the neurons on either side see each other.";
    var ex = v.exact, ks = ["8", "16", "32", "64", "128"];
    $("facts").innerHTML = "<b>" + title(v) + "</b><br>Exact sums at " + ks.map(function (k) { return k; }).join(" / ") + " bits: " + ks.map(function (k) { return ex[k] === undefined ? "–" : Math.round(ex[k] * 100) + "%"; }).join(" / ");
    cross($("cross"), v, what, pull, true); curve();
    Array.prototype.forEach.call(document.querySelectorAll(".card"), function (c) { c.classList.toggle("on", +c.dataset.i === V.indexOf(v)); });
  }
  function cross(cv, v, what, pull, big) {
    var c = cv.getContext("2d"), W = cv.width, H = cv.height, s = W / 2.4, cx = W / 2, cy = H / 2, sc = scaleOf(v, what, pull);
    c.clearRect(0, 0, W, H); c.drawImage(Pyro.board(W, H), 0, 0); c.strokeStyle = css("--line"); c.lineWidth = big ? 2 : 1.5; c.beginPath(); c.arc(cx, cy, s, 0, 6.2832); c.stroke();
    if (big) { c.strokeStyle = css("--ink"); c.globalAlpha = 0.4; c.lineWidth = 1.5;
      for (var i = 0; i < C.K; i++) { c.beginPath(); c.moveTo(cx + v.r0[i] * Math.cos(v.th0[i]) * s, cy - v.r0[i] * Math.sin(v.th0[i]) * s); c.lineTo(cx + v.r[i] * Math.cos(v.th[i]) * s, cy - v.r[i] * Math.sin(v.th[i]) * s); c.stroke(); }
      c.globalAlpha = 1; }
    var idx = []; for (var j = 0; j < C.K; j++) idx.push(j); idx.sort(function (a, b) { return v.z[a] - v.z[b]; });
    idx.forEach(function (i) { var x = cx + v.r[i] * Math.cos(v.th[i]) * s, y = cy - v.r[i] * Math.sin(v.th[i]) * s, rr = (big ? 8 : 5) + (big ? 14 : 7) * v.z[i];
      c.beginPath(); c.arc(x, y, rr, 0, 6.2832); c.fillStyle = col(value(v, i, what, pull) / sc); c.fill(); c.lineWidth = 1.5; c.strokeStyle = css("--panel"); c.stroke(); });
  }
  function curve() {
    var cv = $("curve"), c = cv.getContext("2d"), W = cv.width, H = cv.height, v = cur, m = 1e-9, d;
    for (d = 0; d <= C.REACH; d += 0.02) m = Math.max(m, Math.abs(curveB(v, d)), Math.abs(curveG(v, d)));
    var X = function (d) { return 30 + (W - 45) * d / C.REACH; }, Y = function (s) { return H / 2 - (H / 2 - 18) * s / m; };
    c.clearRect(0, 0, W, H); c.drawImage(Pyro.board(W, H), 0, 0); c.strokeStyle = css("--line"); c.lineWidth = 1; c.beginPath(); c.moveTo(30, H / 2); c.lineTo(W - 15, H / 2); c.stroke();
    c.fillStyle = css("--dim"); c.font = "20px system-ui, sans-serif"; c.fillText("0", X(0) - 5, H - 4); c.fillText("1", X(1) - 5, H - 4); c.fillText("1.6", X(1.6) - 30, H - 4); c.fillText("excites", 34, 22); c.fillText("quietens", 34, H - 28);
    [[curveB, []], [curveG, [8, 6]]].forEach(function (f) { if (f[0] === curveG && !v.axis) return; c.setLineDash(f[1]); c.strokeStyle = css("--ink"); c.lineWidth = 3; c.beginPath();
      for (d = 0; d <= C.REACH + 1e-9; d += 0.02) { var y = Y(f[0](v, d)); if (d) c.lineTo(X(d), y); else c.moveTo(X(d), y); } c.stroke(); });
    c.setLineDash([]);
  }
  function grid() {
    var g = $("grid"), what = $("what").value; g.innerHTML = "";
    V.forEach(function (v, i) {
      var d = document.createElement("div"); d.className = "card"; d.dataset.i = i; var cv = document.createElement("canvas"); cv.width = 260; cv.height = 260; d.appendChild(cv);
      var t = document.createElement("div"); t.textContent = title(v).replace("Wrap-around addition", "Wrap-around").replace("Inverted carry", "Inverted") + " · 128 bits: " + (v.exact["128"] === undefined ? "–" : Math.round(v.exact["128"] * 100) + "%"); d.appendChild(t);
      d.onclick = function () { $("vol").value = i; load(i); window.scrollTo({ top: 0, behavior: "smooth" }); };
      g.appendChild(d); cross(cv, v, what, pulls(v), false);
    });
  }
  function load(i) { cur = V[i]; draw(); }
  V.forEach(function (v, i) { var e = document.createElement("option"); e.value = i; e.textContent = title(v); $("vol").appendChild(e); });
  $("vol").onchange = function () { load(+this.value); };
  $("what").onchange = function () { draw(); grid(); }; $("nsl").onchange = draw; $("links").onchange = draw; $("start").onchange = draw;
  view.addEventListener("pointerdown", function (e) { drag = [e.clientX, e.clientY, yaw, pitch]; view.setPointerCapture(e.pointerId); view.style.cursor = "grabbing"; });
  view.addEventListener("pointermove", function (e) { if (!drag) return; yaw = drag[2] + (e.clientX - drag[0]) * 0.008; pitch = Math.max(-1.57, Math.min(1.57, drag[3] + (e.clientY - drag[1]) * 0.008)); draw(); });
  view.addEventListener("pointerup", function () { drag = null; view.style.cursor = "grab"; });
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () { draw(); grid(); });
  var first = V.findIndex(function (v) { return v.seam === "seam_half"; }); $("vol").value = first < 0 ? 0 : first; load(first < 0 ? 0 : first); grid();
})();
</script>
<script src="../style/pin.js" data-pin="#view"></script>
</body>
</html>
