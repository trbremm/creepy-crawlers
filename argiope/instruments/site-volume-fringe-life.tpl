<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui}
main{width:min(1120px,94%);margin:16px auto 60px}header,.bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
header{border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:20px}
h1,h2{font:normal 28px/1.1 Georgia,serif;letter-spacing:-.03em;margin:0}h1{font-size:clamp(36px,5vw,60px)}
small,output{font:bold 12px/1.5 system-ui;letter-spacing:.11em;text-transform:uppercase;color:var(--acc)}
section{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(300px,1fr);gap:clamp(18px,4vw,48px)}
figure{margin:0;align-self:start;position:sticky;top:8px}
canvas{display:block;width:100%;aspect-ratio:1;border:1px solid #aa8252;border-radius:12px;touch-action:none;cursor:crosshair}
#stage{max-width:min(100%,calc(100vh - 100px));margin:auto}
figcaption{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;padding-top:8px;font-size:14px}
button{color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:24px;padding:9px 16px;font:bold 15px system-ui;cursor:pointer}
button:hover{border-color:var(--acc)}#play{background:var(--ink);color:var(--panel);min-width:88px}
p{margin:8px 0 16px}article{padding:18px 0;border-top:1px solid var(--line);margin-top:16px}
input{width:100%;accent-color:var(--acc);margin:12px 0}label{font-weight:600}a{color:var(--acc)}
#probe{min-height:3em;font-variant-numeric:tabular-nums}aside .bar{justify-content:flex-start}
@media(max-width:760px){section{display:block}figure{position:relative;top:0}aside{margin-top:16px}button{padding:8px 13px}#stage{max-width:100%}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main><header><h1>@@AG:fields:h1@@</h1><small>96 × 96 &nbsp; / &nbsp; a living moiré</small></header>
<section><figure><div id="stage"><canvas id="board" width="960" height="960" aria-label="Living cells on two crossed gratings. Drag to paint or erase."></canvas></div>
<figcaption><output id="time"></output><span id="status"></span></figcaption></figure>
<aside>
<div data-material="Grating patches">Births and deaths load the cloth. Each patch of eight by eight cells shifts together.</div>
<div class="bar"><button id="play">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button><button id="reset">@@AG:fields:button-3@@</button><button id="fresh">@@AG:fields:button-4@@</button></div>
<p>@@AG:fields:p@@</p>
<label for="shift">@@AG:fields:label@@</label>
<input id="shift" type="range" min="0" max="96" value="@@AG:initial:shift@@">
<div class="bar"><label for="speed">@@AG:fields:label-2@@</label><output id="rate">5</output></div>
<input id="speed" type="range" min="1" max="18" value="@@AG:initial:speed@@">
<article><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@</p>
<div id="probe"></div>
<p>@@AG:fields:p-3@@</p>
</article>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<a href="moire.html">Visit the listening tree</a></article>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="fringe-life.js"></script>
<script>
const $=id=>document.getElementById(id);
const {N,at,field,start,step}=FringeLife;
const board=$('board'),g=board.getContext('2d'),P=Pyro.kit(g);
let seed=11,s=start(seed),running=true,hover=at(48,48),brush=null,previous=0;
function draw(){
  const shift=+$('shift').value,f=field(s.phase,shift);
  P.ground(960,960,8);
  let live=0;
  for(let i=0;i<N*N;i++){
    const x=i%N,y=i/N|0,u=x*10,v=y*10;
    const z=f.strength[i];
    g.fillStyle=Pyro.tint(z>=0?'ochre':'ash',.07+.32*Math.abs(z));
    g.fillRect(u,v,10,10);
    const t=2*Math.PI/N;
    const weave=Math.cos(16*x*t)+Math.cos(16*y*t)+Math.cos((15*x+2*y+shift%N)*t+s.phase[i])+Math.cos((15*y-2*x+shift%N)*t+s.phase[i]);
    if(weave>0) P.knot(u+5,v+5,.55+weave*.36,.26);
    if(s.cells[i]){
      live++;
      P.knot(u+4.8,v+5.3,3.8+.4*Math.sin(i),.94);
      g.fillStyle=Pyro.tint('ochre',.8);g.fillRect(u+3,v+3,1.6,1.6);
    }
  }
  $('time').textContent='Generation '+s.tick;
  $('status').textContent=live.toLocaleString()+' alive  ·  Seed '+seed;
  const x=hover%N,y=hover/N|0,d=f.near[hover]?1:2;
  let count=0;
  for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1],[d,d],[-d,d],[d,-d],[-d,-d]]){
    const j=at(x+a,y+b);count+=s.cells[j];
    if(!running){
      g.beginPath();g.arc(j%N*10+5,(j/N|0)*10+5,5,0,7);
      g.strokeStyle=Pyro.ink();g.lineWidth=2;g.stroke();
    }
  }
  if(!running){g.strokeStyle=Pyro.tint('ember',1);g.lineWidth=3;g.strokeRect(x*10-1,y*10-1,12,12)}
  $('probe').textContent='Cell ('+x+', '+y+') · '+count+' live neighbours · '+(d===1?'short':'long')+' diagonals · birth at '+(f.extra[hover]?'3 or 6':'3');
}
function advance(){s=step(s,+$('shift').value,true,HyperBench);draw()}
function play(on){running=on;$('play').textContent=on?'Pause':'Play';draw()}
$('play').onclick=()=>play(!running);
$('step').onclick=()=>{play(false);advance()};
function reset(){s=start(seed);$('shift').value=0;play(false)}
$('reset').onclick=reset;
$('fresh').onclick=()=>{seed++;reset()};
$('shift').oninput=draw;
$('speed').oninput=()=>$('rate').textContent=$('speed').value;
function locate(e){
  const b=board.getBoundingClientRect();
  return at(Math.floor(N*(e.clientX-b.left)/b.width),Math.floor(N*(e.clientY-b.top)/b.height));
}
function paint(e){
  hover=locate(e);
  if(brush!==null){
    for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)if(i*i+j*j<=4)
      s.cells[at(hover%N+i,(hover/N|0)+j)]=brush;
  }
  if(!running || brush!==null)draw();
}
board.onpointerdown=e=>{board.setPointerCapture(e.pointerId);brush=1-s.cells[locate(e)];paint(e)};
board.onpointermove=paint;
board.onlostpointercapture=()=>{brush=null};
function frame(t){if(running && t-previous>=1000/+$('speed').value){advance();previous=t}requestAnimationFrame(frame)}
draw();requestAnimationFrame(frame);
</script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>

