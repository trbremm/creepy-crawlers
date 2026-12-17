<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@ &middot; @@AG:fields:title-2@@</title>
<meta name="description" content="Move the shelter and watch a pillbug choose between walking and rolling.">
<link rel="stylesheet" href="../style/pyro.css">
<style>
:root {
  color-scheme: light dark;
  --paper: light-dark(#f5eee1, #1d1813);
  --panel: light-dark(#fbf6ed, #292018);
  --ink: light-dark(#352416, #f0dfc7);
  --muted: light-dark(#66513c, #cbb495);
  --edge: light-dark(#d5c3a9, #63503b);
  --accent: light-dark(#854a2b, #e5a678);
}
* { box-sizing: border-box }
body {
  height: 100vh;
  height: 100dvh;
  display: grid;
  grid-template-rows: auto auto minmax(0, 1fr);
  margin: 0;
  overflow: hidden;
  background: var(--paper);
  color: var(--ink);
  font: 14px/1.35 system-ui, sans-serif;
}
header, main { width: min(1540px, 100%); margin-inline: auto }
header { display: flex; align-items: center; gap: 12px; padding: 8px clamp(10px, 2vw, 24px) }
h1, h2 { font: 500 24px/1.05 Georgia, serif; margin: 0 }
h1 { font-size: clamp(24px, 3vw, 34px); letter-spacing: -.035em }
.cc-home {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 8px; border: 1px solid var(--edge); border-radius: 6px;
  color: var(--ink); text-decoration: none; font-weight: 600;
}
.cc-home:hover { border-color: var(--accent) }
.cc-home svg { width: 14px; height: 14px }
.board {
  display: grid;
  grid-template-columns: minmax(0, 1fr) clamp(254px, 25vw, 326px);
  min-height: 0;
  gap: clamp(8px, 2vw, 22px);
  padding: 0 clamp(10px, 2vw, 24px) 10px;
}
.viewport {
  display: grid; place-items: start center;
  min-width: 0; min-height: 0;
  container-type: size;
}
.stage {
  position: relative; width: min(100%, calc(100cqh * 100 / 62)); aspect-ratio: 100 / 62;
  border-radius: 8px; overflow: hidden; background: #e8c99b;
  box-shadow: 0 2px 12px #41240e29;
}
canvas { display: block; width: 100%; height: auto; cursor: crosshair; touch-action: manipulation }
#gardenStatus {
  position: absolute; inset: 0; display: grid; place-items: center;
  margin: 0; padding: 20px; text-align: center; color: #352416; background: #e8c99b;
}
[hidden] { display: none !important }
aside {
  min-height: 0; min-width: 0; padding: 2px 8px 12px 2px;
  overflow-y: auto; overscroll-behavior: contain; scrollbar-gutter: stable;
  scroll-padding: 10px;
}
.controls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px 8px }
#gapControls:not([hidden]) { display: contents }
.field { min-width: 0 }
#nose { grid-column: 1 / -1; padding: 8px; border: 1px solid var(--edge); border-radius: 6px; background: var(--panel) }
#nose svg { display: block; width: 100%; height: 42px; margin-block: 4px }
#nose output { font-size: 13px; font-weight: 650 }
#nose small { display: block; color: var(--muted) }
.field label { display: flex; align-items: baseline; justify-content: space-between; gap: 4px; margin-bottom: 3px }
label { font-size: 13px; font-weight: 650 }
button, select {
  min-height: 34px; padding: 4px 6px; border: 1px solid var(--edge);
  border-radius: 5px; background: var(--panel); color: inherit; font: inherit; font-size: 13px;
}
select, input[type="range"] { width: 100%; min-width: 0; accent-color: var(--accent) }
input[type="range"] { margin: 0; min-height: 29px }
button { cursor: pointer }
button:hover { border-color: var(--accent) }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }
.buttons { grid-column: 1 / -1; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px }
.primary { background: var(--accent); color: var(--paper); border-color: transparent }
.readout, details { margin-top: 12px; padding-top: 9px; border-top: 1px solid var(--edge) }
.readout h2 { margin-bottom: 7px; font-size: 21px }
.gauge {
  display: grid; grid-template-columns: 74px minmax(0, 1fr) 32px; gap: 6px; align-items: center;
  margin-block: 4px;
}
meter { width: 100%; accent-color: var(--accent) }
output, dd { font-variant-numeric: tabular-nums }
.gauge output { text-align: right }
dl { display: grid; grid-template-columns: 1fr auto; gap: 3px 8px; margin: 8px 0 0; font-size: 13px }
dt, details p { color: var(--muted) }
dd { margin: 0; text-align: right }
summary { cursor: pointer; color: var(--accent); font-weight: 650 }
details p { margin: 6px 0 0 }
@media (max-width: 700px) and (orientation: portrait), (max-width: 490px) {
  .board { grid-template-columns: 1fr; grid-template-rows: min(46dvh, 62vw) minmax(0, 1fr); gap: 8px }
  aside { padding-left: 2px }
  button, select { min-height: 39px }
}
@media (max-height: 460px) and (orientation: landscape) {
  header { padding-block: 4px }
  h1 { font-size: 23px }
  .board { padding-bottom: 5px }
}
.arenas { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px }
.arenas button { display: grid; justify-items: center; gap: 1px; padding: 5px 2px 4px; min-height: 0; font-size: 11.5px; line-height: 1.1 }
.arenas svg { width: 38px; height: 26px; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round }
.arenas button[aria-pressed="true"] { background: rgba(180,70,26,.16); border-color: #b4461a; color: #7a2e10 }
.arenaField { grid-column: 1 / -1 }
.field .label { font-size: 13px; opacity: .8 }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js" data-reference></script>
</head>
<body data-cc-more="off">
<header>
<h1>@@AG:fields:h1@@ &middot; @@AG:fields:h1-2@@</h1>
</header>
<main class="board">
<div class="viewport">
  <div class="stage" id="stage">
    <p id="gardenStatus" role="status">@@AG:fields:p@@&hellip;</p>
    <canvas id="garden" width="1000" height="620" aria-label="Pillbug arena. Click the ground to move the shelter, or use the near and far shelter buttons."></canvas>
  </div>
</div>
<aside tabindex="0" aria-label="Pillbug controls and observations">
<p style="margin:0 0 8px"><a style="color:var(--accent)" id="labLink" href="?lab=1">Compare brains in the lab</a></p>
<div data-material="Shell and drive">Move the shelter near, then far.</div>
<section class="controls">
<div class="field">
  <label for="camera">@@AG:fields:label@@</label>
  <select id="camera"><option value="relief">@@AG:fields:option@@</option><option value="plan" selected>@@AG:fields:option-2@@</option></select>
</div>
<div id="gapControls" hidden>
  <div class="field">
    <label for="gapWidth">@@AG:fields:label-2@@</label>
    <select id="gapWidth"><option value="0.85">@@AG:fields:option-3@@</option><option value="0.98">@@AG:fields:option-4@@</option><option selected value="1.05">@@AG:fields:option-5@@</option><option value="1.30">@@AG:fields:option-6@@</option><option value="1.80">@@AG:fields:option-7@@</option><option value="2.40">@@AG:fields:option-8@@</option></select>
  </div>
  <div class="field">
    <label for="gapTrial">@@AG:fields:label-3@@</label>
    <select id="gapTrial"><option value="0">@@AG:fields:option-9@@</option><option value="1">@@AG:fields:option-10@@</option><option value="2">@@AG:fields:option-11@@</option></select>
  </div>
</div>
<div class="field">
  <label for="sensing">@@AG:fields:label-4@@</label>
  <select id="sensing"><option value="feelers">@@AG:fields:option-12@@</option><option value="contact">@@AG:fields:option-13@@</option></select>
</div>
<div class="field">
  <label for="initialNeed">@@AG:fields:label-5@@ <output id="initialNeedValue" for="initialNeed">80%</output></label>
  <input id="initialNeed" type="range" min="0" max="100" value="@@AG:initial:initialNeed@@">
</div>
<div class="field">
  <label for="initialReserve">@@AG:fields:label-6@@ <output id="initialReserveValue" for="initialReserve">84%</output></label>
  <input id="initialReserve" type="range" min="0" max="100" value="@@AG:initial:initialReserve@@">
</div>
<div class="field" id="azimuthRow">
  <label for="azimuth">@@AG:fields:label-7@@</label>
  <input id="azimuth" type="range" min="-48" max="48" value="@@AG:initial:azimuth@@">
</div>
<div class="field labOnly" hidden>
  <label for="mind">@@AG:fields:label-8@@</label>
  <select id="mind">
    <option value="intact">@@AG:fields:option-14@@ &middot; @@AG:fields:option-15@@</option>
    <option value="extended">@@AG:fields:option-16@@ &middot; @@AG:fields:option-17@@</option>
    <option value="cut">@@AG:fields:option-18@@ &middot; @@AG:fields:option-19@@</option>
    <option value="original">@@AG:fields:option-20@@</option>
  </select>
</div>
<div class="field">
  <label for="demo">@@AG:fields:label-9@@</label>
  <select id="demo">
    <option value="manual">@@AG:fields:option-21@@</option>
    <option value="short">@@AG:fields:option-22@@ &middot; @@AG:fields:option-23@@</option>
    <option value="long">@@AG:fields:option-24@@ &middot; @@AG:fields:option-25@@</option>
    <option value="shuttle">@@AG:fields:option-26@@</option>
  </select>
</div>
<div class="buttons">
  <button id="pause" class="primary" type="button">@@AG:fields:button@@</button>
  <button id="reset" type="button">@@AG:fields:button-2@@</button>
  <button id="near" type="button" aria-label="Near shelter">@@AG:fields:button-3@@</button>
  <button id="far" type="button" aria-label="Far shelter">@@AG:fields:button-4@@</button>
</div>
<div class="field arenaField">
  <span class="label">Arena</span>
  <div id="arenas" class="arenas" role="group" aria-label="Arena"><button type="button" data-ground="hills" aria-pressed="false" title="Rolling hills"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M2 24c6 0 7-13 13-13s7 9 11 9 5-12 12-12"/><path d="M9 24c3 0 4-6 6-6s3 4 5 4" opacity=".55"/></svg><span>Hills</span></button><button type="button" data-ground="ramp" aria-pressed="false" title="One long climb to a ledge"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M2 24h10c6 0 10-14 16-14h10"/><path d="M14 24c4 0 7-6 10-6" opacity=".55"/></svg><span>Ramp</span></button><button type="button" data-ground="spatial" aria-pressed="false" title="Hillside garden"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M2 24C10 24 12 9 20 9s10 15 18 15"/><circle cx="9" cy="17" r="1.6"/><circle cx="31" cy="18" r="1.3"/><circle cx="25" cy="14" r="1"/></svg><span>Hillside</span></button><button type="button" data-ground="gap" aria-pressed="false" title="Narrowing gap"><svg viewBox="0 0 40 28" aria-hidden="true"><ellipse cx="11" cy="14" rx="8" ry="6"/><ellipse cx="30" cy="14" rx="8" ry="6"/><path d="M20.5 25V5" stroke-dasharray="2 2.5"/></svg><span>Gap</span></button><button type="button" data-ground="stones" aria-pressed="false" title="Level stony garden"><svg viewBox="0 0 40 28" aria-hidden="true"><ellipse cx="10" cy="17" rx="6" ry="4.5"/><ellipse cx="25" cy="10" rx="5" ry="4"/><ellipse cx="30" cy="21" rx="4" ry="3.2"/></svg><span>Stones</span></button><button type="button" data-ground="uneven" aria-pressed="false" title="Uneven gravel"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M2 20c3-4 5 3 8-1s5 2 8-2 5 3 8-1 5 2 8-1 4 1 4 1"/><circle cx="8" cy="11" r="1"/><circle cx="20" cy="8" r="1"/><circle cx="31" cy="11" r="1"/></svg><span>Bumpy</span></button><button type="button" data-ground="mixed" aria-pressed="false" title="Gravel crossing"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M14 3v22M26 3v22"/><circle cx="18" cy="8" r="1.3"/><circle cx="22" cy="14" r="1.3"/><circle cx="17" cy="19" r="1.3"/><circle cx="23" cy="23" r="1"/></svg><span>Crossing</span></button><button type="button" data-ground="smooth" aria-pressed="false" title="Smooth ground"><svg viewBox="0 0 40 28" aria-hidden="true"><path d="M3 20h34"/><path d="M8 14h24" opacity=".35"/></svg><span>Smooth</span></button><button type="button" data-ground="gravel" aria-pressed="false" title="All gravel"><svg viewBox="0 0 40 28" aria-hidden="true"><circle cx="7" cy="8" r="1.4"/><circle cx="17" cy="12" r="1.4"/><circle cx="28" cy="7" r="1.4"/><circle cx="34" cy="17" r="1.4"/><circle cx="11" cy="20" r="1.4"/><circle cx="23" cy="22" r="1.4"/><circle cx="25" cy="15" r="1"/></svg><span>Gravel</span></button></div>
  <select id="ground" hidden aria-hidden="true"><option value="hills">@@AG:fields:option-27@@</option><option value="ramp">@@AG:fields:option-28@@</option><option value="spatial">@@AG:fields:option-29@@</option><option value="gap">@@AG:fields:option-30@@</option><option value="stones">@@AG:fields:option-31@@</option><option value="uneven">@@AG:fields:option-32@@</option><option value="mixed">@@AG:fields:option-33@@</option><option value="smooth">@@AG:fields:option-34@@</option><option value="gravel">@@AG:fields:option-35@@</option></select>
</div>
<div id="gapControls" hidden>
  <div class="field">
    <label for="gapWidth">@@AG:fields:label-10@@</label>
    <select id="gapWidth"><option value="0.85">@@AG:fields:option-36@@</option><option value="0.98">@@AG:fields:option-37@@</option><option selected value="1.05">@@AG:fields:option-38@@</option><option value="1.30">@@AG:fields:option-39@@</option><option value="1.80">@@AG:fields:option-40@@</option><option value="2.40">@@AG:fields:option-41@@</option></select>
  </div>
  <div class="field">
    <label for="gapTrial">@@AG:fields:label-11@@</label>
    <select id="gapTrial"><option value="0">@@AG:fields:option-42@@</option><option value="1">@@AG:fields:option-43@@</option><option value="2">@@AG:fields:option-44@@</option><option value="3">@@AG:fields:option-45@@</option></select>
  </div>
</div>
<div class="field">
  <label for="sensing">@@AG:fields:label-12@@</label>
  <select id="sensing"><option value="feelers">@@AG:fields:option-46@@</option><option value="contact">@@AG:fields:option-47@@</option></select>
</div>
<div class="field">
  <label for="wants">@@AG:fields:label-13@@</label>
  <select id="wants"><option value="hand">@@AG:fields:option-48@@</option><option value="designed">@@AG:fields:option-49@@</option><option value="grown">@@AG:fields:option-50@@</option></select>
</div>
<div class="field">
  <label for="loadSense">@@AG:fields:label-14@@</label>
  <select id="loadSense"><option value="off">@@AG:fields:option-51@@</option><option value="shell">@@AG:fields:option-52@@</option><option value="shared">@@AG:fields:option-53@@</option></select>
</div>
<div class="field labOnly" hidden>
  <label for="scentMode">@@AG:fields:label-15@@</label>
  <select id="scentMode"><option value="off">@@AG:fields:option-54@@</option><option value="eye">@@AG:fields:option-55@@</option><option value="reverse">@@AG:fields:option-56@@</option><option value="exact">@@AG:fields:option-57@@</option></select>
</div>
<div id="nose" hidden>
  <output id="trend"></output>
  <svg viewBox="0 0 240 44" preserveAspectRatio="none" role="img" aria-label="Recent scent changes. Warmer above the line, colder below.">
    <path d="M0 22H240" stroke="var(--edge)"/>
    <path id="warmer" stroke="#c86432" stroke-width="8"/>
    <path id="colder" stroke="#348696" stroke-width="8"/>
  </svg>
  <small>Half-second samples · warmer above, colder below</small>
</div>
<div class="field">
  <label for="initialNeed">@@AG:fields:label-16@@ <output id="initialNeedValue" for="initialNeed">80%</output></label>
  <input id="initialNeed" type="range" min="0" max="100" value="@@AG:initial:initialNeed-2@@">
</div>
<div class="field">
  <label for="initialReserve">@@AG:fields:label-17@@ <output id="initialReserveValue" for="initialReserve">84%</output></label>
  <input id="initialReserve" type="range" min="0" max="100" value="@@AG:initial:initialReserve-2@@">
</div>
</section>
<section class="readout">
<h2 id="posture" role="status">@@AG:fields:h2@@</h2>
<div id="echoPanel">
  <dl>
    <dt>Scent jumps</dt><dd id="jumpCount">0</dd>
    <dt>Last choice</dt><dd id="lastChoice">&mdash;</dd>
    <dt>Motor command</dt><dd id="echoDrive">Following</dd>
  </dl>
  <div class="gauge"><label for="restGate">@@AG:fields:label-18@@</label><meter id="restGate" max="1"></meter><output id="restValue"></output></div>
</div>
<div class="gauge"><label for="seekWant">@@AG:fields:label-19@@</label><meter id="seekWant" max="1"></meter><output id="seekValue"></output></div>
<div class="gauge"><label for="rollWant">@@AG:fields:label-20@@</label><meter id="rollWant" max="1"></meter><output id="rollValue"></output></div>
<div class="gauge"><label for="need">@@AG:fields:label-21@@</label><meter id="need" max="1"></meter><output id="needValue"></output></div>
<div class="gauge"><label for="energy">@@AG:fields:label-22@@</label><meter id="energy" max="1"></meter><output id="energyValue"></output></div>
<dl><dt>Spent on curl / walk / roll</dt><dd id="energySpent"></dd><dt>Speed</dt><dd id="speed"></dd><dt>Rolling motor work</dt><dd id="rollWork"></dd><dt id="grownRow" hidden>Learned costs (share of reserve)</dt><dd id="grownNote" hidden></dd><dt id="loadRow" hidden>Felt load · shell store / leg store</dt><dd id="load" hidden></dd><dt>Shelter scent</dt><dd id="scent"></dd><dt>Ground pickups</dt><dd id="texture"></dd><dt id="whiskerRow">Whisker touch</dt><dd id="whiskers"></dd><dt>Body height</dt><dd id="elevation"></dd><dt id="gapReadout" hidden>Gap outcome</dt><dd id="gapResult" hidden></dd><dt>Trip time</dt><dd id="time"></dd></dl>
</section>
<details><summary>@@AG:fields:summary@@</summary>
<p class="labOnly" hidden>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p class="labOnly" hidden>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@&rsquo;@@AG:fields:p-8@@ <b>Load sense</b> gives the shell (and the legs) their own small energy stores and lets them pass up how hard the ground pulls back: the motors&rsquo; push minus what went into speeding up. That load enters the roll desire where rough ground does, so nothing is retrained. On the <b>Ramp</b>, with shell and legs both feeling it, the bug uncurls on a steep climb and crawls up. If only the shell feels it, it curls and uncurls over and over, because the load stops once it stops rolling. On gentler slopes the desire lands at the shell&rsquo;s tipping point and it dithers. Crawling uphill is not cheaper for this body: both gaits pay for the height, and walking also costs twice as much per metre.</p>
<p><b>Wants designed</b> swaps who wrote what the pillbug wants. <b>By hand</b> is the pillbug above: a person wrote the formulas its wants were schooled on. <b>From the body card</b> is a pillbug whose wants a program wrote from a list of its senses, its actions and what each gait costs per metre. Its rule for rolling is plain arithmetic: curl up when the way left is long enough to earn back the cost of curling, and open again where rolling costs more than walking. The costs were measured on the body. With costs typed in from the old price list it rolled onto gravel and starved, 0 of 18 trips on the Crossing; with measured costs it opens for gravel like the hand-made one and arrives on every arena (430 of 432 trips against 405, at four board densities). It rolls right into the shelter, so it is quicker. It is clumsier among the Stones: it turns away only while a whisker touches, then turns back. Its legs, shell and rolling reflexes are the same frozen parts as before. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1645-pillbug-designed-without-a-hand-results-against.md">Read the entry</a>.</p>
<p><b>Grown from a genome</b> is a third pillbug. It is born with the same wants, but nobody gives it the price of walking and rolling to keep: it feels its own reserve drop and works the prices out while it lives. Its leg clock is a ring of eight cells grown from one line of its genome, &ldquo;flash every 16 ticks&rdquo;. Its memory for stones starts with no cells and grows when it bumps the same stone twice. Watch <b>Learned costs</b> in the readout change as it travels; it keeps what it learned from trip to trip until you reload the page. On 432 trips it arrived 422 times fresh from the genome and 431 times after a short childhood (by hand 405, from the body card 430), and on the Crossing it spends the least of the three, because it learned that a roll already going is cheap and getting going is dear. Three things went wrong and taught us something. Born believing gravel is cheap, it dies on its first gravel before it can learn otherwise: a deadly cost has to be in the genome. Until it could feel the tilt of the ground, the hills taught it that rolling is dear everywhere. Its grown stone memory does not help, and at first it did not care about stones at all: with both front whiskers pressed alike it pushed head-on for seconds (61 bumps a trip). Now it listens to its accelerometer. Summed over one beat of its leg clock, the accelerometer tells it how fast it is really going; pushing with a whisker pressed and not moving is a stall, and a stall turns it aside, always to the same side. Bumps fell to 11 a trip and it arrives on 60 of 72 Stones trips fresh and 62 after a childhood (before: 54 and 49; designed 70). The rest starved a few steps short, and not from bumps: it curled up on a clear stretch, paid for getting going, and met the next rough patch a hand's width later, which its feelers cannot see coming. So it now remembers how far its last roll got, and counts on the next one lasting that far plus however far it has walked since. With that it arrives on 66 of 72 Stones trips fresh from the genome and 71 after a childhood, one more than the designed pillbug. The same memory hurts a newborn on the Hills: it gives up its first roll on the first rise, concludes that rolls are short here, and walks (68 of 72); after a childhood, 72. On the Hills in this toy it gives up its roll at every rise and walks, slowly, because it expects the slope under its feet to last the whole way. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1732-pillbug-grown-from-a-genome-results-on-432-trips.md">Read the entry</a>.</p>
</details>
</aside>
</main>
<script src="../style/pyro.js"></script>
<script>
  const showGardenLoadError = () => {
    document.getElementById('gardenStatus').textContent =
      'The garden could not start. Reload the page or open it through the project preview.';
  };
  if (location.protocol === 'file:') {
    const script = document.createElement('script');
    script.src = './view-offline.js';
    script.addEventListener('error', showGardenLoadError);
    window.addEventListener('error', event => {
      if (event.filename === script.src) showGardenLoadError();
    });
    document.body.append(script);
  } else {
    import('./view.mjs?v=grown3').catch(error => {
      console.error(error);
      showGardenLoadError();
    });
  }
</script>
</body>
</html>
