<!doctype html>
<html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
body{max-width:860px;margin:2rem auto;padding:0 4vw;font:18px/1.48 Georgia,serif;background:var(--bg);color:var(--ink)}
h1{font-size:clamp(32px,6vw,54px);line-height:1.04;margin:.4em 0}
a,small{color:var(--acc)}button,select,output,small,label{font:600 15px/1.45 system-ui}
button,select{background:var(--panel);color:var(--ink);border:1px solid var(--dim);border-radius:8px;padding:.5em .8em;cursor:pointer}
button:hover,button[aria-pressed=true]{color:var(--panel);background:var(--ink)}
nav,section{display:flex;flex-wrap:wrap;align-items:center;gap:.55rem;margin:1rem 0}
canvas{width:100%;display:block;border-radius:12px}output{display:block;min-height:2em;margin:.7rem 0}
input{max-width:100%;vertical-align:middle}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<small><a href="./">Volume viewer</a> &nbsp; / &nbsp; Fly school · research lead</small>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@ <b>Scrambled</b>. Two consecutive gate openings can fool a hungry fly. Change any gap by pressing its letter, or switch rhythms while the reader runs.</p>
<nav id="patterns"><button data-word="SLSLSL">@@AG:fields:button@@</button><button data-word="SSLL">@@AG:fields:button-2@@</button><button data-word="SSLSLL">@@AG:fields:button-3@@</button><button id="pause">@@AG:fields:button-4@@</button><button id="step">@@AG:fields:button-5@@</button><button id="clear">@@AG:fields:button-6@@</button></nav>
<section id="letters"></section>
<canvas width="840" height="350" aria-label="Flash history, three-gap position and learned centres, with evidence for each response"></canvas>
<output id="report" aria-live="off"></output>
<section><label>@@AG:fields:label@@ <select id="mode"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></label>
<label>@@AG:fields:label-2@@ <input type="range" min="500" max="1100" step="10" value="@@AG:initial:gap@@" id="gap"> <span id="ms"></span></label></section>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@ <a href="../bolt/taps.html">BOLT bench</a> also has to find the taps in accelerometer samples.</p>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-4@@</p>
<canvas id="socket" width="840" height="230" aria-label="Two terminals and their weighted paths, followed by six crossings of an impulse"></canvas>
<section><label><input id="crossed" type="checkbox" checked> Cross terminals</label>
<label>@@AG:fields:label-3@@ <input id="width" type="range" min="35" max="200" step="any" value="@@AG:initial:width@@"></label>
<label><input id="match" type="checkbox"> Match gain</label>
<button id="restore">@@AG:fields:button-7@@</button></section>
<output id="gain"></output>
<p>@@AG:fields:p-5@@</p>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-6@@</p>
<canvas id="loop" width="840" height="210" aria-label="Six complex values after repeated unitary Fourier transforms"></canvas>
<section><button id="again">@@AG:fields:button-8@@</button><span id="turn"></span></section>
<p>@@AG:fields:p-7@@</p>
<h2 id="check">@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-8@@ <b>Holds:</b> the live fly caught food 36/36 and rejected every balanced six- and eight-gap scramble 36/36, for every seed. An uncrossed join never saw food. A mirror with no overlap was fooled like the original reader. Wider and narrower overlap traded switching speed (3, 4, 6, 10 or 32 gaps) against strictness. <b>Limits:</b> the seam counts alternating gaps in a row, so eight alternations followed by a break fool it (7/36 rejected). It is tuned to one tempo: the same food 20% faster or slower is caught about half the time. With 20% timing jitter, 292/432 food runs were caught. The learned part is a 15-number tensor. The seam, its injection and the 80% gate are designed. Built as point clouds, the seam's retention depends on how spread out each terminal is, not on point count. Its working window is only about 0.725–0.775. Verdict: reframed. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0104-verifying-the-rhythm-reader-and-the-crossed-seam.md">Log</a> · <a href="https://github.com/trbremm/creepy-crawlers/tree/main/fly/rhythm_verify">scripts</a>.</p>
<script src="seam.js"></script><script src="../style/pyro.js"></script><script src="rhythm.js"></script>
<script>
const weights={"ear": [0.6149764060974121, 1.3602243661880493], "width": -1.5526363849639893, "gain": 3.303243398666382, "floor": -8.200987815856934, "sites": [[-1.0710036754608154, 1.0807862281799316, -1.077152967453003], [1.0840835571289062, -1.0791254043579102, 1.0778180360794067]], "radius": -0.7468448877334595, "power": 3.5602848529815674, "rest": -6.388740062713623, "tau": 0.5256973505020142};
const $=id=>document.getElementById(id), ctx=document.querySelector('canvas').getContext('2d'), pen=Pyro.kit(ctx);
const tick=rhythmReader(weights);
let injection=1, mode=0, cross=makeSeam();
let word='SSLSLL', i=0, timer, running=true, trail=[], out=tick({pulse:true,dt:0});
function draw(){
  pen.ground(840,350,13);
  function label(text,x,y,size=19){
    ctx.fillStyle=Pyro.ink(.95);ctx.font=size+'px Georgia';ctx.fillText(text,x,y);
  }
  const point=([x,y,z])=>[208+83*x-54*y,175+31*x+36*y-72*z];
  for(let n=0;n<8;n++){
    const v=[1,2,4].map(b=>n&b?1:-1);
    v.forEach((s,j)=>{if(s<0){const end=v.slice();end[j]=1;pen.thread(point(v),point(end),{sag:0})}});
  }
  for(const [j,site] of weights.sites.entries()){
    const [x,y]=point(site);pen.ball(x,y,18,{seed:j+3});
    label(site[0]>0?'S L S':'L S L',x-24,y-25,16);
  }
  const [x,y]=point(out.position);
  pen.ball(x,y,9,{fill:Pyro.ink(.94)});
  label('Recent gaps',420,44);
  trail.forEach(([c,on],j)=>{
    const x=437+j*38;
    pen.ball(x,83,15,{fill:on?Pyro.ink(.92):Pyro.PALE});
    ctx.fillStyle=on?Pyro.PALE:Pyro.ink(1);ctx.fillText(c,x-6,89);
  });
  ['short','long','alternating'].forEach((name,j)=>{
    const y=154+j*67;
    label(name,420,y);pen.thread([538,y-6],[744,y-6],{sag:0});
    pen.tube([[538,y-6],[539+205*out[name],y-6]],6);
    label(Math.round(out[name]*100)+'%',762,y);
  });
  $('report').textContent='Next gap · '+word[i]+'   /   Three-gap gate '+(out.alternating>=.8?'open':out.alternating<=.2?'quiet':'between thresholds')+'   /   Mode '+Math.round(Math.abs(mode)*100)+'%   /   Combined '+(Math.abs(mode)>=.8 && out.alternating>=.8?'open':'quiet');
  [...$('letters').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
}
function gap(){
  return $('mode').selectedIndex===0?(word[i]==='S'?65:135):(word[i]==='S'?320:Number($('gap').value));
}
function schedule(){
  clearTimeout(timer);
  $('pause').textContent=running?'Pause':'Play';
  if(running) timer=setTimeout(advance,gap()*($('mode').selectedIndex===0?5:1));
}
function advance(){
  out=tick({pulse:true,dt:gap()/($('mode').selectedIndex===1?5000:1000)});
  mode=cross(injection*(out.short-out.long));
  trail.push([word[i],out.alternating>=.8]);trail=trail.slice(-10);
  i=(i+1)%word.length;draw();schedule();
}
function choose(s,start=0){
  word=s;i=start;$('letters').replaceChildren();
  [...word].forEach((c,j)=>{
    const b=document.createElement('button');b.textContent=c;
    b.onclick=()=>choose(word.slice(0,j)+(c==='S'?'L':'S')+word.slice(j+1),i);
    $('letters').append(b);
  });
  draw();schedule();
}
for(const b of document.querySelectorAll('[data-word]')) b.onclick=()=>choose(b.dataset.word);
$('pause').onclick=()=>{running=!running;schedule()};
$('step').onclick=()=>{running=false;advance()};
$('clear').onclick=()=>{running=false;out=tick({pulse:false,dt:.32});trail=[];draw();schedule()};
function clock(){
  $('gap').disabled=$('mode').selectedIndex===0;
  $('ms').textContent=($('gap').disabled?135:$('gap').value)+' ms';schedule();
}
$('mode').onchange=$('gap').oninput=clock;
const loop=$('loop').getContext('2d'), ink=Pyro.kit(loop), ear=rhythmReader(weights);
ear({pulse:true,dt:0});
let passes=0, z=[...'SSLSLL'].map(c=>{
  const v=ear({pulse:true,dt:c==='S'?.065:.135});
  return [v.short-v.long,0];
});
function plot(){
  ink.ground(840,210,47);
  z.forEach(([a,b],k)=>{
    const x=75+k*138,y=98;
    ink.thread([x-61,y],[x+61,y],{sag:0});
    ink.thread([x,y-65],[x,y+65],{sag:0});
    const tip=[x+39*a,y-39*b];
    if(Math.hypot(a,b)>.001)ink.tube([[x,y],tip],3);
    ink.ball(...tip,6);
    loop.fillStyle=Pyro.ink(.95);loop.font='18px Georgia';loop.textAlign='center';
    loop.fillText([a,b].map(v=>(Math.abs(v)<.005?0:v).toFixed(2)).join(', '),x,188);
  });
  $('turn').textContent='Pass '+passes+' · '+['original','spectrum','circular reversal','inverse spectrum'][passes%4];
}
$('again').onclick=()=>{
  z=z.map((_,k)=>z.reduce(([r,i],[a,b],n)=>{
    const t=-2*Math.PI*k*n/z.length, c=Math.cos(t)/Math.sqrt(z.length),s=Math.sin(t)/Math.sqrt(z.length);
    return [r+a*c-b*s,i+a*s+b*c];
  },[0,0]));
  passes++;plot();
};
const sc=$('socket').getContext('2d'), socket=Pyro.kit(sc);
function join(width){
  const flip=$('crossed').checked;
  cross=makeSeam(width,flip);
  const impulse=makeSeam(width,flip);
  impulse(4);
  const levels=Array.from({length:6},()=>impulse(0));
  injection=$('match').checked?4*(1-Math.abs(levels[0])):1;
  mode=0;
  socket.ground(840,230,23);
  sc.fillStyle=Pyro.ink(1);sc.font='19px Georgia';
  sc.fillText('Sender',28,32);sc.fillText('Receiver',222,32);
  sc.fillText('One impulse, six crossings',419,32);
  for(const light of [true,false])for(const i of [0,1]){
    const j=light?1-i:i;
    const weight=(1+(i===j?1:-1)*Math.abs(levels[0]))/2;
    socket.tube([[60,72+106*i],[263,72+106*j]],.5+8*weight);
  }
  for(const i of [0,1]){
    socket.ball(60,72+106*i,14);
    socket.ball(263,72+106*i,14);
    sc.fillStyle=Pyro.ink(1);sc.font='bold 20px Georgia';
    sc.fillText(i?'-':'+',54,79+106*i);
    sc.fillText((i===0)!==flip?'+':'-',257,79+106*i);
  }
  socket.thread([370,121],[808,121],{sag:0});
  levels.forEach((v,i)=>{
    const x=402+i*73;
    socket.tube([[x,121],[x,121-74*v]],5);
    socket.ball(x,121-74*v,7);
    sc.fillStyle=Pyro.ink(1);sc.fillText(String(i+1),x-5,218);
  });
  $('gain').textContent='First crossing '+levels[0].toFixed(3)+'  /  second '+levels[1].toFixed(4)+'  /  reach '+width.toFixed(3);
  draw();
}
$('match').onchange=$('width').oninput=$('crossed').onchange=()=>join(Number($('width').value)/100);
$('restore').onclick=()=>{$('match').checked=false;$('width').value=100*Math.sqrt(2/Math.log(7));$('crossed').checked=true;join(Math.sqrt(2/Math.log(7)))};
plot();clock();choose(word);$('restore').click();
</script>
</html>
