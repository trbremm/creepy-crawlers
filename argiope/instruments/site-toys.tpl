<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="The toys run boards compiled from the parts shelf: shelf checkpoint, exporter, compiler, browser bundle, rebuilt by CI. Which toys are fed this way and which still use their own exporters.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<link rel="stylesheet" href="../style/pyro.css">
<style>
/* Same look as docs/antennae/ (from docs/tm/): pale wood ground, sepia ink, ember for the touch. The picture shows the real fields of trained skin 1. */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px)}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:440px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:180px}
.readout{border-top:1px solid var(--line);padding-top:8px;font-size:16px}
.big{font-family:Alegreya,Georgia,serif;font-size:30px;line-height:1.1}
.verdict{font-family:Alegreya,Georgia,serif;font-size:21px}
.note{font-size:14px;color:var(--dim)}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--dim);margin-top:8px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
.lamp{display:inline-block;width:22px;height:22px;border-radius:50%;border:2px solid var(--ink);vertical-align:-4px;margin-left:8px;background:transparent}
.lamp.on{background:var(--ember);box-shadow:0 0 14px var(--ember)}
[hidden]{display:none!important}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}
.rules{font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;white-space:pre;overflow-x:auto}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:360px}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start}}
</style>
<style>
table{border-collapse:collapse;width:100%;font-size:15px} td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.scroll{overflow-x:auto} .pipe{max-width:980px;margin:18px 0} .pipe svg{width:100%;height:auto;display:block}
.pipe .ln{fill:none;stroke:currentColor;stroke-width:1.6} .pipe .tx{font:italic 15px Alegreya,Georgia,serif;fill:currentColor} .pipe .sm{font-size:12.5px}
.honest{border-left:3px solid var(--ember);padding:4px 12px;margin:14px 0;max-width:80ch}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@</p>
  <div class="pipe pyro-plate"><svg class="pyro" viewBox="0 0 980 170" aria-label="shelf checkpoint, exporter, compiler, bundle, toy page">
    <g class="ln"><rect x="14" y="40" width="150" height="70" rx="6"/><rect x="210" y="40" width="150" height="70" rx="6"/><rect x="406" y="40" width="170" height="70" rx="6"/><rect x="622" y="40" width="150" height="70" rx="6"/><rect x="818" y="40" width="150" height="70" rx="6"/>
    <path d="M164,75 H204 M360,75 H400 M576,75 H616 M772,75 H812"/><path d="M198,69 l8,6 -8,6 M394,69 l8,6 -8,6 M610,69 l8,6 -8,6 M806,69 l8,6 -8,6"/>
    <path d="M490,110 Q490,150 690,150 Q890,150 893,114" stroke-dasharray="3 4"/></g>
    <text x="30" y="68" class="tx">shelf part</text><text x="30" y="90" class="tx sm">library/parts/*.pt</text>
    <text x="226" y="68" class="tx">exporter</text><text x="226" y="90" class="tx sm">fly/export_field.py</text>
    <text x="422" y="68" class="tx">compiler</text><text x="422" y="90" class="tx sm">wiring file → schedule</text>
    <text x="638" y="68" class="tx">bundle</text><text x="638" y="90" class="tx sm">compiled/flight.js</text>
    <text x="834" y="68" class="tx">toy page</text><text x="834" y="90" class="tx sm">style/volumes.js runs it</text>
    <text x="560" y="164" class="tx sm">checked: one cell against Python, the board against the compiler's runner</text>
    <text x="30" y="28" class="tx sm">CI checks all of this on every push; exporters re-run only when a shelf file changes</text></svg></div>

  <h2>@@AG:fields:h2@@</h2>
  <p><code>python -m volumes.toys build</code> reads <code>volumes/toys.json</code>. For each board it runs the exporters on the shelf checkpoints, compiles the board's wiring file for every seed and density the toy offers, and replays the bundle with the same runtime the page loads: the whole board against the compiler's own Python runner on 400 ticks of random inputs with a reset half way (agreeing to 10<sup>&minus;15</sup> in all 4,000 output numbers per variant). <code>check</code> also fails when the committed bundle is out of date; <code>verify</code> only replays.</p>
  <p><b>A mistake on the first day.</b> The first version let CI commit a rebuilt bundle on main. A different GitHub machine rounded the exported weights differently (up to 10<sup>&minus;6</sup>), which broke the compiler's fly check, and that commit triggered no other check. Exports are now pinned: they are made again only when the shelf file they come from changes, and CI never commits.</p>
  <p><b>Does the toy behave the same?</b> The fly page with the compiled board against the page before it: 18 flights (seeds 1&ndash;3, 1&times; and 2&times;, worlds 751, 787 and 1009, 20 s = 40,000 physics ticks each) matched in every state number at every tick, so fruit, soft landings and crashes are the same too. As a control, changing one bias in the bundle by 10<sup>&minus;5</sup> made the flights differ from the first tick. The byte comparison in <code>check</code> catches any change to the bundle.</p>
  <p><b>The wiring gains left the page</b> (12 December, evening). The fly's seven wiring gains, the half-turns on its joins and the brake's twist of the climb input moved from page code into the board's wiring file (<code>volumes/boards/fly_toy.json</code>); the page now hands the board raw senses. Against the page before, 36 of 36 flights (the 18 above with the brake on and again with it off) matched at every tick. Changing one gain in the wiring file (0.37 to 0.38) made the flights differ from tick 12. The browser runtime now also runs any strip part from the shelf and every geometry operation of the compiler, checked against the compiler's Python runner on four more boards before any toy uses them.</p>
  <div class="honest">Only the fly's five-adder board comes from the compiler so far. Its eyes, normalizer and loom brake are still loaded from the older export files, and the wing hinge (arrow to stroke) is still page code. The bundle records the SHA-256 of every source it was built from, and the fly page prints them. The live Pages route is checked by the deploy run, not from here.</div>

  <h2>@@AG:fields:h2-2@@</h2>
  <div class="scroll"><table>
    <tr><th>Toy</th><th>Status</th><th>Compiled</th><th>Still from its own exporter</th></tr>
    <tr><td><a href="../fly/">Fruit fly</a></td><td>✓ compiled</td><td>five field adders (lean, level, steady, climb, turn) and their wiring gains as one board, 3 seeds × 1×/2×</td><td>eye rings, normalizer, loom brake, 16-point adders: still fly/export_js.py, export_norm.py, export_calib.py; wing hinge in the page</td></tr>
    <tr><td><a href="../godot-fly/">Godot fly</a></td><td>~ compiled, own route</td><td>the same board as a Godot script (python -m volumes build --target godot)</td><td>not rebuilt by the toys workflow yet</td></tr>
    <tr><td><a href="../critters/">Critters, arena</a></td><td>✗ exporter</td><td>&ndash;</td><td>walk/web/build.py, docs/arena/build.py: bug parts are not board files yet</td></tr>
    <tr><td><a href="../tentacle/">Tentacle</a></td><td>✗ exporter</td><td>&ndash;</td><td>walk/tentacle_toy/*: muscle and skin cells</td></tr>
    <tr><td><a href="../biped/">Biped</a></td><td>✗ exporter</td><td>&ndash;</td><td>biped/export_js.py: the page replays recorded MuJoCo runs, so it needs re-recording through the compiled board (strip_stand.json exists); the stance/swing leg swap stays outside the wiring</td></tr>
    <tr><td><a href="../water/">Water creatures</a></td><td>✗ exporter</td><td>&ndash;</td><td>water/build_page.py</td></tr>
    <tr><td><a href="../spider/">Spider, grasshopper</a></td><td>✗ exporter</td><td>&ndash;</td><td>shelf eye kernel (vision/stack) not in the compiler</td></tr>
    <tr><td><a href="../bolt/">BOLT</a></td><td>✗ exporter</td><td>&ndash;</td><td>sphero/*, volumes/bolt-*.cjs (Codex)</td></tr>
    <tr><td><a href="../pillbug/">Pillbug</a></td><td>✗ exporter</td><td>&ndash;</td><td>pillbug/build.py</td></tr>
    <tr><td><a href="../memory/">Memory, habit, decide, neurons, TM</a></td><td>✗ exporter</td><td>&ndash;</td><td>memory/, neurons/, decide/, tm/ export_*.py</td></tr>
    <tr><td><a href="../catalog/">Parts shelves</a></td><td>✗ exporter</td><td>&ndash;</td><td>docs/catalog/build.py (drawings of points, not a board)</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-2@@ <code>volumes/TOYS.md</code> and in the debt channel.</p>
</div></section>
</body>
</html>
