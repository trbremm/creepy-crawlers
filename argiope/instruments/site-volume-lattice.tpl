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
  main { max-width:1040px; margin:0 auto; padding:20px 16px 48px; }
  h1 { font-size:22px; margin:0 0 4px; } p { margin:6px 0; } .dim { color:var(--dim); }
  .row { display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; margin:12px 0; }
  select, button { font:inherit; color:var(--ink); background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:5px 9px; }
  button { cursor:pointer; min-width:64px; }
  label { display:flex; gap:6px; align-items:center; }
  .stage { display:grid; grid-template-columns: 1fr 250px; gap:14px; }
  @media (max-width:760px) { .stage { grid-template-columns:1fr; } }
  canvas { background:var(--panel); border:1px solid var(--line); border-radius:8px; width:100%; display:block; touch-action:none; }
  #view { aspect-ratio: 4 / 3; cursor:grab; }
  .side canvas { aspect-ratio: 3 / 2; margin-bottom:4px; }
  .side h2 { font-size:13px; font-weight:600; margin:10px 0 4px; color:var(--dim); }
  #time { width:100%; margin:0; }
  #strip { height:26px; aspect-ratio:auto; border-radius:6px; margin-top:8px; }
  .legend { display:flex; flex-wrap:wrap; gap:4px 14px; font-size:13px; color:var(--dim); margin-top:6px; }
  .sw { display:inline-block; width:11px; height:11px; border-radius:2px; margin-right:5px; vertical-align:-1px; }
  .scale { display:flex; align-items:center; gap:8px; font-size:13px; color:var(--dim); margin-top:8px; }
  .scale i { flex:1; height:10px; border-radius:5px; background:linear-gradient(90deg,#2f6fb7,#c4aa80,#c8452f); }
  #now { font-variant-numeric: tabular-nums; }
.hist{margin:10px 0 12px;padding:10px 14px;border-left:3px solid #b07a3a;background:rgba(176,122,58,.10);border-radius:4px;max-width:78ch}.hist b{color:inherit}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
  <h1>@@AG:fields:h1@@</h1>
  <p class="hist"><b>History (6 December).</b> These memory volumes sit on a fixed flat lattice, and each neuron hears its lattice neighbours, so the lines here are fixed links. The method has since dropped wiring: neurons are points that training places, and their strengths come from one shared distance curve. See the <a href="./">volume viewer</a> for that. On the looping point cloud a stored pattern keeps .95 at 8 times the trained wait (3 of 3 seeds); on this lattice it fell to about .6.</p>
  <p class="dim">@@AG:fields:p@@</p>

  <div class="row">
    <label>@@AG:fields:label@@ <select id="scene"></select></label>
    <label>@@AG:fields:label-2@@ <select id="what"></select></label>
    <label><input type="checkbox" id="links" checked> links</label>
  </div>
  <p id="note" class="dim"></p>

  <div class="stage">
    <div>
      <canvas id="view" width="1040" height="780"></canvas>
      <div class="scale"><span id="lo">-1</span><i></i><span id="hi">+1</span></div>
    </div>
    <div class="side">
<div data-material="Lattice sample">Try loading twice, waiting and reversing.</div><div data-receiver="Current colour values in site order, scaled to their peak."></div>
      <h2>@@AG:fields:h2@@</h2><canvas id="tgt" width="500" height="333"></canvas>
      <h2>@@AG:fields:h2-2@@</h2><canvas id="ans" width="500" height="333"></canvas>
      <p id="score" class="dim"></p>
    </div>
  </div>

  <canvas id="strip" width="1040" height="26"></canvas>
  <input type="range" id="time" min="0" max="1" value="@@AG:initial:time@@">
  <div class="row">
    <button id="play">@@AG:fields:button@@</button>
    <span id="now"></span>
  </div>
  <div class="legend">
    <span><span class="sw" style="background:#2a9d6f"></span>pattern shown with the store signal</span>
    <span><span class="sw" style="background:#8f959c"></span>gap, nothing shown</span>
    <span><span class="sw" style="background:#d9902f"></span>another pattern shown without the store signal (to ignore)</span>
    <span><span class="sw" style="background:#7a5cc4"></span>recall signal</span>
  </div>
  <p class="dim" style="margin-top:18px">@@AG:fields:p-2@@</p>
</main>

<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="scene_pat_near_1.js"></script>
<script src="scene_pat_solo_1.js"></script>
<script src="scene_pat_axes_1.js"></script>
<script src="scene_bits_two_1.js"></script>
<script>
(function () {
  var S = window.SCENES || [], $ = function (id) { return document.getElementById(id); };
  var view = $("view"), ctx = view.getContext("2d"), strip = $("strip"), sctx = strip.getContext("2d");
  var cur = null, t = 0, yaw = -0.5, pitch = 1.0, timer = null, drag = null;
  var KIND = { A: "#2a9d6f", B: "#2a9d6f", ".": "#8f959c", D: "#d9902f", R: "#7a5cc4" };
  var KNAME = { A: "pattern shown with the store signal", B: "new pattern with the store signal", ".": "gap", D: "a pattern to ignore is shown", R: "recall signal" };

  function colour(v) {                     // -1 .. 1 -> blue, grey, red
    v = Math.max(-1, Math.min(1, v)); var a = v < 0 ? [47, 111, 183] : [200, 69, 47], g = [143, 149, 156], k = Math.abs(v);
    return "rgb(" + [0, 1, 2].map(function (i) { return Math.round(g[i] + (a[i] - g[i]) * k); }).join(",") + ")";
  }
  function css(name) { return PYRO_INK[name] || getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }   // canvases are drawn on the wood board in burnt ink (docs/style/pyro.js), in light and dark mode
  var PYRO_INK = { "--ink": "#3a2210", "--line": "rgba(58,34,16,.3)", "--dim": "rgba(58,34,16,.65)", "--panel": "rgba(58,34,16,.85)" };

  function options() {
    var w = $("what"), keep = w.value, nch = cur.frames[0].act.length, list = [["answer", "answer if asked now"], ["error", "error of that answer"], ["shown", "what the neuron is shown"]];
    for (var c = 0; c < nch; c++) list.push(["act" + c, "activity number " + (c + 1)]);
    list.push(["heard", "how loud its neighbours are"]);
    w.innerHTML = ""; list.forEach(function (o) { var e = document.createElement("option"); e.value = o[0]; e.textContent = o[1]; w.appendChild(e); });
    if (list.some(function (o) { return o[0] === keep; })) w.value = keep;
  }
  function values() {
    var f = cur.frames[t], k = $("what").value, sc = cur.scale;
    if (k === "answer") return f.answer.map(function (v) { return v / sc; });
    if (k === "error") return f.answer.map(function (v, i) { return (v - cur.target[i]) / sc; });
    if (k === "shown") return f.shown.map(function (v) { return v / sc; });
    if (k === "heard") return f.heard.map(function (v) { return cur.hmax ? v / cur.hmax : 0; });
    return f.act[+k.slice(3)];
  }
  function project(p) {
    var x = p[0] - cur.mid[0], y = p[1] - cur.mid[1], z = (p[2] - cur.mid[2]) * 1.6, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x1 = x * cy - y * sy, y1 = x * sy + y * cy, y2 = y1 * cp - z * sp, z2 = y1 * sp + z * cp, s = view.width / (cur.span * 1.25);
    return [view.width / 2 + x1 * s, view.height / 2 - y2 * s, z2, s];
  }
  function draw() {
    if (!cur) return;
    var W = view.width, H = view.height, ink = css("--ink"), v = values(), pts = cur.pos.map(project);
  HyperReceiver.sample(()=>HyperReceiver.normalize(v),
    ()=>cur.pos.map(([x,y,z])=>({x:2*x/cur.span,y:2*y/cur.span,z:2*z/cur.span})));
    ctx.clearRect(0, 0, W, H); ctx.drawImage(Pyro.board(W, H), 0, 0);
    if ($("links").checked && cur.hmax) {
      ctx.strokeStyle = ink;
      cur.links.forEach(function (l) {
        var a = pts[l[0]], b = pts[l[1]]; ctx.globalAlpha = Math.min(0.75, 0.06 + 0.7 * l[2] / cur.wmax); ctx.lineWidth = 0.6 + 3.2 * l[2] / cur.wmax;
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      });
      ctx.globalAlpha = 1;
    }
    var order = pts.map(function (_, i) { return i; }).sort(function (a, b) { return pts[a][2] - pts[b][2]; }), r = Math.max(6, pts[0][3] * 0.24);
    order.forEach(function (i) {
      ctx.beginPath(); ctx.arc(pts[i][0], pts[i][1], r, 0, 6.2832); ctx.fillStyle = colour(v[i]); ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = css("--panel"); ctx.stroke();
    });
    flat($("tgt"), cur.target.map(function (x) { return x / cur.scale; })); flat($("ans"), cur.frames[t].answer.map(function (x) { return x / cur.scale; }));
    var f = cur.frames[t], err = 0, tot = 0, right = 0;
    f.answer.forEach(function (a, i) { err += (a - cur.target[i]) * (a - cur.target[i]); tot += cur.target[i] * cur.target[i]; if ((a > 0) === (cur.target[i] > 0)) right++; });
    $("score").textContent = cur.bits ? right + " of " + cur.target.length + " neurons would answer right" : "Share of the pattern kept: " + (1 - err / tot).toFixed(2);
    $("now").textContent = "Step " + (t + 1) + " of " + cur.frames.length + ": " + KNAME[f.kind];
    var k = $("what").value; $("lo").textContent = k === "heard" ? "" : "low / off"; $("hi").textContent = k === "heard" ? "loud" : "high / on";
    drawStrip();
  }
  function flat(cv, v) {                    // looking straight down on the volume
    var c = cv.getContext("2d"), W = cv.width, H = cv.height, s = Math.min(W / (cur.ext[0] + 1.6), H / (cur.ext[1] + 1.6)), r = Math.max(3, s * 0.36);
    c.clearRect(0, 0, W, H); c.drawImage(Pyro.board(W, H), 0, 0);
    cur.pos.forEach(function (p, i) { c.beginPath(); c.arc(W / 2 + (p[0] - cur.mid[0]) * s, H / 2 + (p[1] - cur.mid[1]) * s, r * (p[2] > 0.3 ? 0.7 : 1), 0, 6.2832); c.fillStyle = colour(v[i]); c.fill(); });
  }
  function drawStrip() {
    var n = cur.frames.length, W = strip.width, H = strip.height; sctx.clearRect(0, 0, W, H); sctx.drawImage(Pyro.board(W, H), 0, 0);
    cur.frames.forEach(function (f, i) { sctx.fillStyle = KIND[f.kind]; sctx.fillRect(i * W / n, 0, W / n - 1, H); });
    sctx.fillStyle = css("--ink"); sctx.fillRect((t + 0.5) * W / n - 2, 0, 4, H);
  }
  function load(i) {
    cur = S[i]; var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    cur.pos.forEach(function (p) { for (var k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); } });
    cur.mid = lo.map(function (v, k) { return (v + hi[k]) / 2; }); cur.ext = lo.map(function (v, k) { return hi[k] - v; }); cur.span = Math.max(cur.ext[0], cur.ext[1]) + 1;
    cur.wmax = cur.links.reduce(function (m, l) { return Math.max(m, l[2]); }, 0.001);
    cur.hmax = 0; cur.frames.forEach(function (f) { f.heard.forEach(function (h) { cur.hmax = Math.max(cur.hmax, h); }); });
    cur.scale = cur.bits ? 1 : 2;
    t = 0; $("time").max = cur.frames.length - 1; $("time").value = 0; $("note").textContent = cur.note; options(); draw();
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; $("play").textContent = "Play"; } }

  if (!S.length) { $("note").textContent = "No recorded volumes were found beside this page."; return; }
  S.forEach(function (s, i) { var e = document.createElement("option"); e.value = i; e.textContent = s.title; $("scene").appendChild(e); });
  $("scene").onchange = function () { stop(); load(+this.value); };
  $("what").onchange = draw; $("links").onchange = draw;
  $("time").oninput = function () { stop(); t = +this.value; draw(); };
  $("play").onclick = function () {
    if (timer) return stop();
    if (t >= cur.frames.length - 1) t = 0;
    $("play").textContent = "Pause";
    timer = setInterval(function () { if (t >= cur.frames.length - 1) return stop(); t++; $("time").value = t; draw(); }, 140);
  };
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
