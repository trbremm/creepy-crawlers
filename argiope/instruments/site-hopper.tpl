<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A six-legged grasshopper that walks on library parts and jumps between islands of a pond. It judges the distance by swaying its head and reading the parallax, through shelf parts and one new trained part, the range cell.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:18px}
p{margin:.5em 0;max-width:72ch}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;aspect-ratio:1/1;max-height:80vh;background:#ead6ab;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:100%}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:28px;line-height:1.1}
.note{font-size:14px;color:var(--dim)}
#meter{width:100%;height:auto;display:block;background:#ead6ab;border:1px solid var(--line);border-radius:10px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:var(--panel);max-width:72ch}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@ <b>sways its head from side to side</b> and reads how much the leaf seems to move. That is how real locusts judge a jump. Then it loads its hind-leg catapult until the stored energy matches the distance, and lets go. Too short or too long, and it lands in the water.</p>
  <div class="stage">
    <div class="fig" id="stageBox"><canvas id="cv" aria-label="Top-down pond: islands, the leaf, and the grasshopper walking, peering and jumping"></canvas></div>
    <div class="side">
<div data-material="Spring and sway">Try loading twice, waiting and reversing.</div><div data-receiver="Spring charge divided by ten and head sway over the last eight seconds. Scrub past the first jump."></div>
      <div class="row"><span>Range from</span><button data-a="parts" class="on">@@AG:fields:button@@</button><button data-a="ring">@@AG:fields:button-2@@</button><button data-a="hand">@@AG:fields:button-3@@</button><button data-a="nopeer">@@AG:fields:button-4@@</button></div>
      <div class="row"><span>Pond</span><button data-w="0" class="on">@@AG:fields:button-5@@</button><button data-w="1">@@AG:fields:button-6@@</button><button data-w="2">@@AG:fields:button-7@@</button></div>
      <div class="row"><span>Speed</span><button data-v="1" class="on">@@AG:fields:button-8@@</button><button data-v="0.3">@@AG:fields:button-9@@</button><button data-v="3">@@AG:fields:button-10@@</button><button id="pause">@@AG:fields:button-11@@</button></div>
      <input type="range" id="scrub" min="0" max="1000" value="@@AG:initial:scrub@@" aria-label="Time">
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <canvas id="meter" width="520" height="260" aria-label="Peering and charging: the parallax the head sees, the range part's estimate and the spring's charge"></canvas>
      <p class="note">@@AG:fields:p-2@@<code>hopper/hopper.py record</code>), the same pond for each choice, so you can compare them. <b>Parts + ring sway</b> uses the ring sway and its own range cell (seed 1). Left: the pond seen from above; while it peers, two thin lines run from its swaying head to the leaf. Right: the parallax it reads, the range part's estimate against the true distance, and the catapult's charge.</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@</p>
  <ul>
    <li><b>Eye</b>: the shelf's mirror-paired bearing eye (24 columns). Its arrow's sideways part says where the leaf is.</li>
    <li><b>Memory</b>: a <b>relay chain</b> from the shelf, 11 slices long, used as a <b>delay line</b>. What the eye said enters at its head and comes out half a sway later. A travelling signal is the memory.</li>
    <li><b>Parallax</b>: the shelf's <b>arrow adder</b> with a half-turn seam: now minus half a sway ago.</li>
    <li><b>Rectifier</b>: a second half-turn seam, switched by the sway motor itself, turns the parallax over while the head moves one way. Now it is always positive. An operation, not a part.</li>
    <li><b>Range</b>: the one <b>new part</b>, a three-slice cell schooled to turn the parallax into a distance (2–10 m).</li>
    <li><b>Catapult</b>: one more arrow adder compares the range with what the spring holds; the extensor loads while the difference is positive, and the trigger fires when it reaches zero. At a 45° take-off, range is proportional to stored energy, so the comparison is linear.</li>
  </ul>
  <h2 id="results">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-4@@</p>
  <div class="scroll"><table>
  <tr><th>How it judges range</th><th>Density</th><th class="n">Leaves / 90 s</th><th class="n">Jumps that splash</th><th class="n">Range error, median (90%)</th></tr>
  <tr><td>True distance (hand, the bar)</td><td>–</td><td class="n">10.0</td><td class="n">7%</td><td class="n">0</td></tr>
  <tr><td><b>Peering, trained parts</b> (range seeds 1 / 3 / 4)</td><td>1×</td><td class="n"><b>9.6 / 10.5 / 10.1</b></td><td class="n">18 / 19 / 6%</td><td class="n">0.21 / 0.38 / 0.71 m (0.7–1.1)</td></tr>
  <tr><td>Peering, trained parts</td><td>2×</td><td class="n">6.4 / 5.4 / 3.5</td><td class="n">37 / 61 / 65%</td><td class="n">0.9–1.5 m</td></tr>
  <tr><td>Peering, trained parts</td><td>3×</td><td class="n">6.6 / 8.5 / 4.6</td><td class="n">33 / 25 / 57%</td><td class="n">0.8–0.9 m</td></tr>
  <tr><td>Peering, trained parts</td><td>½×</td><td class="n">2.2 / 1.2 / 1.5</td><td class="n">69–79%</td><td class="n">1.7–2.5 m</td></tr>
  <tr><td>No peering (always 6 m)</td><td>–</td><td class="n">7.0</td><td class="n">72%</td><td class="n">–</td></tr>
  <tr><td>Walker (never jumps)</td><td>–</td><td class="n">0</td><td class="n">–</td><td class="n">–</td></tr>
  </table></div>
  <p class="honest"><b>Honest reading.</b> At the density it mostly learned at, the peering grasshopper is as good as one told the true distance, in all three range seeds. Away from it, it is not: at 2× and 3× the whole chain reads distances 1 m off and a third to two thirds of jumps land in the water, though even then it rarely does worse than guessing. At ½× it fails, like every eye part. Blind 6 m jumps eat 7 leaves only because they skip the 3.6 s of peering and try again quickly; 72% of them splash. The range school itself: seed 1 within 0.32–0.45 m median at 1×–2× upstream (90% within 0.8–1.2 m), seed 3 at 1× only, eye seed 2 gave one stuck seed and one weak one; none meets the bar at 3× upstream. Each part was tested on fresh scenes; the pond numbers rest on 10 worlds per row.</p>
  <p>@@AG:fields:p-5@@</p>
  <h2 id="ring">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-6@@ <b>mean of its slices is a triangle</b>: that is the head's sway. The seam is switched by the sign of the ring's fourth slice, which turns over just before the head passes the middle, as the old seam did. One rhythm moves the head and tells the eye how to read what it sees: a copy of the motor command gates perception, and both are the same structure, not two clocks that must agree. Choose <b>parts + ring sway</b> above to watch it.</p>
  <p>@@AG:fields:p-7@@</p>
  <div class="scroll"><table>
  <tr><th>Sway</th><th>Density</th><th class="n">Leaves / 90 s (range seed 1 / 3)</th><th class="n">Splashes per jump</th><th class="n">Range error, median</th></tr>
  <tr><td>Hand sine, sine-taught range</td><td>1×</td><td class="n">8.9 / 8.9</td><td class="n">24 / 36%</td><td class="n">0.25 / 0.40 m</td></tr>
  <tr><td><b>Ring, ring-taught range</b></td><td>1×</td><td class="n"><b>8.8 / 9.7</b></td><td class="n">22 / 10%</td><td class="n">0.21 / 0.41 m</td></tr>
  <tr><td>Hand sine</td><td>2×</td><td class="n">5.9 / 6.3</td><td class="n">55 / 55%</td><td class="n">0.92 / 0.97 m</td></tr>
  <tr><td><b>Ring</b></td><td>2×</td><td class="n"><b>7.0 / 7.6</b></td><td class="n">44 / 35%</td><td class="n">0.71 / 0.75 m</td></tr>
  <tr><td>Hand sine</td><td>3×</td><td class="n">7.7 / 8.1</td><td class="n">34 / 33%</td><td class="n">0.70 / 0.83 m</td></tr>
  <tr><td><b>Ring</b></td><td>3×</td><td class="n"><b>7.8 / 7.4</b></td><td class="n">31 / 36%</td><td class="n">0.63 / 1.09 m</td></tr>
  <tr><td>Hand sine / ring</td><td>½×</td><td class="n">1.7 / 1.7 vs 2.2 / 3.0</td><td class="n">~80% vs 74–79%</td><td class="n">2.0–2.2 vs 1.6–1.7 m</td></tr>
  </table></div>
  <p class="honest"><b>Honest reading.</b> The ring ties the hand sine at 1×, does better at 2× and ½×, and is a little worse for range seed 3 at 3× (−0.6 leaves). Cutting it shows it carries the work: with no sway the grasshopper eats 2–4 leaves instead of 9–10. With the seam held still, range seed 1 collapses (2.4 leaves), but range seed 3 barely notices (9.6). That seed's range cell learned to read the unrectified parallax, so for it the seam is not doing the job we thought. Two constants were picked by a scan at 1×: which slice switches the seam (4, as reasoned) and the sway's gain. The sway is scaled by the ring's own mean amplitude, because the relay swings 4–7% less at 3×. It is a lead until someone else verifies it; the default stays the sine.</p>
  <h2>@@AG:fields:h2-4@@</h2>
  <p><b>How long to peer (14 Dec, same lead):</b> the kick that starts the ring also runs down a line of 54 relay slices, and peering ends when it arrives. That is exactly the hand counter's 60 ticks at 1&times; (the same jumps on all 64 ponds) and a tie at 2&times; and 3&times;. A 57-slice line peered 3 ticks longer and lost up to a leaf: not for the time, but because the range was then read at another point of the sway. Each range cell is a little off at some phases of the swing, so <i>when</i> it reads matters more than how long it looks.</p>
  <p><b>When the leaf is centred (14 Dec, same lead):</b> two copies of the compare part test &ldquo;angle within 0.06&rdquo; and a short relay line tests &ldquo;held for 10 steps&rdquo;. It centres the leaf as well as the hand rule at 1&times;&ndash;3&times;, and range seed 3 eats the same. Range seed 1 loses 1.6 leaves per pond at 1&times;, and so does the hand rule when it just holds the face longer: that eye reader learned what the scene looks like right after the hand&rsquo;s face turn. The third time in this line a reader carried its producer&rsquo;s habits (the sine&rsquo;s shape, the read phase, now the settle). At ½&times; the window fails.</p>
  <p>@@AG:fields:p-8@@</p>
