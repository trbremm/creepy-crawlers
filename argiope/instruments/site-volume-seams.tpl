<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* VOICE everyday explainer for the owner: plain words, real numbers, honest about what fails
   IDEA the project's own pyrography board: burnt sepia threads and dots on pale wood
   PICTURE the trained looping volume itself, its real 16 points per slice, running the real weights
   COLOUR pale wood ground, sepia ink, ember for carry and seams, ash blue for "quietens"; charred wood at night
   TYPE Alegreya display + Alegreya Sans text
   LAYOUT stage (drawing left, step text right) then a playground band and the evidence table; stacked under 820px */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px)}
h3{font-size:19px}
p{margin:.5em 0}
a{color:inherit}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:68ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:500px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.stepno{color:var(--dim);font-size:15px}
.facts{display:grid;gap:6px;margin:6px 0 0;padding:0;list-style:none}
.facts li{display:grid;grid-template-columns:5.2em minmax(0,1fr);gap:10px;align-items:baseline;border-top:1px solid var(--line);padding-top:6px;font-size:15px}
.facts b{font-family:Alegreya,Georgia,serif;font-size:19px;white-space:nowrap;text-align:right}
.note{font-size:14px;color:var(--dim)}
.ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:auto;padding-top:8px}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.dots{display:flex;flex-wrap:wrap;gap:4px}
.dots button{min-height:32px;min-width:32px;padding:0;border-width:1px;font-size:14px;border-radius:50%}
.dots button.cur{background:var(--ember);border-color:var(--ember);color:var(--bg)}
.aux{width:100%;height:150px;display:none}
.play{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:16px}
.play .fig{min-height:420px;cursor:pointer}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
.readout{font-size:16px;border-top:1px solid var(--line);padding-top:8px}
.readout code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.06em}
.verdict{font-family:Alegreya,Georgia,serif;font-size:22px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:700}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--dim);margin-top:8px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
@media(max-width:820px){.stage,.play{grid-template-columns:minmax(0,1fr)}.fig{min-height:360px}.play .fig{min-height:340px}}
@media(max-width:600px){table{font-size:13px}th,td{padding:6px 4px}.facts li{grid-template-columns:4.4em minmax(0,1fr)}}
@media(min-width:821px){.stage .fig,.play .fig{position:sticky;top:10px;align-self:start}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p><a href="genome.html">Grow a pulse</a> to see a compiler choose when to twist a loop.</p>
  <p class="lede">@@AG:fields:p@@ <code>ribbon/</code>. The dots are the volume's own 16 points per slice, and in steps 3, 7 and 8 the page runs their real trained weights in your browser.</p>
  <div class="stage">
    <div class="fig" id="stageFig"><canvas id="stage" aria-label="Animated drawing of the looping volume"></canvas></div>
    <div class="side">
      <div class="stepno" id="stepno"></div>
      <h2 id="stitle"></h2>
      <div id="stext"></div>
      <svg class="aux" id="aux" role="img" aria-label="Strength against distance"></svg>
      <ul class="facts" id="sfacts"></ul>
      <div class="ctrl">
        <button id="prev" aria-label="Previous step">@@AG:fields:button@@</button>
        <button id="playb" aria-label="Play through the steps">@@AG:fields:button-2@@</button>
        <button id="next" aria-label="Next step">@@AG:fields:button-3@@</button>
        <div class="dots" id="dots"></div>
      </div>
    </div>
  </div>
  <div class="legend"><span><i class="sw" style="background:var(--ember)"></i>active up / carry / seam</span><span><i class="sw" style="background:var(--ash)"></i>active down / quietens</span><span><i class="sw" style="background:var(--line)"></i>at rest</span><span>Drawing spreads the slices apart for clarity; all distances are computed in the real volume, where slices are 1 apart and points sit within radius 1.</span></div>
</div>
</section>

<section class="band" style="background:var(--panel);border-block:1px solid var(--line)">
<div class="wrap">
  <h2>@@AG:fields:h2@@</h2>
  <p class="lede" style="margin-top:6px">@@AG:fields:p-2@@</p>
  <div class="play">
    <div class="fig" id="playFig"><canvas id="playc" aria-label="Trained volume; click a join to toggle a seam"></canvas></div>
    <div class="side">
      <div data-material="Carry loop">Move a seam and let the next sum inherit the dents.</div>
      <p class="note">@@AG:fields:p-3@@</p>
      <div class="row">
        <label for="pvol">@@AG:fields:label@@</label>
        <select id="pvol"></select>
      </div>
      <div class="row">
        <label for="plen">@@AG:fields:label-2@@</label>
        <select id="plen"><option value="8">@@AG:fields:option@@</option><option value="16">@@AG:fields:option-2@@</option></select>
        <button id="pnew">@@AG:fields:button-4@@</button>
      </div>
      <div class="row">
        <button id="ptest">@@AG:fields:button-5@@</button>
        <button id="pclear">@@AG:fields:button-6@@</button>
        <button id="preset">@@AG:fields:button-7@@</button>
      </div>
      <div class="readout" id="pout"></div>
      <div class="verdict" id="pverdict"></div>
      <div class="note" id="pbatch"></div>
    </div>
  </div>
</div>
</section>

<section class="band">
<div class="wrap">
  <h2>@@AG:fields:h2-2@@</h2>
  <div class="scroll" style="margin-top:12px">
  <table>
    <thead><tr><th>Claim</th><th>Result</th><th>Runs</th><th>Log entry</th></tr></thead>
    <tbody>
      <tr><td>A plain loop learns the wrap-round carry (2ⁿ − 1) and keeps it from 8 to 128 bits</td><td class="n">100% at every length</td><td class="n">3 of 3 seeds</td><td>2026-12-07 00:45 (other clone)</td></tr>
      <tr><td>The same points with open ends never learn it</td><td class="n">34–44%</td><td class="n">6 runs</td><td>00:45</td></tr>
      <tr><td>Bent into a ring, it learns 8 bits but breaks when lengthened</td><td class="n">0% at 64 bits</td><td class="n">5 of 6</td><td>00:45</td></tr>
      <tr><td>A plain loop cannot learn the turned-over carry (2ⁿ + 1)</td><td class="n">1–7% at 8 bits</td><td class="n">3 of 3</td><td>04:53</td></tr>
      <tr><td>A gradual twist is invisible from 32 bits up</td><td class="n">unchanged</td><td class="n">6 of 6</td><td>04:29</td></tr>
      <tr><td>One seam (half turn or mirror) built in: 2ⁿ + 1 learned and kept from 8 to 128 bits</td><td class="n">100%</td><td class="n">6 of 6</td><td>04:53</td></tr>
      <tr><td>A second seam or a moved seam works with no retraining</td><td class="n">99–100%</td><td class="n">6 of 6</td><td>09:26</td></tr>
      <tr><td>Any arrangement of 0 to 16 seams of the volume's own kind</td><td class="n">87–100%</td><td class="n">6 volumes × 6 layouts</td><td>09:49</td></tr>
      <tr><td>Swapping in the other kind of seam</td><td class="n">0–100%, by volume</td><td class="n">6 volumes</td><td>09:49</td></tr>
      <tr><td>Memory: a held pattern barely fades; loop and seams do not matter</td><td class="n">.95 at 8× the wait</td><td class="n">3 seeds per arm, 27 runs</td><td>10:10, 10:40 UTC</td></tr>
    </tbody>
  </table>
  </div>
  <p class="note" style="margin-top:12px">@@AG:fields:p-4@@</p>
</div>
</section>
<script src="../style/pyro.js"></script>
<script>
{
const VOLS = [{"id":"modadd_cyl_loop_D1_A1_s1","task":"wrap","seam":"none","seed":1,"axis":1,"r":[0.7009,0.7881,0.4311,0.7875,0.6691,0.5637,0.96,0.3955,0.5785,0.8639,0.8344,0.1333,0.9803,0.5919,0.7826,0.9126],"th":[1.8171,0.3218,4.7107,3.964,2.0529,3.1513,4.0456,2.8225,4.0607,0.2897,6.1182,5.9743,2.4044,5.6577,3.0142,1.444],"z":[0.4804,0.8713,0.6406,0.526,0.4741,0.4333,0.5972,0.1113,0.7584,0.8706,0.7915,0.2932,0.4142,0.2963,0.4473,0.2208],"A":0.704,"B":[0.2039,-0.9984,0.2446,0.7137],"G":[-0.3233,-0.4771,-0.1074,-0.9883],"bias":[0.0208,-0.0406,0.0971,-0.1186,-0.0173,0.1208,0.0302,-0.2254,-0.1312,-0.0848,-0.0209,0.0161,-0.0258,0.0392,0.0995,-0.0314],"ga":[-1.3935,-0.467,-0.9788,-1.5453,-1.1558,1.2924,-0.9813,0.4038,0.4811,-0.8617,-0.555,-3.5041,-1.7945,-0.5393,-0.7612,-0.8562],"gb":[-0.8168,-1.1432,-1.3244,-1.068,-0.7347,0.9899,-1.5004,-1.466,-1.4227,-0.6808,-0.7748,-0.3442,0.162,-0.4842,-0.9044,-0.6236],"ro":[0.3216,0.527,0.8119,-1.653,0.4612,2.7844,1.1792,-1.8583,-2.8645,1.2416,-2.0468,-1.0717,-2.1373,-0.4593,1.8291,-1.0485]},{"id":"modadd_cyl_loop_D1_A1_s2","task":"wrap","seam":"none","seed":2,"axis":1,"r":[0.8645,0.649,0.7882,0.2511,0.4923,0.9323,0.4937,0.9049,0.6032,0.5941,0.2326,0.9175,0.8808,0.7753,0.8631,0.7827],"th":[2.6353,4.5168,0.405,3.6067,6.1667,4.8279,6.0861,3.2672,3.0454,6.1896,6.1356,2.9999,1.8298,2.2484,4.3904,4.6198],"z":[0.6468,0.5421,0.469,0.3914,0.5199,0.0764,0.0634,0.935,0.4315,0.4917,0.7093,0.2806,0.2617,0.0493,0.5078,0.4785],"A":0.2105,"B":[-0.4733,-1.0869,0.163,0.8642],"G":[-0.2207,1.3133,0.0223,-1.5662],"bias":[-0.0117,-0.0162,-0.0471,0.0546,-0.044,0.0506,-0.04,0.124,-0.2876,-0.0921,0.357,-0.0519,0.1209,-0.0612,-0.0857,-0.0399],"ga":[0.8339,0.6116,-0.3615,1.2128,-1.148,-1.7682,0.1175,0.7689,-0.4559,0.7518,-0.6406,0.9287,-0.3116,0.0661,1.5477,1.2108],"gb":[-1.0768,0.897,0.1866,0.3501,-1.0908,-1.6359,0.1701,0.4838,-0.5142,1.011,-0.7859,-1.523,-0.2255,1.1618,1.2195,0.9706],"ro":[2.4661,2.5513,-3.4695,1.1872,1.6698,2.2212,1.5491,-1.4395,-0.453,3.169,-1.3011,-2.3745,-0.5863,0.909,0.5039,-1.7599]},{"id":"modadd_cyl_loop_D1_A1_s3","task":"wrap","seam":"none","seed":3,"axis":1,"r":[0.0633,0.1386,0.9132,0.971,0.3071,0.6362,0.6465,0.4816,0.6152,0.5456,0.7497,0.5585,0.5672,0.7253,0.5747,0.6206],"th":[0.8139,2.8615,4.7124,3.2341,2.4508,0.2762,0.0446,5.6109,1.0782,0.4766,5.5933,1.0238,0.0059,4.2964,0.8242,1.3425],"z":[0.1395,0.0719,0.3973,0.8325,0.0457,0.9474,0.2441,0.0341,0.2182,0.196,0.0544,0.2219,0.225,0.3018,0.7195,0.5994],"A":0.7359,"B":[-0.1142,-0.1475,-0.4664,0.8125],"G":[-0.1615,0.5522,0.5165,-1.1746],"bias":[0.0149,-0.1868,-0.0256,-0.0156,-0.3109,-0.1202,0.0613,0.0631,0.1212,-0.0427,-0.0614,0.107,0.0347,-0.1588,-0.1824,0.0758],"ga":[0.9684,-1.3144,0.6469,-0.5525,0.9135,0.1283,-0.7252,0.042,0.6811,-1.0177,0.935,0.7061,-1.7001,-1.3237,1.0681,1.1434],"gb":[1.0183,1.0445,-0.6609,0.4348,-1.1835,-0.2704,-1.0789,0.4707,0.6528,-0.858,0.6449,0.7092,-0.2031,-0.1607,1.0545,1.9221],"ro":[2.7336,-3.1391,-2.4823,-4.2996,-3.5483,-0.6613,-0.1356,-0.3783,1.6887,2.4127,-0.9637,1.6363,0.489,-0.419,-2.0483,-1.6066]},{"id":"twistadd_inv_seam_half_s1","task":"inv","seam":"seam_half","seed":1,"axis":1,"r":[0.966,0.8126,0.7234,0.9325,0.9372,0.7306,0.9657,0.8651,0.941,0.9038,0.8371,0.5658,0.9845,0.4635,0.8859,0.9],"th":[1.3062,0.3517,0.3264,3.9099,1.3082,3.4269,5.5279,3.2057,3.1368,0.1827,0.2189,1.0457,2.0902,0.5138,2.4914,0.8185],"z":[0.544,0.5886,0.5432,0.3899,0.5408,0.5272,0.4085,0.6446,0.6389,0.6384,0.7353,0.3094,0.763,0.2869,0.6086,0.7977],"A":0.702,"B":[0.6154,-0.6666,0.2341,0.6112],"G":[-0.665,0.1045,-0.2443,-0.8478],"bias":[-0.0789,0.1782,0.0409,-0.0244,-0.0455,-0.0291,0.0092,-0.0023,0.0836,0.1288,0.0856,0.0129,-0.0664,0.0087,-0.0004,0.0147],"ga":[-0.7305,-0.9313,-1.9213,-1.4162,-0.4686,0.6573,-0.4154,1.4017,1.5299,-0.9434,-0.5194,-1.401,-1.4417,-0.3743,0.805,-0.6064],"gb":[-1.2078,-1.1453,-1.3145,-1.3178,-1.3096,1.0453,-0.8251,1.141,1.4093,-0.6471,-0.5648,-0.6903,1.5458,-1.652,0.5461,-0.826],"ro":[-0.0199,0.3821,1.9057,-4.4485,-0.4457,1.7995,0.114,-1.1498,-3.2363,0.8148,0.0052,-2.0363,-1.8121,-2.7923,3.5464,-1.6254]},{"id":"twistadd_inv_seam_half_s2","task":"inv","seam":"seam_half","seed":2,"axis":1,"r":[0.8445,0.7893,0.8686,0.409,0.6892,0.9644,0.6619,0.7522,0.4679,0.5822,0.3068,0.7751,0.7447,0.6355,0.8066,0.8301],"th":[3.1501,4.4974,1.4682,3.0842,5.7942,4.5491,5.9303,2.8107,3.1897,0.6378,1.5493,2.6063,2.5913,2.6133,4.1859,4.4912],"z":[0.6794,0.6264,0.6508,0.3954,0.6486,0.0878,0.0391,0.6382,0.4774,0.5235,0.4763,0.1604,0.1878,0.1203,0.6989,0.5343],"A":0.3135,"B":[-0.9659,-0.9602,0.2945,0.6722],"G":[0.1979,1.4388,-0.1878,-1.6521],"bias":[0.3171,-0.0224,0.0201,-0.0798,0.0242,0.0093,-0.1616,0.2127,0.0205,-0.054,0.0256,0.3183,-0.0454,-0.0307,-0.0447,0.0008],"ga":[1.0288,0.1919,-0.7467,1.0007,-0.9262,-1.5792,0.177,1.0395,-0.8882,0.6257,-0.12,0.6198,-0.9409,0.9984,1.157,0.909],"gb":[0.3919,0.6948,-0.654,-1.1087,-1.0066,-1.5083,0.1679,0.7429,0.1661,0.7364,-0.2021,-0.6586,-0.5984,0.8782,0.3248,1.1277],"ro":[1.2407,3.044,1.8469,2.9942,1.3043,1.9218,2.3677,-1.663,-0.4339,2.4596,-1.3528,-2.8215,-0.5269,2.9436,0.2846,-1.6641]},{"id":"twistadd_inv_seam_half_s3","task":"inv","seam":"seam_half","seed":3,"axis":1,"r":[0.1403,0.1751,0.6439,0.9899,0.3796,0.7622,0.7057,0.5034,0.5711,0.3988,0.4867,0.1796,0.2621,0.5763,0.5707,0.5421],"th":[0.4483,2.3509,4.5016,3.0802,2.4239,0.7172,5.205,5.7022,2.0225,0.8916,5.4693,0.2999,5.6655,5.1098,1.6302,1.4747],"z":[0.1103,0.0879,0.5819,0.8941,0.0749,0.9335,0.5257,0.038,0.5067,0.0608,0.0543,0.34,0.2186,0.5218,0.5207,0.5282],"A":0.6714,"B":[0.0788,-0.3021,-0.1254,0.5781],"G":[-0.6471,-0.0638,0.1598,-1.3604],"bias":[0.0028,-0.0354,0.0868,-0.0767,-0.1207,0.1766,0.0327,0.0226,0.0242,-0.0322,0.0427,-0.2004,-0.1142,0.0551,0.0423,0.063],"ga":[1.1276,-1.8928,-0.275,-0.6807,1.2959,-0.4583,-0.7251,0.6399,0.9698,-0.7832,1.3802,0.7057,-1.6305,-0.9188,1.1123,1.0002],"gb":[0.6732,0.4688,-0.2912,-0.1436,-1.1931,-0.4905,-0.7404,1.4062,0.8265,-0.5927,0.8599,0.2424,1.1415,-0.8383,0.9869,0.9514],"ro":[3.9959,-2.4062,-3.5459,-3.4448,-3.6959,-0.6383,1.3595,-1.3092,0.7681,2.2606,-2.0782,2.0277,2.7741,0.2467,-2.0308,-2.2343]},{"id":"twistadd_inv_seam_mirror_s1","task":"inv","seam":"seam_mirror","seed":1,"axis":1,"r":[0.8204,0.9803,0.8971,0.6801,0.7369,0.6354,0.9845,0.634,0.5699,0.9417,0.8723,0.2368,0.9368,0.3487,0.9151,0.8815],"th":[1.3248,0.0727,4.7185,3.5659,1.9689,3.1644,2.8501,1.8782,3.3532,4.8543,4.8862,1.1001,1.3695,5.8379,2.0807,1.4122],"z":[0.2805,0.3669,0.3596,0.417,0.416,0.5184,0.3712,0.3661,0.4556,0.8066,0.8775,0.2421,0.8621,0.2327,0.423,0.8666],"A":0.3057,"B":[-0.9952,-0.1478,1.045,-0.5539],"G":[-0.5678,-0.8601,-0.9033,0.4557],"bias":[0.0505,-0.0063,-0.0276,0.0638,-0.0115,-0.2002,-0.141,-0.1614,-0.032,0.0511,0.0123,-0.1869,0.1641,0.0251,-0.2008,0.2343],"ga":[-1.436,-0.7011,-0.997,-0.4423,-1.0808,-0.0917,-0.16,0.4215,0.9834,1.4903,1.3602,-1.8397,-0.9181,-1.0918,-0.5002,-0.709],"gb":[-1.5088,0.0121,-0.9295,-0.4232,-0.5311,-0.1527,-1.7267,-0.3572,-0.3252,1.33,1.3209,-0.0291,-0.7884,-0.9246,-1.3851,-0.7175],"ro":[0.9274,-2.2375,-2.8814,-0.7671,0.5091,1.2937,1.5549,-5.3965,-2.3695,1.7726,-0.577,0.4802,0.6321,-2.7738,2.8378,0.7858]},{"id":"twistadd_inv_seam_mirror_s2","task":"inv","seam":"seam_mirror","seed":2,"axis":1,"r":[0.8026,0.7156,0.5716,0.6015,0.6387,0.7942,0.757,0.8926,0.479,0.4002,0.3469,0.86,0.788,0.6022,0.8374,0.6664],"th":[2.708,4.2872,0.5753,3.4561,5.9148,4.6441,5.8169,2.6955,3.23,0.6792,0.8435,2.4929,1.1724,1.8988,4.2118,4.5976],"z":[0.6931,0.5768,0.5703,0.4522,0.564,0.0664,0.0171,0.8034,0.6054,0.6506,0.6579,0.14,0.7817,0.0087,0.6418,0.5601],"A":-0.0674,"B":[-0.8889,-1.2343,0.683,0.3876],"G":[0.4543,1.9937,-1.381,-1.0413],"bias":[0.0588,0.0587,0.2551,0.1574,0.1753,-0.2538,-0.2825,-0.1076,0.0935,0.0166,0.0784,-0.0902,0.2196,0.1485,-0.0288,0.1142],"ga":[1.3438,0.512,0.7542,2.0353,-1.1147,-1.6289,0.3465,0.4309,-0.2836,0.4327,-0.4234,1.6122,-0.6487,0.2932,2.0853,1.1682],"gb":[-1.3304,1.1703,0.8229,0.2604,-1.0873,-1.6948,0.3745,0.0712,0.6498,1.5315,-0.1133,-1.7897,-0.6221,-0.0674,0.2949,1.4327],"ro":[3.6238,4.7979,-3.4268,2.932,2.5216,3.6239,0.6722,-1.3254,-2.3632,2.8071,-0.7881,-3.1811,-1.0993,0.7206,0.3598,-3.1021]},{"id":"twistadd_inv_seam_mirror_s3","task":"inv","seam":"seam_mirror","seed":3,"axis":1,"r":[0.3971,0.2433,0.807,0.9792,0.2433,0.8223,0.8277,0.6128,0.6774,0.5029,0.6268,0.1736,0.3496,0.5575,0.5973,0.5884],"th":[0.2067,2.5135,4.8273,2.3789,1.8068,1.2436,5.2608,5.6873,1.7273,0.7489,5.56,0.3751,5.5294,4.8411,1.1129,1.2894],"z":[0.1845,0.1177,0.5155,0.8391,0.1136,0.862,0.5144,0.041,0.4942,0.0892,0.0484,0.4024,0.1708,0.4689,0.5222,0.5134],"A":0.6634,"B":[-0.0446,-0.364,-0.1354,0.7369],"G":[-0.2832,0.2373,0.4935,-1.2827],"bias":[0.0258,0.0079,-0.1448,-0.001,-0.1521,0.1797,-0.1414,0.117,-0.0711,0.2243,0.0955,0.1025,0.0008,-0.0612,-0.1069,-0.1587],"ga":[1.1742,-1.3662,-0.3397,-0.7813,1.083,-0.3297,-0.9035,1.0851,0.6102,-0.8665,1.1872,0.7922,-0.7947,-1.0085,1.1901,1.1676],"gb":[1.0382,0.0897,-0.1739,0.4723,-0.9574,-0.444,-0.8388,1.0754,0.278,-0.9362,1.2947,0.9006,1.0222,-0.8667,1.0327,0.9691],"ro":[3.9154,-1.7494,-2.0956,-3.2321,-3.6851,-0.8088,1.6816,-1.2597,0.5698,1.7913,-2.7812,2.8508,2.4852,0.465,-1.1563,-1.1228]}];
const K = 16, REACH = 1.6, CEN = [0, .4, .8, 1.2], BW = .3, TAU = Math.PI * 2;
const byId = id => VOLS.find(v => v.id === id);
const PLAIN = byId('modadd_cyl_loop_D1_A1_s1'), SEAMV = byId('twistadd_inv_seam_half_s1');
const kindOf = v => v.seam === 'seam_mirror' ? 'mirror' : 'half';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- the volume: weights from distance, settling ---------- */
function band(d, k) { let w = Math.max(0, 1 - (d / REACH) ** 2); w *= w; const q = (d - CEN[k]) / BW; return w * Math.exp(-(q * q)); }
function strength(v, d, dzd) { let s = 0; for (let k = 0; k < 4; k++) s += band(d, k) * (v.B[k] + v.axis * v.G[k] * dzd); return s; }
function crossed(ti, off, T, seams) { let c = 0, t = ti; const st = Math.sign(off); for (let s = 0; s < Math.abs(off); s++) { const t2 = t + st; if (seams.has(((Math.max(t, t2) % T) + T) % T)) c++; t = t2; } return c; }
function links(v, T, seams, kind) {
  const L = [];
  for (let i = 0; i < T * K; i++) {
    const ti = Math.floor(i / K), ki = i % K;
    for (let off = -2; off <= 2; off++) {
      const tj = ((ti + off) % T + T) % T, flip = crossed(ti, off, T, seams) % 2 === 1;
      for (let kj = 0; kj < K; kj++) {
        const j = tj * K + kj; if (j === i) continue;
        const raw = (tj + v.z[kj]) - (ti + v.z[ki]), dz = raw - T * Math.round(raw / T);
        let th = v.th[kj]; if (flip) th = kind === 'half' ? th + Math.PI : -th;
        const dx = v.r[kj] * Math.cos(th) - v.r[ki] * Math.cos(v.th[ki]), dy = v.r[kj] * Math.sin(th) - v.r[ki] * Math.sin(v.th[ki]);
        const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9); if (d >= REACH) continue;
        L.push(i, j, strength(v, d, dz / d));
      }
    }
  }
  return Float64Array.from(L);
}
function run(v, T, seams, kind, a, b, keep, material) {
  const N = T * K, L = links(v, T, seams, kind), drive = new Float64Array(N), frames = [];
  for (let i = 0; i < N; i++) { const t = Math.floor(i / K), k = i % K; drive[i] = (2 * a[t] - 1) * v.ga[k] + (2 * b[t] - 1) * v.gb[k] + v.bias[k]; }
  let h = new Float64Array(N);
  const read = h => { const o = []; for (let t = 0; t < T; t++) { let s = 0; for (let k = 0; k < K; k++) s += h[t * K + k] * v.ro[k]; o.push(s); } return o; };
  if (keep) frames.push({ h: h.slice(), o: read(h) });
  for (let st = 1; st <= 3 * T; st++) {
    const heard = new Float64Array(N);
    if (material) heard.set(HyperBench.volume(material,h,material.slots));
    for (let e = 0; e < L.length; e += 3) heard[L[e]] += L[e + 2] * h[L[e + 1]];
    const nh = new Float64Array(N);
    for (let i = 0; i < N; i++) nh[i] = .5 * h[i] + .5 * Math.tanh(v.A * h[i] + heard[i] + drive[i]);
    h = nh; if (keep) frames.push({ h: h.slice(), o: read(h) });
  }
  return keep ? frames : read(h);
}
/* the design rule: the carry is turned over at every seam (join g sits just below slice g; join 0 is where the loop closes) */
function rule(a, b, seams) {
  const T = a.length, go = cin => { let c = cin; const s = [], cin_ = []; for (let t = 0; t < T; t++) { if (t > 0 && seams.has(t)) c = 1 - c; cin_.push(c); const x = a[t] + b[t] + c; s.push(x % 2); c = x >> 1; } if (seams.has(0)) c = 1 - c; return { s, cin: cin_, out: c }; };
  const r0 = go(0); if (r0.out === 0) return r0; const r1 = go(1); return r1.out === 1 ? r1 : r0;
}
const toNum = bits => bits.reduce((s, x, i) => s + x * 2 ** i, 0);
let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const randBits = T => Array.from({ length: T }, () => rnd() < .5 ? 1 : 0);

/* ---------- drawing ---------- */
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
const css = n => { probe.style.color = `var(${n})`; return getComputedStyle(probe).color; };
let C = {};
const readColours = () => { C = { ink: '#3a2210', dim: 'rgb(110,80,52)', line: '#c9ab7c', ember: '#b4461a', ash: '#3f6a8a', panel: '#f1e0bb', ok: '#4d6b1f' }; };   // the views are the wood board in burnt ink (owner's pyrography style, docs/style/pyro.js), in light and dark mode
function mix(c1, c2, k) { const p = c => { const x = document.createElement('canvas').getContext('2d'); x.fillStyle = c; const s = x.fillStyle; return s.startsWith('#') ? [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)) : s.match(/\d+/g).slice(0, 3).map(Number); }; const A = p(c1), B = p(c2); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})`; }
const cache = new Map(); const mixc = (a, b, k) => { const key = a + b + Math.round(k * 20); if (!cache.has(key)) cache.set(key, mix(a, b, Math.round(k * 20) / 20)); return cache.get(key); };
const actCol = x => { x = Math.max(-1, Math.min(1, x)); return x >= 0 ? mixc(C.line, C.ember, x) : mixc(C.line, C.ash, -x); };

function setup(cv) { const r = cv.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1); cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr); const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); return { g, W: r.width, H: r.height }; }

/* geometry of a drawn volume: T slices, bent from a straight cylinder (bend 0) to a closed loop (bend 1) */
function makeView(W, H, T, o) {
  const sp = o.sp || (T <= 8 ? 1.7 : 1.15), L = T * sp, al = .72, sa = Math.sin(al), ca = Math.cos(al), bend = o.bend ?? 1, gap = o.gap || 0;
  const rho = bend > 1e-3 ? L / (TAU * bend) : 0, R1 = L / TAU;
  const E = o.ext || 1.25, fitRing = Math.min((W - 30) / (2 * (R1 + E)), (H - (o.padY || 60)) / (2 * ((R1 + E) * sa + ca * 1.25)));
  const S = o.straight ? Math.min(fitRing, (W - 30) / (L + 2.4)) : fitRing, cx = (o.cx ?? .5) * W, cy = (o.cy ?? .5) * H;
  const off = rho ? (-rho + (bend >= .5 ? rho : -rho * Math.cos(Math.PI * bend))) / 2 : 0, dn = (rho ? Math.min(rho, R1 * 3) : 1) + 1.25;
  function at(u, a, b) {               // u: position along the volume in slices (0..T); a, b: cross-section coordinates
    let X, Q, rx, rq;
    const uu = (u - T / 2) * (1 - gap / T);
    if (rho === 0) { X = uu * sp; Q = 0; rx = 0; rq = -1; }
    else { const ph = uu * sp / rho; X = rho * Math.sin(ph); Q = -rho * Math.cos(ph) - off; rx = Math.sin(ph); rq = -Math.cos(ph); }
    const X3 = X + a * rx, Q3 = Q + a * rq, Z = b;
    return [cx + S * X3, cy + S * (Q3 * sa - Z * ca), Math.max(-1, Math.min(1, (Q3 * ca + Z * sa) / dn))];
  }
  return { at, S, T };
}
function pointsOf(v, T, rot) { const P = []; for (let t = 0; t < T; t++) for (let k = 0; k < K; k++) { const th = v.th[k] + (rot ? rot(t) : 0); P.push({ t, k, i: t * K + k, u: t + v.z[k], a: v.r[k] * Math.cos(th), b: v.r[k] * Math.sin(th) }); } return P; }
function drawThreads(g, V, T, alpha) {
  g.save(); g.globalAlpha = alpha ?? .55; g.strokeStyle = C.line; g.lineWidth = 1;
  for (let t = 0; t <= T; t++) { g.beginPath(); for (let s = 0; s <= 28; s++) { const p = V.at(t, Math.cos(s / 28 * TAU), Math.sin(s / 28 * TAU)); s ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); }
  for (let s = 0; s < 8; s++) { g.beginPath(); for (let t = 0; t <= T * 6; t++) { const p = V.at(t / 6, Math.cos(s / 8 * TAU), Math.sin(s / 8 * TAU)); t ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); }
  g.restore();
}
function drawSeam(g, V, j, label, al) {
  g.save(); g.globalAlpha = al ?? 1; g.strokeStyle = C.ember; g.lineWidth = 3.5; g.beginPath();
  for (let s = 0; s <= 32; s++) { const p = V.at(j, 1.08 * Math.cos(s / 32 * TAU), 1.08 * Math.sin(s / 32 * TAU)); s ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }
  g.stroke();
  if (label) { const p = V.at(j, 1.6, -1.2); txt(g, label, p[0], p[1], C.ember, 14, 'center'); }
  g.restore();
}
function drawPoints(g, V, P, colour, size, alphaFn) {
  const Q = P.map(p => ({ p, s: V.at(p.u, p.a, p.b) })).sort((x, y) => x.s[2] - y.s[2]);
  const r0 = Math.max(2.2, Math.min(6.5, V.S * .095 * (size || 1)));
  for (const q of Q) { g.globalAlpha = alphaFn ? alphaFn(q.p) : 1; g.beginPath(); g.arc(q.s[0], q.s[1], r0 * (1 + .18 * q.s[2]), 0, TAU); g.fillStyle = colour(q.p); g.fill(); g.lineWidth = 1; g.strokeStyle = C.ink; g.globalAlpha *= .75; g.stroke(); const rr = r0 * (1 + .18 * q.s[2]); if (rr > 3) Pyro.kit(g).stipple(q.s[0], q.s[1], rr * .9, { seed: q.p.i * 7, n: Math.round(4 + rr * 1.5), a: .5, dot: 1 }); }
  g.globalAlpha = 1;
}
function txt(g, s, x, y, col, size, align, bold) { g.font = `${bold ? 700 : 500} ${size || 14}px "Alegreya Sans",system-ui,sans-serif`; g.textAlign = align || 'center'; g.textBaseline = 'middle'; g.lineWidth = 4; g.strokeStyle = C.panel; g.strokeText(s, x, y); g.fillStyle = col || C.ink; g.fillText(s, x, y); }
/* bits round the loop: a, b and the volume's answer, outside each slice */
function drawBits(g, V, T, a, b, o, sure, ok) {
  for (let t = 0; t < T; t++) {
    const p = V.at(t + .5, 1.6, -.15), q = V.at(t + .5, 2.2, -.15);
    if (T <= 8) txt(g, `${a[t]}+${b[t]}`, p[0], p[1], C.dim, 13);
    if (o) { g.globalAlpha = Math.min(1, .25 + .75 * sure[t]); txt(g, String(o[t]), q[0], q[1], ok && !ok[t] ? C.ash : C.ink, 18, 'center', true); g.globalAlpha = 1; }
  }
}
function drawCarry(g, V, T, cin, seams, time) {
  for (let t = 0; t < T; t++) {            /* a diamond at each join: filled when a carry enters the slice above it */
    const p = V.at(t, 1.6, -.15), on = cin[t] === 1, r = 7;
    g.beginPath(); g.moveTo(p[0], p[1] - r); g.lineTo(p[0] + r, p[1]); g.lineTo(p[0], p[1] + r); g.lineTo(p[0] - r, p[1]); g.closePath();
    g.fillStyle = on ? C.ember : C.panel; g.fill(); g.lineWidth = 1.8; g.strokeStyle = C.ink; g.stroke();
  }
  if (time !== undefined) {            /* a spark running round the outside, lit over the joins where a carry crosses */
    const u = (time * 1.4) % T, j = Math.round(u) % T;
    if (cin[j] === 1) { const p = V.at(u, 1.6, -.15); g.beginPath(); g.arc(p[0], p[1], 11, 0, TAU); g.fillStyle = C.ember; g.globalAlpha = .3; g.fill(); g.globalAlpha = 1; }
  }
}
/* ---------- the steps ---------- */
const EX = { a: [1, 1, 0, 1, 0, 0, 1, 1], b: [1, 0, 1, 1, 0, 1, 1, 0] };
let simCache = {};
function sim(key, v, T, seams, a, b) { if (!simCache[key]) simCache[key] = run(v, T, seams, kindOf(v), a, b, true); return simCache[key]; }
const fin = f => f[f.length - 1];
function settleScene(g, W, H, time, v, seams, a, b, key, labels) {
  const T = a.length, fr = sim(key, v, T, seams, a, b), n = fr.length - 1;
  const idx = reduce ? n : Math.max(0, Math.min(n, Math.floor(time * 7))), f = fr[idx], V = makeView(W, H, T, { padY: 70, ext: 2.3 });
  const r = rule(a, b, seams), o = f.o.map(x => x > 0 ? 1 : 0), sure = f.o.map(x => Math.min(1, Math.abs(x) / 2));
  drawThreads(g, V, T); seams.forEach(j => drawSeam(g, V, j, 'seam'));
  drawPoints(g, V, pointsOf(v, T), p => actCol(f.h[p.i]));
  drawBits(g, V, T, a, b, o, sure, o.map((x, t) => x === r.s[t]));
  if (idx === n) drawCarry(g, V, T, r.cin, seams, reduce ? undefined : time);
  txt(g, idx < n ? `settling: step ${idx} of ${n}` : `settled after ${n} steps`, 14, 20, C.dim, 14, 'left');
  const ok = o.every((x, t) => x === r.s[t]);
  if (labels) txt(g, labels(o, r, ok, idx === n), 14, H - 20, ok || idx < n ? C.ink : C.ash, 15, 'left');
}
const STEPS = [
 { title: 'Points in space, no wires', dur: 8,
   text: '<p>Each slice of the volume holds the same 16 points. Training chose where they sit; every slice copies that layout. Eight slices give room for 8 bits.</p><p>Close the cylinder and the top slice becomes the bottom slice\'s neighbour. That is the whole "loop".</p>',
   facts: [['16', 'points per slice, in the same places in every slice'], ['0', 'wires: nothing says which point talks to which']],
   draw(g, W, H, t) { const T = 8, k = reduce ? 1 : Math.min(1, Math.max(0, (t - 2.2) / 3)), e = k * k * (3 - 2 * k), V = makeView(W, H, T, { bend: Math.max(.001, e), padY: 40, straight: true }), show = reduce ? T : Math.min(T, t * 4);
     drawThreads(g, V, T, .45 * Math.min(1, show / T)); drawPoints(g, V, pointsOf(SEAMV, T), p => C.ink, 1, p => p.t < show ? 1 : 0);
     txt(g, e < .98 ? 'a straight cylinder of 8 slices' : 'closed into a loop: no ends', 14, 20, C.dim, 14, 'left'); } },
 { title: 'Each strength comes from a distance', dur: 10, aux: true,
   text: '<p>How strongly two points act on each other is read off one shared curve, from how far apart they are (and, in these volumes, whether the other point lies up or down the axis). Anything further than 1.6 is ignored.</p><p>So the whole volume has 8 numbers of "wiring". Moving points changes who talks to whom.</p><p class="note">Line: strength by distance alone. Dots: this point&rsquo;s actual neighbours, off the line by the up-or-down part.</p>',
   facts: [['1.6', 'reach, in slices'], ['4 + 4', 'numbers on the shared curve: by distance, and by up-or-down']],
   draw(g, W, H, t) { const T = 8, v = SEAMV, V = makeView(W, H, T, { padY: 40 }), P = pointsOf(v, T), picks = [2 * K + 3, 3 * K + 9, 5 * K + 12, 4 * K + 6], me = P[picks[Math.floor((reduce ? 0 : t) / 2.5) % picks.length]], ln = links(v, T, new Set(), 'half');
     drawThreads(g, V, T, .35); const my = []; for (let e = 0; e < ln.length; e += 3) if (ln[e] === me.i) my.push([ln[e + 1], ln[e + 2]]);
     const m = Math.max(...my.map(x => Math.abs(x[1]))), sm = V.at(me.u, me.a, me.b);
     for (const [j, w] of my) { const s = V.at(P[j].u, P[j].a, P[j].b); g.beginPath(); g.moveTo(sm[0], sm[1]); g.lineTo(s[0], s[1]); g.strokeStyle = w > 0 ? C.ember : C.ash; g.lineWidth = .5 + 3.5 * Math.abs(w) / m; g.globalAlpha = .25 + .75 * Math.abs(w) / m; g.stroke(); }
     g.globalAlpha = 1; drawPoints(g, V, P, p => p.i === me.i ? C.ink : C.line, 1, p => p.i === me.i || my.some(x => x[0] === p.i) ? 1 : .35);
     txt(g, `this point hears ${my.length} others`, 14, 20, C.dim, 14, 'left'); auxCurve(v, me, P, my); } },
 { title: 'Adding: one bit per slice', dur: 9,
   text: '<p>Slice t gets bit t of each number (lowest bit at the bottom slice). The volume settles for 3 steps per bit, then each slice reads out one bit of the sum.</p><p>A carry is not a wire either: it is activity that spreads from slice to slice, round the loop. The diamonds sit on the joins: filled where a carry crosses (as the arithmetic says), so you can check the answer.</p>',
   facts: [['24', 'settling steps for 8 bits, real trained weights running here'], ['203 + 109', 'needs a carry out of the top slice']],
   draw(g, W, H, t) { settleScene(g, W, H, t, PLAIN, new Set(), EX.a, EX.b, 's3', (o, r, ok, done) => done ? `${toNum(EX.a)} + ${toNum(EX.b)} → the volume answers ${toNum(o)}${ok ? ' (exact)' : ''}` : ''); } },
 { title: 'A plain loop: the carry comes back in at the bottom', dur: 9,
   text: '<p>The carry that leaves the top slice walks into the bottom slice, the same way as between any other two slices. That is "end-around carry": arithmetic that wraps at 2ⁿ − 1 (255 for 8 bits, so 312 wraps to 57).</p><p>Because every slice has the same surroundings, the rule learned on 8 bits runs unchanged on 128.</p>',
   facts: [['100%', 'exact at 8, 16, 32, 64 and 128 bits, 3 of 3 seeds (other clone)'], ['34–44%', 'same points with open ends: never learns the wrap, 6 runs'], ['0%', 'bent into a ring: breaks by 64 bits, 5 of 6'], ['1–7%', 'a plain loop asked to turn the carry over instead (2ⁿ + 1), 3 of 3']],
   draw(g, W, H, t) { const T = 8, cyc = reduce ? 0 : t % 9, open = cyc > 3.5 && cyc < 7 ? Math.min(1, (cyc - 3.5) / 1.2, (7 - cyc) / .8) : 0, V = makeView(W, H, T, { bend: 1 - .22 * open, gap: 1.2 * open, padY: 60 }), r = rule(EX.a, EX.b, new Set()), fr = fin(sim('s3', PLAIN, 8, new Set(), EX.a, EX.b));
     drawThreads(g, V, T); drawPoints(g, V, pointsOf(PLAIN, T), p => actCol(fr.h[p.i]), 1, () => 1 - .5 * open); drawCarry(g, V, T, r.cin, new Set(), open > .1 || reduce ? undefined : t);
     txt(g, open > .1 ? 'cut open: the carry has nowhere to go back to' : 'loop: carry out of the top enters the bottom', 14, 20, C.dim, 14, 'left'); } },
 { title: 'A gradual twist changes nothing', dur: 9,
   text: '<p>Turn every slice a little further than the last, half a turn in total. Each point turns with its neighbours, so what any point "sees" around it is nearly the same. The volume cannot tell it was twisted.</p><p>Only on short loops, where each slice turns a lot (45° per slice for a whole turn on 8 bits), does it break.</p>',
   facts: [['6 of 6', 'trained loops unchanged from 32 bits up, half and whole twists'], ['4 of 6', 'broken at 8 bits by a whole turn (4–60% left)']],
   draw(g, W, H, t) { const T = 16, amt = reduce ? 1 : .5 - .5 * Math.cos(t / 9 * TAU), rot = s => Math.PI * amt * s / T, V = makeView(W, H, T, { padY: 50 });
     drawThreads(g, V, T, .4); drawPoints(g, V, pointsOf(PLAIN, T, rot), p => p.k === 6 ? C.ember : p.k === 11 ? C.ash : C.line, .9);
     txt(g, `twist so far: ${Math.round(amt * 180)}° round the loop`, 14, 20, C.dim, 14, 'left'); txt(g, 'two points coloured so you can follow the twist', 14, H - 18, C.dim, 13, 'left'); } },
 { title: 'A seam: one join that is different', dur: 12,
   text: '<p>At one join, the next slice is seen turned by half a turn (or mirrored). Every other join is plain. Now one place in the loop differs from all the others, and points near it hear different neighbours.</p><p>On the right: the slice just below the seam (filled) and the slice above it as the points below see it (hollow).</p>',
   facts: [['1', 'special place in an otherwise uniform loop'], ['half turn', 'or mirror: both work the same']],
   draw(g, W, H, t) { const T = 8, wide = W > 560, V = makeView(wide ? W * .56 : W, wide ? H : H * .55, T, { cx: wide ? .5 : .5, cy: .5, padY: 40 });
     drawThreads(g, V, T, .45); drawSeam(g, V, 0, 'seam'); drawPoints(g, V, pointsOf(SEAMV, T), p => (p.t === 0 || p.t === T - 1) ? C.ink : C.line, 1);
     const cx = wide ? W * .78 : W * .5, cy = wide ? H * .5 : H * .77, R = Math.min(wide ? W * .19 : W * .3, wide ? H * .36 : H * .2), v = SEAMV, cyc = reduce ? 4 : t % 12;
     const turn = cyc < 1 ? 0 : cyc < 3 ? (cyc - 1) / 2 : cyc < 6 ? 1 : cyc < 7 ? 1 - (cyc - 6) : 0, mir = cyc < 7 ? 1 : cyc < 9 ? 1 - 2 * (cyc - 7) / 2 : cyc < 11.5 ? -1 : -1 + 2 * (cyc - 11.5) / .5;
     g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.strokeStyle = C.line; g.lineWidth = 1.5; g.stroke();
     const up = []; for (let k = 0; k < K; k++) { const th = v.th[k] + Math.PI * turn; up.push([cx + R * v.r[k] * Math.cos(th), cy - R * v.r[k] * Math.sin(th) * mir]); }
     const lo = []; for (let k = 0; k < K; k++) lo.push([cx + R * v.r[k] * Math.cos(v.th[k]), cy - R * v.r[k] * Math.sin(v.th[k])]);
     const me = lo[3], near = up.map((p, k) => [Math.hypot(p[0] - me[0], p[1] - me[1]), k]).sort((x, y) => x[0] - y[0]).slice(0, 3);
     for (const [, k] of near) { g.beginPath(); g.moveTo(me[0], me[1]); g.lineTo(up[k][0], up[k][1]); g.strokeStyle = C.ember; g.lineWidth = 2; g.stroke(); }
     lo.forEach((p, k) => { g.beginPath(); g.arc(p[0], p[1], 5, 0, TAU); g.fillStyle = k === 3 ? C.ember : C.ink; g.fill(); });
     up.forEach(p => { g.beginPath(); g.arc(p[0], p[1], 5.5, 0, TAU); g.strokeStyle = C.ink; g.lineWidth = 1.8; g.stroke(); });
     const lab = cyc < 1 || cyc >= 11.5 ? 'plain join' : cyc < 7 ? 'half-turn seam' : 'mirror seam';
     txt(g, lab, cx, cy + R + 18, C.ember, 15, 'center', true); txt(g, 'its 3 nearest across the join', cx, cy - R - 16, C.dim, 13); } },
 { title: 'The seam turns the carry over', dur: 9,
   text: '<p>Train a loop with a seam on a new task: the carry that crosses the seam must be turned over (1 becomes 0, 0 becomes 1). That is the arithmetic of 2ⁿ + 1.</p><p>A plain loop cannot learn this: no place in it knows it is "the place". With a seam it is learned exactly, and kept from 8 to 128 bits. The diamond at the seam shows the carry after it has been turned over.</p>',
   facts: [['100%', 'exact at 8, 16, 32, 64 and 128 bits, 6 of 6 (3 half-turn, 3 mirror)'], ['1–7%', 'the same task on a plain loop, 3 of 3'], ['23–40%', 'on the open cylinder, 3 of 3']],
   draw(g, W, H, t) { settleScene(g, W, H, t, SEAMV, new Set([0]), EX.a, EX.b, 's7', (o, r, ok, done) => done ? (ok ? 'answer matches "turn the carry over at the seam"' : 'answer differs from the rule') : ''); } },
 { title: 'A seam is a part you can place', dur: 20,
   text: '<p>Same trained weights, no retraining. Add a second seam half-way round, and the carry is turned over at both. Move the seam, and it is turned over where it now is. Take it out, and the volume goes back to the plain wrap.</p><p>The volume did not learn "the bottom of the number"; it learned "where the join is twisted".</p>',
   facts: [['99–100%', 'second seam added: carry turned over at both, 6 of 6'], ['99–100%', 'seam moved to the middle, 6 of 6'], ['100%', 'seam taken out: back to 2ⁿ − 1, 6 of 6'], ['87–100%', 'any of 0 to 16 seams, apart or touching, 6 volumes'], ['0–100%', 'the other kind of seam: depends on the volume']],
   draw(g, W, H, t) { const sets = [[0], [0, 4], [4], [], [1, 3, 6]], i = reduce ? 1 : Math.floor(t / 4) % sets.length, S = new Set(sets[i]);
     settleScene(g, W, H, reduce ? 99 : t % 4 * 1.4 + 1.2, SEAMV, S, EX.a, EX.b, 's8_' + i, (o, r, ok, done) => done ? `${S.size} seam${S.size === 1 ? '' : 's'} · ${ok ? 'matches the rule' : 'differs from the rule'}` : ''); } },
 { title: 'Memory does not need the loop, or seams', dur: 12,
   text: '<p>A different task on the same kind of volume: store a smooth pattern, wait, recall it. It is held almost perfectly, but the holding is local: each point keeps it with its near neighbours.</p><p>Cut the loop open and only the slices at the cut lose some. Seams, in any arrangement, change nothing. This drawing is schematic, coloured from the measured numbers.</p>',
   facts: [['.95', 'kept at 8× the longest trained wait on the loop, 3 of 3 (earlier flat lattice: about .6)'], ['.95, .94', 'trained as an open cylinder instead (third seed .67)'], ['.65–.83', 'loop cut open after training: the 2 slices at each end; inside .94–.96'], ['.93–.97', 'with seams at scale-tuned or random joins, 3 seeds each']],
   draw(g, W, H, t) { const T = 16, cyc = reduce ? 9 : t % 12, open = cyc > 6 && cyc < 11 ? Math.min(1, (cyc - 6) / 1, (11 - cyc) / .6) : 0, V = makeView(W, H, T, { bend: 1 - .12 * open, gap: 1.4 * open, padY: 50 });
     const wave = u => (Math.sin(TAU * 2 * u / T + .7) + .6 * Math.sin(TAU * 4 * u / T + 2.1) + .35 * Math.sin(TAU * 8 * u / T + .3)) / 1.6;
     const fade = s => { const d = Math.min(s.t + .5, T - s.t - .5); return open > 0 ? 1 - open * .3 * Math.max(0, (2.2 - d) / 2.2) : 1; };
     const wait = cyc < 1 ? 0 : Math.round(Math.min(320, 20 * 2 ** ((cyc - 1) * .8)));
     drawThreads(g, V, T, .45); drawPoints(g, V, pointsOf(PLAIN, T), p => actCol(wave(p.u) * fade(p) + (reduce ? 0 : .06 * Math.sin(37 * p.i + t * 3))), .9);
     txt(g, cyc < 1 ? 'storing the pattern' : open > .1 ? 'cut open: only the ends fade' : `waiting… ${wait} steps (trained waits: up to 40)`, 14, 20, C.dim, 14, 'left'); } }
];

/* side curve for step 2 */
const aux = document.getElementById('aux');
function auxCurve(v, me, P, my) {
  const W = aux.clientWidth, H = aux.clientHeight; if (!W) return;
  const xs = d => 34 + (W - 44) * d / REACH, vals = []; for (let d = .02; d <= REACH; d += .02) vals.push([d, strength(v, d, 0)]);
  const pts = my.map(([j, w]) => { const q = P[j], dx = q.a - me.a, dy = q.b - me.b, dz = q.u - me.u; return [Math.sqrt(dx * dx + dy * dy + dz * dz), w]; });
  const m = Math.max(...vals.map(x => Math.abs(x[1])), ...pts.map(x => Math.abs(x[1]))) * 1.1, ys = s => H / 2 - (H / 2 - 12) * s / m;
  aux.innerHTML = `<line x1="34" x2="${W - 10}" y1="${ys(0)}" y2="${ys(0)}" stroke="var(--line)"/>
   <path d="M${vals.map(([d, s]) => `${xs(d).toFixed(1)},${ys(s).toFixed(1)}`).join('L')}" fill="none" stroke="var(--ink)" stroke-width="2.5"/>
   ${pts.map(([d, s]) => `<circle cx="${xs(d).toFixed(1)}" cy="${ys(s).toFixed(1)}" r="3.5" fill="${s > 0 ? 'var(--ember)' : 'var(--ash)'}"/>`).join('')}
   <text x="34" y="${H - 4}" font-size="13" fill="var(--dim)">0</text><text x="${W - 10}" y="${H - 4}" font-size="13" fill="var(--dim)" text-anchor="end">1.6 apart</text>
   <text x="38" y="14" font-size="13" fill="var(--dim)">excites</text><text x="38" y="${H - 18}" font-size="13" fill="var(--dim)">quietens</text>`;
}

/* ---------- stage control ---------- */
const $ = id => document.getElementById(id), cvS = $('stage');
let cur = 0, t0 = performance.now(), auto = false, ctxS = setup(cvS);
function show(i) {
  cur = (i + STEPS.length) % STEPS.length; t0 = performance.now(); const s = STEPS[cur];
  $('stepno').textContent = `Step ${cur + 1} of ${STEPS.length}`; $('stitle').textContent = s.title; $('stext').innerHTML = s.text;
  $('sfacts').innerHTML = s.facts.map(([n, l]) => `<li><b>${n}</b><span>${l}</span></li>`).join('');
  aux.style.display = s.aux ? 'block' : 'none';
  [...$('dots').children].forEach((b, k) => { b.classList.toggle('cur', k === cur); b.setAttribute('aria-current', k === cur ? 'step' : 'false'); });
}
$('dots').innerHTML = STEPS.map((s, k) => `<button aria-label="Step ${k + 1}: ${s.title}">${k + 1}</button>`).join('');
[...$('dots').children].forEach((b, k) => b.onclick = () => { auto = false; $('playb').classList.remove('on'); show(k); });
$('prev').onclick = () => show(cur - 1); $('next').onclick = () => show(cur + 1);
$('playb').onclick = () => { auto = !auto; $('playb').classList.toggle('on', auto); $('playb').textContent = auto ? 'Pause' : 'Play all'; if (auto) show(cur); };
addEventListener('keydown', e => { if (e.target.closest('select')) return; if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); });
function frame(now) {
  const t = (now - t0) / 1000, s = STEPS[cur];
  if (auto && t > s.dur) show(cur + 1);
  const { g, W, H } = ctxS; g.clearRect(0, 0, W, H); g.drawImage(Pyro.board(W, H, 12), 0, 0, W, H);
  try { s.draw(g, W, H, Math.max(0, t)); } catch (e) { console.error(e); }
  drawPlay(); requestAnimationFrame(frame);
}

/* ---------- playground ---------- */
const cvP = $('playc'); let ctxP = setup(cvP);
const PV = VOLS.filter(v => v.task === 'inv').concat(VOLS.filter(v => v.task === 'wrap'));
$('pvol').innerHTML = PV.map((v, i) => `<option value="${i}">${v.task === 'inv' ? (v.seam === 'seam_half' ? 'Trained with a half-turn seam' : 'Trained with a mirror seam') : 'Plain loop, never saw a seam'}, seed ${v.seed}</option>`).join('');
const P = { v: PV[0], T: 8, seams: new Set([0]), a: EX.a.slice(), b: EX.b.slice(), frames: null, start: 0, joins: [] };
function prun() {
  if (P.material?.slots.length !== P.T || P.material.slots[0] !== P.v)
    P.material = {slots:Array(P.T).fill(P.v)};
  P.frames = run(P.v, P.T, P.seams, kindOf(P.v), P.a, P.b, true, P.material);
  P.done = false;
  P.start = performance.now();
  $('pbatch').textContent = '';
}
function drawPlay() {
  if (!P.frames) return; const { g, W, H } = ctxP; g.clearRect(0, 0, W, H); g.drawImage(Pyro.board(W, H, 12), 0, 0, W, H);
  const n = P.frames.length - 1, idx = reduce ? n : Math.max(0, Math.min(n, Math.floor((performance.now() - P.start) / 1000 * 9))), f = P.frames[idx], T = P.T, V = makeView(W, H, T, { padY: 70, ext: 2.3 });
  const r = rule(P.a, P.b, P.seams), o = f.o.map(x => x > 0 ? 1 : 0), sure = f.o.map(x => Math.min(1, Math.abs(x) / 2));
  drawThreads(g, V, T, .5); P.seams.forEach(j => drawSeam(g, V, j)); P.joins = [];
  for (let j = 0; j < T; j++) { const p = V.at(j, 1.6, -.15); P.joins.push([p[0], p[1], j]); }
  drawPoints(g, V, pointsOf(P.v, T), p => actCol(f.h[p.i]), T > 8 ? .8 : 1);
  drawBits(g, V, T, P.a, P.b, o, sure, o.map((x, t) => x === r.s[t]));
  drawCarry(g, V, T, idx === n ? r.cin : r.cin.map(() => 0), P.seams);
  txt(g, idx < n ? `settling: step ${idx} of ${n}` : 'click a diamond (a join) to add or remove a seam', 14, 20, C.dim, 14, 'left');
  if (idx === n && !P.done) { P.done = true; const ok = o.every((x, t) => x === r.s[t]);
    $('pout').innerHTML = `<div>a <code>${P.a.slice().reverse().join('')}</code> (${toNum(P.a)})</div><div>b <code>${P.b.slice().reverse().join('')}</code> (${toNum(P.b)})</div><div>volume <code>${o.slice().reverse().join('')}</code></div><div>rule&nbsp;&nbsp; <code>${r.s.slice().reverse().join('')}</code></div><div class="note">Highest bit on the left. ${P.seams.size} seam${P.seams.size === 1 ? '' : 's'}, at join${P.seams.size === 1 ? '' : 's'} ${[...P.seams].sort((x, y) => x - y).join(', ') || 'none'}.</div>`;
    $('pverdict').textContent = ok ? 'Matches the rule.' : 'Does not match the rule.'; $('pverdict').style.color = ok ? C.ok : C.ash; }
  if (idx < n) P.done = false;
}
cvP.addEventListener('click', e => { const r = cvP.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, bd = 26; for (const [jx, jy, j] of P.joins) { const d = Math.hypot(jx - x, jy - y); if (d < bd) { bd = d; best = j; } } if (best === null) return; P.seams.has(best) ? P.seams.delete(best) : P.seams.add(best); prun(); });
$('pvol').onchange = e => { P.v = PV[+e.target.value]; prun(); };
$('plen').onchange = e => { P.T = +e.target.value; P.a = randBits(P.T); P.b = randBits(P.T); P.seams = new Set([0]); prun(); };
$('pnew').onclick = () => { P.a = randBits(P.T); P.b = randBits(P.T); prun(); };
$('pclear').onclick = () => { P.seams = new Set(); prun(); };
$('preset').onclick = () => { P.seams = new Set([0]); prun(); };
$('ptest').onclick = () => { $('pbatch').textContent = 'Running 100 sums…'; setTimeout(() => { let ok = 0; for (let n = 0; n < 100; n++) { const a = randBits(P.T), b = randBits(P.T), o = run(P.v, P.T, P.seams, kindOf(P.v), a, b, false).map(x => x > 0 ? 1 : 0), r = rule(a, b, P.seams); if (o.every((x, t) => x === r.s[t])) ok++; } $('pbatch').textContent = `${ok} of 100 random sums exactly as the rule says, with this arrangement of seams.`; }, 30); };

const onResize = () => { ctxS = setup(cvS); ctxP = setup(cvP); readColours(); cache.clear(); };
const roS = new ResizeObserver(onResize); roS.observe(cvS); roS.observe(cvP);
new MutationObserver(() => { readColours(); cache.clear(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { readColours(); cache.clear(); });
readColours(); show(0); prun(); requestAnimationFrame(frame);
}

</script>
<script src="../style/pin.js" data-pin="#stageFig, #playFig"></script>
</body>
</html>
