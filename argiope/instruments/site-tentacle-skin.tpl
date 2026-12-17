<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A skin of touch cells laid along the tentacle at its own spacing, separate from the muscle segments, joined through the field port.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* Same look as docs/tm/: pale wood ground, sepia ink, ember for the touch. The picture shows the real fields of trained skin 1. */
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
.rules{font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;white-space:pre;overflow-x:auto}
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
    <div class="fig"><canvas id="cv" aria-label="The arm, its skin cells with their arrows, and the muscle segments with the value each one reads"></canvas></div>
    <div class="side">
<div data-material="Pressure strip">Try loading twice, waiting and reversing.</div><div data-receiver="Relative pressure along the arm at the selected contact point."></div>
      <div class="row"><label for="zt">@@AG:fields:label@@</label><input type="range" id="zt" min="0" max="36" value="@@AG:initial:zt@@"><span id="ztv"></span></div>
      <div class="row" id="sp"><span>Skin spacing</span><button data-s="0.0125">@@AG:fields:button@@</button><button data-s="0.025" class="on">@@AG:fields:button-2@@</button><button data-s="0.05">@@AG:fields:button-3@@</button></div>
      <div class="row" id="sg"><span>Muscle segments</span><button data-n="8">@@AG:fields:button-4@@</button><button data-n="12">@@AG:fields:button-5@@</button><button data-n="16">@@AG:fields:button-6@@</button><button data-n="24" class="on">@@AG:fields:button-7@@</button></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <div class="legend"><span><i class="sw" style="background:var(--ember)"></i>skin cell's arrow (up = touched side)</span><span><i class="sw" style="background:var(--ink)"></i>what each segment reads</span><span><i class="sw" style="border:1.5px dashed var(--dim)"></i>the designed field</span></div>
      <p class="note">@@AG:fields:p-2@@</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@</p>
  <div class="scroll"><table>
    <tr><th>Segments</th><th>Designed field (a perfect skin)</th><th>Skin, port at once</th><th>Old senders, at once</th><th>Skin, port 0.4 s late</th><th>Old senders, late</th></tr>
    <tr><td>8</td><td class="n">61 / 49 / 55%</td><td class="n">58 / 45 / 55%</td><td class="n">–</td><td class="n">–</td><td class="n">–</td></tr>
    <tr><td>12</td><td class="n">89 / 85 / 84%</td><td class="n">77 / 76 / 75%</td><td class="n">–</td><td class="n">–</td><td class="n">–</td></tr>
    <tr><td>16</td><td class="n">93 / 90 / 91%</td><td class="n"><b>86 / 86 / 85%</b></td><td class="n">84 / 82 / 81%</td><td class="n">90 / 87 / 89%</td><td class="n">93 / 89 / 91%</td></tr>
    <tr><td>24</td><td class="n">81 / 75 / 63%</td><td class="n"><b>82 / 74 / 63%</b></td><td class="n">46 / 61 / 35%</td><td class="n"><b>96 / 93 / 90%</b></td><td class="n">82 / 88 / 75%</td></tr>
  </table></div>
  <ul>
    <li><b>One skin serves every arm size.</b> On 24 segments, where no touch part was ever trained, the skin gives the bend cells exactly what a perfect skin would. The old senders lost 20 to 40 points there. With the port 0.4 s late, the 24-segment arm holds 90–96%, its best score so far.</li>
    <li><b>On 16 segments it helps only a little</b> (+2 to +4 points). The old touch part was trained on that arm, so there was less to win.</li>
    <li><b>The bend cell is now the limit.</b> On 24 segments the skin already matches the designed field. Each segment still reads one value at its centre, so the finer touch does not yet reach the muscles as finer touch.</li>
    <li><b>12 segments is the odd one</b>: 8–12 points below the designed field. Not explained yet.</li>
  </ul>
  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-4@@</p>
  <div class="scroll"><table>
    <tr><th>Segments</th><th>1.25 cm (128 cells)</th><th>2.5 cm (trained)</th><th>5 cm (32 cells)</th></tr>
    <tr><td>16</td><td class="n">84 / 39 / 64%</td><td class="n">87 / 86 / 84%</td><td class="n">75 / 45 / 79%</td></tr>
    <tr><td>24</td><td class="n">61 / 27 / 52%</td><td class="n">74 / 72 / 72%</td><td class="n">49 / 25 / 63%</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-5@@</p>
  <p>@@AG:fields:p-6@@</p>
  <h2>@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-7@@ <b>drum skin</b> leaves the spreading to the shape. Its trained part is a 178-number cell that sees only its own pressure points and says "pressed, and on which side". The spreading is the heat kernel of the skin chain itself, taken from the eigen decomposition of its links measured in metres. That makes a 10 cm spot whether the skin has 20 cells or 128. It was trained at 2.5 cm only, in 13 seconds.</p>
  <div class="scroll"><table>
    <tr><th>Segments</th><th>1.25 cm (128 cells)</th><th>2.5 cm (trained)</th><th>5 cm (32 cells)</th><th>8 cm (20 cells)</th></tr>
    <tr><td>16</td><td class="n">87 / 82 / 84%</td><td class="n">87 / 83 / 84%</td><td class="n">86 / 82 / 84%</td><td class="n">84 / 79 / 82%</td></tr>
    <tr><td>24</td><td class="n">79 / 71 / 61%</td><td class="n">78 / 73 / 61%</td><td class="n">78 / 73 / 60%</td><td class="n">77 / 74 / 62%</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-8@@</p>
  <p>@@AG:fields:p-9@@</p>
  <h2>@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-10@@ <i>averaged</i> over its neighbours, schooled at a new density every batch (½× to 3×). Nothing told it how to normalise the spot. With the plain-arrow bend cells, held at once (3 skin seeds, mean of 3 bend cells, 300 touches):</p>
  <div class="scroll"><table>
    <tr><th>Segments</th><th>Spacing</th><th>Hand kernel</th><th>Learned, averaged (seeds 1 / 2 / 3)</th><th>Learned, summed</th></tr>
    <tr><td>16</td><td>1.25 cm</td><td class="n">84%</td><td class="n">83 / 84 / 65%</td><td class="n">29 / 74 / 76%</td></tr>
    <tr><td>16</td><td>5 cm</td><td class="n">84%</td><td class="n">77 / 83 / 44%</td><td class="n">20 / 5 / 0%</td></tr>
    <tr><td>16</td><td>8 cm (never trained)</td><td class="n">82%</td><td class="n">0 / 1 / 4%</td><td class="n">–</td></tr>
    <tr><td>24</td><td>5 cm</td><td class="n">70%</td><td class="n">74 / 70 / 22%</td><td class="n">24 / 7 / 0%</td></tr>
  </table></div>
  <p>@@AG:fields:p-11@@</p>
  <h2>@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-12@@ <i>where along it</i> the prey is, its arrow was turned by up to 60° by how far the touch sits above or below its centre. This is the twist join of the multiplier work: multiply by a turn. The drum skin makes that turned arrow well, at any spacing. But new bend cells that read it, copied and fine-tuned the same way, hold less than the current ones: 74–81% against 90–93% on 16 segments, and 2–61% against 63–81% on 24. The cells do use the angle (take it away and two of three collapse). The loss came in the fine-tune, which gained 0–3 points here, against 12–18 points for the current cells. 3 seeds, 300 touches per setting. The plain arrow stays.</p>
  <h2>@@AG:fields:h2-6@@</h2>
  <ul>
    <li><b>Skin cells</b> every 2.5 cm (64 over the 1.6 m arm: 4 per segment of the 16-segment arm, 6 per segment of the 24-segment arm). Each reads 4 pressure points per side over its own patch of the elastic skin, through the same double press as the touch school.</li>
    <li><b>One shared rule</b> (a small recurrent cell, 10,096 numbers) in every skin cell, with messages from its two neighbours each tick and its own spacing as an input.</li>
    <li><b>Its port:</b> each cell drives a ring of 16 points. The ring's arrow, read from where the activity sits, with nothing trained in between, is taught to point to the touched side with a length that falls off over 10 cm from the touch.</li>
    <li><b>Skin to muscles (hand-written, by place):</b> each segment reads the skin's arrow at its centre, interpolated between the two nearest skin cells. The skin knows nothing of the segments, and the segments know nothing of the skin cells.</li>
  </ul>
  <p class="note">@@AG:fields:p-13@@ <code>walk/tentskin.py</code>. Drum skin: <code>walk/tentskin_drum.py</code>. Notebook: <a href="https://github.com/trbremm/creepy-crawlers/tree/main/log/2026-12-08">2026-12-08, 13:56 to 17:41</a>.</p>
