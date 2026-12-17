<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="An insect eye as a ring of identical units running one shared local rule: where the bright thing is, which way the world slides, and a bug that steers by it.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);--blue:light-dark(#3b6ea5,#7fa8d6)}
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
.stage{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(16px,2.5vw,32px);margin-top:20px}
.fig{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px;min-height:420px}
.fig canvas{width:100%;flex:1;min-height:300px;display:block}
.ctl{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ctl button{font:600 14px system-ui;padding:6px 12px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.ctl button.on{background:var(--acc);color:var(--panel);border-color:var(--acc)}
.legend{font-size:13.5px;color:var(--mute)}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start;height:calc(100vh - 20px);max-height:560px}}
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
</head>
<body>
<div class="wrap">
<p class="num">@@AG:fields:p@@</p>
<h1>@@AG:fields:h1@@</h1>
<p class="lede"><b>Next rungs (12-12):</b> the eye now tells its own turning from the world's, with a forward and an inverse cell on top of this stack. <a href="../flyvision/">Fly vision: seeing what you cause</a>.</p>
<p class="lede">@@AG:fields:p-2@@</p>

<div class="stage">
<div class="fig">
  <div class="ctl" id="pick">
    <button data-k="b0" class="on">@@AG:fields:button@@</button><button data-k="b1">@@AG:fields:button-2@@</button><button data-k="m0">@@AG:fields:button-3@@</button>
    <button id="pause">@@AG:fields:button-4@@</button>
  </div>
  <canvas id="cv"></canvas>
  <div class="legend" id="leg"></div>
<div data-material="Retinal sample">Try loading twice, waiting and reversing.</div><div data-receiver="Outer brightness ring at the current frame. Pause to repeat a view."></div>
</div>

<div>
<h2 style="margin-top:0">@@AG:fields:h2@@</h2>
<ul>
<li><b>Outer ring:</b> what each unit sees (brightness). <b>Inner ring:</b> each slice's read-out (orange above zero, blue below).</li>
<li><b>The output is an arrow set by geometry</b>, the same one the field port uses: each slice pushes along its own bearing by its read-out. No trained read-out sits on top, so the arrow speaks the port's language on an eye of any size.</li>
<li>These are recorded runs of the trained parts (seed 1). Nothing is trained in the page.</li>
</ul>

<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@ <b>picking one of two blobs</b> and giving a <b>clean arrow</b>.</p>
<table>
<tr><th>version (3 seeds each)</th><th>12 units: error, two blobs picked</th><th>other sizes: error</th></tr>
<tr><td>raw brightness, no school</td><td>2–4°, 55%</td><td>2–4°</td></tr>
<tr><td>one ring, trained at 12</td><td>3–6°, 52–78%</td><td><b>24–67° off</b></td></tr>
<tr><td>one ring, trained at 8, 12, 16</td><td>4–6°, 52–62%</td><td>7–16° at 8, 16; 37–45° at 24, 32</td></tr>
<tr><td><b>mirror-paired ring</b>, trained at 12</td><td><b>3–4°, 88–90%</b></td><td><b>2–4° from 8 to 32 units</b> (6 fails)</td></tr>
</table>
<div class="honest"><b>What failed, and the cure.</b> The learned rule had a handedness: a point hears its neighbour ahead differently from the one behind, so the bump it builds sits shifted round the ring. Training calibrates the shift away at 12 units only, so on other eyes the arrow pointed 25–65° off. Pairing the ring with its mirror image (the same part, run on the reflected scene) leaves no handedness, and the arrow holds from 8 to 32 units. <b>Still wrong:</b> the arrow's length is right only at 12 units (0.2 of it at 32), and two far-apart blobs compete poorly on big eyes (52–64% at 24–32).</div>

