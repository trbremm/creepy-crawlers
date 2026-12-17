<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
  :root { color-scheme: light dark; --bg:#f0e2c6; --ink:#3a2415; --dim:#7b5a3e; --line:#d6bf99; --panel:#f7ecd6; }
  @media (prefers-color-scheme: dark) { :root { --bg:#1a120c; --ink:#f1dfc0; --dim:#bfa17e; --line:#4a3626; --panel:#241911; } }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.45 system-ui, sans-serif; }
  main { max-width:960px; margin:0 auto; padding:20px 16px 48px; }
  h1 { font-size:22px; margin:0 0 4px; } p { margin:6px 0; } .dim { color:var(--dim); } a { color:inherit; }
  .row { display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; margin:12px 0; }
  select, button { font:inherit; color:var(--ink); background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:5px 9px; }
  button { cursor:pointer; min-width:64px; } label { display:flex; gap:6px; align-items:center; }
  canvas { background:var(--panel); border:1px solid var(--line); border-radius:8px; width:100%; display:block; touch-action:none; }
  #view { aspect-ratio: 4 / 3; cursor:grab; } #curve { aspect-ratio: 6 / 1; margin-top:10px; }
  #time { width:100%; margin:8px 0 0; } #now { font-variant-numeric: tabular-nums; }
  .legend { display:flex; flex-wrap:wrap; gap:4px 14px; font-size:13px; color:var(--dim); margin-top:6px; }
  .sw { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:5px; vertical-align:-1px; }
.hist{margin:10px 0 12px;padding:10px 14px;border-left:3px solid #b07a3a;background:rgba(176,122,58,.10);border-radius:4px;max-width:78ch}.hist b{color:inherit}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
  <h1>@@AG:fields:h1@@</h1>
  <p class="hist"><b>History (7 December).</b> This is the step that led to the current method: links that follow from where the neurons are, so that moving a neuron changes its links. Passes beat no passes and random moves, and positions learned by gradient beat both (12 runs); the point-cloud volumes now in use learn their positions that way. It was run on Game of Life, which is no longer a target. See the <a href="./">volume viewer</a> for current volumes.</p>
  <p class="dim">@@AG:fields:p@@ <a href="./">Back to the volume viewer.</a></p>

  <div class="row">
    <label>@@AG:fields:label@@ <select id="run"></select></label>
    <label>@@AG:fields:label-2@@ <select id="what"><option value="cluster">@@AG:fields:option@@</option><option value="speak">@@AG:fields:option-2@@</option></select></label>
    <label><input type="checkbox" id="copies" checked> neighbouring cells</label>
  </div>

  <canvas id="view" width="960" height="720"></canvas>
  <input type="range" id="time" min="0" max="1000" value="@@AG:initial:time@@">
  <div class="row"><button id="play">@@AG:fields:button@@</button><span id="now"></span></div>
  <div class="legend" id="legend"></div>
<div data-material="Speaking sites">Try loading twice, waiting and reversing.</div><div data-receiver="Relative signed activity at the selected training snapshot."></div>
  <canvas id="curve" width="960" height="160"></canvas>
  <p class="dim">@@AG:fields:p-2@@</p>
</main>

<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="passes_data.js"></script>
<script>
(function () {
  var S = window.PASSES || [], $ = function (id) { return document.getElementById(id); };
  var view = $("view"), ctx = view.getContext("2d"), cv = $("curve"), cc = cv.getContext("2d");
  var cur = null, u = 0, yaw = -0.6, pitch = 1.05, timer = null, drag = null;
  var GROUP = ["#2f6fb7", "#d9902f", "#2a9d6f", "#7a5cc4"], LET = "ABCD";
  function css(n) { return PYRO_INK[n] || getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }   // canvases are drawn on the wood board in burnt ink (docs/style/pyro.js), in light and dark mode
  var PYRO_INK = { "--ink": "#3a2210", "--line": "rgba(58,34,16,.3)", "--dim": "rgba(58,34,16,.65)", "--panel": "rgba(58,34,16,.85)" };
  function mix(v) { v = Math.max(-1, Math.min(1, v)); var a = v < 0 ? [47, 111, 183] : [200, 69, 47], g = [143, 149, 156], k = Math.abs(v); return "rgb(" + [0, 1, 2].map(function (i) { return Math.round(g[i] + (a[i] - g[i]) * k); }).join(",") + ")"; }
  function proj(p) {
    var x = p[0], y = p[1], z = (p[2] - 0.9) * 1.0, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x1 = x * cy - y * sy, y1 = x * sy + y * cy, y2 = y1 * cp - z * sp, z2 = y1 * sp + z * cp, s = view.width / 4.6;
    return [view.width / 2 + x1 * s, view.height / 2 - y2 * s, z2, s];
  }
  function state() {                        // positions between two snapshots
    var n = cur.frames.length - 1, a = Math.min(n - 1, Math.floor(u * n)), f = u * n - a, A = cur.frames[a], B = cur.frames[a + 1];
    if (u >= 1) { a = n - 1; f = 1; A = cur.frames[a]; B = cur.frames[n]; }
    var pos = A.pos.map(function (p, i) { return p.map(function (v, k) { return v + (B.pos[i][k] - v) * f; }); });
    var near = f < 0.5 ? A : B;
    return { pos: pos, speak: near.speak, clusters: B.clusters || A.clusters, A: A, B: B, f: f, near: near };
  }
  function draw() {
    if (!cur) return; var W = view.width, H = view.height, st = state(), ink = css("--ink"), what = $("what").value, i, dx, dy;
    ctx.clearRect(0, 0, W, H); ctx.drawImage(Pyro.board(W, H), 0, 0);
    ctx.strokeStyle = css("--line"); ctx.lineWidth = 1.5;
    for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
      var c = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]].map(function (q) { return proj([dx + q[0], dy + q[1], 0]); });
      ctx.beginPath(); ctx.moveTo(c[0][0], c[0][1]); for (i = 1; i < 4; i++) ctx.lineTo(c[i][0], c[i][1]); ctx.closePath(); ctx.stroke();
      if (!dx && !dy) { ctx.globalAlpha = 0.12; ctx.fillStyle = ink; ctx.fill(); ctx.globalAlpha = 1; }
    }
    var list = [];
    for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
      if ((dx || dy) && !$("copies").checked) continue;
      st.pos.forEach(function (p, k) { var q = proj([p[0] + dx, p[1] + dy, p[2]]); list.push({ x: q[0], y: q[1], z: q[2], k: k, main: !dx && !dy, foot: proj([p[0] + dx, p[1] + dy, 0]) }); });
    }
    list.sort(function (a, b) { return a.z - b.z; });
    var smax = Math.max.apply(null, st.speak.map(Math.abs)) || 1, r = W / 4.6 * 0.085;
  HyperReceiver.sample(()=>HyperReceiver.normalize(st.speak),()=>st.pos.map(([x,y,z])=>({x,y,z})));
    list.forEach(function (d) {
      var col = what === "speak" ? mix(st.speak[d.k] / smax) : (st.clusters ? GROUP[st.clusters[d.k]] : "#8f959c");
      ctx.globalAlpha = d.main ? 1 : 0.22;
      if (d.main) { ctx.strokeStyle = ink; ctx.globalAlpha = 0.25; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(d.x, d.y); ctx.lineTo(d.foot[0], d.foot[1]); ctx.stroke(); ctx.globalAlpha = 1; }
      ctx.beginPath(); ctx.arc(d.x, d.y, d.main ? r : r * 0.7, 0, 6.2832); ctx.fillStyle = col; ctx.fill();
      if (d.main) { ctx.lineWidth = 2; ctx.strokeStyle = css("--panel"); ctx.stroke(); if (what === "cluster" && st.clusters) { ctx.fillStyle = "#fff"; ctx.font = "bold " + Math.round(r * 1.1) + "px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(LET[st.clusters[d.k]], d.x, d.y + 1); } }
    });
    ctx.globalAlpha = 1;
    var A = st.A, B = st.B, moving = A.note === "before pass" && B.note === "after pass";
    $("now").textContent = moving ? "Step " + A.step + ": the pass moves the neurons. Error " + A.err.toFixed(1) + "% before, " + B.err.toFixed(1) + "% right after."
      : "Training, step " + Math.round(A.step + (B.step - A.step) * st.f) + ". Error " + A.err.toFixed(1) + "% at step " + A.step + ", " + B.err.toFixed(1) + "% at step " + B.step + ".";
    $("legend").innerHTML = what === "speak" ? '<span><span class="sw" style="background:#c8452f"></span>speaks to excite</span><span><span class="sw" style="background:#2f6fb7"></span>speaks to quiet</span>'
      : (st.clusters ? LET.split("").map(function (l, i) { return '<span><span class="sw" style="background:' + GROUP[i] + '"></span>group ' + l + "</span>"; }).join("") : "<span>No groups yet: the first pass has not happened.</span>");
    curve(st);
  }
  function curve(st) {
    var W = cv.width, H = cv.height, T = cur.frames[cur.frames.length - 1].step || 1, X = function (s) { return 8 + (W - 16) * s / T; }, Y = function (e) { return H - 8 - (H - 16) * Math.min(e, 30) / 30; };
    cc.clearRect(0, 0, W, H); cc.drawImage(Pyro.board(W, H), 0, 0); cc.strokeStyle = css("--line"); cc.lineWidth = 1; cc.beginPath(); cc.moveTo(8, Y(0)); cc.lineTo(W - 8, Y(0)); cc.stroke();
    cur.frames.forEach(function (f) { if (f.note === "after pass") { cc.strokeStyle = "#7a5cc4"; cc.lineWidth = 2; cc.beginPath(); cc.moveTo(X(f.step), 8); cc.lineTo(X(f.step), H - 8); cc.stroke(); } });
    var pts = [[0, cur.frames[0].err]].concat(cur.curve); cur.frames.forEach(function (f) { if (f.note !== "start") pts.push([f.step + (f.note === "after pass" ? 0.5 : 0), f.err]); });
    pts.sort(function (a, b) { return a[0] - b[0]; }); cc.strokeStyle = css("--ink"); cc.lineWidth = 2; cc.beginPath(); pts.forEach(function (p, i) { if (i) cc.lineTo(X(p[0]), Y(p[1])); else cc.moveTo(X(p[0]), Y(p[1])); }); cc.stroke();
    var s = st.A.step + (st.B.step - st.A.step) * st.f; cc.fillStyle = css("--ink"); cc.fillRect(X(s) - 2, 4, 4, H - 8);
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; $("play").textContent = "Play"; } }
  if (!S.length) { $("now").textContent = "No recorded runs were found beside this page."; return; }
  S.forEach(function (s, i) { var e = document.createElement("option"); e.value = i; e.textContent = s.title + " (ends at " + s.final.toFixed(1) + "% wrong)"; $("run").appendChild(e); });
  function load(i) { cur = S[i]; u = 0; $("time").value = 0; draw(); }
  $("run").onchange = function () { stop(); load(+this.value); };
  $("what").onchange = draw; $("copies").onchange = draw;
  $("time").oninput = function () { stop(); u = +this.value / 1000; draw(); };
  $("play").onclick = function () { if (timer) return stop(); if (u >= 1) u = 0; $("play").textContent = "Pause"; timer = setInterval(function () { u = Math.min(1, u + 0.004); $("time").value = Math.round(u * 1000); draw(); if (u >= 1) stop(); }, 40); };
  view.addEventListener("pointerdown", function (e) { drag = [e.clientX, e.clientY, yaw, pitch]; view.setPointerCapture(e.pointerId); view.style.cursor = "grabbing"; });
  view.addEventListener("pointermove", function (e) { if (!drag) return; yaw = drag[2] + (e.clientX - drag[0]) * 0.008; pitch = Math.max(0, Math.min(1.57, drag[3] + (e.clientY - drag[1]) * 0.008)); draw(); });
  view.addEventListener("pointerup", function () { drag = null; view.style.cursor = "grab"; });
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
  load(0);
})();
</script>
<script src="../style/pin.js" data-pin="#view"></script>
</body>
</html>
