<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>#bench{max-width:1180px;margin:2em auto;padding:0 4%}
#bench .cc-stage{background:none;box-shadow:none}
#plate{border-radius:14px;overflow:hidden}
#bench .cc-side{min-width:0}
#bench h2,#bench p{margin:0 0 .45em}
#bench .cc-lede{margin-bottom:1.2em}
#bench .cc-row{margin:.65em 0}
#bench fieldset{margin:0;padding:0;border:0;min-width:0}
#bench label{display:block;margin:.5em 0}
#bench select{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);padding:.3em;border-radius:6px;max-width:100%}
#bench section{border-top:1px solid var(--line);padding-top:.6em}
#bench pre,#bench output{white-space:pre-wrap;overflow-wrap:anywhere;display:block}
#bench output{font-size:1.2em}
#bench button:disabled,#bench fieldset:disabled{opacity:.55}
#bench summary{cursor:pointer}
#bench td,#bench th{padding:.1em .45em;text-align:left}
#bench #rows{max-height:14em;overflow:auto}
</style>
<style>
#bench #profiles{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:12px 0}
#profiles button{padding:9px 3px;border-radius:12px}
#profiles small{display:block;font-variant-numeric:tabular-nums}
input[type=range]{width:100%;accent-color:var(--acc)}
#bench section{margin-bottom:18px}
#bench #meter{font-size:1.45em}
#bench #stats{display:grid;grid-template-columns:repeat(3,1fr);margin:14px 0;gap:8px}
#stats b{display:block;font-size:1.5em;font-variant-numeric:tabular-nums}
#bench .cc-title{font-size:clamp(2rem,4vw,3.4rem)}
</style>
<style>/* site.css: the one shared look of every page (2026-12-13). Guide: ../style/SITE.md.
   Load it AFTER a page's own <style>, with site.js:
     <link rel="stylesheet" href="../style/site.css">
     <script src="../style/site.js" defer></script>
   It sets the colours (the owner's pyrography board: pale wood, burnt sepia, soft washes), the type
   (Alegreya for titles, Alegreya Sans for text), the top bar and the shared components, all named cc-*.
   Page CSS may add its own classes; it should not redefine the tokens below. */

