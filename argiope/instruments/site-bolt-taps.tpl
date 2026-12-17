<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png">
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:17px/1.45 Georgia,serif;margin:0}
main{width:min(1050px,93%);margin:2rem auto}
h1,h2,p{margin:0 0 .65rem}
h1{font-size:clamp(2rem,6vw,3.8rem);line-height:1.04;margin-top:1.25rem}
h2{font-size:1.38rem}
nav,a{color:var(--acc)}
.columns{display:grid;grid-template-columns:1.45fr 1fr;gap:1em;align-items:start;margin-top:1.4em}
section{min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:clamp(13px,2vw,24px)}
canvas{display:block;width:100%;height:auto;border-radius:10px;margin:.7em 0;touch-action:manipulation}
#map{cursor:crosshair;outline-offset:3px}
#arena{background:var(--panel)}
#seek{width:100%;accent-color:var(--ember);min-height:26px;margin:0;padding:0}
#beat{color:var(--acc);font-weight:bold;font-variant-numeric:tabular-nums}
#signal{height:5px;border-radius:4px;background:var(--line);margin:8px 0;position:relative}
#signal i{display:block;position:absolute;top:-4px;left:50%;width:5px;height:13px;border-radius:5px;background:var(--ember)}
#signal:after{content:'';position:absolute;left:50%;top:-2px;height:9px;border-left:1px solid var(--dim)}
#listen{margin-top:1em}
#listen>summary{font-size:1.15rem;font-weight:bold}
#start,#end,#example{font-size:14px}
input[type=checkbox]{min-height:0;accent-color:var(--acc)}
label{display:flex;align-items:center;gap:.45rem;flex-wrap:wrap}
select{max-width:100%}
h2{font-weight:normal;font-size:1.6rem}
#result{min-height:1.6em}
#cue{display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap}
.row{display:flex;align-items:center;gap:.45rem;flex-wrap:wrap;margin:.6em 0}
button,select,input{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--dim);border-radius:8px;max-width:100%;padding:.4em .65em;min-height:44px}
button,select{cursor:pointer}
button:hover,button.primary{color:var(--panel);background:var(--ink)}
button:disabled{opacity:.5;cursor:default}
.small,output,nav,.row{font:15px/1.42 system-ui,sans-serif}
.small{color:var(--dim)}
output{display:block;font-variant-numeric:tabular-nums}
#goal{color:var(--acc);font-weight:bold;font-size:1.3rem;text-transform:capitalize}
#status{overflow-wrap:anywhere}
#threshold{width:7rem}
#events{max-height:6rem;overflow:auto}
summary{cursor:pointer}
@media(max-width:820px){.columns{grid-template-columns:1fr}main{margin:1rem auto}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
<nav><a href="index.html">BOLT twin</a> &nbsp;·&nbsp; <a href="senses.html">Sensor bench</a> &nbsp;·&nbsp; <a href="ear.html">The toddler ear</a></nav>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<div class="columns">
<section id="arena">
<div id="cue"><h2>@@AG:fields:h2@@</h2><output id="beat">Listening</output></div>
<div id="signal"><i></i></div>
<canvas id="map" width="960" height="720" tabindex="0" aria-label="Two by one and a half metre sand field. Tap to plant a thumper or use arrow keys to place and move it."></canvas>
<output id="result" role="status">Tap the sand to plant a thumper.</output>
<input id="seek" type="range" min="0" max="1" value="@@AG:initial:seek@@" disabled aria-label="Scrub the hunt">
<div class="row"><button id="pause" disabled>@@AG:fields:button@@</button><button id="replay" disabled>@@AG:fields:button-2@@</button>
<select id="rate" aria-label="Playback speed"><option value="1">@@AG:fields:option@@</option><option value="4">@@AG:fields:option-2@@</option><option selected value="12">@@AG:fields:option-3@@</option><option value="30">@@AG:fields:option-4@@</option></select>
<button id="clear" disabled>@@AG:fields:button-3@@</button></div>
<div class="row"><label>@@AG:fields:label@@ <select id="shape">
<option value="wound">@@AG:fields:option-5@@</option><option value="mirror">@@AG:fields:option-6@@</option>
<option value="twice">@@AG:fields:option-7@@</option><option value="straight">@@AG:fields:option-8@@</option>
</select></label></div>
<canvas id="sleeve" width="960" height="252" aria-label="Five delayed samples touch rails on a cylinder. The end view shows their combined direction."></canvas>
<p class="small" id="shape-note"></p>
</section>
<div>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<div class="row"><label>@@AG:fields:label-2@@ <select id="sense"><option value="phase">@@AG:fields:option-9@@</option><option value="amplitude">@@AG:fields:option-10@@</option></select></label></div>
<div class="row"><label>@@AG:fields:label-3@@ <select id="surface"><option value="flat">@@AG:fields:option-11@@</option><option value="uneven">@@AG:fields:option-12@@</option><option value="smooth">@@AG:fields:option-13@@</option></select></label></div>
<div class="row"><label>@@AG:fields:label-4@@ <select id="pitch"><option value="switch">@@AG:fields:option-14@@</option><option value="0">@@AG:fields:option-15@@</option><option value="-.05">@@AG:fields:option-16@@</option><option value=".05">@@AG:fields:option-17@@</option></select></label></div>
<div class="row"><label>@@AG:fields:label-5@@ <select id="tune"><option value="adaptive">@@AG:fields:option-18@@</option><option value="startup">@@AG:fields:option-19@@</option><option value="always">@@AG:fields:option-20@@</option><option value="off">@@AG:fields:option-21@@</option></select></label></div>
<output id="estimate">Clock estimate · waiting</output>
<canvas id="bands" width="720" height="186" aria-label="Five Fourier chains from 8 to 12 Hz. Arrow angle shows phase and length shows strength."></canvas>
<p class="small">@@AG:fields:p-2@@</p>
<div class="row"><label><input id="delay" type="checkbox" checked> Sound takes time to travel</label></div>
<p class="small">@@AG:fields:p-3@@</p>
<details class="small"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
</details>
</section>
<section id="wide"><details>
<summary>@@AG:fields:summary-2@@</summary>
<div class="row"><label>@@AG:fields:label-6@@ <select id="example-ear">
<option value="live">@@AG:fields:option-22@@</option>
<option value="aligned">@@AG:fields:option-23@@</option>
<option value="missing">@@AG:fields:option-24@@</option>
<option value="opposed">@@AG:fields:option-25@@</option>
</select></label></div>
<canvas id="spectrum" width="720" height="340" aria-label="Frequency amplitudes above and signed harmonic residuals below, in order from 1 to 24 hertz"></canvas>
<output id="ear-note"></output>
<p class="small">@@AG:fields:p-8@@</p>
</details></section>
<section id="listen"><details><summary>@@AG:fields:summary-3@@</summary>
<p class="small">@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@ <b>follow</b>. Two spaced taps mean <b>stop</b>. A single tap gives no command.</p>
<div class="row"><button id="start" class="primary">@@AG:fields:button-4@@</button><button id="end" disabled>@@AG:fields:button-5@@</button><button id="example">@@AG:fields:button-6@@</button></div>
<p class="small">@@AG:fields:p-11@@</p>
<label class="small">@@AG:fields:label-7@@
<input id="file" type="file" accept=".jsonl,.ndjson,.txt"></label>
<p id="status" role="status" class="small"></p>
<canvas id="trace" width="1040" height="370" aria-label="Impulse strength over time, circles on detected peaks and a dashed threshold"></canvas>
<div class="row"><output id="goal"></output><output id="numbers"></output></div>
<output id="events" class="small"></output>
<div class="row"><button id="save" disabled>@@AG:fields:button-7@@</button><button id="apply" disabled>@@AG:fields:button-8@@</button></div>
<details class="small"><summary>@@AG:fields:summary-4@@</summary>
<p>@@AG:fields:p-12@@</p>
<label>@@AG:fields:label-8@@ <input type="number" id="threshold" min="0" step="any" placeholder="Auto"></label>
</details>
</details></section></div></div>
</main>
<script src="../style/pyro.js"></script>
<script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script>
<script src="../style/effortcell.js"></script>
<script src="twin.js"></script>
<script src="taps.js"></script>
<script src="helix.js"></script>
<script src="harmonics.js?v=helix1"></script>
<script src="thumper.js?v=helix1"></script>
<script src="thumper-view.js?v=helix1"></script>
<script>
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const ctx = $('trace').getContext('2d'), pen = Pyro.kit(ctx);
  ctx.scale(2,2);
  let rows = [], active = false, timeout, renderTimer, captureId = 0, lastEvent = -1;
  function show() {
    pen.ground(520,185);
    $('save').disabled = rows.length<2;
    $('apply').disabled = true;
    $('goal').textContent = $('numbers').textContent = $('events').textContent = '';
    if (rows.length < 2 || rows.at(-1).t - rows[0].t < 1) {
      $('numbers').textContent = 'Waiting for one second of quiet samples…';
      return;
    }
    const cut = $('threshold').valueAsNumber;
    let data;
    try { data = TapLab.analyze(rows,cut>0 ? cut : undefined); }
    catch (e) { $('numbers').textContent = e.message; return; }
    const {points,peaks,threshold,events,hz,goal} = data;
    if (!points.length) {
      $('numbers').textContent = 'Need at least three readings in the first second.';
      return;
    }
    const min=points[0].t, span=Math.max(.001,points.at(-1).t-min);
    const top=points.reduce((a,p)=>Math.max(a,p.value),Math.max(threshold,1e-8));
    const x=t=>18+484*(t-min)/span, y=v=>146-114*v/top;
    ctx.strokeStyle='#7b492b';ctx.lineWidth=1;ctx.setLineDash([6,5]);
    ctx.beginPath();ctx.moveTo(18,y(threshold));ctx.lineTo(502,y(threshold));ctx.stroke();
    ctx.setLineDash([]);ctx.beginPath();
    for (const p of points) ctx.lineTo(x(p.t),y(p.value));
    ctx.lineWidth=1.65;ctx.strokeStyle='#3a2210';ctx.stroke();
    for (const p of peaks) {
      pen.smudge(x(p.t),y(p.value),11,11,{tint:'ember'});
      pen.circle(x(p.t),y(p.value),5);
    }
    ctx.font='16px Georgia';ctx.fillStyle='#482b17';ctx.textAlign='left';
    ctx.fillText('Scale '+top.toPrecision(3),16,21);
    ctx.fillText('0 s',16,171);ctx.textAlign='right';ctx.fillText(span.toFixed(2)+' s',504,171);
    $('goal').textContent = goal;
    $('apply').disabled = goal==='listen';
    if (active && events.length && events.at(-1).t>lastEvent) {
      lastEvent=events.at(-1).t;
      applyGoal(goal);
    }
    $('numbers').textContent = peaks.length+' peaks · '+hz.toFixed(1)+' Hz · threshold '+threshold.toPrecision(3);
    $('events').textContent = events.map(e=>(e.t-min).toFixed(2)+' s  '+e.goal).join('  ·  ') || 'No pair detected yet.';
  }
  function finish() {
    captureId++;
    window.removeEventListener('devicemotion',receive);
    clearTimeout(timeout); clearInterval(renderTimer);
    active=false;$('start').disabled=false;$('end').disabled=true;
  }
  function sample() {
    finish();
    rows=Array.from({length:501},(_,i)=>({t:i/100,x:0,y:0,z:9.81+.002*Math.sin(i)+([145,175,300,390].includes(i)?1:0)}));
    $('status').textContent='Synthetic example · one quick pair and one spaced pair';
    show();
  }
  $('example').onclick=sample;
  $('threshold').oninput=show;
  $('file').onchange=async e=>{
    const file=e.target.files[0];if (!file) return;
    finish();const id=captureId;
    rows=[];show();e.target.value='';
    try {
      const text=await file.text();if (id!==captureId) return;
      rows=TapLab.parse(text);
      if (rows.length<2) throw Error('Too few accelerometer rows.');
      $('status').textContent=file.name+' · '+rows.length+' packets';
      show();
    } catch (err) { if (id===captureId) $('status').textContent='Could not read recording. '+err.message; }
  };
  let origin;
  function receive(e) {
    const a=e.accelerationIncludingGravity;
    if (!active || !a || ![a.x,a.y,a.z].every(Number.isFinite)) return;
    if (!rows.length) origin=e.timeStamp;
    const t=(e.timeStamp-origin)/1000;
    if (rows.length && t<=rows.at(-1).t) return;
    rows.push({t,x:a.x,y:a.y,z:a.z});
    $('status').textContent=t<1?'Calibrating… keep still.':'Listening · '+t.toFixed(1)+' s';
  }
  function stop() {
    finish();
    $('status').textContent=rows.length?'Phone capture ended · '+rows.length+' samples':'No motion samples. Check browser permissions or open a recording.';
    show();
  }
  $('end').onclick=stop;
  $('start').onclick=async()=>{
    finish();const id=captureId;
    $('start').disabled=true;
    $('status').textContent='Checking motion permission…';
    try {
      if (!window.DeviceMotionEvent) throw Error('Motion unavailable. Try HTTPS on a phone.');
      if (typeof DeviceMotionEvent.requestPermission==='function' && await DeviceMotionEvent.requestPermission()!=='granted') throw Error('Motion permission denied.');
      if (id!==captureId) return;
      rows=[];active=true;lastEvent=-1;$('end').disabled=false;
      sand.pause();
      $('result').textContent='Listening for a quick pair…';
      $('status').textContent='Waiting for motion data…';show();
      window.addEventListener('devicemotion',receive);
      renderTimer=setInterval(show,120);
      timeout=setTimeout(()=>{if (!rows.length) stop(); else timeout=setTimeout(stop,26000);},4000);
    } catch (err) { if (id===captureId) {finish();$('status').textContent=err.message;} }
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden && active) stop();});
  sample();
  const sand=mountThumper();
  function applyGoal(goal) {
    if (goal==='follow') sand.run();
    if (goal==='stop') {
      sand.pause();
      $('result').textContent='Stop heard · animation paused';
    }
  }
  $('apply').onclick=()=>applyGoal($('goal').textContent);
  $('save').onclick=()=>{
    const text=rows.map(({t,x,y,z})=>JSON.stringify({event:'sample',host_t:t,raw:{accelerometer:{x,y,z}}})).join('\n');
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([text],{type:'application/x-ndjson'}));
    link.download='tap-samples.jsonl';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  };
})();
</script>
</body>
</html>
