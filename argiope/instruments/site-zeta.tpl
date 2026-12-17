<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Can a zeta function guide the volume compiler? Two readings tested: a zeta of the parts shelf and a zeta of a board's loops. Mostly no; one weak lead.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:22px}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:440px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:15px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 12px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:26px;line-height:1.15}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px;margin:8px 0}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}li.ok::marker{content:'✓  '}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:360px}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@</p>

  <div class="stage">
    <div class="fig" id="fig"><canvas id="cv" aria-label="Scatter of half-density choice-dial rings: a measure of the ring's wiring against the share of heads that survived"></canvas></div>
    <div class="side">
      <div class="row" id="pick" role="group" aria-label="Measure on the horizontal axis"></div>
      <div class="readout">
        <div class="big" id="rd">…</div>
        <p class="note" id="rdn"></p>
      </div>
      <p class="note">@@AG:fields:p-2@@</p>
    </div>
  </div>

  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@</p>
  <p>@@AG:fields:p-4@@</p>
  <ul>
    <li class="mix"><b>All loops</b> (the dynamical zeta at 1, a log-determinant). Ranks survival at half density with +.61 on the old rings and +.59 on the fresh ones. The worst-place spectral radius does −.64 and −.58. They mostly say the same thing: together they explain about a third of the ranking (rank R² .37) against .28 for spectral radius alone. Across densities this zeta only counts points. A weak lead, sent to the verification pool.</li>
    <li class="fail"><b>Loops that never step straight back</b> (the Ihara zeta). No signal (−.07, −.32).</li>
    <li class="fail"><b>Loops that go round the ring</b> (a zeta with a "winding" twist). +.59 on the old rings, +.38 on the fresh: did not hold. The twist barely changes anything, because in one step all strong loops are local; going round takes 12 steps.</li>
  </ul>
  <p>@@AG:fields:p-5@@</p>
  <p>@@AG:fields:p-6@@</p>

  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-7@@</p>
  <div class="scroll"><table>
    <tr><th>budget (learned numbers)</th><td class="n">100</td><td class="n">155</td><td class="n">250</td><td class="n">500</td><td class="n">1,000</td><td class="n">2,000</td></tr>
    <tr><th>boards, exact count</th><td class="n">74</td><td class="n">635</td><td class="n">12,193</td><td class="n">4.1 M</td><td class="n">1.4 × 10<sup>10</sup></td><td class="n">5.2 × 10<sup>14</sup></td></tr>
    <tr><th>zeta saddle estimate / exact</th><td class="n">1.11</td><td class="n">0.97</td><td class="n">0.94</td><td class="n">0.99</td><td class="n">1.01</td><td class="n">1.01</td></tr>
  </table></div>
  <ul>
    <li class="fail">It adds nothing a compiler needs: the exact count from the same product takes milliseconds.</li>
    <li class="fail">It cannot tell whether a new part is a composite in disguise. Three habituation jobs, and flee and rest gates, count as separate primes. That question needs behaviour (can two parts reproduce the new part's answers?), not counting.</li>
    <li class="fail">It counts bags of parts, not wirings, so it undercounts every real board. Its "holes" (113 budgets under 179 that no bag of parts hits exactly) mean nothing for design.</li>
  </ul>

  <h2>@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-8@@</p>
  <div class="stage">
    <div class="fig" id="fig2"><canvas id="cv2" aria-label="Mode map: eigenvalues of a board's one-tick update in the complex plane, with the unit circle"></canvas></div>
    <div class="side">
      <div class="row" id="pick2" role="group" aria-label="Board to show"></div>
      <div class="readout"><div class="big" id="rd2">…</div><p class="note" id="rdn2"></p></div>
      <p class="note">@@AG:fields:p-9@@</p>
    </div>
  </div>
  <ul>
    <li class="fail"><b>Why heads die at half density:</b> no feature of the map held on the fresh rings. Flicker modes ranked survival −.58 on the old rings and −.35 on the fresh (predicted −.5 or better); holding modes −.05 then −.56. Spectral radius (−.58) and the all-loops zeta (+.59) stay the best, and they are not good. The cause is open.</li>
    <li class="fail"><b>A travelling pulse is not a mode.</b> On 45 relay chains the map at rest did not predict how strong a pulse arrives 16 slices later (+.10). A pure shift has every mode at the centre; travel lives in how the modes lean on each other, and the front is a nonlinear thing that rebuilds at every slice.</li>
    <li class="mix"><b>The flying rods.</b> In a ring that holds a pattern the modes are almost perfectly perpendicular, more so with more points (median cosine .024 at half density, .003 at 1×), as in the owner's video. In a relay chain most are perpendicular but a few are nearly the same rod (condition number up to 10<sup>10</sup>): that bundle is the travelling signal. Loops hold, chains move, and the difference is perpendicular versus leaning modes. Perpendicularity did not predict which half-density rings keep their heads (+.29, then +.08).</li>
  </ul>
  <p>@@AG:fields:p-10@@</p>

  <h2>@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-11@@ <code>zeta/loopzeta.py</code> and <code>zeta/shelfzeta.py</code>; the log entries are 2026-12-12 21:28 (predictions) and 21:37 (results); the mode map is <code>zeta/modemap.py</code>, log 21:47 and 21:53.</p>
</div>
</section>
<script src="../style/pyro.js"></script>
<script>
const DATA = [{"part":"twoway_s1","m":0.5,"seed":0,"alive":0.0,"rho_max":0.969,"z1_med":10.5941,"nb_med":0.7088,"wind_drop_min":0.0049,"tilt_max":0.6785},{"part":"twoway_s1","m":0.5,"seed":1,"alive":0.0625,"rho_max":0.8708,"z1_med":11.507,"nb_med":0.6912,"wind_drop_min":0.0037,"tilt_max":0.7503},{"part":"twoway_s1","m":0.5,"seed":2,"alive":0.0938,"rho_max":0.929,"z1_med":7.7835,"nb_med":0.7078,"wind_drop_min":-0.0123,"tilt_max":0.7522},{"part":"twoway_s1","m":0.5,"seed":3,"alive":0.125,"rho_max":0.8472,"z1_med":13.3823,"nb_med":0.7047,"wind_drop_min":0.004,"tilt_max":0.6576},{"part":"twoway_s1","m":0.5,"seed":4,"alive":0.0,"rho_max":0.8764,"z1_med":9.3095,"nb_med":0.6795,"wind_drop_min":-0.0067,"tilt_max":0.6581},{"part":"twoway_s1","m":0.5,"seed":5,"alive":0.0,"rho_max":0.9188,"z1_med":7.6373,"nb_med":0.6725,"wind_drop_min":0.0061,"tilt_max":0.4608},{"part":"twoway_s1","m":0.5,"seed":6,"alive":0.0312,"rho_max":0.7727,"z1_med":13.8621,"nb_med":0.6549,"wind_drop_min":0.0075,"tilt_max":0.8789},{"part":"twoway_s1","m":0.5,"seed":7,"alive":0.0,"rho_max":0.9028,"z1_med":4.7795,"nb_med":0.6961,"wind_drop_min":0.0049,"tilt_max":0.6533},{"part":"twoway_s1","m":0.5,"seed":8,"alive":0.1562,"rho_max":0.882,"z1_med":13.2458,"nb_med":0.7013,"wind_drop_min":-0.0033,"tilt_max":0.5045},{"part":"twoway_s1","m":0.5,"seed":9,"alive":0.0625,"rho_max":0.8402,"z1_med":13.2642,"nb_med":0.6559,"wind_drop_min":0.0,"tilt_max":0.6754},{"part":"twoway_s1","m":0.5,"seed":10,"alive":0.0312,"rho_max":0.8706,"z1_med":11.1987,"nb_med":0.6842,"wind_drop_min":0.0056,"tilt_max":0.643},{"part":"twoway_s1","m":0.5,"seed":11,"alive":0.0,"rho_max":0.9634,"z1_med":2.259,"nb_med":0.7121,"wind_drop_min":-0.0127,"tilt_max":0.6673},{"part":"twoway_s1","m":1.0,"seed":0,"alive":1.0,"rho_max":0.9391,"z1_med":24.6338,"nb_med":0.7655,"wind_drop_min":0.0042,"tilt_max":0.2144},{"part":"twoway_s1","m":1.0,"seed":1,"alive":1.0,"rho_max":0.9391,"z1_med":24.6338,"nb_med":0.7655,"wind_drop_min":0.0042,"tilt_max":0.2144},{"part":"twoway_s1","m":1.0,"seed":2,"alive":1.0,"rho_max":0.9391,"z1_med":24.6338,"nb_med":0.7655,"wind_drop_min":0.0042,"tilt_max":0.2144},{"part":"twoway_s1","m":1.0,"seed":3,"alive":1.0,"rho_max":0.9391,"z1_med":24.6338,"nb_med":0.7655,"wind_drop_min":0.0042,"tilt_max":0.2144},{"part":"twoway_s1","m":2.0,"seed":0,"alive":1.0,"rho_max":0.8953,"z1_med":37.8015,"nb_med":0.7519,"wind_drop_min":0.0029,"tilt_max":0.2144},{"part":"twoway_s1","m":2.0,"seed":1,"alive":1.0,"rho_max":0.8781,"z1_med":31.29,"nb_med":0.7424,"wind_drop_min":0.0024,"tilt_max":0.2144},{"part":"twoway_s1","m":2.0,"seed":2,"alive":0.7188,"rho_max":0.8838,"z1_med":37.3859,"nb_med":0.7473,"wind_drop_min":0.0024,"tilt_max":0.2144},{"part":"twoway_s1","m":2.0,"seed":3,"alive":0.875,"rho_max":0.8847,"z1_med":34.4348,"nb_med":0.7469,"wind_drop_min":0.0026,"tilt_max":0.2144},{"part":"twoway_s1","m":3.0,"seed":0,"alive":1.0,"rho_max":0.8705,"z1_med":40.1917,"nb_med":0.7511,"wind_drop_min":-0.0002,"tilt_max":0.2144},{"part":"twoway_s1","m":3.0,"seed":1,"alive":1.0,"rho_max":0.8664,"z1_med":50.8019,"nb_med":0.7467,"wind_drop_min":0.0021,"tilt_max":0.2144},{"part":"twoway_s1","m":3.0,"seed":2,"alive":1.0,"rho_max":0.8776,"z1_med":49.109,"nb_med":0.7568,"wind_drop_min":0.0023,"tilt_max":0.2144},{"part":"twoway_s1","m":3.0,"seed":3,"alive":1.0,"rho_max":0.8767,"z1_med":45.6666,"nb_med":0.7585,"wind_drop_min":0.0023,"tilt_max":0.2144},{"part":"twoway_s2","m":0.5,"seed":0,"alive":0.0,"rho_max":0.8893,"z1_med":13.6806,"nb_med":0.7279,"wind_drop_min":-0.0005,"tilt_max":0.6872},{"part":"twoway_s2","m":0.5,"seed":1,"alive":0.5625,"rho_max":0.8449,"z1_med":19.2385,"nb_med":0.6927,"wind_drop_min":0.0072,"tilt_max":0.9311},{"part":"twoway_s2","m":0.5,"seed":2,"alive":0.5,"rho_max":0.8901,"z1_med":12.5213,"nb_med":0.7266,"wind_drop_min":0.0062,"tilt_max":0.922},{"part":"twoway_s2","m":0.5,"seed":3,"alive":0.2812,"rho_max":0.8527,"z1_med":16.5853,"nb_med":0.6816,"wind_drop_min":0.006,"tilt_max":0.6857},{"part":"twoway_s2","m":0.5,"seed":4,"alive":0.375,"rho_max":0.8431,"z1_med":18.7158,"nb_med":0.6832,"wind_drop_min":0.0067,"tilt_max":0.6824},{"part":"twoway_s2","m":0.5,"seed":5,"alive":0.0,"rho_max":0.9051,"z1_med":11.5749,"nb_med":0.719,"wind_drop_min":0.0053,"tilt_max":0.6518},{"part":"twoway_s2","m":0.5,"seed":6,"alive":0.25,"rho_max":0.8175,"z1_med":18.2518,"nb_med":0.6966,"wind_drop_min":0.0076,"tilt_max":0.9053},{"part":"twoway_s2","m":0.5,"seed":7,"alive":0.0,"rho_max":0.9177,"z1_med":11.0443,"nb_med":0.7258,"wind_drop_min":0.0049,"tilt_max":0.6802},{"part":"twoway_s2","m":0.5,"seed":8,"alive":0.4062,"rho_max":0.8079,"z1_med":18.1872,"nb_med":0.6887,"wind_drop_min":0.0071,"tilt_max":0.6749},{"part":"twoway_s2","m":0.5,"seed":9,"alive":0.0312,"rho_max":0.8448,"z1_med":20.2709,"nb_med":0.6611,"wind_drop_min":0.0074,"tilt_max":0.8658},{"part":"twoway_s2","m":0.5,"seed":10,"alive":0.4375,"rho_max":0.875,"z1_med":15.6893,"nb_med":0.6832,"wind_drop_min":0.0066,"tilt_max":0.6712},{"part":"twoway_s2","m":0.5,"seed":11,"alive":0.0,"rho_max":0.879,"z1_med":11.5752,"nb_med":0.7169,"wind_drop_min":0.0051,"tilt_max":0.8706},{"part":"twoway_s2","m":1.0,"seed":0,"alive":1.0,"rho_max":0.8325,"z1_med":31.8823,"nb_med":0.7235,"wind_drop_min":0.0005,"tilt_max":0.4018},{"part":"twoway_s2","m":1.0,"seed":1,"alive":1.0,"rho_max":0.8325,"z1_med":31.8823,"nb_med":0.7235,"wind_drop_min":0.0005,"tilt_max":0.4018},{"part":"twoway_s2","m":1.0,"seed":2,"alive":1.0,"rho_max":0.8325,"z1_med":31.8823,"nb_med":0.7235,"wind_drop_min":0.0005,"tilt_max":0.4018},{"part":"twoway_s2","m":1.0,"seed":3,"alive":1.0,"rho_max":0.8325,"z1_med":31.8823,"nb_med":0.7235,"wind_drop_min":0.0005,"tilt_max":0.4018},{"part":"twoway_s2","m":2.0,"seed":0,"alive":1.0,"rho_max":0.8398,"z1_med":63.8413,"nb_med":0.7199,"wind_drop_min":0.0014,"tilt_max":0.4018},{"part":"twoway_s2","m":2.0,"seed":1,"alive":1.0,"rho_max":0.8494,"z1_med":59.3993,"nb_med":0.7214,"wind_drop_min":0.0051,"tilt_max":0.4018},{"part":"twoway_s2","m":2.0,"seed":2,"alive":1.0,"rho_max":0.8455,"z1_med":61.9094,"nb_med":0.7244,"wind_drop_min":0.0012,"tilt_max":0.4018},{"part":"twoway_s2","m":2.0,"seed":3,"alive":1.0,"rho_max":0.8501,"z1_med":62.4766,"nb_med":0.722,"wind_drop_min":0.0015,"tilt_max":0.4018},{"part":"twoway_s2","m":3.0,"seed":0,"alive":1.0,"rho_max":0.8643,"z1_med":81.691,"nb_med":0.7272,"wind_drop_min":0.0049,"tilt_max":0.4018},{"part":"twoway_s2","m":3.0,"seed":1,"alive":1.0,"rho_max":0.8406,"z1_med":93.3022,"nb_med":0.7166,"wind_drop_min":0.0023,"tilt_max":0.4018},{"part":"twoway_s2","m":3.0,"seed":2,"alive":1.0,"rho_max":0.848,"z1_med":94.2629,"nb_med":0.7239,"wind_drop_min":0.0026,"tilt_max":0.4018},{"part":"twoway_s2","m":3.0,"seed":3,"alive":1.0,"rho_max":0.8513,"z1_med":89.7882,"nb_med":0.7235,"wind_drop_min":0.0014,"tilt_max":0.4018},{"part":"twoway_s3","m":0.5,"seed":0,"alive":0.0312,"rho_max":0.933,"z1_med":16.9971,"nb_med":0.7452,"wind_drop_min":0.0065,"tilt_max":0.6866},{"part":"twoway_s3","m":0.5,"seed":1,"alive":0.1562,"rho_max":0.8343,"z1_med":16.8322,"nb_med":0.7025,"wind_drop_min":0.0061,"tilt_max":0.7709},{"part":"twoway_s3","m":0.5,"seed":2,"alive":0.2812,"rho_max":0.8711,"z1_med":14.0051,"nb_med":0.7274,"wind_drop_min":0.0057,"tilt_max":0.7727},{"part":"twoway_s3","m":0.5,"seed":3,"alive":0.2812,"rho_max":0.8649,"z1_med":17.2241,"nb_med":0.7314,"wind_drop_min":0.0055,"tilt_max":0.6816},{"part":"twoway_s3","m":0.5,"seed":4,"alive":0.0625,"rho_max":0.856,"z1_med":16.1537,"nb_med":0.6964,"wind_drop_min":0.0049,"tilt_max":0.6827},{"part":"twoway_s3","m":0.5,"seed":5,"alive":0.0,"rho_max":0.9131,"z1_med":13.4847,"nb_med":0.728,"wind_drop_min":0.0038,"tilt_max":0.4865},{"part":"twoway_s3","m":0.5,"seed":6,"alive":0.1562,"rho_max":0.7973,"z1_med":18.622,"nb_med":0.7006,"wind_drop_min":0.0074,"tilt_max":0.8988},{"part":"twoway_s3","m":0.5,"seed":7,"alive":0.0,"rho_max":0.8965,"z1_med":11.143,"nb_med":0.7288,"wind_drop_min":0.0046,"tilt_max":0.6788},{"part":"twoway_s3","m":0.5,"seed":8,"alive":0.2188,"rho_max":0.8258,"z1_med":17.9359,"nb_med":0.7161,"wind_drop_min":0.0049,"tilt_max":0.5247},{"part":"twoway_s3","m":0.5,"seed":9,"alive":0.0,"rho_max":0.8209,"z1_med":20.0698,"nb_med":0.6714,"wind_drop_min":0.0073,"tilt_max":0.7033},{"part":"twoway_s3","m":0.5,"seed":10,"alive":0.125,"rho_max":0.8813,"z1_med":16.773,"nb_med":0.7128,"wind_drop_min":0.0064,"tilt_max":0.6644},{"part":"twoway_s3","m":0.5,"seed":11,"alive":0.0,"rho_max":0.9126,"z1_med":8.6855,"nb_med":0.7428,"wind_drop_min":0.0042,"tilt_max":0.7032},{"part":"twoway_s3","m":1.0,"seed":0,"alive":1.0,"rho_max":0.9514,"z1_med":36.153,"nb_med":0.8029,"wind_drop_min":0.0061,"tilt_max":0.2341},{"part":"twoway_s3","m":1.0,"seed":1,"alive":1.0,"rho_max":0.9514,"z1_med":36.153,"nb_med":0.8029,"wind_drop_min":0.0061,"tilt_max":0.2341},{"part":"twoway_s3","m":1.0,"seed":2,"alive":1.0,"rho_max":0.9514,"z1_med":36.153,"nb_med":0.8029,"wind_drop_min":0.0061,"tilt_max":0.2341},{"part":"twoway_s3","m":1.0,"seed":3,"alive":1.0,"rho_max":0.9514,"z1_med":36.153,"nb_med":0.8029,"wind_drop_min":0.0061,"tilt_max":0.2341},{"part":"twoway_s3","m":2.0,"seed":0,"alive":0.4062,"rho_max":0.9265,"z1_med":65.8312,"nb_med":0.7943,"wind_drop_min":0.0055,"tilt_max":0.2341},{"part":"twoway_s3","m":2.0,"seed":1,"alive":0.9062,"rho_max":0.9112,"z1_med":59.8969,"nb_med":0.7887,"wind_drop_min":0.0051,"tilt_max":0.2341},{"part":"twoway_s3","m":2.0,"seed":2,"alive":0.1562,"rho_max":0.9171,"z1_med":65.0864,"nb_med":0.7916,"wind_drop_min":0.0052,"tilt_max":0.2341},{"part":"twoway_s3","m":2.0,"seed":3,"alive":0.1875,"rho_max":0.9172,"z1_med":62.5614,"nb_med":0.7904,"wind_drop_min":0.0052,"tilt_max":0.2341},{"part":"twoway_s3","m":3.0,"seed":0,"alive":0.1562,"rho_max":0.9094,"z1_med":86.2477,"nb_med":0.7915,"wind_drop_min":0.005,"tilt_max":0.2341},{"part":"twoway_s3","m":3.0,"seed":1,"alive":0.3438,"rho_max":0.9045,"z1_med":91.7429,"nb_med":0.7885,"wind_drop_min":0.005,"tilt_max":0.2341},{"part":"twoway_s3","m":3.0,"seed":2,"alive":0.2812,"rho_max":0.9161,"z1_med":93.9698,"nb_med":0.794,"wind_drop_min":0.0052,"tilt_max":0.2341},{"part":"twoway_s3","m":3.0,"seed":3,"alive":0.625,"rho_max":0.9164,"z1_med":91.853,"nb_med":0.7916,"wind_drop_min":0.0053,"tilt_max":0.2341}];
const MEAS = {
  z1_med: { name: 'all loops (zeta at 1)', fmt: v => v.toFixed(1), sp: '+.61 old · +.59 fresh', verdict: 'weak lead' },
  rho_max: { name: 'spectral radius (worst place)', fmt: v => v.toFixed(2), sp: '−.64 old · −.58 fresh', verdict: 'the baseline' },
  nb_med: { name: 'no-backtrack loops (Ihara)', fmt: v => v.toFixed(2), sp: '−.07 old · −.32 fresh', verdict: 'failed' },
  wind_drop_min: { name: 'winding loops', fmt: v => v.toFixed(4), sp: '+.59 old · +.38 fresh', verdict: 'did not hold' },
  tilt_max: { name: 'slice tilt (lopsided cloud)', fmt: v => v.toFixed(2), sp: '+.65 old · −.13 fresh', verdict: 'did not hold' },
};
const TINTS = { twoway_s1: 'ember', twoway_s2: 'sea', twoway_s3: 'moss' };
const half = DATA.filter(r => r.m < 1);
let cur = 'z1_med';
const cv = document.getElementById('cv'), g = cv.getContext('2d'), P = Pyro.kit(g);
const pick = document.getElementById('pick');
for (const k in MEAS) { const b = document.createElement('button'); b.textContent = MEAS[k].name; b.dataset.k = k; b.onclick = () => { cur = k; draw(); }; pick.appendChild(b); }
function draw() {
  const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1, w = r.width, h = r.height;
  cv.width = w * dpr; cv.height = h * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0);
  P.ground(w, h, 3);
  const L = 58, R = w - 22, T = 26, B = h - 54;
  const xs = half.map(d => d[cur]), x0 = Math.min(...xs), x1 = Math.max(...xs), pad = (x1 - x0) * 0.06 || 1;
  const X = v => L + (v - x0 + pad) / (x1 - x0 + 2 * pad) * (R - L), Y = a => B - a * (B - T);
  for (let a = 0; a <= 1.001; a += 0.25) P.thread([L, Y(a)], [R, Y(a)], { a: 0.25 });
  P.seg(L, B, R, B, { w: 1.3 }); P.seg(L, B, L, T, { w: 1.3 });
  for (let a = 0; a <= 1.001; a += 0.5) P.label((a * 100).toFixed(0) + '%', L - 8, Y(a) + 4, { align: 'right', size: 12 });
  P.label('heads alive', L - 48, T - 10, { size: 12, align: 'left' });
  P.label(MEAS[cur].fmt(x0), L, B + 20, { size: 12, align: 'left' }); P.label(MEAS[cur].fmt(x1), R, B + 20, { size: 12, align: 'right' });
  P.label(MEAS[cur].name + ' →', (L + R) / 2, B + 40, { size: 14, align: 'center' });
  half.forEach((d, i) => {
    const x = X(d[cur]), y = Y(d.alive) - (i % 3) * 1.5, fresh = d.seed >= 6;
    P.wash(c => c.arc(x, y, 9, 0, 7), TINTS[d.part], 0.35);
    if (fresh) P.circle(x, y, 5, { seed: i + 1, w: 1.4 }); else P.ball(x, y, 5, { seed: i + 1 });
  });
  pick.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === cur));
  document.getElementById('rd').textContent = MEAS[cur].name + ': ' + MEAS[cur].verdict;
  document.getElementById('rdn').textContent = 'Rank agreement with survival (Spearman, 18 rings each): ' + MEAS[cur].sp + '. 0 = none, ±1 = perfect order.';
}
addEventListener('resize', draw); new ResizeObserver(draw).observe(cv); draw();
</script>
<script>
(function () {
  const cv = document.getElementById('cv2'), g = cv.getContext('2d'), P = Pyro.kit(g), pick = document.getElementById('pick2');
  let M = null, cur = 0, list = [];
  const label = r => r.part.startsWith('relay') ? `relay chain ${r.m}×` : `dial ${r.m}×, ${Math.round(r.alive * 100)}% alive`;
  function rng(s) { return () => (s = (s * 16807) % 2147483647) / 2147483647; }
  function draw() {
    if (!M) return; const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1, w = r.width, h = r.height;
    cv.width = w * dpr; cv.height = h * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0); P.ground(w, h, 5);
    const b = list[cur], S = Math.min(w, h * 0.78) * 0.36, cx = w / 2, cy = h * 0.42;
    P.seg(cx - S * 1.35, cy, cx + S * 1.35, cy, { a: .35, w: 1 }); P.seg(cx, cy - S * 1.35, cx, cy + S * 1.35, { a: .35, w: 1 });
    P.circle(cx, cy, S, { w: 1.6, seed: 2 }); P.label('keeps all (1)', cx + S * .72, cy - S * .78, { size: 12 });
    P.label('steady →', cx + S * 1.05, cy + 16, { size: 12 }); P.label('← flips', cx - S * 1.32, cy + 16, { size: 12 });
    b.ev.forEach(([x, y], i) => { const px = cx + x * S, py = cy - y * S, out = Math.hypot(x, y) > 1;
      if (out) P.wash(c => c.arc(px, py, 7, 0, 7), 'ember', .45); P.knot(px, py, 2.1, .85); });
    // rods: 16 random mode directions drawn as rods from one point, spread = perpendicular, bunched = leaning
    const R = rng(7 + cur), y0 = h * 0.88, x0 = w / 2, spread = Math.min(1, 1 - b.perp_cos * 1.8), lean = Math.log10(b.cond) / 10;
    for (let k = 0; k < 16; k++) { const bunch = k < Math.round(16 * lean * 0.6);
      const a = bunch ? -Math.PI / 2 + (R() - .5) * 0.12 : -Math.PI / 2 + (R() - .5) * Math.PI * spread;
      P.seg(x0, y0, x0 + Math.cos(a) * h * .1, y0 + Math.sin(a) * h * .1, { w: 1.2, a: .8 }); }
    pick.querySelectorAll('button').forEach((x, i) => x.classList.toggle('on', i === cur));
    document.getElementById('rd2').textContent = label(b);
    document.getElementById('rdn2').textContent = `${b.ev.length} modes. Farthest point ${Math.max(...b.ev.map(([x, y]) => Math.hypot(x, y))).toFixed(2)}` +
      `; median cosine between modes ${b.perp_cos}; leaning (condition number) ${b.cond.toExponential(1)}.` + (b.part.startsWith('relay') && b.m === 0.5 ? '' : '');
  }
  fetch('modes.json').then(r => r.json()).then(d => { M = d; list = d.dial.concat(d.relay);
    list.forEach((b, i) => { const x = document.createElement('button'); x.textContent = label(b); x.onclick = () => { cur = i; draw(); }; pick.appendChild(x); }); draw(); });
  addEventListener('resize', draw); new ResizeObserver(draw).observe(cv);
})();
</script>
<script src="../style/pin.js" data-pin="#fig, #fig2"></script>
</body>
</html>