:root{color-scheme:light dark;
  /* the board and the burner */
  --bg:light-dark(#faf6ee,#161519);--panel:light-dark(#fffdf8,#1f1d22);--ink:light-dark(#2f2822,#ebe5db);
  --mute:light-dark(#6d635a,#b8afa3);--dim:light-dark(#978d82,#8c847a);--line:light-dark(#e9e1d3,#34312f);
  --acc:light-dark(#a4441c,#e8a06a);--accent:var(--acc);--code:light-dark(#f4eee3,#232126);
  /* soft washes, the only colour (Pyro.tint) */
  --ember:light-dark(#b4461a,#ff8a4c);--ash:light-dark(#3f6a8a,#86b6e3);--moss:light-dark(#5d7a2a,#a9cf6a);
  --ochre:light-dark(#a8761f,#e2b45a);--plum:light-dark(#7a3d5c,#d79bbb);--sea:light-dark(#2f6e78,#82c4cc);
  --ok:var(--moss);--warn:var(--ember);
  --wood:#ead6ab;--burn:#3a2210;
  /* type */
  --serif:Alegreya,"Iowan Old Style","Palatino Linotype",Georgia,serif;
  --sans:"Alegreya Sans","Segoe UI",system-ui,-apple-system,sans-serif;
  --mono:ui-monospace,"Cascadia Code",Consolas,monospace;
  --radius:12px;--read:68ch}

html{-webkit-text-size-adjust:100%}
.cc-moire{position:fixed;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none;fill:none;
  stroke:var(--lv,var(--acc));stroke-width:.7;opacity:.075}
@media (prefers-color-scheme:dark){.cc-moire{opacity:.11}}
@media print{.cc-moire{display:none}}
body{background:var(--bg);color:var(--ink);font-family:var(--sans)}
h1,h2,h3,h4{font-family:var(--serif);color:var(--ink);text-wrap:balance}
a{color:var(--acc)}
button,select,input,textarea{font-family:inherit}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}

/* ---------- the top bar (inserted by site.js) ---------- */
.cc-bar~.cc-home,.cc-bar~* .cc-home{display:none!important}   /* the old Home pill: the bar replaces it */
.cc-bar{display:flex;align-items:center;gap:10px 18px;flex-wrap:wrap;padding:10px clamp(12px,3vw,28px);
  border-bottom:1px solid var(--line);font:500 15px/1.3 var(--sans);color:var(--mute);background:var(--bg);position:relative;z-index:60}
.cc-bar a{color:inherit;text-decoration:none}
.cc-bar a:hover{color:var(--acc)}
.cc-mark{display:inline-flex;align-items:center;gap:8px;font:700 18px/1 var(--serif);color:var(--ink)!important;letter-spacing:.01em}
.cc-mark svg{width:26px;height:26px;flex:none}
.cc-crumb{display:flex;align-items:center;gap:6px;flex-wrap:wrap;min-width:0}
.cc-crumb .sep{opacity:.5}
.cc-crumb b{font-weight:500;color:var(--ink)}
.cc-q{display:inline-flex;align-items:center;gap:6px;margin-left:8px;padding:3px 12px 3px 8px;border-radius:999px;font:italic 500 15px/1.3 var(--serif);color:var(--ink);
  background:color-mix(in srgb,var(--lv,var(--acc)) 12%,transparent);border:1px dashed color-mix(in srgb,var(--lv,var(--acc)) 45%,transparent)}
.cc-q svg{width:15px;height:15px;flex:none;color:var(--lv,var(--acc))}
@media (max-width:640px){.cc-q{margin-left:0;font-size:14px}}
.cc-bar .cc-links{margin-left:auto;display:flex;gap:16px}
.cc-tag{display:inline-block;padding:2px 9px;border-radius:999px;font:700 11.5px/1.5 var(--sans);letter-spacing:.08em;text-transform:uppercase;
  background:color-mix(in srgb,var(--lv,var(--acc)) 16%,transparent);color:var(--lv,var(--acc))}
.cc-float{position:fixed;left:10px;top:10px;z-index:950;display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;
  border-radius:50%;background:var(--panel);border:1px solid var(--line);box-shadow:0 2px 10px rgba(58,34,21,.18)}
.cc-float svg{width:26px;height:26px}

/* the five levels and their wash */
.lv-idea{--lv:var(--ember)} .lv-creatures{--lv:var(--moss)} .lv-parts{--lv:var(--ochre)}
.lv-volume{--lv:var(--sea)} .lv-method{--lv:var(--plum)} .lv-archive{--lv:var(--dim)}

/* ---------- page bodies ---------- */
.cc-read{max-width:880px;margin:0 auto;padding:clamp(18px,4vw,44px) clamp(14px,4vw,32px) 64px;font-size:18px;line-height:1.6}
.cc-read p,.cc-read li{max-width:var(--read)}
.cc-wide{max-width:1280px;margin:0 auto;padding:clamp(14px,3vw,28px) clamp(12px,3vw,28px) 56px}
.cc-kicker{font:700 13px/1.2 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--lv,var(--acc));margin:0 0 8px}
.cc-title{font:700 clamp(32px,5.4vw,52px)/1.05 var(--serif);margin:0 0 12px;letter-spacing:-.01em}
.cc-lede{font:400 clamp(18px,2.2vw,21px)/1.5 var(--sans);color:var(--ink);max-width:60ch;margin:0 0 18px}
.cc-mute{color:var(--mute)}

/* a toy: the live view stays in sight (sticky) while the text and controls scroll beside it */
.cc-toy{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(300px,1fr);gap:clamp(16px,3vw,32px);align-items:start}
.cc-stage{position:sticky;top:12px;border-radius:var(--radius);overflow:hidden;background:var(--wood);box-shadow:0 1px 0 var(--line),0 10px 30px -18px rgba(58,34,21,.55)}
.cc-stage canvas{display:block;width:100%;height:auto}
.cc-side{display:grid;gap:14px;font-size:16.5px;line-height:1.55}
@media (max-width:860px){.cc-toy{grid-template-columns:1fr}.cc-stage{position:relative;top:0}}

/* controls */
.cc-controls{display:grid;gap:10px;padding:14px;border:1px solid var(--line);border-radius:var(--radius);background:var(--panel)}
.cc-row{display:flex;align-items:center;gap:8px 12px;flex-wrap:wrap}
.cc-row>label:first-child{min-width:7em;color:var(--mute);font-weight:500}
.cc-btn{appearance:none;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:7px 15px;
  font:500 15px/1.2 var(--sans);cursor:pointer}
.cc-btn:hover{border-color:var(--acc);color:var(--acc)}
.cc-btn.on,.cc-btn[aria-pressed="true"],.cc-btn.primary{background:var(--ink);border-color:var(--ink);color:var(--panel)}
.cc-seg{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden}
.cc-seg .cc-btn{border:0;border-radius:0}
input[type=range]{accent-color:var(--acc)}
.cc-meter{height:7px;border-radius:4px;background:color-mix(in srgb,var(--ink) 10%,transparent);overflow:hidden}
.cc-meter>i{display:block;height:100%;background:var(--lv,var(--acc));opacity:.75}

/* reading parts */
.cc-note{margin:14px 0;padding:10px 14px;border-left:3px solid var(--lv,var(--acc));background:var(--panel);border-radius:0 8px 8px 0;font-size:.95em;max-width:var(--read)}
.cc-note b:first-child{color:var(--lv,var(--acc))}
.cc-claims{border-collapse:collapse;margin:12px 0 16px;font-size:15.5px;width:100%;max-width:820px}
.cc-claims th,.cc-claims td{padding:6px 12px 6px 0;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
.cc-claims th{color:var(--mute);font-weight:600}
.cc-claims .ok{color:var(--moss)} .cc-claims .fail{color:var(--ember)}
.cc-figure{margin:16px 0}
.cc-figure figcaption{font-size:14.5px;color:var(--mute);margin-top:6px;max-width:var(--read)}
.cc-read pre,.cc-pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow-x:auto;font:13.5px/1.5 var(--mono)}
details.cc-more-text{margin:14px 0;border-top:1px solid var(--line);padding-top:10px}
details.cc-more-text>summary{cursor:pointer;font:600 16px var(--serif);color:var(--acc)}

/* ---------- cards (landing page and "more" rows) ---------- */
.cc-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px}
.cc-card{position:relative;display:flex;flex-direction:column;gap:4px;padding:10px 10px 14px;background:var(--panel);border:1px solid var(--line);
  border-radius:var(--radius);color:var(--ink);text-decoration:none;transition:border-color .15s,transform .15s,box-shadow .15s}
.cc-card:hover,.cc-card:focus-visible{border-color:var(--lv,var(--acc));transform:translateY(-2px);box-shadow:0 10px 24px -16px rgba(58,34,21,.6)}
.cc-card b{font:700 18px/1.2 var(--serif);color:var(--ink);padding:0 4px}
.cc-card span{font-size:15px;line-height:1.45;color:var(--mute);padding:0 4px}
.cc-card .cc-tag{position:absolute;top:16px;left:16px}
.cc-plate,.cc-card>svg,.cc-card>img{display:block;width:100%;height:auto;aspect-ratio:2;object-fit:cover;border-radius:8px;margin-bottom:8px;
  --ink:#3a2210;--mute:#6b4c33;--acc:#8a3b1e;--part:#8a5a12;--ok:#4d6b1f;--bg:#f1e0bb;--panel:#f4e4c4;--line:#c9ab7c;
  background:radial-gradient(ellipse at 50% 45%,#efdcb2 35%,#dcc193 100%);color:#3a2210}
.cc-card>svg{filter:url(#pyro-wobble)}
.cc-cards.feature{grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr));gap:18px}
.cc-cards.feature .cc-card{padding:12px 12px 18px;border-color:color-mix(in srgb,var(--lv,var(--acc)) 35%,var(--line))}
.cc-cards.feature .cc-card b{font-size:clamp(22px,2.4vw,26px)}
.cc-cards.feature .cc-card span{font-size:16px}
.cc-cards.feature .cc-card>svg,.cc-cards.feature .cc-card>img{aspect-ratio:1.5}
.cc-card>img{object-fit:contain;padding:6% 0}
.cc-cards.small{grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}
.cc-cards.small .cc-card b{font-size:16px}
.cc-cards.small .cc-card span{font-size:14px}
/* the schematic vocabulary inside card drawings */
.cc-card .ln{fill:none;stroke:var(--mute);stroke-width:1.5}.cc-card .ln.thin{stroke-width:1;opacity:.7}
.cc-card .dt circle{fill:var(--acc)}.cc-card .dt circle.b{fill:#3b6ea5}
.cc-card .seam{stroke:#c0391b;stroke-width:4;fill:none;stroke-linecap:round}
.cc-card .tx{font:600 12px var(--sans);fill:var(--ink)}.cc-card .tx.sm{font-size:11px;fill:var(--mute)}.cc-card .tx.acc{fill:var(--acc)}.cc-card .tx.mu{fill:var(--mute)}.cc-card .tx.inv{fill:var(--panel)}
.cc-card .cell rect{fill:var(--panel);stroke:var(--ink);stroke-width:1.3}.cc-card .cell rect.on{fill:var(--ink)}
.cc-card .head{fill:#c0391b}
.cc-card .body{fill:none;stroke:var(--ink);stroke-width:8;stroke-linecap:round}
.cc-card .leg{fill:none;stroke:var(--ink);stroke-width:2.2;stroke-linecap:round}
.cc-card .food{fill:#c0391b}
.cc-card .part,.cc-card .part rect{fill:var(--panel);stroke:var(--acc);stroke-width:2}
.cc-card .hand{fill:var(--panel);stroke:var(--mute);stroke-width:1.5;stroke-dasharray:4 3}
.cc-card .port{fill:var(--acc);fill-opacity:.25;stroke:var(--acc);stroke-width:1.5}
.cc-card .wire,.cc-card .wire line{stroke:var(--mute);stroke-width:1.6;fill:none}
.cc-card .plank{fill:var(--acc);opacity:.45}.cc-card .fdk circle{fill:none;stroke:var(--acc);stroke-width:1.2}
.cc-card .tile rect{fill:var(--panel);stroke:var(--line);stroke-width:1.5}.cc-card .tile rect.hl{stroke:var(--acc);stroke-width:2}

/* "more on this level", appended by site.js */
.cc-more{max-width:1180px;margin:56px auto 0;padding:22px clamp(12px,3vw,28px) 40px;border-top:1px solid var(--line)}
.cc-more h2{font:700 22px/1.2 var(--serif);margin:0 0 4px}
.cc-more p{margin:0 0 14px;color:var(--mute);font-size:15.5px}
.cc-more .cc-card b{font-size:16.5px}

/* ---------- the landing page ---------- */
.cc-hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(18px,4vw,48px);align-items:center;
  max-width:1180px;margin:0 auto;padding:clamp(18px,4vw,44px) clamp(14px,3vw,28px) 10px}
.cc-hero canvas{display:block;width:100%;aspect-ratio:1.25;border-radius:16px;cursor:pointer;touch-action:manipulation;
  box-shadow:0 1px 0 var(--line),0 18px 44px -26px rgba(58,34,21,.7)}
.cc-hero .cc-title{font-size:clamp(40px,6.5vw,72px)}
.cc-verse{font:italic 500 clamp(19px,2.3vw,23px)/1.55 var(--serif);color:var(--ink);margin:4px 0 18px;padding:0;list-style:none}
.cc-verse li{opacity:.92}
.cc-verse li span{color:var(--lv);font-style:normal;font:700 12px/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;margin-right:8px;vertical-align:2px}
.cc-hint{font-size:14px;color:var(--mute);margin-top:6px}
.cc-level{max-width:1180px;margin:0 auto;padding:44px clamp(14px,3vw,28px) 6px}
.cc-level>header{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin:0 0 16px;padding-bottom:10px;border-bottom:1px solid color-mix(in srgb,var(--lv) 40%,var(--line))}
.cc-level>header h2{font:700 clamp(26px,3.4vw,36px)/1.1 var(--serif);margin:0}
.cc-level>header .n{font:700 13px var(--sans);letter-spacing:.12em;color:var(--lv)}
.cc-level>header p{margin:0;color:var(--mute);font-size:17px;flex:1 1 300px}
.cc-level+.cc-level{padding-top:36px}
details.cc-archive{max-width:1180px;margin:40px auto 0;padding:0 clamp(14px,3vw,28px)}
details.cc-archive>summary{cursor:pointer;font:700 22px var(--serif);color:var(--mute);padding:14px 0;border-top:1px solid var(--line)}
details.cc-archive>summary small{font:400 15px var(--sans);margin-left:10px}
.cc-foot{max-width:1180px;margin:56px auto 0;padding:22px clamp(14px,3vw,28px) 48px;border-top:1px solid var(--line);color:var(--mute);font-size:15px}
@media (max-width:820px){.cc-hero{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.cc-card{transition:none}}

/* native meters and progress bars in burnt ink, not the browser's green */
meter,progress{-webkit-appearance:none;appearance:none;height:8px;border:0;border-radius:4px;background:color-mix(in srgb,var(--ink) 11%,transparent);overflow:hidden}
meter::-webkit-meter-bar{background:color-mix(in srgb,var(--ink) 11%,transparent);border:0;border-radius:4px;height:8px}
meter::-webkit-meter-optimum-value,meter::-webkit-meter-suboptimum-value,meter::-webkit-meter-even-less-good-value{background:color-mix(in srgb,var(--acc) 75%,transparent);border-radius:4px}
meter::-moz-meter-bar{background:color-mix(in srgb,var(--acc) 75%,transparent);border-radius:4px}
progress::-webkit-progress-bar{background:transparent}
progress::-webkit-progress-value{background:color-mix(in srgb,var(--acc) 75%,transparent);border-radius:4px}
progress::-moz-progress-bar{background:color-mix(in srgb,var(--acc) 75%,transparent)}

/* Folded intro: the first sentences stay, the rest opens on demand (toys stay brief). */
details.cc-fold { margin: -.4em 0 .9em; font-size: .95em }
details.cc-fold > summary { cursor: pointer; color: var(--ember); font-weight: 600; list-style: none; display: inline-block }
details.cc-fold > summary::-webkit-details-marker { display: none }
details.cc-fold > summary::before { content: '+ '; }
details.cc-fold[open] > summary::before { content: '\2212 '; }
details.cc-fold > p { margin-top: .4em }

/* Phones: nothing on a reading or toy page may push the page sideways (owner 12-13: "adapt to the device"). */
@media (max-width:700px){
  body:not([data-cc-more="off"]):not([data-cc="float"]) table{display:block;max-width:100%;overflow-x:auto}
  body:not([data-cc-more="off"]):not([data-cc="float"]) :is(canvas,img,video,figure,.fig,#figbox){max-width:100%}
  body:not([data-cc-more="off"]):not([data-cc="float"]) canvas{height:auto}
  body:not([data-cc-more="off"]):not([data-cc="float"]) :is(code,label){overflow-wrap:anywhere}
  body:not([data-cc-more="off"]):not([data-cc="float"]) label{white-space:normal;max-width:100%}
  body:not([data-cc-more="off"]):not([data-cc="float"]) pre{max-width:100%;overflow-x:auto}
  body:not([data-cc-more="off"]):not([data-cc="float"]) select{max-width:100%}
}
</style>
</head><body data-cc="bare"><style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a><a href="../journal/index.html#material-4" style="display:inline-block;margin:10px;color:inherit">Material toys</a>
<main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas width="720" height="458" id="board" aria-label="Round spending gauge, two possible patterns, predictions and actual lights"></canvas></div>
<div class="cc-row"><button class="cc-btn primary" id="run">@@AG:fields:button@@</button><button class="cc-btn" id="step">@@AG:fields:button-2@@</button><button class="cc-btn" id="retry">@@AG:fields:button-3@@</button><button class="cc-btn" id="reset">@@AG:fields:button-4@@</button></div>
<output id="note" aria-live="polite"></output>
<div id="stats"><div>Spent<b id="spent"></b></div><div>Misses / jobs<b id="misses"></b></div><div>Net return<b id="net"></b></div></div>
</div>
<aside class="cc-side">
<div data-material="Two four-bit patterns">Step a round, then load both patterns.</div><div data-receiver="Left then right. A zero bends down and a one bends up."></div><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<section>
<h2>@@AG:fields:h2@@</h2>
<div id="profiles"></div>
<label for="cap">@@AG:fields:label@@ <b id="meter"></b></label>
<input id="cap" type="range" min="0" max="1300" value="@@AG:initial:cap@@">
<p id="hint"></p>
</section>
<section><h2>@@AG:fields:h2-2@@</h2>
<label>@@AG:fields:label-2@@ <select id="price"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option selected>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option><option>@@AG:fields:option-5@@</option></select></label>
<label>@@AG:fields:label-3@@ <select id="fine"><option>@@AG:fields:option-6@@</option><option selected>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></label>
<label>@@AG:fields:label-4@@ <select id="clock"><option>@@AG:fields:option-9@@</option><option selected>@@AG:fields:option-10@@</option></select></label>
<p>@@AG:fields:p-3@@ <b>Step</b>. Raise the cost of a mistake to <b>2,000</b> and press <b>Retry round</b>. Watch the rings above the columns. Each marks a comparison used to decide whether to ask.</p>
</section>
<section><h2>@@AG:fields:h2-3@@</h2><p id="path"></p><p id="bill"></p><details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
</details></section></aside></div></main>
<script src="../style/pyro.js"></script><script>
const {read}=(()=>{
// Only reset-word queries cross the world boundary. No access to the evaluator.
const bits = [0,1]
const original = (a,b) => Number(a !== b)
function read(t, env) {
  if (!Array.isArray(t)) return typeof t === 'number' ? t : env[t]
  return read(t[1],env) ? read(t[2],env) : read(t[3],env)
}

// Enumerate distinct behaviours by increasing tree size. No operator names from the target.
function mirror(ask) {
  const cases = bits.flatMap(a=>bits.map(b=>({a,b})))
  const target = cases.map(({a,b})=>ask(a,b)).join('')
  const known = new Map()
  let tries = 0
  function offer(tree,cost) {
    tries++
    const key = cases.map(env=>read(tree,env)).join('')
    if (!known.has(key)) known.set(key,{tree,cost})
  }
  for (const leaf of [0,1,'a','b']) offer(leaf,0)
  const layers = []
  for (let n=1;n<=3;n++) {
    const pool = [...known.values()]
    layers.push([...known.keys()])
    if (known.has(target)) break
    for (const x of pool) for (const y of pool) for (const z of pool)
      if (x.cost+y.cost+z.cost===n-1) offer(['pick',x.tree,y.tree,z.tree],n)
  }
  if (!known.has(target)) throw Error('search exhausted')
  return {...known.get(target),tries,target,layers}
}

function port(arm,tree) {
  if (arm==='raw') return original
  return (a,b)=> arm==='cut' || (arm==='lesion' && !a && b) ? 0 : read(tree,{a,b})
}

// Binary class index, cold start class 0. Shannon expansion with equal arms folded.
function grow(table) {
  const cells = {}
  const width = Math.ceil(Math.log2(table.length))
  const names = Array.from({length:width},(_,i)=>'s'+i)
  function tree(values,depth=0) {
    if (values.every(x=>x===values[0])) return values[0]
    const pin = depth===width ? 'x' : '~'+names[depth]
    const mid = values.length/2
    const a = tree(values.slice(mid),depth+1), b = tree(values.slice(0,mid),depth+1)
    if (JSON.stringify(a)===JSON.stringify(b)) return a
    return a===1 && b===0 ? pin : ['pick',pin,a,b]
  }
  const lines = Array.from({length:2**width},(_,i)=>table[i]??table[0]).flat()
  names.forEach((name,i)=>cells[name]=tree(lines.map(([q])=>q>>(width-i-1)&1)))
  cells.y = tree(lines.map(([,y])=>y))
  return cells
}

function discover(ask,arm='child',depth=2,part=mirror(original),prefix="") {
  const events=[], samples=new Map(), trace=[]
  const suffixes=['0','1'], reps=[]
  let rows=[], calls=0
  const compare=port(arm,part.tree)
  function emit(kind,note,genome=null) {
    events.push({kind,note,states:reps.length,probes:samples.size,suffixes:[...suffixes],rows,genome})
  }
  emit('Mirror','Four questions gave '+part.target+'. Wires and constants cannot say that.')
  emit('Build','Tried '+part.tries+' expressions. A pair of selectors can decide when two answers differ.',
       {split:part.tree,cells:{}})
  function last(word) {
    if (!samples.has(word)) {
      if (samples.size>=512 || word.length>18) throw Error('probe budget')
      samples.set(word,Number(ask(word).at(-1)))
    }
    return samples.get(word)
  }
  function difference(h,k) {
    for (const s of suffixes) {
      calls++
      if (compare(last(h+s),last(k+s))) return s
    }
  }
  const histories=['']
  for(let i=0;i<depth;i++) for(const h of histories.filter(h=>h.length===i))
    for(const x of bits) histories.push(h+x)
  for(let n=depth+1;n<=prefix.length;n++) histories.push(prefix.slice(0,n))
  // Include successors so an apparent merge can contradict its own next move.
  for(let round=0;round<32;round++) {
    const border=[...new Set([...histories,...histories.flatMap(h=>bits.map(x=>h+x))])]
    rows=border.map(h=>[h,suffixes.map(s=>last(h+s)).join('')])
    reps.length=0
    const find=h=>reps.findIndex(k=>!difference(k,h))
    for(const h of histories) if(find(h)<0) reps.push(h)
    emit('Observe','Reset and ask each ending. Compare the last lamp for each history.')
    let conflict
    outer: for(const h of histories) for(const k of histories) {
      if(h===k || difference(h,k)) continue
      for(const x of bits) {
        const s=difference(h+x,k+x)
        if(s) { conflict={h,k,x,s}; break outer }
      }
    }
    if(conflict) {
      const {h,k,x,s}=conflict
      suffixes.push(x+s)
      trace.push({...conflict,answers:[last(h+x+s),last(k+x+s)]})
      emit('Question',(h||'Start')+' and '+(k||'start')+' looked alike. After '+x+', ending '+s+' separates them. Ask '+x+s+'.')
      continue
    }
    const missing=border.find(h=>find(h)<0)
    if(missing!==undefined) {
      histories.push(missing)
      emit('Extend','Keep history '+missing+' as a new starting point.')
      continue
    }
    const table=reps.map(h=>bits.map(x=>[find(h+x),last(h+x)]))
    const genome={split:part.tree,cells:grow(table)}
    emit('Grow','The table closes on these probes. Try a longer word to challenge it.',genome)
    return {events,genome,table,trace,calls,probes:[...samples],reps}
  }
  throw Error('round budget')
}

function execute(cells,word,damage=false) {
  let state={}, out=''
  for(const name in cells) state['~'+name]=0
  for(const x of word) {
    const env={...state,x:+x}
    for(const [name,t] of Object.entries(cells)) {
      const value=read(t,env)
      if(name==='y') out+=value
      else state['~'+name]=damage?0:value
    }
  }
  return out
}

return {read}})();
const {choose,vote,observe,gate,teacher}=(()=>{


// Four input rows, leftmost is 00. Deterministic shuffle of a single spark sweep.
const xs=[0,1,2,3], env=x=>({a:x>>1,b:x&1})
function spark(seed,n=4) {
  const trees={}, triples=[]
  let work=0
  function offer(t) {
    const key=xs.map(x=>read(t,env(x))).join('')
    trees[key]??=t
    work+=4*(Array.isArray(t)?4:1)+1
  }
  const leaves=['a','b',0,1].slice(0,n)
  leaves.forEach(offer)
  for(const a of leaves) for(const b of leaves) for(const c of leaves)
    triples.push(['pick',a,b,c])
  while(triples.length && Object.keys(trees).length<8){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    offer(triples.splice(Math.floor(seed/2**32*triples.length),1)[0])
  }
  return {trees,work}
}

// Reference and reconstructed authorization port. Training happens outside a life.
const teacher=(a,b)=>Number(a && b)
const gate=Object.freeze({tree:Object.freeze(['pick','a','b',0])})
function create(cfg,inherited=null){
  const {trees,work}=spark(cfg.seed,cfg.primitives)
  const live=inherited ? [...inherited] : Object.keys(trees)
  // Rebuild missing foreign names from their four bits as lookup entries.
  const fee=work+live.length*cfg.wire
  return {cfg:{...cfg},trees,live,saved:[...live],tick:0,pending:false,
    energy:cfg.energy-fee,exception:false,table:false,suspended:false,
    visits:0,waiting:[],costs:{build:work,copy:fee-work},income:0,
    history:[{kind:'Spark',x:null,guess:null,answer:null,source:'picker',
      delta:-fee,note:live.length+' candidate rules. Construction '+work+', copying '+(fee-work)+'.'}]}
}

function vote(s,x,bill){
  let ones=0
  for(const h of s.live){
    const t=s.trees[h]
    bill('read',1)
    if(!s.table && Array.isArray(t)) bill('execute',1)
    ones+=s.table || t===undefined ? +h[x] : read(t,env(x))
    bill('tally',1)
  }
  return ones
}

// Cambrian Scientist's minimax split. A tie goes to the first place.
function choose(s,bill){
  let best=0,q=null
  for(const x of xs){
    const ones=vote(s,x,bill)
    const split=Math.min(ones,s.live.length-ones)
    bill('compare',1)
    if(split>best){best=split;q=x}
  }
  return q
}
function observe(s,x,y,bill){
  s.live=s.live.filter(h=>{
    bill('filter',2)
    return +h[x]===y
  })
  s.saved=[...s.live]
}

function step(s){
  const c=s.cfg, before=s.energy
  function bill(k,v){
    s.costs[k]=(s.costs[k]||0)+v
    s.energy-=v
  }
  function record(kind,x,guess,answer,source,note){
    s.history.push({kind,x,guess,answer,source,delta:s.energy-before,note})
    s.tick++
  }
  function sense(x){
    const r=(Math.imul(c.seed+31*s.visits,2654435761)>>>0)
    const y=r%100<c.regular ? ((c.seed*7+8)>>>x)&1 : r>>>31
    return y^Number(s.exception && x===3)
  }
  bill('rent',s.live.length*c.rent)
  if(s.pending && !s.waiting.length && !s.suspended && s.live.length>1){
    const cap=c.ask+c.wire+4*(3*s.live.length+1)+2*s.live.length+1
    bill('gate',1)
    if(read(gate.tree,{a:+s.pending,b:+(s.energy>=cap)})){
      const q=choose(s,bill)
      s.pending=false
      if(q!==null){
        bill('ask',c.ask)
        bill('wire',c.wire)
        const y=sense(q)
        observe(s,q,y,bill)
        return record('Ask',q,null,y,'split','Bought a split. '+s.live.length+' remain.')
      }
    }
  }
  const x=Math.floor(s.visits/c.burst)%4
  const ones=vote(s,x,bill), n=s.live.length
  const guess=+(ones>n/2), y=sense(x)
  const source=n===1?s.live[0]:n?ones+' of '+n:'dark reflex'
  s.visits++
  s.waiting.push([x,guess,y])
  if(s.waiting.length<c.burst)
    return record('Wait',x,guess,null,source,'Prediction sealed until the batch returns.')
  let errors=0
  for(const [k,g,a] of s.waiting){
    errors+=+(g!==a)
    bill('wire',c.wire)
    observe(s,k,a,bill)
    s.income+=55
    s.energy+=55
  }
  bill('miss',errors*c.miss)
  s.waiting=[]
  s.pending=s.live.length>1 && (errors>0 || s.pending)
  record(errors?'Surprise':'Return',x,guess,y,source,
    '+55 per visit. '+errors+' mistakes. '+(!s.live.length?'No rule fits.':s.pending?'A question is waiting.':s.live.length+' remain.'))
}

return {choose,vote,observe,gate,teacher}})();
const {predict}=(()=>{


const rows=[0,1,2,3], jobs=[1,2,3]
// Prior panels arrive as four observations each. No access to the current panel.
function predict(history,sensor,credit,mode,law={}){
  if(mode==='idle') return {outputs:[],costs:{},q:null,credit}
  const costs={}, bill=(key,n)=>{costs[key]=(costs[key]||0)+n;credit-=n}
  const cache=['cache','direct'].includes(mode), reflex=['zero','coin','idle'].includes(mode)
  const s={live:[],table:true,trees:{}}
  if(!reflex && !cache) for(const panel of history){
    let h=''
    for(const x of rows){
      h+=panel[x]
      bill('receive',law.wire??1)
      bill('write',1)
    }
    bill('dedup',4*s.live.length)
    if(!s.live.includes(h)) s.live.push(h)
  }
  const ask=law.ask??1200
  const wire=law.wire??1
  const outputs=[]
  let q=null, known=null
  const rent=law.rent??1
  bill('maintenance',4*s.live.length*rent)
  let split=s.live.length>1
  if((mode==='value' || mode==='learned') && s.live.length===2){
    let different=0
    for(const x of jobs){
      bill('estimate',3)
      different+=+(s.live[0][x]!==s.live[1][x])
    }
    if(mode==='learned'){
      bill('decide',1)
      split=read(law.tree,{a:+(different===3),b:+!law.immediate})
    } else split=500*(law.immediate?Math.min(1,different):different)>ask
  }
  const room=credit>=ask+wire+10*s.live.length+5
  const gateIn=+(cache || split)
  bill('authorize',1)
  const allow=mode==='teacher'?teacher(gateIn,+room):read(gate.tree,{a:gateIn,b:+room})
  if(allow && !['passive','cut'].includes(mode)){
    q=cache?+(mode==='direct'):mode==='fixed'?0:mode==='random'?law.random:choose(s,bill)
    if(q!==null){
      bill('purchase',ask+wire)
      const y=sensor(q)
      if(cache){known=y;bill('write',1)}
      else if(mode!=='discard') observe(s,q,mode==='shuffle'?law.fake:y,bill)
    }
  }
  const held=[]
  for(const x of jobs){
    if(cache) bill('lookup',1)
    const g=cache && q===x ? known : mode==='coin'?+law.coin[x]:+(vote(s,x,bill)>s.live.length/2)
    if(mode!=='idle') outputs.push(g)
    bill('maintenance',s.live.length*4*rent)
    if(law.immediate) observe(s,x,sensor(x),bill)
    else held.push(x)
  }
  // Corrections have the same delivery charge on either clock.
  for(const x of held) observe(s,x,sensor(x),bill)
  bill('feedback',3*wire)
  return {outputs,costs,q,credit}
}

return {predict}})();
const models=[{"fn": "0110", "cols": [1, 2, 3], "loss": 188090031.63545376, "values": [[1420, 1419], [942.9915254237288, 1419], [352.0612244897959, 1419], [-221.16129032258064, 1419]], "cost": 2303525}, {"fn": "0110", "cols": [1, 2, 3], "loss": 122149574.04197676, "values": [[1420, 1419], [948.4067796610169, 1419], [888.0408163265306, 1419], [823.0967741935484, 1419]], "cost": 2303525}];

</script><script>
const policies={"0,500,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,236.60169491525426,531.2244897959183,817.5806451612904]},"0,500,450":{"tree":["pick","~s0",["pick","~s1",1,"x"],["pick","~s1","x",0]],"gains":[-1,236.60169491525426,531.2244897959183,817.5806451612904]},"0,500,700":{"tree":["pick","~s0",["pick","~s1","x",0],0],"gains":[-1,236.60169491525426,531.2244897959183,817.5806451612904]},"0,500,950":{"tree":0,"gains":[-1,236.60169491525426,531.2244897959183,817.5806451612904]},"0,500,1200":{"tree":0,"gains":[-1,236.60169491525426,531.2244897959183,817.5806451612904]},"0,1000,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,476.00847457627117,1066.938775510204,1640.1612903225807]},"0,1000,450":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,476.00847457627117,1066.938775510204,1640.1612903225807]},"0,1000,700":{"tree":["pick","~s0",["pick","~s1",1,"x"],["pick","~s1","x",0]],"gains":[-1,476.00847457627117,1066.938775510204,1640.1612903225807]},"0,1000,950":{"tree":["pick","~s0",["pick","~s1",1,"x"],["pick","~s1","x",0]],"gains":[-1,476.00847457627117,1066.938775510204,1640.1612903225807]},"0,1000,1200":{"tree":["pick","~s0",["pick","~s1","x",0],0],"gains":[-1,476.00847457627117,1066.938775510204,1640.1612903225807]},"0,2000,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,954.8220338983051,2138.3673469387754,3285.322580645161]},"0,2000,450":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,954.8220338983051,2138.3673469387754,3285.322580645161]},"0,2000,700":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,954.8220338983051,2138.3673469387754,3285.322580645161]},"0,2000,950":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,954.8220338983051,2138.3673469387754,3285.322580645161]},"0,2000,1200":{"tree":["pick","~s0",["pick","~s1",1,"x"],["pick","~s1","x",0]],"gains":[-1,954.8220338983051,2138.3673469387754,3285.322580645161]},"1,500,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,249.1376518218624,249.1376518218624,249.1376518218624]},"1,500,450":{"tree":0,"gains":[-1,249.1376518218624,249.1376518218624,249.1376518218624]},"1,500,700":{"tree":0,"gains":[-1,249.1376518218624,249.1376518218624,249.1376518218624]},"1,500,950":{"tree":0,"gains":[-1,249.1376518218624,249.1376518218624,249.1376518218624]},"1,500,1200":{"tree":0,"gains":[-1,249.1376518218624,249.1376518218624,249.1376518218624]},"1,1000,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,510.2712550607288,510.2712550607288,510.2712550607288]},"1,1000,450":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,510.2712550607288,510.2712550607288,510.2712550607288]},"1,1000,700":{"tree":0,"gains":[-1,510.2712550607288,510.2712550607288,510.2712550607288]},"1,1000,950":{"tree":0,"gains":[-1,510.2712550607288,510.2712550607288,510.2712550607288]},"1,1000,1200":{"tree":0,"gains":[-1,510.2712550607288,510.2712550607288,510.2712550607288]},"1,2000,200":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,1032.5384615384614,1032.5384615384614,1032.5384615384614]},"1,2000,450":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,1032.5384615384614,1032.5384615384614,1032.5384615384614]},"1,2000,700":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,1032.5384615384614,1032.5384615384614,1032.5384615384614]},"1,2000,950":{"tree":["pick","~s0",1,["pick","~s1",1,"x"]],"gains":[-1,1032.5384615384614,1032.5384615384614,1032.5384615384614]},"1,2000,1200":{"tree":0,"gains":[-1,1032.5384615384614,1032.5384615384614,1032.5384615384614]}};

</script><script>
const profiles={Rest:0,Reflex:4,Observe:80,Thrifty:300,Balanced:800,Deep:1300}
function selectAction(pair,cap,price,instant,fine){
  if(cap<4)return ['idle',0,'Rest',[]]
  if(cap<80)return ['zero',0,'Dark reflex',[]]
  if(cap<price+97)return ['passive',0,'Wait for feedback',[]]
  // One indexed read. A constant tree never touches a panel.
  const path=[]
  const {tree}=policies[[+instant,fine,price]]
  function pin(x){
    return {get value(){
      path.push(x)
      return +models[+instant].fn[2*Number(pair[0][x])+Number(pair[1][x])]
    }}
  }
  const cols=models[+instant].cols
  const buy=read(tree,{
    get '~s0'(){return pin(cols[0]).value},
    get '~s1'(){return pin(cols[1]).value},
    get x(){return pin(cols[2]).value}
  })
  return [buy?'active':'passive',1+4*path.length,buy?'Buy a reading':
    path.length?'Decline the price':'Skip all three comparisons',path]
}
function round(pair,truth,cap,price,instant,fine=1000){
  const [mode,thinking,reason,path]=selectAction(pair,cap,price,instant,fine)
  const r=predict(pair,x=>+truth[x],cap-thinking,mode,{ask:price,immediate:instant})
  const spent=cap-r.credit
  if(spent>cap || spent!==thinking+Object.values(r.costs).reduce((a,b)=>a+b,0))
    throw Error('Meter mismatch')
  const errors=r.outputs.filter((v,j)=>v!==+truth[j+1]).length
  const jobs=r.outputs.length
  return {pair,truth,cap,price,instant,fine,mode,reason,path,spent,errors,jobs,
    net:jobs*500-errors*fine-spent,query:r.q,outputs:r.outputs,ledger:{thinking,...r.costs}}
}

</script><script>
const $=id=>document.getElementById(id)
const P=Pyro.kit($('board').getContext('2d'))
const label=(v,x,y,size=23)=>P.label(String(v),x,y,{size,align:'center',base:'middle'})
const cap=()=>+$('cap').value
const scenarios=[]
for(let a=0;a<16;a++)for(let b=a+1;b<16;b++)
  for(const t of [a,b])scenarios.push([a,b,t].map(n=>n.toString(2).padStart(4,'0')))
let trail=[],timer
function scene(i){

  return scenarios[(i*73+101)%240]
}
function draw(){
  const last=trail.at(-1), [a,b]=last?.pair??scene(0)
  HyperReceiver.sample(()=>[...a,...b].map(x=>2*Number(x)-1),
    ()=>Array.from({length:8},(_,i)=>({x:.4*(i%4),y:i<4?0:1,z:0})))
  P.ground(720,458)
  const point=(v,r)=>[181-r*Math.cos(v*Math.PI/1300),210-r*Math.sin(v*Math.PI/1300)]
  const spoke=(v,r,s,w)=>P.seg(...point(v,r),...point(v,s),{w})
  label(last?'Round '+trail.length:'Ready',180,32)
  for(let n=0;n<=1300;n+=25){
    spoke(n,n%100?133:124,141,n%100?1:2)
    if(n<(last?.spent??0))spoke(n,104,121,5)
  }
  const ceiling=last?.cap??cap()
  P.ball(...point(ceiling,150),8,{wash:Pyro.tint('moss',.6)})
  spoke(last?.spent??0,0,115,3)
  P.knot(181,210,9)
  label((last?.spent??0)+' / '+ceiling,181,250,32)
  label('work spent / limit',181,287,21)
  P.thread([350,26],[350,308])
  const x=j=>483+j*60
  for(let j=0;j<4;j++)label(j,x(j),36,21)
  function beads(name,values,y,start=0){
    label(name,405,y,21)
    for(let i=0;i<values.length;i++){
      const xx=x(i+start)
      P.circle(xx,y,15)
      if(+values[i])P.knot(xx,y,12)
    }
  }
  for(const col of last?.path??[])P.circle(x(col),36,19,{w:2})
  beads('A',a,82);beads('B',b,136)
  if(last?.query!=null)P.circle(x(last.query),last.truth===a?82:136,23,{w:3})
  P.thread([375,175],[698,175])
  beads('Guess',last?.outputs??[],215,1)
  beads('Truth',last?.jobs?last.truth.slice(1):[],270,1)
  last?.outputs.forEach((v,i)=>{if(v!==+last.truth[i+1])P.circle(x(i+1),215,22,{w:3})})
  P.thread([25,317],[695,317])
  label('Recent spending',125,356)
  label('0 to 1,300',125,394,20)
  P.seg(243,425,685,425)
  trail.slice(-20).forEach((r,i)=>{
    const xx=254+i*22,yy=425-r.spent/1300*85
    P.seg(xx,425,xx,yy,{w:3})
    P.ball(xx,yy,5,{wash:Pyro.tint(r.errors?'ember':'moss',.6)})
  })
  $('retry').disabled=!last
  $('note').textContent=last?last.reason+(last.query===null?'':' at place '+last.query)+' · '+last.spent+' spent · '+last.errors+' misses':'Choose a profile and step into the first encounter.'
  const sum=k=>trail.reduce((s,r)=>s+r[k],0).toLocaleString('en-US')
  $('spent').textContent=sum('spent');$('misses').textContent=sum('errors')+' / '+sum('jobs');$('net').textContent=sum('net')
  $('path').textContent=last?(last.ledger.thinking ? 'Decision cost '+last.ledger.thinking+' · '+(last.path.length?'Checked '+last.path.join(' → '):'No columns needed') : 'No valuation attempted')+' · Penalty '+last.fine+' · Net '+last.net:''
  $('bill').textContent=last?(Object.entries(last.ledger).filter(([,v])=>v).map(([k,v])=>k+' '+v).join(' · ')||'No work')+'. '+(last.cap-last.spent)+' unused.':'No work yet.'
}
function update(){
  $('meter').textContent=cap()
  for(const el of $('profiles').children)el.setAttribute('aria-pressed',+el.value===cap())
  $('hint').textContent=cap()<4?'Rest and let the jobs pass.':cap()<80?'Use the dark reflex for all three jobs.':cap()<+$('price').value+97?'Use stored patterns and free corrections.':'Enough to consider buying a reading.'
  if(!trail.length)draw()
}
for(const [name,value] of Object.entries(profiles)){
  const el=document.createElement('button')
  el.className='cc-btn';el.innerHTML=name+'<small>'+value+'</small>';el.value=value
  el.onclick=()=>{$('cap').value=value;update()}
  $('profiles').append(el)
}
function advance(){
  const [a,b,t]=scene(trail.length)
  trail.push(round([a,b],t,cap(),+$('price').value,!!$('clock').selectedIndex,+$('fine').value))
  draw()
  if(trail.length>=240)stopRun()
  $('step').disabled=$('run').disabled=trail.length>=240
}
function stopRun(){clearInterval(timer);timer=null;$('run').textContent='Run'}
$('cap').oninput=$('price').onchange=update
$('run').onclick=()=>{if(timer)return stopRun();$('run').textContent='Pause';timer=setInterval(advance,850)}
$('step').onclick=()=>{stopRun();advance()}
$('retry').onclick=()=>{stopRun();trail.pop();advance()}
$('reset').onclick=()=>{stopRun();trail=[];$('step').disabled=$('run').disabled=false;draw()}
update()


</script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>