</div></section>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="worlds.js"></script>
<script>
(function(){
'use strict';
const cv=document.getElementById('cv'), ctx=cv.getContext('2d'), mt=document.getElementById('meter'), mx=mt.getContext('2d');
let arm='parts', wi=0, speed=1, paused=false, fi=0, acc=0, last=performance.now();
const run=()=>HOP.worlds.find(w=>w.arm===arm&&w.world===wi);
function sel(attr,fn){document.querySelectorAll('['+attr+']').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('['+attr+']').forEach(x=>x.classList.remove('on'));b.classList.add('on');fn(b.getAttribute(attr));}));}
sel('data-a',v=>{arm=v;}); sel('data-w',v=>{wi=+v;fi=0;}); sel('data-v',v=>{speed=+v;});
document.getElementById('pause').onclick=e=>{paused=!paused;e.target.classList.toggle('on',paused);e.target.textContent=paused?'play':'pause';};
const scrub=document.getElementById('scrub'); scrub.oninput=()=>{const R=run();fi=Math.floor(scrub.value/1000*(R.frames.length-1));};
function size(){const r=cv.getBoundingClientRect(),d=devicePixelRatio||1;cv.width=Math.round(r.width*d);cv.height=Math.round(r.height*d);}
new ResizeObserver(size).observe(cv); size();
function view(R){const c=R.islands;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const p of c){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1]);}
  const pad=HOP.isl_r+2.5,W=cv.width,H=cv.height,s=Math.min(W/(x1-x0+2*pad),H/(y1-y0+2*pad));const cx=(x0+x1)/2,cy=(y0+y1)/2;return p=>[W/2+(p[0]-cx)*s,H/2-(p[1]-cy)*s,s];}
