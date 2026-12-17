<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>


<style>
/* VOICE: lab bench notes; plain, exact, numbers with units.
   IDEA: the camera's live window: two rings of tiny shared rules settle onto the dish rim and the pupil, and keep a stage homography honest.
   PICTURE: the synthetic camera frame, large, with stored homography (dashed), corrected homography (dotted) and the living rings.
   COLOUR and TYPE: control room: steel panel, black camera field; teal ring, amber stored, orange corrected, red bumps. Inter Tight + Inter.
   LAYOUT: title; camera beside live readouts; controls; error chart; paste-your-homography; how it works. */
:root{color-scheme:light dark;--bg:light-dark(#d5dbe0,#16191c);--panel:light-dark(#e9edf0,#1f2327);--ink:light-dark(#0e1114,#eef1f3);--mute:light-dark(#4b5561,#9aa5af);--line:light-dark(#b9c2ca,#323940);--ring:#18b3a4;--bump:#e8251a}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(20px,3.5vw,48px) max(4vw,14px);max-width:1240px;margin:0 auto}
h1{font:700 clamp(28px,4vw,44px)/1.05 "Inter Tight",Inter,sans-serif;margin:0 0 8px;text-wrap:balance;max-width:26ch}
h2{font:600 20px/1.2 "Inter Tight",Inter,sans-serif;margin:22px 0 8px}
p{margin:0 0 10px;max-width:70ch}.mute{color:var(--mute)}.small{font-size:14px}
.top{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:16px;margin-top:16px}
@media(max-width:820px){.top{grid-template-columns:minmax(0,1fr)}}
.cam{background:#000;border-radius:10px;border:1px solid var(--line);overflow:hidden;position:relative}
.cam canvas{display:block;width:100%;aspect-ratio:4/3;cursor:crosshair;touch-action:none}
.cam .hud{position:absolute;left:10px;bottom:8px;right:10px;display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:#cfd6dc}
.key{display:inline-flex;align-items:center;gap:6px}.sw{width:18px;height:0;border-top:2px solid}
.flag{position:absolute;top:10px;left:10px;right:10px;background:rgba(232,37,26,.9);color:#fff;border-radius:6px;padding:6px 10px;font-size:14px}
.side{display:grid;gap:10px;align-content:start}
.read{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.read h3{font:600 15px/1.2 "Inter Tight",Inter,sans-serif;margin:0 0 6px}
.rows{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:2px 12px;font-size:14px;font-variant-numeric:tabular-nums}
.rows b{font-weight:600;text-align:right;white-space:nowrap}.rows span.h{color:var(--mute);font-size:13px;text-align:right}
.ctl{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
button{font:600 15px Inter,sans-serif;min-height:44px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
button.bump{background:var(--bump);color:#fff;border-color:var(--bump)}
button:focus-visible,textarea:focus-visible,input:focus-visible{outline:3px solid var(--ring);outline-offset:2px}
.fig{position:relative;height:200px;background:var(--panel);border:1px solid var(--line);border-radius:10px;margin-top:14px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%}
.paste{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:14px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
@media(max-width:700px){.paste{grid-template-columns:minmax(0,1fr)}}
textarea{width:100%;min-height:110px;font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
label{font-size:14px;display:block;margin:6px 0 2px}input[type=number]{font:16px Inter,sans-serif;width:100%;min-height:44px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.dir{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
ul{padding-left:1.2em;margin:6px 0}li{margin:4px 0;max-width:75ch}
</style>
</head>
<body><style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a><a href="../journal/index.html#material-4" style="display:inline-block;margin:10px;color:inherit">Material toys</a>
<div class="band">
  <h1>@@AG:fields:h1@@</h1>
  <p class="mute">@@AG:fields:p@@</p>
  <div class="top">
    <div class="cam">
      <canvas id="cv" width="640" height="480" aria-label="Synthetic camera frame with the dish rim and objective pupil, the homography predictions and the living rings"></canvas>
      <div class="flag" id="flag" hidden></div>
      <div class="hud"><span class="key"><i class="sw" style="border-color:#ffb400;border-top-style:dashed"></i>stored homography</span><span class="key"><i class="sw" style="border-color:#ff7a1a;border-top-style:dotted"></i>corrected</span><span class="key"><i class="sw" style="border-color:#18b3a4"></i>living ring</span><span class="key" id="truthKey" hidden><i class="sw" style="border-color:#fff"></i>truth</span></div>
    </div>
    <div class="side">
<div data-material="Two yielding contours">Bump the door. Each contour resists its recent radial steps.</div><label><input id="returnBend" type="checkbox" checked> Feed bend back into the next step</label><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script>
function materialGain() {return document.getElementById('returnBend').checked ? 1 : 0}
</script>

      <div class="read"><h3>@@AG:fields:h3@@</h3><div class="rows" id="errRows"></div></div>
      <div class="read"><h3>@@AG:fields:h3-2@@</h3><div class="rows" id="corRows"></div>
        <p class="small mute" style="margin:6px 0 0">@@AG:fields:p-2@@</p></div>
      <div class="read small" id="status"></div>
    </div>
  </div>
  <div class="ctl">
    <button id="bumpB" class="bump">@@AG:fields:button@@</button>
    <button id="moveB">@@AG:fields:button-2@@</button>
    <button id="autoB" aria-pressed="true">@@AG:fields:button-3@@</button>
    <button id="zB">@@AG:fields:button-4@@</button>
    <button id="startB" aria-pressed="true">@@AG:fields:button-5@@</button>
    <button id="nbB" aria-pressed="true">@@AG:fields:button-6@@</button>
    <button id="cfB" aria-pressed="true">@@AG:fields:button-7@@</button>
    <button id="slowB" aria-pressed="false">@@AG:fields:button-8@@</button>
    <button id="truthB" aria-pressed="false">@@AG:fields:button-9@@</button>
  </div>
  <p class="small mute" style="margin-top:8px">@@AG:fields:p-3@@</p>
  <div class="fig"><canvas id="ch" aria-label="Dish centre error over the last 20 seconds"></canvas></div>
  <p class="small mute" style="margin-top:6px">@@AG:fields:p-4@@ <span style="color:#ffb400">stored homography</span>, <span style="color:#ff7a1a">corrected</span>, <span style="color:#18b3a4">ring</span>. Red ticks are door bumps.</p>

  <h2>@@AG:fields:h2@@</h2>
  <div class="paste">
    <div>
      <label for="hIn">@@AG:fields:label@@</label>
      <textarea id="hIn" spellcheck="false"></textarea>
      <div class="dir" role="group" aria-label="Direction of the matrix">
        <button id="dirSI" aria-pressed="true">@@AG:fields:button-10@@</button><button id="dirIS" aria-pressed="false">@@AG:fields:button-11@@</button>
      </div>
    </div>
    <div>
      <label for="wIn">@@AG:fields:label-2@@</label><input id="wIn" type="number" value="@@AG:initial:wIn@@" min="16">
      <label for="hgIn">@@AG:fields:label-3@@</label><input id="hgIn" type="number" value="@@AG:initial:hgIn@@" min="16">
      <div class="ctl"><button id="applyB">@@AG:fields:button-12@@</button><button id="resetB">@@AG:fields:button-13@@</button></div>
      <p class="small mute" id="hMsg" style="margin-top:8px"></p>
    </div>
  </div>
  <p class="small mute" style="margin-top:6px">@@AG:fields:p-5@@</p>

  <h2>@@AG:fields:h2-2@@</h2>
  <ul class="small">
    <li><b>The world.</b> The stage reports X and Y exactly; the stored homography maps them to pixels (the example has 1.6° rotation, 1.5% shear and slight perspective). The truth adds a drift transform about the image centre: door bumps shift the camera by about 2–3 px and twist and scale it by a fraction of a percent, plus slow wander. Z only moves within ±100 µm: it changes focus (blur) and magnification by at most 0.3%.</li>
    <li><b>A living ring.</b> Its 32 cells start on the predicted contour: the dish circle pushed through the (corrected) homography, so an ellipse if the matrix has perspective. Every cell reads 9 brightness values along the contour's normal (−4 to +4 px), normalised, plus how far it sits from its two neighbours and its own confidence; it outputs a step along the normal (up to 2 px) and a new confidence. After each step a weighted least-squares fit finds the shift, rotation and scale that carry the predicted contour onto the cells. 10 steps per frame.</li>
    <li><b>Training.</b> Evolution strategies on random frames (random drift, stage position, focus, glare on half, noise), starting at the stored homography. 3 seeds per ring, 250 generations, about 80 s each. On 300 test frames: dish centre error 3.98 px (median, stored) → 0.05–0.06 px; pupil 1.74 → 0.07–0.08 px; all 3 seeds. Here neighbours and confidence matter: without them the radius error roughly doubles to triples (e.g. dish 0.06–0.08 → 0.12–0.33 px, or 0.37–0.42 px without confidence).</li>
    <li><b>The correction.</b> Each frame gives one pair: where the corrected homography predicts the dish centre, and where the ring found it. A recursive least-squares fit of a similarity transform (shift, rotation, scale about the image centre) on those pairs, with slow forgetting, is composed on top of the stored homography. The rings then start from the corrected prediction. If the pairs stop fitting a similarity (leftover error above 0.5 px), the page flags that the homography itself may need recalibrating.</li>
    <li><b>Limits.</b> Synthetic frames: ideal circles, no dust or real objective reflections. The dish ring measures the centre of the imaged ellipse, which under perspective is not exactly the image of the dish's centre; for microscope-like matrices this is far below 0.01 px.</li>
  </ul>
</div>
<script>// Synthetic microscope view + "living rings" that correct a stale calibration.
// Camera image W x H (grey, 0..1). Two shapes in different planes:
//   pupil: the objective's aperture, fixed to the camera optics (bright, streaky, dark centre). Drifts slowly; a door bump
//          can shift the optics against the sensor by a little.
//   dish:  the rim of a sample dish on an XY/Z stage (double wall). Its image position follows the stage through a
//          calibration; a door bump shifts the camera against the stage, so the dish image moves while the stage
//          readout does not; Z changes defocus (blur), magnification, and a small sideways shift (stage axis not plumb).
// A calibration predicts both circles from the stage readout but knows nothing about bumps, drift, tilt or the true
// magnification change. Each living ring: N cells on a circle, one shared tiny rule per ring type.
(function (root) {
'use strict';
const W = 160, H = 120;
function rngf(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function gauss(r) { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }
const sm = (x, s) => 1 / (1 + Math.exp(-x / Math.max(0.35, s)));          // soft step with blur width s (px)
const ridge = (x, s) => Math.exp(-0.5 * (x / Math.max(0.6, s)) ** 2);        // thin bright line blurred to width s

// ---- the true optical state of one frame ----
// st: { pupil: {x, y, r, blur}, dish: {x, y, r, blur}, glare: {a, w, k} | null, noise, seed }
function render(st, out) {
  const img = out || new Float32Array(W * H), P = st.pupil, D = st.dish, rn = rngf(st.seed || 1);
  const gl = st.glare;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const x = i + 0.5, y = j + 0.5;
    let v = 0.06 + 0.04 * (1 - ((x - W / 2) ** 2 + (y - H / 2) ** 2) / (W * W / 2));        // dark field + vignette
    // dish: double wall (outer rim at r, inner at r - 3.2), a little brighter inside
    let dd, sd = D.blur;
    if (D.Hinv) { const q = D.Hinv, w = q[6] * x + q[7] * y + q[8], u = (q[0] * x + q[1] * y + q[2]) / w, v = (q[3] * x + q[4] * y + q[5]) / w;
      dd = Math.hypot(u - D.sx, v - D.sy) * D.pxPerUnit; }                  // distance measured on the stage plane, in image px
    else dd = Math.hypot(x - D.x, y - D.y);
    v += 0.05 * (1 - sm(dd - D.r, sd)) + 0.32 * ridge(dd - D.r, sd) + 0.2 * ridge(dd - (D.r - 3.2), sd);
    if (gl) { const a = Math.atan2(y - D.y, x - D.x), da = Math.atan2(Math.sin(a - gl.a), Math.cos(a - gl.a)); v += gl.k * Math.exp(-0.5 * (da / gl.w) ** 2) * ridge(dd - D.r + 1, sd + 1.5); }
    // pupil: bright lens disc with radial streaks and a dark centre, fixed to the optics
    const dp = Math.hypot(x - P.x, y - P.y), ap = Math.atan2(y - P.y, x - P.x), sp = P.blur, inP = 1 - sm(dp - P.r, sp);
    const streak = 0.09 * Math.sin(9 * ap + 1.3) + 0.06 * Math.sin(23 * ap) + 0.05 * Math.sin(dp * 0.9);
    v += inP * (0.28 + streak) * (0.55 + 0.45 * sm(dp - 0.38 * P.r, 1.2)) + 0.12 * ridge(dp - P.r, sp);
    img[j * W + i] = Math.max(0, Math.min(1, v + st.noise * gauss(rn)));
  }
  return img;
}
function sample(img, x, y) {                     // bilinear, clamped
  x -= 0.5; y -= 0.5; const i = Math.max(0, Math.min(W - 2, Math.floor(x))), j = Math.max(0, Math.min(H - 2, Math.floor(y))), fx = Math.max(0, Math.min(1, x - i)), fy = Math.max(0, Math.min(1, y - j));
  const a = img[j * W + i], b = img[j * W + i + 1], c = img[(j + 1) * W + i], d = img[(j + 1) * W + i + 1];
  return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy;
}

// ---- the living ring ----
// Rule (shared by every cell of a ring): inputs = 9 intensities along the cell's own radial line (offsets -4..+4 px,
// normalised by their own mean and spread), the gap to its two neighbours' average radius, its current confidence, bias.
// Hidden 8 tanh units; outputs: radial step (up to +-2 px) and confidence (0..1). 12*8 + 9*2 = 114 numbers.
const NI = 12, NH = 8, NPAR = NI * NH + (NH + 1) * 2, OFFS = [-4, -3, -2, -1, 0, 1, 2, 3, 4];
class Ring {
  constructor(n = 32) { this.n = n; }
  start(cx, cy, r) { this.cx = cx; this.cy = cy; this.R = r; this.off = new Float64Array(this.n); this.conf = new Float64Array(this.n).fill(0.5); this.lastStep = new Float64Array(this.n); }
  pts() { const out = []; for (let i = 0; i < this.n; i++) { const a = 2 * Math.PI * i / this.n, r = this.R + this.off[i]; out.push([this.cx + r * Math.cos(a), this.cy + r * Math.sin(a)]); } return out; }
  step(img, th, opt = {}) {
    const n = this.n, x = new Float64Array(NI), steps = new Float64Array(n), confs = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = 2 * Math.PI * i / n, ca = Math.cos(a), sa = Math.sin(a), r = this.R + this.off[i];
      let m = 0; for (let k = 0; k < 9; k++) { x[k] = sample(img, this.cx + (r + OFFS[k]) * ca, this.cy + (r + OFFS[k]) * sa); m += x[k]; }
      m /= 9; let s = 0; for (let k = 0; k < 9; k++) s += (x[k] - m) ** 2; s = Math.sqrt(s / 9) + 0.02; for (let k = 0; k < 9; k++) x[k] = (x[k] - m) / s;
      const nb = (this.off[(i + n - 1) % n] + this.off[(i + 1) % n]) / 2 - this.off[i];
      x[9] = opt.noNeighbours ? 0 : Math.max(-3, Math.min(3, nb / 2)); x[10] = this.conf[i]; x[11] = 1;
      let o0 = th[NI * NH + NH], o1 = th[NI * NH + 2 * NH + 1];
      for (let h = 0; h < NH; h++) { let z = 0; for (let k = 0; k < NI; k++) z += th[h * NI + k] * x[k]; z = Math.tanh(z); o0 += th[NI * NH + h] * z; o1 += th[NI * NH + NH + 1 + h] * z; }
      steps[i] = 2 * Math.tanh(o0); confs[i] = 1 / (1 + Math.exp(-o1));
    }
    for (let i = 0; i < n; i++) { this.off[i] += steps[i]; this.conf[i] = opt.noConfidence ? 1 : confs[i]; this.lastStep[i] = steps[i]; }
    this.refit();
  }
  refit() {                                        // weighted algebraic circle fit (Kasa); cells keep their residuals
    const P = this.pts(), w = Array.from(this.conf, c => c + 1e-3); let sw = 0, mx = 0, my = 0;
    for (let i = 0; i < this.n; i++) { sw += w[i]; mx += w[i] * P[i][0]; my += w[i] * P[i][1]; } mx /= sw; my /= sw;
    let suu = 0, svv = 0, suv = 0, suuu = 0, svvv = 0, suvv = 0, svuu = 0;
    for (let i = 0; i < this.n; i++) { const u = P[i][0] - mx, v = P[i][1] - my, q = w[i]; suu += q * u * u; svv += q * v * v; suv += q * u * v; suuu += q * u * u * u; svvv += q * v * v * v; suvv += q * u * v * v; svuu += q * v * u * u; }
    const det = suu * svv - suv * suv; if (Math.abs(det) < 1e-9) return;
    const b1 = 0.5 * (suuu + suvv), b2 = 0.5 * (svvv + svuu), uc = (b1 * svv - b2 * suv) / det, vc = (suu * b2 - suv * b1) / det;
    const cx = mx + uc, cy = my + vc, R = Math.sqrt(uc * uc + vc * vc + (suu + svv) / sw);
    if (!isFinite(R) || R < 3 || R > 200) return;
    // re-express every cell around the new centre: its radius along its own angle, minus the new mean radius
    const newOff = new Float64Array(this.n);
    for (let i = 0; i < this.n; i++) { const a = 2 * Math.PI * i / this.n, ca = Math.cos(a), sa = Math.sin(a), dx = P[i][0] - cx, dy = P[i][1] - cy; newOff[i] = dx * ca + dy * sa - R; }
    for (let i = 0; i < this.n; i++) newOff[i] = Math.max(-6, Math.min(6, newOff[i] * 0.85));     // residuals decay: the ring stays a ring
    this.cx = cx; this.cy = cy; this.R = R; this.off = newOff;
  }
}

// ---- the world: stage, Z, door bumps, drift, and the calibration that ignores them ----
class World {
  constructor(seed = 1) {
    this.r = rngf(seed); this.t = 0;
    this.stage = { x: 0, y: 0, z: 0 }; this.goal = { x: 0, y: 0, z: 0 };
    this.cam = { x: 0, y: 0 };      // camera vs stage (door bumps, slow drift): moves the dish image
    this.opt = { x: 0, y: 0 };      // optics vs sensor: moves the pupil image a little
    this.tiltX = 0.9; this.tiltY = -0.6;   // px of sideways image shift per unit Z (stage axis not plumb); unknown to calibration
    this.magPerZ = 0.035;           // true radius change per unit Z; the calibration believes 0.02
    this.glare = null; this.seed = 1;
  }
  bump(k = 1) { const r = this.r; this.cam.x += gauss(r) * 2.2 * k; this.cam.y += gauss(r) * 2.2 * k; this.opt.x += gauss(r) * 0.8 * k; this.opt.y += gauss(r) * 0.8 * k; }
  tick(dt = 1) {
    const r = this.r; this.t += dt;
    for (const k of ['x', 'y', 'z']) this.stage[k] += (this.goal[k] - this.stage[k]) * 0.08 * dt;
    this.cam.x += 0.01 * gauss(r) * dt; this.cam.y += 0.01 * gauss(r) * dt; this.opt.x += 0.004 * gauss(r) * dt; this.opt.y += 0.004 * gauss(r) * dt;
  }
  state(noise = 0.03) {                            // the truth that the camera sees
    const s = this.stage, zf = s.z;
    return {
      pupil: { x: 80 + this.opt.x, y: 60 + this.opt.y, r: 22, blur: 1.0 },
      dish: { x: 80 + s.x + this.cam.x + this.tiltX * zf, y: 60 + s.y + this.cam.y + this.tiltY * zf, r: 44 * (1 + this.magPerZ * zf), blur: 0.8 + 1.6 * Math.abs(zf) },
      glare: this.glare, noise, seed: (this.seed = (this.seed * 1664525 + 1013904223) >>> 0)
    };
  }
  calib() {                                       // what the stored calibration predicts from the stage readout
    const s = this.stage; return { pupil: { x: 80, y: 60, r: 22 }, dish: { x: 80 + s.x, y: 60 + s.y, r: 44 * (1 + 0.02 * s.z) } };
  }
}

// ---- random training scenes: calibrations that are off by bumps, drift, tilt and magnification ----
function randomScene(r) {
  const z = (r() * 2 - 1) * 1.6, sx = (r() * 2 - 1) * 12, sy = (r() * 2 - 1) * 8;
  const cam = [gauss(r) * 3.5, gauss(r) * 3.5], opt = [gauss(r) * 1.5, gauss(r) * 1.5];
  const st = {
    pupil: { x: 80 + opt[0], y: 60 + opt[1], r: 22 * (1 + gauss(r) * 0.02), blur: 0.7 + r() * 0.8 },
    dish: { x: 80 + sx + cam[0] + 0.9 * z, y: 60 + sy + cam[1] - 0.6 * z, r: 44 * (1 + 0.035 * z), blur: 0.8 + 1.6 * Math.abs(z) },
    glare: r() < 0.5 ? { a: r() * 2 * Math.PI, w: 0.2 + r() * 0.4, k: 0.4 + r() * 0.5 } : null, noise: 0.015 + r() * 0.04, seed: (r() * 1e9) >>> 0
  };
  // the prior: the stored calibration applied to the (precise) stage readout. Its errors come only from what it does not
  // know: camera bumps and drift, optics drift, the stage's Z tilt and the true magnification change with Z.
  const cal = { pupil: { x: 80, y: 60, r: 22 }, dish: { x: 80 + sx, y: 60 + sy, r: 44 * (1 + 0.02 * z) } };
  return { st, cal };
}


// ---------- homographies (row-major 3x3) ----------
const Hm = {
  apply(H, x, y) { const w = H[6] * x + H[7] * y + H[8]; return [(H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w]; },
  mul(A, B) { const C = new Array(9).fill(0); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) C[3 * i + j] += A[3 * i + k] * B[3 * k + j]; return C; },
  inv(M) { const [a, b, c, d, e, f, g, h, i] = M, A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    return [A / det, -(b * i - c * h) / det, (b * f - c * e) / det, B / det, (a * i - c * g) / det, -(a * f - c * d) / det, C / det, -(a * h - b * g) / det, (a * e - b * d) / det]; },
  sim(a, b, tx, ty) { return [a, -b, tx, b, a, ty, 0, 0, 1]; },              // x' = a x - b y + tx, y' = b x + a y + ty
  about(M, cx, cy) { return Hm.mul(Hm.mul([1, 0, cx, 0, 1, cy, 0, 0, 1], M), [1, 0, -cx, 0, 1, -cy, 0, 0, 1]); }
};
// the stored calibration: stage units -> image px, with a little rotation, shear and perspective (as a real fit would have)
const H_STORED = (() => { const s = 4.0, th = 1.6 * Math.PI / 180, sh = 0.015;
  return [s * Math.cos(th), -s * Math.sin(th) + s * sh, 80, s * Math.sin(th), s * Math.cos(th), 60, 0.0012, -0.0008, 1]; })();

// ---------- contour ring: cells on a predicted contour, moving along its normals; fits a similarity transform ----------
class ContourRing {
  constructor(n = 32) { this.n = n; }
  start(q, cx, cy) {                // q: n predicted contour points (image px), (cx, cy): predicted centre
    this.q = q.map(p => p.slice()); this.c0 = [cx, cy]; const n = this.n;
    this.nrm = q.map((p, i) => { const a = q[(i + n - 1) % n], b = q[(i + 1) % n], tx = b[0] - a[0], ty = b[1] - a[1], L = Math.hypot(tx, ty) || 1; let nx = ty / L, ny = -tx / L;
      if (nx * (p[0] - cx) + ny * (p[1] - cy) < 0) { nx = -nx; ny = -ny; } return [nx, ny]; });
    this.T = [1, 0, 0, 0]; this.off = new Float64Array(n); this.conf = new Float64Array(n).fill(0.5); this.update();
  }
  tf(p) { const [a, b, tx, ty] = this.T; return [a * p[0] - b * p[1] + tx, b * p[0] + a * p[1] + ty]; }
  tn(v) { const [a, b] = this.T, L = Math.hypot(a, b); return [(a * v[0] - b * v[1]) / L, (b * v[0] + a * v[1]) / L]; }
  update() { const c = this.tf(this.c0), L = Math.hypot(this.T[0], this.T[1]); this.cx = c[0]; this.cy = c[1]; this.scale = L; }
  pts() { return this.q.map((p, i) => { const b = this.tf(p), m = this.tn(this.nrm[i]); return [b[0] + this.off[i] * m[0], b[1] + this.off[i] * m[1]]; }); }
  step(img, th, opt = {}) {
    const n = this.n, x = new Float64Array(NI), P = this.pts(), st = new Float64Array(n), cf = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const m = this.tn(this.nrm[i]); let mean = 0;
      for (let k = 0; k < 9; k++) { x[k] = sample(img, P[i][0] + OFFS[k] * m[0], P[i][1] + OFFS[k] * m[1]); mean += x[k]; }
      mean /= 9; let s = 0; for (let k = 0; k < 9; k++) s += (x[k] - mean) ** 2; s = Math.sqrt(s / 9) + 0.02; for (let k = 0; k < 9; k++) x[k] = (x[k] - mean) / s;
      const nb = (this.off[(i + n - 1) % n] + this.off[(i + 1) % n]) / 2 - this.off[i];
      x[9] = opt.noNeighbours ? 0 : Math.max(-3, Math.min(3, nb / 2)); x[10] = this.conf[i]; x[11] = 1;
      let o0 = th[NI * NH + NH], o1 = th[NI * NH + 2 * NH + 1];
      for (let h = 0; h < NH; h++) { let z = 0; for (let k = 0; k < NI; k++) z += th[h * NI + k] * x[k]; z = Math.tanh(z); o0 += th[NI * NH + h] * z; o1 += th[NI * NH + NH + 1 + h] * z; }
      st[i] = 2 * Math.tanh(o0); cf[i] = 1 / (1 + Math.exp(-o1));
    }
    const drag=HyperBench.bank(this,st.map(v=>Math.tanh(v/2)));
    for (let i = 0; i < n; i++) { this.off[i] += st[i] - .2*materialGain()*drag[i]; this.conf[i] = opt.noConfidence ? 1 : cf[i]; }
    this.refit();
  }
  refit() {                          // weighted least squares similarity mapping predicted points q_i onto the cells
    const P = this.pts(), w = Array.from(this.conf, c => c + 1e-3), n = this.n; let sw = 0, qx = 0, qy = 0, px = 0, py = 0;
    for (let i = 0; i < n; i++) { sw += w[i]; qx += w[i] * this.q[i][0]; qy += w[i] * this.q[i][1]; px += w[i] * P[i][0]; py += w[i] * P[i][1]; }
    qx /= sw; qy /= sw; px /= sw; py /= sw; let sxx = 0, sab = 0, sba = 0;
    for (let i = 0; i < n; i++) { const ux = this.q[i][0] - qx, uy = this.q[i][1] - qy, vx = P[i][0] - px, vy = P[i][1] - py; sxx += w[i] * (ux * ux + uy * uy); sab += w[i] * (ux * vx + uy * vy); sba += w[i] * (ux * vy - uy * vx); }
    const a = sab / sxx, b = sba / sxx; if (!isFinite(a) || Math.hypot(a, b) < 0.5 || Math.hypot(a, b) > 2) return;
    const T = [a, b, px - (a * qx - b * qy), py - (b * qx + a * qy)];
    const newOff = new Float64Array(n); this.T = T;
    for (let i = 0; i < n; i++) { const base = this.tf(this.q[i]), m = this.tn(this.nrm[i]); newOff[i] = Math.max(-6, Math.min(6, ((P[i][0] - base[0]) * m[0] + (P[i][1] - base[1]) * m[1]) * 0.85)); }
    this.off = newOff; this.update();
  }
}
function circlePts(n, cx, cy, r, H) { const out = []; for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n, u = cx + r * Math.cos(a), v = cy + r * Math.sin(a); out.push(H ? Hm.apply(H, u, v) : [u, v]); } return out; }

// ---------- world with a homography: dish on a precise stage, camera that gets bumped ----------
// truth: image = D . H_stored . stage, where D is a small drift transform about the image centre (bumps: shift + tiny rotation
// + tiny scale). Z range is small (+-0.1 units, about 200 um): it only changes focus (blur) and magnification by up to 0.3%.
class HWorld {
  constructor(seed = 1, H = H_STORED, img = { cx: 80, cy: 60 }) {
    this.r = rngf(seed); this.t = 0; this.setH(H, img); this.stage = { x: this.s0[0], y: this.s0[1], z: 0 }; this.goal = { ...this.stage };
    this.D = [1, 0, 0, 0]; this.opt = { x: 0, y: 0 }; this.glare = null; this.seed = 1;
  }
  setH(H, img) { this.H = H.slice(); this.Hinv = Hm.inv(H); this.img = img; const c = Hm.apply(this.Hinv, img.cx, img.cy); this.s0 = c;
    const p = Hm.apply(this.Hinv, img.cx + 1, img.cy); this.pxPerUnit = 1 / Math.hypot(p[0] - c[0], p[1] - c[1]); this.rDish = 44 / this.pxPerUnit; }
  bump(k = 1) { const r = this.r, [a, b, tx, ty] = this.D, dth = gauss(r) * 0.004 * k, ds = gauss(r) * 0.002 * k, a2 = (1 + ds) * Math.cos(dth), b2 = (1 + ds) * Math.sin(dth);
    this.D = [a2 * a - b2 * b, a2 * b + b2 * a, a2 * tx - b2 * ty + gauss(r) * 2.4 * k, b2 * tx + a2 * ty + gauss(r) * 2.4 * k]; this.opt.x += gauss(r) * 0.7 * k; this.opt.y += gauss(r) * 0.7 * k; }
  tick() { const r = this.r; this.t++; for (const k of ['x', 'y', 'z']) this.stage[k] += (this.goal[k] - this.stage[k]) * 0.08; this.D[2] += 0.008 * gauss(r); this.D[3] += 0.008 * gauss(r); }
  Dfull() { return Hm.about(Hm.sim(...this.D), this.img.cx, this.img.cy); }   // drift acts about the image centre
  Htrue() { return Hm.mul(this.Dfull(), this.H); }
  state(noise = 0.03) {
    const s = this.stage, Ht = this.Htrue(), c = Hm.apply(Ht, s.x, s.y), mag = 1 + 0.03 * s.z;
    return { pupil: { x: 80 + this.opt.x, y: 60 + this.opt.y, r: 22, blur: 1.0 },
      dish: { x: c[0], y: c[1], r: this.rDish * this.pxPerUnit * Math.hypot(this.D[0], this.D[1]) * mag, blur: 0.8 + 8 * Math.abs(s.z), Hinv: Hm.inv(Ht), sx: s.x, sy: s.y, pxPerUnit: this.pxPerUnit * Math.hypot(this.D[0], this.D[1]) * mag, rStage: this.rDish },
      glare: this.glare, noise, seed: (this.seed = (this.seed * 1664525 + 1013904223) >>> 0) };
  }
}
// training scenes for contour rings: a random homography near H_STORED, random drift, random stage position
function randomHScene(r) {
  const w = new HWorld((r() * 1e9) >>> 0); w.stage.x = w.s0[0] + (r() * 2 - 1) * 3; w.stage.y = w.s0[1] + (r() * 2 - 1) * 2; w.stage.z = (r() * 2 - 1) * 0.1;
  w.bump(1.4); w.opt.x = gauss(r) * 1.5; w.opt.y = gauss(r) * 1.5; w.glare = r() < 0.5 ? { a: r() * 2 * Math.PI, w: 0.2 + r() * 0.4, k: 0.4 + r() * 0.5 } : null;
  const st = w.state(0.015 + r() * 0.04);
  const pred = { dish: circlePts(32, w.stage.x, w.stage.y, w.rDish, w.H), dishC: Hm.apply(w.H, w.stage.x, w.stage.y), pupil: circlePts(32, 80, 60, 22), pupilC: [80, 60] };
  return { st, pred, w };
}
root.RingSim2 = { Hm, H_STORED, ContourRing, HWorld, circlePts, randomHScene };

root.RingSim = { W, H, render, sample, Ring, World, randomScene, rngf, gauss, NPAR };
if (typeof module !== 'undefined') module.exports = Object.assign({}, root.RingSim, root.RingSim2);
})(typeof window !== 'undefined' ? window : globalThis);
</script>
<script>
{
const S = window.RingSim, X = window.RingSim2, Hm = X.Hm, RULES = {"pupil": [-0.40258244188089687, -0.9367199598492391, 0.22523240930410507, -0.6785933451991921, -0.411243105450122, 0.46565214325502174, 0.9007429552377173, 0.0870630970780378, -0.3509141386748038, 0.7573251321474298, 1.1594821473845518, 0.6676319692661115, -0.45385103249794384, -0.37039391278383604, -0.4068489181633645, -1.21704694194632, 0.9062015935502733, 0.5254772859458883, -0.3533654311309043, 0.9289657122066383, 0.6999856989371556, 0.17814971318979883, -1.410694044071913, -0.4739860052855361, 0.2087235599657169, 0.21854007503952602, 0.2180577296657764, 0.9033036009017534, 0.02649256845004635, -0.12170361466834424, 0.06819297448345497, 0.5579013283408347, -1.7127062423038928, 0.22127972883820052, -0.39706654785262185, -1.1259715580961747, 0.002514478441575676, -1.26756422831063, -0.0736132281564812, -1.3807586675982024, -0.02080527222474003, 0.5380575037034567, -1.1345430338336673, -0.634802258625218, 0.47667682730451294, 0.5614839376557196, 0.05632386182746384, -0.5332234041487053, 1.0742614865473026, 0.26334524813561383, -0.11776434400355687, -1.12933939599505, 0.00564553573846536, -0.10216862322131401, 0.06571795013248875, 0.009785970688269537, -0.20041167624437675, -0.2294425759972716, 0.7617919975669086, -0.4793762096786414, -0.4134346618475085, -0.6387923539771744, -0.07282809823711893, 0.3714654545766024, -1.1333361973419935, -1.0642242041302195, 0.9151376519206242, 1.5252424333545984, 0.5363934781740174, -0.1200357858783227, 0.22179014139571893, 0.3694503578770303, -0.1185533872184659, 0.0947482204483096, -1.17251010691172, -0.4043106666350762, 0.15874760765257384, 0.6331781088688384, 1.0492751484857945, -0.3602967060662401, -0.775320397977859, 0.024755887844446628, 1.1562254718147307, -0.5873067417750855, -0.7805895909618404, 0.024068442672642458, 0.5454447238726872, 2.5715792560383295, 0.7685817014872692, -0.2821261251080991, -0.17757747161779167, -0.9274492635715289, -0.18822179461101798, 0.7355849985048373, 0.9116578630936385, 0.2333175829953868, 0.40103339296168383, -0.8111971019454307, 0.17763762615924125, 0.19059270893865735, 0.05325551357478002, 0.45174153214609986, 0.5954547487964397, 0.2912963726916301, -0.2659384476865358, -0.49174084359374004, 0.3979935845722996, 1.0429943121925689, -0.10881772968698941, 1.280319489330019, -0.09628353760709596, 1.2376608504573194, 0.5344082840178613, -1.4554768306693344], "dish": [0.571036678138976, -1.2620798950644083, 0.6978186989377996, -0.11609207025206571, -0.36375851987220786, 1.6153628102644169, -0.2331830418636476, -1.1157355297025842, -1.0279904673680185, -0.4433301548609561, 0.16397212011885948, 1.0254580087090868, 0.06230506559308807, -0.031056517747871774, 0.056506023384818, -0.4146122027374267, 1.3787328218948853, 0.23640870841164371, -0.003726330671947718, -0.9280894941904951, -0.29844668386750434, -0.25214555225001895, 0.7309385358350801, -0.344389029762874, -0.7753477091566559, 0.14827374373259705, -0.13669228052956162, -0.4739675872835601, 0.03360031371789231, -0.10661805248299346, 0.4279576823821703, -0.8771325152716112, -0.3432678995666085, 1.5074562393642144, -0.4070460133679129, -0.07281219526590453, -1.1043958586365026, -0.5440633476700579, 0.10271582299800713, 1.0786707639943995, 1.099535077768136, 0.5481809254634072, 0.30355547044471176, 0.3881191954583562, 0.35731619953422783, 0.5692892220787208, 0.3766541771854693, 1.0801547627163188, 0.5230174792255597, 0.29745402425248363, 0.3163870591867034, 0.3920550830990018, 0.8172767920092774, 0.26764536963297114, -0.8254953621090216, -1.5227733855192898, 0.4559771952930121, -2.438911707521217, 0.051972830449102746, 0.25039055397348836, -0.1843955794512386, -1.4763252176978587, 1.507290874051321, 0.09370657227918074, -1.0776984337895639, 0.019978446930855515, -0.4355634368557929, 0.7443961047812282, 1.5054077275369562, 0.24945545410884823, 0.5625588276712213, -0.6236977153280975, 1.7011849764504963, -0.9450506601454473, -0.5948185399796918, -0.8015498674654935, -0.7937865962032657, -1.2601328065489636, 0.43905645544804517, -0.4901600885307203, 0.3181560472856085, -0.1500844515201167, 0.3166645361963492, -0.8439695525896131, -0.27489570338025154, 0.44859832864530347, -0.8018464538672891, 0.09527588939509003, 1.392011962098401, 1.5351655805724855, 0.20048637784902185, -0.760059648872061, 0.5743508469761166, 0.7421137431883369, -0.7590854866030524, 0.25982754040053807, -0.8985577089088204, -0.28178769438879503, 0.9573428358368095, 0.9827322195398169, -1.1450725439217049, 0.4673601451919489, -0.4682348464290604, 0.895007983403767, 0.1934264028148226, 0.36026549070630626, -1.250324114970596, 1.0392863027315222, -0.5206676481990251, -0.7344712423790415, -0.26872728672098, -0.2985725575168955, -1.608980803789941, 0.6651302833064462]};
const $ = id => document.getElementById(id), cv = $('cv'), g = cv.getContext('2d'), ch = $('ch'), gc = ch.getContext('2d');
const W = S.W, H = S.H, img = new Float32Array(W * H), id = g.createImageData(W, H), off = document.createElement('canvas'); off.width = W; off.height = H; const og = off.getContext('2d');
let world = new X.HWorld(7), auto = true, startMode = 'corr', nb = true, cf = true, slow = false, truth = false, nextMove = 0, frame = 0, bumps = [], settle = 0, dirSI = true;
world.glare = { a: 2.4, w: 0.35, k: 0.6 };
const rings = { pupil: new X.ContourRing(32), dish: new X.ContourRing(32) };
// corrector: similarity C about the image centre, x' = a u - b v + tx (u, v relative to centre); RLS on [a, b, tx, ty]
function rls(n, lam) { return { n, lam, w: [1, 0, 0, 0], P: Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? (i < 2 ? 1e-4 : 25) : 0))) }; }
function rlsUpdate(m, x, y, wt) {
  const n = m.n, Px = m.P.map(r => r.reduce((s, v, j) => s + v * x[j], 0)), den = m.lam / wt + x.reduce((s, v, i) => s + v * Px[i], 0), k = Px.map(v => v / den);
  const e = y - x.reduce((s, v, i) => s + v * m.w[i], 0); m.w = m.w.map((v, i) => v + k[i] * e);
  m.P = m.P.map((r, i) => r.map((v, j) => (v - k[i] * Px[j]) / m.lam)); return e;
}
let C = rls(4, 0.985), pupOff = [0, 0], resid = [];
const Cmat = () => Hm.about(Hm.sim(C.w[0], C.w[1], C.w[2], C.w[3]), world.img.cx, world.img.cy);
const Hcor = () => Hm.mul(Cmat(), world.H);
function predict(Hx, s) { return { dish: X.circlePts(32, s.x, s.y, world.rDish, Hx), dishC: Hm.apply(Hx, s.x, s.y) }; }
function learn(predC) {
  const d = rings.dish, conf = d.conf.reduce((s, c) => s + c, 0) / d.n; if (conf < 0.2) return;
  const u = Hm.apply(world.H, world.stage.x, world.stage.y), ux = u[0] - world.img.cx, uy = u[1] - world.img.cy, mx = d.cx - world.img.cx, my = d.cy - world.img.cy;
  const e1 = rlsUpdate(C, [ux, -uy, 1, 0], mx, conf), e2 = rlsUpdate(C, [uy, ux, 0, 1], my, conf);
  resid.push(Math.hypot(e1, e2)); if (resid.length > 90) resid.shift();
  const p = rings.pupil; pupOff[0] += (p.cx - 80 - pupOff[0]) * 0.05; pupOff[1] += (p.cy - 60 - pupOff[1]) * 0.05;
}
const hist = []; let st, pr;
function moveStage(x, y) { const s0 = world.s0, sc = 1 / world.pxPerUnit; world.goal.x = x ?? s0[0] + (Math.random() * 2 - 1) * 14 * sc; world.goal.y = y ?? s0[1] + (Math.random() * 2 - 1) * 10 * sc; }
function newFrame() {
  world.tick(); st = world.state();
  const ps = predict(world.H, world.stage), pc = predict(Hcor(), world.stage);
  pr = { stored: ps, corr: pc };
  const useP = startMode === 'stale' ? ps : pc;
  if (!(startMode === 'track' && frame > 0)) { rings.dish.start(useP.dish, ...useP.dishC); const pp = startMode === 'stale' ? [80, 60] : [80 + pupOff[0], 60 + pupOff[1]]; rings.pupil.start(X.circlePts(32, pp[0], pp[1], 22), pp[0], pp[1]); }
  else { rings.dish.start(rings.dish.pts(), rings.dish.cx, rings.dish.cy); rings.pupil.start(rings.pupil.pts(), rings.pupil.cx, rings.pupil.cy); }
  S.render(st, img); settle = 0;
}
function settleStep() { for (const k of ['pupil', 'dish']) rings[k].step(img, RULES[k], { noNeighbours: !nb, noConfidence: !cf }); settle++; }
function finishFrame() {
  learn(); const D = st.dish, P = st.pupil, pc = Hm.apply(Hcor(), world.stage.x, world.stage.y), ps = pr.stored.dishC;
  const e = { cal: Math.hypot(ps[0] - D.x, ps[1] - D.y), cor: Math.hypot(pc[0] - D.x, pc[1] - D.y), ring: Math.hypot(rings.dish.cx - D.x, rings.dish.cy - D.y),
    pcal: Math.hypot(80 - P.x, 60 - P.y), pcor: Math.hypot(80 + pupOff[0] - P.x, 60 + pupOff[1] - P.y), pring: Math.hypot(rings.pupil.cx - P.x, rings.pupil.cy - P.y) };
  hist.push([frame, e]); while (hist.length > 600) hist.shift(); readouts(e); frame++;
}
const f2 = x => x.toFixed(2), deg = r => (r * 180 / Math.PI).toFixed(3) + '°', pct = s => ((s - 1) * 100).toFixed(2) + '%';
function readouts(e) {
  $('errRows').innerHTML = `<span></span><span class="h">dish</span><span class="h">pupil</span>
    <span>stored homography</span><b>${f2(e.cal)}</b><b>${f2(e.pcal)}</b><span>corrected</span><b>${f2(e.cor)}</b><b>${f2(e.pcor)}</b><span>living ring</span><b>${f2(e.ring)}</b><b>${f2(e.pring)}</b>`;
  const [a, b, tx, ty] = C.w, [ta, tb, ttx, tty] = world.D, T = truth;
  $('corRows').innerHTML = `<span></span><span class="h">learned</span><span class="h">${T ? 'truth' : ''}</span>
    <span>shift x, y (px)</span><b>${f2(tx)}, ${f2(ty)}</b><b>${T ? f2(ttx) + ', ' + f2(tty) : ''}</b>
    <span>rotation</span><b>${deg(Math.atan2(b, a))}</b><b>${T ? deg(Math.atan2(tb, ta)) : ''}</b>
    <span>scale</span><b>${pct(Math.hypot(a, b))}</b><b>${T ? pct(Math.hypot(ta, tb)) : ''}</b>
    <span>pupil offset x, y (px)</span><b>${f2(pupOff[0])}, ${f2(pupOff[1])}</b><b>${T ? f2(world.opt.x) + ', ' + f2(world.opt.y) : ''}</b>`;
  const rr = resid.length ? Math.sqrt(resid.reduce((s, v) => s + v * v, 0) / resid.length) : 0;
  $('status').textContent = `Stage X ${world.stage.x.toFixed(3)}, Y ${world.stage.y.toFixed(3)} (stage units, as read out), Z ${(world.stage.z * 1000).toFixed(0)} µm. Leftover error after the correction: ${f2(rr)} px (last 3 s).`;
  const fl = $('flag'); fl.hidden = !(rr > 0.5 && frame > 120); fl.textContent = 'The pairs no longer fit a shift + rotation + scale (' + f2(rr) + ' px): the homography itself may need recalibrating.';
}
function draw() {
  for (let i = 0; i < W * H; i++) { const v = Math.round(img[i] * 255); id.data[4 * i] = id.data[4 * i + 1] = id.data[4 * i + 2] = v; id.data[4 * i + 3] = 255; }
  og.putImageData(id, 0, 0); const s = cv.width / W; g.drawImage(off, 0, 0, cv.width, cv.height);
  const poly = (P, col, dash, w) => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0] * s, p[1] * s) : g.moveTo(p[0] * s, p[1] * s)); g.closePath(); g.setLineDash(dash); g.strokeStyle = col; g.lineWidth = w; g.stroke(); g.setLineDash([]); };
  poly(pr.stored.dish, '#ffb400', [8, 6], 2); poly(X.circlePts(32, 80, 60, 22), '#ffb400', [8, 6], 2);
  poly(predict(Hcor(), world.stage).dish, '#ff7a1a', [2, 5], 2.5); poly(X.circlePts(32, 80 + pupOff[0], 60 + pupOff[1], 22), '#ff7a1a', [2, 5], 2.5);
  for (const k of ['pupil', 'dish']) { const r = rings[k], P = r.pts();
    P.forEach((p, i) => { g.beginPath(); g.arc(p[0] * s, p[1] * s, 3.2, 0, 2 * Math.PI); g.fillStyle = `rgba(24,179,164,${0.25 + 0.75 * r.conf[i]})`; g.fill(); });
    poly(r.q.map(q => r.tf(q)), '#18b3a4', [], 2); g.beginPath(); g.arc(r.cx * s, r.cy * s, 3, 0, 2 * Math.PI); g.fillStyle = '#18b3a4'; g.fill(); }
  if (truth) { const Ht = world.Htrue(); poly(X.circlePts(48, world.stage.x, world.stage.y, world.rDish * (1 + 0.03 * world.stage.z), Ht), 'rgba(255,255,255,.9)', [], 1); poly(X.circlePts(48, st.pupil.x, st.pupil.y, 22), 'rgba(255,255,255,.9)', [], 1); }
  drawChart();
}
function drawChart() {
  const w = ch.clientWidth, h = ch.clientHeight, d = devicePixelRatio || 1; if (ch.width !== Math.round(w * d)) { ch.width = Math.round(w * d); ch.height = Math.round(h * d); }
  gc.setTransform(d, 0, 0, d, 0, 0); gc.clearRect(0, 0, w, h);
  const th = document.documentElement.dataset.theme, dark = th ? th === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const L = 40, R = 10, T = 10, B = 22, lo = Math.log10(0.02), hi = Math.log10(20), y = v => T + (h - T - B) * (1 - (Math.log10(Math.max(0.02, Math.min(20, v))) - lo) / (hi - lo));
  gc.font = '12px Inter, sans-serif'; gc.fillStyle = dark ? '#9aa5af' : '#4b5561';
  for (const v of [0.05, 0.1, 0.5, 1, 5, 10]) { gc.strokeStyle = dark ? '#323940' : '#b9c2ca'; gc.lineWidth = 1; gc.beginPath(); gc.moveTo(L, y(v)); gc.lineTo(w - R, y(v)); gc.stroke(); gc.fillText(String(v), 4, y(v) + 4); }
  if (hist.length < 2) return; const f0 = hist[0][0], f1 = Math.max(f0 + 1, hist[hist.length - 1][0]), x = f => L + (w - L - R) * (f - f0) / (f1 - f0);
  for (const b of bumps) if (b >= f0) { gc.strokeStyle = '#e8251a'; gc.lineWidth = 1; gc.beginPath(); gc.moveTo(x(b), T); gc.lineTo(x(b), h - B); gc.stroke(); }
  for (const [key, col] of [['cal', '#ffb400'], ['cor', '#ff7a1a'], ['ring', '#18b3a4']]) { gc.strokeStyle = col; gc.lineWidth = 2; gc.beginPath(); hist.forEach(([f, e], i) => i ? gc.lineTo(x(f), y(e[key])) : gc.moveTo(x(f), y(e[key]))); gc.stroke(); }
}
let last = performance.now(), acc = 0;
function loop(t) {
  acc += Math.min(0.2, (t - last) / 1000); last = t;
  while (acc > 1 / 30) { acc -= 1 / 30;
    if (auto && frame >= nextMove) { if (Math.random() < 0.3) world.goal.z = (Math.random() * 2 - 1) * 0.1; moveStage(); nextMove = frame + 75 + (Math.random() * 75 | 0); }
    if (slow) { if (settle === 0 || settle >= 10) { if (settle >= 10) finishFrame(); newFrame(); } settleStep(); }
    else { newFrame(); for (let k = 0; k < 10; k++) settleStep(); finishFrame(); } }
  draw(); requestAnimationFrame(loop);
}
const tog = (b, v, txt) => { $(b).setAttribute('aria-pressed', v); if (txt) $(b).textContent = txt; };
$('bumpB').onclick = () => { world.bump(1); bumps.push(frame); };
$('zB').onclick = () => { world.goal.z = (Math.random() * 2 - 1) * 0.1; };
$('moveB').onclick = () => moveStage();
$('autoB').onclick = () => { auto = !auto; tog('autoB', auto); };
$('startB').onclick = () => { startMode = { corr: 'stale', stale: 'track', track: 'corr' }[startMode]; tog('startB', true, 'Rings start from: ' + { corr: 'corrected', stale: 'stored homography', track: 'last frame' }[startMode]); };
$('nbB').onclick = () => { nb = !nb; tog('nbB', nb); };
$('cfB').onclick = () => { cf = !cf; tog('cfB', cf); };
$('slowB').onclick = () => { slow = !slow; tog('slowB', slow); };
$('truthB').onclick = () => { truth = !truth; tog('truthB', truth); $('truthKey').hidden = !truth; };
cv.addEventListener('pointerdown', e => { const r = cv.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * W, py = (e.clientY - r.top) / r.height * H, q = Hm.apply(Hm.inv(Hcor()), px, py); moveStage(q[0], q[1]); auto = false; tog('autoB', false); });
// ---- your homography ----
const fmt = M => [0, 1, 2].map(i => M.slice(3 * i, 3 * i + 3).map(v => (Math.abs(v) < 1e-3 && v !== 0 ? v.toExponential(4) : v.toFixed(5))).join('  ')).join('\n');
$('hIn').value = fmt(X.H_STORED.map((v, i) => v));
$('dirSI').onclick = () => { dirSI = true; tog('dirSI', true); tog('dirIS', false); };
$('dirIS').onclick = () => { dirSI = false; tog('dirSI', false); tog('dirIS', true); };
function useH(Hpage, msg) {
  const w = new X.HWorld(7, Hpage); w.glare = world.glare; world = w; C = rls(4, 0.985); pupOff = [0, 0]; resid = []; hist.length = 0; bumps = []; frame = 0; nextMove = 0;
  $('hMsg').textContent = msg; newFrame(); for (let k = 0; k < 10; k++) settleStep(); finishFrame();
}
$('applyB').onclick = () => {
  const nums = ($('hIn').value.match(/[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?/gi) || []).map(Number);
  if (nums.length !== 9 || nums.some(v => !isFinite(v))) { $('hMsg').textContent = `Found ${nums.length} numbers; I need exactly 9.`; return; }
  let Hu = dirSI ? nums : Hm.inv(nums); const iw = +$('wIn').value, ih = +$('hgIn').value;
  if (!(iw > 0 && ih > 0)) { $('hMsg').textContent = 'Image width and height must be positive.'; return; }
  const sx = W / iw, sy = H / ih, Hp = Hm.mul([sx, 0, 0, 0, sy, 0, 0, 0, 1], Hu), n = Hp.map(v => v / Hp[8]);
  const c = Hm.apply(Hm.inv(n), 80, 60), p = Hm.apply(Hm.inv(n), 81, 60), units = Math.hypot(p[0] - c[0], p[1] - c[1]);
  if (!isFinite(units) || units === 0) { $('hMsg').textContent = 'That matrix cannot be inverted.'; return; }
  const rot = Math.atan2(n[3], n[0]) * 180 / Math.PI;
  useH(n, `In use. Image centre = stage (${c[0].toFixed(4)}, ${c[1].toFixed(4)}); one synthetic px ≈ ${units.toPrecision(3)} stage units (one camera px ≈ ${(units * sx).toPrecision(3)}); rotation ${rot.toFixed(2)}°.`);
};
$('resetB').onclick = () => { $('hIn').value = fmt(X.H_STORED); dirSI = true; tog('dirSI', true); tog('dirIS', false); useH(X.H_STORED, 'Back to the example matrix.'); };
newFrame(); for (let k = 0; k < 10; k++) settleStep(); finishFrame();
requestAnimationFrame(loop);
}
</script>
</body>
<script src="../style/pin.js" data-pin="#cv"></script></html>