<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-4@@</p>
<table>
<tr><th>version</th><th>seeds learned</th><th>turn direction right (6 to 32 units)</th><th>slow motion</th></tr>
<tr><td>one ring, brightness only</td><td>0 of 1</td><td>chance</td><td>–</td></tr>
<tr><td><b>one ring + change since last tick</b> (as an insect's lamina)</td><td><b>3 of 3</b></td><td><b>87–98%</b>, a moving bar it never saw included</td><td>59–78%</td></tr>
<tr><td>two strata, the second a tick late, equal spacing</td><td>2 of 3</td><td>90–95%</td><td>68–81%</td></tr>
<tr><td>two strata at moiré spacing (12 and 13 units)</td><td><b>0 of 3</b></td><td>chance</td><td>chance</td></tr>
<tr><td>moiré in time: strata refreshed every 4 and every 5 ticks, so the lag between them sweeps</td><td>1 of 6</td><td>77–88%</td><td>70% (at 12 units)</td></tr>
<tr><td>its control: both every 4 ticks, fixed lag</td><td>2 of 6</td><td>82–93%</td><td>68–78%</td></tr>
</table>
<div class="honest"><b>The moiré eye failed, and why.</b> With spacings 12 and 13 round the same ring, the two strata line up at one place and are half a unit apart at the opposite side. That beat is a fine code for <i>where</i>, but motion detection needs every place to make the same comparison, and the beat makes the comparison change round the ring, so one shared rule cannot fit. What made motion learnable from brightness alone was the <b>delayed second stratum</b>, the classic insect motion detector. <b>Moiré in time failed too:</b> it learned more rarely than a fixed lag (1 of 6 seeds against 2 of 6) and was worse on slow motion in the one pair that can be compared (70% against 78%). In these arms the seed decides whether anything is learned: the same seeds fail in every design. Untested: moiré as the read-out, turning a small slide into a large fringe shift.</div>

<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-5@@ <b>ring of 12 food eyes → the bearing part → a steer part</b> that turns toward the arrow (or all the way round when the food is behind). Same legs, same worlds, nothing retrained.</p>
<table>
<tr><th>food eaten in 60 s (3 bugs × 30 worlds)</th><th>4 segments</th><th>8 segments</th></tr>
<tr><td>old bug: two hand eyes + seek part</td><td><b>14.2</b></td><td>8.6</td></tr>
<tr><td>seeing bug, eye of 12 (3 part seeds)</td><td>12.6–13.5</td><td><b>10.0–11.0</b></td></tr>
<tr><td>seeing bug, eye of 8 / 24 (never trained)</td><td>13.4 / 13.3</td><td>11.3 / 9.2</td></tr>
<tr><td>seeing bug, <b>eye trained under the averaging rule</b>, eye of 12 (3 seeds)</td><td>12.9–13.3</td><td>10.2–10.6</td></tr>
<tr><td>the same, eye of 8 / 24 / at double point density</td><td>13.6 / 12.6 / 13.2</td><td>10.0 / 8.2 / 10.2</td></tr>
<tr><td>all hand rules</td><td>13.8</td><td>7.7</td></tr>
</table>
<div class="honest">It plugs in with nothing retrained, on every seed and on eyes of other sizes. <b>The short bug does a little worse</b> (0.7–1.6 less food); <b>the long bug does better</b> (1.4–2.4 more, better in 50–63 of 90 worlds). A guess, not yet tested: the long bug turns slowly, so seeing food behind it pays. No number was predicted for this arena before it ran.</div>
<div class="honest" id="seebugA">The bearing eye trained under the averaging rule (9 December) drops in with nothing retrained and eats about as much at 12 units (−0.6 to +0.6 food against the old eye, same seeds and worlds), also at double point density. At 8 and 24 units it does worse (−0.7 to −1.3), although it points just as well there. The reason is the arrow's <b>length</b>: the new eye's arrow is shorter (0.53 / 0.82 / 0.32 of the blob's strength at 8 / 12 / 24 units, against 0.50 / 1.01 / 0.46), so the steer part turns more softly. Making the arrow length the same at every eye size is now the open problem. With the shelf's normalizer cell between eye and steer (a unit arrow, nothing retrained) the new eye is level with the old one on the short bug and 0.2–0.9 food ahead on the long bug (3 of 3 seeds); a probe gain does no better. The 24-unit eye stays weak for the short bug either way.</div>

<h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-6@@ <b>lens</b> does the same for a wave arriving from a direction. Here a disc of points is packed densely toward its centre (the Luneburg profile), and every point runs one rule: move toward the average of your neighbours, counted in your own spacings. Where points are dense the wave slows, so density alone bends it. A flat wave enters one side and gathers to a spot on the far rim. This is a screen of the shape with a hand-built wave rule, no training (24 directions per size).</p>
<table>
<tr><th>disc radius</th><th>spot off target: lens / even disc</th><th>spot brightness ÷ rest of far rim: lens / even</th></tr>
<tr><td>3</td><td><b>2°</b> / 23°</td><td><b>1.38</b> / 1.04</td></tr>
<tr><td>4</td><td><b>2°</b> / 19°</td><td><b>1.32</b> / 1.03</td></tr>
<tr><td>6</td><td>1° / 1°</td><td><b>1.57</b> / 1.07</td></tr>
<tr><td>8</td><td>1° / 1°</td><td><b>1.78</b> / 1.35</td></tr>
</table>
<div class="honest">The lens focuses, and more sharply as it grows. But the spot is broad (about a third of the far rim's energy within ±20°), and from radius 6 the even disc also puts a weak peak at the right place (an edge effect), so contrast, not position, tells them apart. Next: a trained lens volume.</div>

<h2>@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-7@@</p>
<table>
<tr><th>shape (base radius 2 or 3)</th><th>tip signal for the same input spot</th><th>spot near the base's rim ÷ centred</th></tr>
<tr><td><b>sharp cone</b> (tip 0.15 of base)</td><td><b>10.6–13.6</b></td><td>0.54–0.70</td></tr>
<tr><td>blunt cone (tip 0.3 of base)</td><td>8.2–9.8</td><td>0.66–0.76</td></tr>
<tr><td>cylinder</td><td>3.2–3.6</td><td>0.73–0.97</td></tr>
</table>
<div class="honest">The cone puts 3–4 times more at its tip than a cylinder, because its walls fold the pulse back toward the axis. But much of the energy bounces off the taper: the gain over its own base is only 1.1–1.3, where an ideal horn would give 3–7. It gathers best from the middle of its base. <b>An exponential taper</b> (the same fraction narrower at every step) puts 1.2–1.6 times more at the tip than the straight cone, up to 6 times a cylinder's, but its gain over its own base stays 1.1–1.5. The pulse is as long as the whole cone, so no taper here is gentle compared with the wave.</div>

<h2 id="stack">@@AG:fields:h2-7@@</h2>
<p>@@AG:fields:p-8@@ <b>lamina</b> reports change, the <b>medulla</b> compares neighbours after a delay (motion), the <b>lobula</b> sums. We now build the eye the same way.</p>
<table>
<tr><th>layer</th><th>seeds learned</th><th>result</th></tr>
<tr><td><b>lamina</b>: each column reports its own change</td><td>3 of 4</td><td>correlation 0.96–0.98 on every eye from 6 to 32 units; whole-eye flicker (never trained) 0.97–0.98</td></tr>
<tr><td><b>medulla</b> on the frozen lamina, hearing only the lamina</td><td>2 of 3</td><td>direction of motion right 88% (80–86% from 6 to 32 units), an unseen bar 88–90%</td></tr>
<tr><td>the same medulla on an <b>untrained</b> lamina</td><td>0 of 3</td><td>chance</td></tr>
</table>
<div class="honest">The stack learns motion with no hand-made input, and only because the lamina was schooled first. It is still weaker than the single ring given a hand-made change signal (88% against 96%). Seed 1 failed in the lamina as it did in every two-layer motion eye before: a bad starting part.</div>
<h3>@@AG:fields:h3@@</h3>
<p>@@AG:fields:p-9@@&times; @@AG:fields:p-10@@&times; @@AG:fields:p-11@@</p>
<table>
<tr><th>eye</th><th>seeds learned</th><th>&frac12;&times; (untrained)</th><th>1&times;</th><th>2&times;</th><th>3&times;</th></tr>
<tr><td>single ring, hand-made change signal</td><td>3 of 3</td><td>55–67%</td><td>88–93%</td><td>93–97%</td><td>89–96%</td></tr>
<tr><td><b>stack</b>: lamina &rarr; medulla, relay</td><td>4 of 4</td><td>51–60%</td><td>75–88%</td><td>89–95%</td><td>92–93%</td></tr>
</table>
<div class="honest">With two or three times the points per column, the learned stack matches the hand-made input (gap 0–2 points). At the trained 1&times; it is about 5–7 points behind; averaging cost the hand-input ring too (96% &rarr; 91%), so most of the old gap was the rule, not the stack. At half density both eyes are at chance: motion compares neighbouring columns, and 8 random points per column are too few. That is a known limit, not trained for.</div>

<h3 id="chiasm">@@AG:fields:h3-2@@</h3>
<p>@@AG:fields:p-12@@</p>
<table>
<tr><th>eye</th><th>6 units</th><th>8–16 units</th><th>24–32 units</th></tr>
<tr><td>one ring</td><td>40–59°</td><td>4–52°</td><td>43–64°</td></tr>
<tr><td><b>mirror pair</b> (the ring on the scene and on its reflection)</td><td>5° (2 of 3)</td><td>3–6°</td><td>2–6°</td></tr>
<tr><td>two layers, no crossing</td><td>41–43°</td><td>5–34°</td><td>30–53°</td></tr>
<tr><td>two layers with a crossing</td><td>55–58°</td><td>5–41°</td><td>44–56°</td></tr>
<tr><td>crossing, one part for both layers</td><td>5–33°</td><td>4–31°</td><td>18–44°</td></tr>
</table>
<div class="honest">A crossing does not make an eye symmetric. Part A followed by the mirror image of part B is still a handed machine: its own mirror image is a different machine. Only two copies side by side (the mirror pair) cancel, and they do in 3 of 3 seeds. Using one part for both layers helps a little in 1–2 of 3 seeds, not reliably. The error off size is a rotation that grows with distance from the trained size, and its direction is learned (it flips between seeds). In real insects the chiasm keeps the map in order where the wiring flips; it is not a symmetry device.</div>

<h2>@@AG:fields:h2-8@@</h2>
<ul>
<li><b>Edges:</b> where brightness changes; with the same steer part it gives wall-following for the bug stuck on logs.</li>
<li><b>Looming:</b> something growing fast; two motion detectors of opposite sign side by side, started from the motion part.</li>
<li><b>Fleeing</b> = looming arrow → turned port → the same steer part. Seeking, fleeing and wall-following should share one steer part.</li>
</ul>
<p class="small mute">@@AG:fields:p-13@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/vision/PLAN.md">vision/PLAN.md</a>. Numbers, seeds and commands: the <a href="https://github.com/trbremm/creepy-crawlers/tree/main/log/2026-12-08">notebook for 8 December</a> (entries 11:30 to 12:31 and later).</p>
</div>
</div>
<footer>Part of <a href="../">creepy crawlers</a>. Written with Claude.</footer>
</div>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script>
(async function(){
const R = await (await fetch('runs.json')).json();
const cv = document.getElementById('cv'), cx = cv.getContext('2d'), leg = document.getElementById('leg');
let key = 'b0', t = 0, paused = false;
const dark = matchMedia('(prefers-color-scheme: dark)');
const PAL = {'--ink':['#2b1d12','#efe4d2'],'--acc':['#b4532a','#d9925f'],'--mute':['#6b5a49','#b3a28c'],'--blue':['#3b6ea5','#7fa8d6']};
const css = n => PAL[n][dark.matches?1:0];
function run(){ return key[0]==='b' ? R.bearing[+key[1]] : R.motion[0]; }
// Drawn in the owner's pyrography style (docs/style/pyro.js): the eye ring burnt into the wood, light as a warm wash,
// the units as burnt (or ash-blue) smudges, the arrows as burnt strokes.
const PK = Pyro.kit(cx);
function arrowTo(x0,y0,x1,y1,col,w,dash){ if(dash) cx.setLineDash(dash); const L=Math.hypot(x1-x0,y1-y0);
  if(L>6) PK.arrow(x0,y0,x1,y1,{w,col,head:10,seed:3}); else PK.knot(x0,y0,w); cx.setLineDash([]); }
function draw(){
  const dpr = window.devicePixelRatio||1, W = cv.clientWidth, H = cv.clientHeight;
  if (cv.width !== Math.round(W*dpr) || cv.height !== Math.round(H*dpr)) { cv.width = Math.round(W*dpr); cv.height = Math.round(H*dpr); }
  cx.setTransform(dpr,0,0,dpr,0,0); cx.clearRect(0,0,W,H); PK.ground(W,H,6);
  const r = run(), N = r.N, T = r.b.length, k = t % T, b = r.b[k], o = r.o[k];
  HyperReceiver.sample(()=>b);
  const mot = key[0]==='m', cxm = W/2, cym = mot ? H*0.42 : H/2, Ro = Math.min(W, mot ? H*0.8 : H)*0.42, Ri = Ro*0.68, Rc = Ro*0.40;
  const ink = Pyro.ink(0.9), acc = Pyro.tint('ember',0.95), mute = Pyro.ink(0.5), blue = Pyro.tint('ash',0.95);
  // phi = 0 straight ahead = up on screen; + to the left
  const pos = (phi, R) => [cxm - R*Math.sin(phi), cym - R*Math.cos(phi)];
  for (let i=0;i<N;i++){ const p0 = 2*Math.PI*(i-0.5)/N, p1 = 2*Math.PI*(i+0.5)/N;
    cx.beginPath(); cx.arc(cxm, cym, Ro, -Math.PI/2 - p1, -Math.PI/2 - p0); cx.arc(cxm, cym, Ri+6, -Math.PI/2 - p0, -Math.PI/2 - p1, true); cx.closePath();
    cx.fillStyle = Pyro.tint('ochre', 0.06+0.6*b[i]); cx.fill();
    if (b[i] < 0.25) { cx.save(); cx.clip(); const [sx,sy] = pos(2*Math.PI*i/N, (Ro+Ri+6)/2); PK.stipple(sx, sy, (Ro-Ri)*0.55, { n: Math.round(30*(1-b[i]/0.25)), seed: i*7, even: true, a: 0.45 }); cx.restore(); }
    const [ax,ay] = pos(p0, Ri+6), [bx,by] = pos(p0, Ro); PK.line([[ax,ay],[bx,by]], { w: 1, a: 0.6, seed: i, ends: false });
    const v = Math.max(-1.5, Math.min(1.5, o[i])), [x,y] = pos(2*Math.PI*i/N, (Ri+Rc)/2), av = Math.min(1, Math.abs(v)), rr = Math.max(2,(Ri-Rc)*0.35*Math.min(1,0.3+av));
    if (av > 0.1) PK.smudge(x, y, rr*1.8, undefined, { tint: v>=0 ? 'ember' : 'ash', a: 0.45*av });
    PK.circle(x, y, rr, { w: 1, a: 0.3+0.6*av, seed: i+50 }); if (av > 0.3) PK.knot(x, y, 1.2+rr*0.35*av, 0.5+0.5*av); }
  PK.circle(cxm, cym, Ro, { w: 1.6, a: 0.85, seed: 1 }); PK.circle(cxm, cym, Ri+6, { w: 1.3, a: 0.75, seed: 2 }); PK.circle(cxm, cym, Rc, { w: 0.9, a: 0.25, seed: 4 });
  // the bug's head: a stippled capsule with two feelers, facing up
  PK.line([[cxm-4,cym-9],[cxm-10,cym-22],[cxm-14,cym-30]], { w: 1, a: 0.8, seed: 8 }); PK.line([[cxm+4,cym-9],[cxm+10,cym-22],[cxm+14,cym-30]], { w: 1, a: 0.8, seed: 9 });
  PK.ball(cxm, cym, 9, { ry: 11, seed: 12 });
  if (!mot) {
    const a = r.arrow[k], raw = r.raw[k], S = Rc*1.0;
    const tip = m => [cxm - S*m[1], cym - S*m[0]];
    if (r.strength[k] > 0) { const [tx,ty] = pos(r.target[k], Ro+12); PK.smudge(tx,ty,10,undefined,{a:0.3}); PK.ball(tx,ty,5,{seed:30, wash: Pyro.tint('ochre',0.5)}); }
    let [x,y] = tip(raw); arrowTo(cxm,cym,x,y,mute,1.6,[5,4]); [x,y] = tip(a); arrowTo(cxm,cym,x,y,acc,3.5);
    leg.innerHTML = `Tick ${k} of ${T}. Dot outside the ring: the brightest blob (${r.nblob[k]} blob${r.nblob[k]==1?'':'s'} in view). <b style="color:${css('--acc')}">Thick arrow</b>: the eye's output. Dashed: raw brightness (no school).` + (N==24?' This eye has 24 units; the part was trained on 12.':'');
  } else {
    const y0 = H*0.88, half = W*0.4, m = r.mean[k], v = r.v[k];
    PK.seg(cxm-half,y0,cxm+half,y0,{w:1.2,a:0.6,seed:5}); PK.seg(cxm,y0-12,cxm,y0+12,{w:1.2,a:0.6,seed:6,ends:false});
    const bw = -half*Math.max(-1.2,Math.min(1.2,m)); PK.hatch(Math.min(cxm,cxm+bw), y0-5, Math.abs(bw), 10, { gap: 3, col: acc, w: 1.2 });
    PK.line([[cxm,y0-5],[cxm+bw,y0-5],[cxm+bw,y0+5],[cxm,y0+5]], { close: true, w: 1.2, col: acc, seed: 7 });
    PK.ball(cxm - half*Math.max(-1.2,Math.min(1.2,v)), y0, 6, { seed: 13 });
    PK.label('world slides left ←', cxm-half*0.6, y0+26, { align: 'center', a: 0.65 }); PK.label('→ right', cxm+half*0.6, y0+26, { align: 'center', a: 0.65 });
    leg.innerHTML = `Tick ${k} of ${T}. Bar: the eye's motion number (mean of the slices). Dot: the true speed. The texture turns with the speed shown.`;
  }
}
function loop(){ if(!paused) t++; draw(); setTimeout(()=>requestAnimationFrame(loop), 90); }
document.getElementById('pick').addEventListener('click', e => { const k = e.target.dataset.k; if (!k) return; key = k; t = 0;
  document.querySelectorAll('#pick button[data-k]').forEach(b => b.classList.toggle('on', b.dataset.k===k)); draw(); });
document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Play' : 'Pause'; };
new ResizeObserver(draw).observe(cv); loop();
})();
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