</div></section>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script>
const cv=document.getElementById('cv'),ctx=cv.getContext('2d'),PK=Pyro.kit(ctx);   // drawn in the owner's pyrography style (docs/style/pyro.js)
let D=null,S='0.025',N=24;
const probe=document.createElement('i');probe.hidden=true;document.body.appendChild(probe);const css=v=>{probe.style.color='var('+v+')';return getComputedStyle(probe).color;};
fetch('skin.json').then(r=>r.json()).then(j=>{D=j;draw();});
function interp(x,xs,ys){if(x<=xs[0])return ys[0];for(let i=1;i<xs.length;i++)if(x<=xs[i]){const t=(x-xs[i-1])/(xs[i]-xs[i-1]);return ys[i-1]+t*(ys[i]-ys[i-1]);}return ys[ys.length-1];}
function draw(){
  if(!D)return;const r=cv.getBoundingClientRect(),dp=devicePixelRatio||1;cv.width=r.width*dp;cv.height=r.height*dp;ctx.setTransform(dp,0,0,dp,0,0);
  const w=r.width,h=r.height,L=D.L,m=28,X=z=>m+(w-2*m)*z/L,ink=css('--ink'),dim=css('--dim'),em=css('--ember'),line=css('--line');
  ctx.clearRect(0,0,w,h);PK.ground(w,h,7);const i=+document.getElementById('zt').value,zt=D.zt[i],sp=D.spacings[S],fx=sp.fx[i].map(v=>v/100),pr=sp.press[i];
  HyperReceiver.sample(()=>HyperReceiver.normalize(pr),()=>sp.zc.map(z=>({x:0,y:0,z})));
  document.getElementById('ztv').textContent=(zt*100).toFixed(0)+' cm from the top';
  const yA=h*0.42,R0=0.05,R1=0.018,sc=(h*0.09)/R0,rad=z=>(R0+(R1-R0)*z/L)*sc;
  // arm
  {const n=12,P=[],RR=[];for(let j=0;j<=n;j++){const z=L*j/n;P.push([X(z),yA]);RR.push(rad(z));}PK.tube(P,RR,{seed:21,cap:false});}   // the arm: an outlined tube, knots at the joints, stippled below
  PK.hatch(X(0)-m,yA-rad(0)-14,m-2,2*rad(0)+28,{gap:4,a:0.5});PK.seg(X(0)-2,yA-rad(0)-14,X(0)-2,yA+rad(0)+14,{w:2,seed:3,ends:false});   // the ceiling
  PK.label('top (ceiling)',X(0),h-8,{a:0.7});PK.label('tip, 1.6 m',X(L),h-8,{a:0.7,align:'right'});
  // object
  const ro=0.08*sc*0.9;PK.ball(X(zt),yA-rad(zt)-ro+0.015*sc,ro,{seed:9,wash:Pyro.tint('ember',0.3)});
  // skin arrows
  const top=yA-rad(0)-4,amp=h*0.26;
  sp.zc.forEach((z,k)=>{const x=X(z),y0=yA-rad(z),p=pr[k];if(p>0){PK.smudge(x,y0,5,5,{tint:'ember',a:0.5*Math.min(1,p/60)});PK.knot(x,y0,1.8,Math.min(1,p/60));}
    const v=fx[k];if(Math.abs(v*amp)>1)PK.line([[x,y0-2],[x,y0-2-v*amp]],{w:Math.max(1,Math.min(3,(w-2*m)/sp.zc.length*0.5)),col:Pyro.tint('ember',0.85),seed:k,ends:false});});
  // segments
  const yS=h*0.62,bh=h*0.25,sl=L/N;let err=0,phantom=0,pk=0,pkv=-9;
  {const Q=[];for(let x=0;x<=100;x++){const z=L*x/100,g=Math.exp(-0.5*((z-zt)/D.W)**2);Q.push([X(z),yS+bh-g*bh*0.9]);}ctx.setLineDash([4,4]);PK.line(Q,{w:1.3,a:0.5,seed:5,ends:false});ctx.setLineDash([]);}
  for(let k=0;k<N;k++){const zc=(k+0.5)*sl,v=interp(zc,sp.zc,fx),g=Math.exp(-0.5*((zc-zt)/D.W)**2);if(v>pkv){pkv=v;pk=zc;}if(g<0.05)phantom=Math.max(phantom,Math.abs(v));
    const x0=X(k*sl)+1,ww=X(sl)-X(0)-2;PK.line([[x0,yS],[x0+ww,yS],[x0+ww,yS+bh],[x0,yS+bh]],{close:true,w:0.9,a:0.3,seed:k+30});const hh=Math.max(-bh*0.2,Math.min(bh,v*bh*0.9)),bw=Math.max(4,(X(sl)-X(0))*0.36),bx0=X(zc)-bw/2;if(Math.abs(hh)>0.5){ctx.fillStyle=Pyro.ink(0.78);ctx.fillRect(bx0,Math.min(yS+bh,yS+bh-hh),bw,Math.abs(hh));PK.line([[bx0,yS+bh],[bx0,yS+bh-hh],[bx0+bw,yS+bh-hh],[bx0+bw,yS+bh]],{w:1,a:0.95,seed:k+60,ends:false});}}
  PK.label(sp.zc.length+' skin cells',X(0),top-amp*0.85,{a:0.7});PK.label(N+' muscle segments: each reads the skin at its centre',X(0),yS-6,{a:0.7});
  document.getElementById('r1').textContent='Strongest segment: '+Math.round(Math.abs(pk-zt)*100)+' cm from the touch';
  document.getElementById('r2').textContent='Largest false arrow on segments far from the touch: '+phantom.toFixed(2)+' (the peak is about 0.9).';
}
document.getElementById('zt').oninput=draw;
document.querySelectorAll('#sp button').forEach(b=>b.onclick=()=>{S=b.dataset.s;document.querySelectorAll('#sp button').forEach(c=>c.classList.toggle('on',c===b));draw();});
document.querySelectorAll('#sg button').forEach(b=>b.onclick=()=>{N=+b.dataset.n;document.querySelectorAll('#sg button').forEach(c=>c.classList.toggle('on',c===b));draw();});
addEventListener('resize',draw);
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