const trail=[];
// Drawn in the owner's pyrography style (docs/style/pyro.js): the pond as a sea wash on the wood with burnt ripples, islands as
// stippled moss discs, the grasshopper as burnt tubes with knotted joints, the jump as a fading trail over a smudged shadow.
const PY=Pyro.kit(ctx), PM=Pyro.kit(mx), INK=Pyro.ink;
function draw(){
  const R=run(),F=R.frames,f=F[Math.min(fi,F.length-1)],T=view(R),W=cv.width,H=cv.height,d=devicePixelRatio||1;
  PY.ground(W,H,3);
  PY.wash(g=>g.rect(0,0,W,H),'sea',.22);
  for(let i=0;i<16;i++){const y=(i+.5)*H/16,pts=[];for(let x=-10;x<=W+10;x+=24)pts.push([x,y+3*d*Math.sin(x/(45*d)+i*1.7)]);PY.line(pts,{w:.7*d,a:.18,seed:40+i,ends:false});}
  R.islands.forEach((c,i)=>{const [px,py,s]=T(c),r=HOP.isl_r*s;PY.wash(g=>g.arc(px,py,r,0,7),'moss',.32);PY.stipple(px,py,r*.97,{seed:60+i,n:Math.round(r*1.3),a:.45});PY.circle(px,py,r,{seed:70+i,w:1.6*d,a:.85});
    for(let k=0;k<7;k++){const an=k*2.4+i,rr=(k%3+1)/4.2*r,x0=px+rr*Math.cos(an),y0=py+rr*Math.sin(an);PY.line([[x0,y0],[x0+2*d,y0-6*d],[x0+3*d,y0-9*d]],{w:.8*d,a:.55,seed:80+k+i*7,ends:false});}});
  const [x,y,th,z,sway,stored,dest,lx,ly,mode,spl,eaten]=f,A=f[12],Hh=f[13];
  // the leaf, with its eating circle as a thread
  {const [px,py,s]=T([lx,ly]);ctx.save();ctx.translate(px,py);ctx.rotate(.6);PY.ball(0,0,.5*s,{ry:.24*s,seed:91,wash:Pyro.tint('moss',.5),n:16});PY.seg(-.55*s,0,.5*s,0,{w:1*d,a:.7,seed:92});ctx.restore();
   const n=28,pts=[];for(let k=0;k<=n;k++){const an=k/n*6.283;pts.push([px+HOP.eat*s*Math.cos(an),py+HOP.eat*s*Math.sin(an)]);}PY.line(pts,{w:.7*d,a:.35,seed:93,ends:false});}
  const c=Math.cos(th),sn=Math.sin(th),seg=HOP.seg,head=[x+seg/2*c,y+seg/2*sn];
  // jump trail
  if(mode==='a')trail.push([x,y,z]); else if(mode==='w'&&trail.length&&fi%50===0)trail.length=0;
  if(trail.length>1)PY.trail(trail.map(p=>{const [px,py,s]=T(p);return [px,py-p[2]*s*.6];}),{w:2*d,a:.5});
  // peering: threads from the swaying head to the leaf
  const ey=[head[0]-sway*sn,head[1]+sway*c];
  if(mode==='p'){const [ax,ay]=T(ey),[bx,by]=T([lx,ly]);PY.thread([ax,ay],[bx,by],{a:.6,sag:0,w:1*d,seed:5});PY.knot(ax,ay,2*d);}
  // shadow, then the body lifted by its height
  const [sx,sy,s]=T([x,y]);const lift=z*s*.6,sc=1+z*.06;
  PY.smudge(sx-seg*s*c*.9,sy+seg*s*sn*.9,1.7*s,.75*s,{a:.3,rot:-th});
  ctx.save();ctx.translate(sx,sy-lift);ctx.rotate(-th);ctx.scale(sc,sc);
  const L=HOP.leg*s*.8,w=HOP.width*s,lr=Math.max(1.2*d,.07*s);
  for(let i=0;i<6;i++){const sg=i>>1,side=i%2?-1:1,cx=-sg*seg*s,a=A[i],h=Hh[i];
    if(sg<2){const fx=cx+L*Math.sin(a),fy=-side*(w/2+L*Math.cos(a)),kx=(cx+fx)/2+3*d,ky=(-side*w/2+fy)/2-side*4*d;PY.leg([[cx,-side*w/2],[kx,ky],[fx,fy]],lr*(h>.5?.8:1),{seed:100+i,a:h>.5?.55:.95});}
    else{const load=mode==='c'?Math.min(stored/Math.max(dest,1),1):0,fold=mode==='a'?-.25:.35+.5*load,hip=[cx,-side*w/2],knee=[cx-1.25*L*Math.cos(fold)+.6*L,-side*(w/2+.95*L*Math.sin(.9))],foot=[knee[0]-1.2*L*Math.cos(fold*2),knee[1]+side*.45*L*(1-fold)];
      PY.leg([hip,knee],lr*2.1,{seed:110+i,wash:load>0?Pyro.tint('ember',.25+.5*load):null});PY.leg([knee,foot],lr*1.1,{seed:120+i});}}
  PY.tube([[-2.9*seg*s,0],[-2.0*seg*s,0],[-1.2*seg*s,0]],[w*.25,w*.45,w*.42],{seed:130,wash:Pyro.tint('moss',.35)});
  PY.tube([[-1.3*seg*s,0],[-.5*seg*s,0]],[w*.48,w*.45],{seed:131,wash:Pyro.tint('moss',.3)});
  const hy=mode==='p'?-sway*s/sc:0; PY.ball(.1*seg*s,hy,.42*seg*s,{ry:w*.42,seed:132,wash:Pyro.tint('moss',.4),n:14});
  PY.knot(.25*seg*s,hy-w*.26,w*.11);PY.knot(.25*seg*s,hy+w*.26,w*.11);
  PY.line([[.45*seg*s,hy-w*.2],[1.1*seg*s,hy-w*.8],[1.6*seg*s,hy-w*1.15]],{w:1*d,a:.8,seed:133});PY.line([[.45*seg*s,hy+w*.2],[1.1*seg*s,hy+w*.8],[1.6*seg*s,hy+w*1.15]],{w:1*d,a:.8,seed:134});
  ctx.restore();
  if(spl){const [px,py]=T(head);for(let k=1;k<4;k++)PY.circle(px,py,(k*8+(fi%20))*d,{w:1.2*d,a:.6,seed:140+k});PY.smudge(px,py,18*d,18*d,{tint:'sea',a:.4});}
  // readouts
  const names={w:'walking',s:'waiting at the shore',f:'turning to face the leaf',p:'peering',c:'loading the catapult',a:'in the air'};
  const dtrue=Math.hypot(lx-head[0],ly-head[1]);
  document.getElementById("r1").textContent=`${eaten} ${eaten===1?"leaf":"leaves"} · ${(fi*HOP.dt).toFixed(1)} s`;
  document.getElementById('r2').textContent=(spl?'splash! swimming back · ':'')+(names[mode]||mode)+(mode==='c'||mode==='a'?` · aimed ${dest.toFixed(1)} m`:'')+(mode==='p'||mode==='f'?` · leaf ${dtrue.toFixed(1)} m away`:'')+` · this run: ${R.jumps} jumps, ${R.splashes} splashes in ${Math.round(R.frames.length*HOP.dt)} s`;
  meter(R,F);
  scrub.value=Math.round(fi/(F.length-1)*1000);
}
function meter(R,F){
  const W=mt.width,H=mt.height;PM.ground(W,H,8);
  const n=Math.round(8/HOP.dt),a=Math.max(0,fi-n),ys=v=>H*.6-v*H*.048;
  HyperReceiver.sample(()=>[HyperReceiver.peak(F.slice(a,fi+1).map(f=>f[5]/10)),HyperReceiver.peak(F.slice(a,fi+1).map(f=>f[4]))]);
  PM.label('the last 8 s: range part, true distance (thread), spring charge, head sway',10,18,{size:13});
  for(let m=0;m<=10;m+=2){PM.thread([30,ys(m)],[W-6,ys(m)],{a:.18,sag:0,seed:m});PM.label(String(m),10,ys(m)+4,{size:12,a:.6});}
  const X=i=>30+(i-a)/n*(W-36);
  const line=(fn,o)=>{let pts=[];const flush=()=>{if(pts.length>1)(o.thread?PM.line(pts,{w:1,a:.45,seed:o.seed,ends:false}):(PM.line(pts,{w:o.w||2,a:.9,seed:o.seed,ends:false}),o.tint&&PM.line(pts,{w:(o.w||2)+3,a:.0,seed:o.seed})));pts=[];};
    for(let i=a;i<=fi;i++){const v=fn(F[i]);if(v==null){flush();continue;}pts.push([X(i),ys(v)]);}flush();};
  mx.save();
  line(f=>(f[9]==='p'||f[9]==='c'||f[9]==='f')?Math.hypot(f[7]-f[0]-HOP.seg/2*Math.cos(f[2]),f[8]-f[1]-HOP.seg/2*Math.sin(f[2])):null,{thread:1,seed:3});
  mx.globalAlpha=1;line(f=>f[9]==='p'?6+5*f[14]:null,{w:2.4,seed:4});
  line(f=>f[9]==='p'?f[4]*4+1:null,{w:1,seed:6});
  mx.restore();
  // the spring as an ember wash under its line
  let pts=[];for(let i=a;i<=fi;i++){const f=F[i];if(f[9]==='c'||f[9]==='a')pts.push([X(i),ys(f[5])]);else if(pts.length){PM.wash(g=>{g.moveTo(pts[0][0],ys(0));pts.forEach(p=>g.lineTo(p[0],p[1]));g.lineTo(pts[pts.length-1][0],ys(0));},'ember',.35);PM.line(pts,{w:2,a:.9,seed:7,ends:false});pts=[];}}
  if(pts.length){PM.wash(g=>{g.moveTo(pts[0][0],ys(0));pts.forEach(p=>g.lineTo(p[0],p[1]));g.lineTo(pts[pts.length-1][0],ys(0));},'ember',.35);PM.line(pts,{w:2,a:.9,seed:7,ends:false});}
  PM.label('range part (thick) · spring (ember) · sway (thin, low)',W-10,H-10,{size:12,align:'right',a:.7});
}
function tick(now){const dt=Math.min(now-last,100)/1000;last=now;if(!paused){acc+=dt*speed;const R=run();while(acc>=HOP.dt){acc-=HOP.dt;fi++;if(fi>=R.frames.length){fi=0;trail.length=0;}}}draw();requestAnimationFrame(tick);}
requestAnimationFrame(tick);
})();
</script>
<script src="../style/pin.js" data-pin="#stageBox"></script>
</body>
</html>
