<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.5 system-ui,sans-serif}
main{width:min(1190px,93%);margin:2vh auto 12vh}
header{margin-bottom:26px}
h1,h2{font-family:Georgia,serif;line-height:1.13;margin:0}
h1{font-size:clamp(36px,5vw,62px);letter-spacing:-.04em}
h2{font-size:25px;margin-bottom:12px}
small{font:bold 12px system-ui;letter-spacing:.16em;color:var(--acc)}
p{margin:.5em 0 1em}
section{display:grid;grid-template-columns: minmax(0,1.9fr) minmax(320px,1fr);gap:4%;align-items:start}
figure{margin:0;position:sticky;top:15px}
canvas{display:block;width:100%;aspect-ratio:1.52;border-radius:14px;cursor:pointer;box-shadow:0 6px 16px #39230922}
figcaption{margin-top:14px}
button,select{background:var(--panel);color:var(--ink);border:1px solid var(--dim);font:inherit;padding:8px 13px;border-radius:8px;cursor:pointer}
button:hover,select:hover{border-color:var(--ember)}
button[aria-pressed=true],#double{background:var(--acc);color:var(--bg)}
button:disabled{opacity:.45;cursor:default}
.row{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0 16px}
article{border-top:1px solid var(--line);padding:19px 0 9px}
a,b{color:var(--acc)}
#path button{min-width:42px;font-weight:bold}
code{overflow-wrap:anywhere}
@media(max-width:850px){section{display:block}figure{position:static;margin-bottom:24px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
<header><small>RELATION SHELF &nbsp; / &nbsp; 01</small>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p></header>
<section>
<figure>
<div id="stage"><canvas aria-label="Two tracks through editable joins and their folded result"></canvas></div>
<figcaption><b id="answer" aria-live="polite"></b><p id="explain"></p></figcaption>
</figure>
<aside>
<div data-material="Signed rails">Try loading twice, waiting and reversing.</div><div data-receiver="Start and successive rails. Zero loads negative, one positive."></div>
<article><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@ <b>Flip</b>. Switch between these paths and watch the exit. Try <b>Force 0</b> in the same spot.</p>
<div class="row"><label>@@AG:fields:label@@ <select id="cut"></select></label><select aria-label="Intervention" id="edit"><option value="I">@@AG:fields:option@@</option><option value="X">@@AG:fields:option-2@@</option><option value="Z">@@AG:fields:option-3@@</option><option value="H">@@AG:fields:option-4@@</option></select></div>
<div class="row"><button data-path="XX">@@AG:fields:button@@</button><button data-path="II">@@AG:fields:button-2@@</button></div>
<p>@@AG:fields:p-3@@</p>
<div class="row"><button data-path="ZI">@@AG:fields:button-3@@</button><button data-path="IZ">@@AG:fields:button-4@@</button></div>
<b id="exit" aria-live="polite"></b>
<p><a href="../notes/#crossing">Why keep the middle?</a></p>
</article>
<article><h2>@@AG:fields:h2-2@@</h2>
<select id="world" aria-label="Interpret the rails"><option>@@AG:fields:option-5@@</option><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option></select>
<div class="row"><button id="source"></button><button id="send">@@AG:fields:button-5@@</button></div>
<p id="reading"></p></article>
<article><h2>@@AG:fields:h2-3@@</h2>
Tap a span on the wood or cycle its letter below.
<div class="row" id="path"></div>
<p><b>I</b> keeps a side. <b>X</b> crosses over. <b>Z</b> sends both sides to 0. <b>H</b> sends both to 1.</p>
<div class="row"><button id="double">@@AG:fields:button-6@@</button><button id="undo">@@AG:fields:button-7@@</button><button id="reset">@@AG:fields:button-8@@</button></div>
</article>
<article><h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<code id="dna"></code><div class="row"><button id="save">@@AG:fields:button-9@@</button><a href="seams.html">Visit the seam toy</a></div>
</article></aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script>
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx)
const rails={I:[0,1],X:[1,0],Z:[0,0],H:[1,1]}
const names=[['0','1'],['left','right'],['false','true']]
const verbs=[['+0','+1','×0','set 1'],['ahead','turn around','face left','face right'],['keep','negate','and false','or true']]
const kinds='IXZH', historyStack=[]
let word='XX', bit=0, cut=1, edit='I', start=0, frame
function tree(w,offset=0){
  if(w.length===1)return offset+1===cut&&edit!=='I'?[w,edit]:w
  const m=w.length/2
  return [tree(w.slice(0,m),offset),tree(w.slice(m),offset+m)]
}
function fold(t){
  if(typeof t==='string')return rails[t]
  const l=fold(t[0]),r=fold(t[1])
  return l.map(x=>r[x])
}
function change(w,c=cut,e=edit){
  historyStack.push([word,cut,edit])
  set(w,c,e)
}
function set(w,c,e){
  word=w;cut=c;edit=e
  for(const button of presets)button.setAttribute('aria-pressed',button.dataset.path===word)
  $('edit').value=e
  $('cut').replaceChildren(...Array.from({length:w.length-1},(_,i)=>new Option(i+1,i+1)))
  $('cut').value=c
  $('path').replaceChildren(...[...word].map((k,i)=>{
    const b=document.createElement('button')
    b.textContent=k;b.setAttribute('aria-label','Join '+(i+1)+' is '+k)
    b.onclick=()=>{cycle(i);$('path').children[i].focus({preventScroll:true})}
    return b
  }))
  $('double').disabled=w.length>=8
  $('undo').disabled=!historyStack.length
  refresh()
}
function cycle(i){change(word.slice(0,i)+kinds[(kinds.indexOf(word[i])+1)%4]+word.slice(i+1))}
function refresh(){
  const t=tree(word), result=fold(t), domain=$('world').selectedIndex, n=names[domain]
  HyperReceiver.sample(()=>{let v=bit;return [2*v-1,...[t].flat(Infinity).map(k=>2*(v=rails[k][v])-1)];},
    ()=>Array.from({length:[t].flat(Infinity).length+1},(_,i)=>({x:.32*i,y:0,z:0})));
  $('source').textContent='Start at '+n[bit]+' ⇄'
  $('exit').textContent='Start '+n[bit]+' → exit '+n[result[bit]]
  $('answer').textContent=n[bit]+' → '+n[result[bit]]+'   ·   '+(result[0]===result[1]?'The start is lost.':'The start can be recovered.')
  $('explain').textContent='Rail 0 ends at '+result[0]+'. Rail 1 ends at '+result[1]+'. '+(word.length>2?'Each arch holds a smaller path.':'')
  $('reading').textContent=(domain===0?'Modulo two. ':domain===1?'One axis. ':'Start with “the lamp is lit”. ')+[...t.flat(Infinity)].map(k=>verbs[domain][kinds.indexOf(k)]).join(' → ')
  $('dna').textContent=JSON.stringify(t)
  start=performance.now();cancelAnimationFrame(frame);draw(start)
}
function draw(now){
  const W=760,H=500, d=devicePixelRatio, w=Math.round(canvas.clientWidth*d)
  if(canvas.width!==w){canvas.width=w;canvas.height=Math.round(w*H/W)}
  ctx.setTransform(w/W,0,0,canvas.height/H,0,0)
  pen.ground(W,H)
  function label(s,x,y,size=22,color='#512c18'){
    ctx.font='bold '+size+'px Georgia';ctx.fillStyle=color;ctx.textAlign='center';ctx.fillText(s,x,y)
  }
  const span=620/(word.length+1)
  function arch(i,n,level){
    if(n===1)return
    const a=76+(i+(i>=cut?1:0))*span,b=64+(i+n+(i+n>cut?1:0))*span,h=98-level*25
    pen.thread([a,h],[b,h],{sag:-23,w:1.6});pen.knot(a,h);pen.knot(b,h)
    arch(i,n/2,level-1);arch(i+n/2,n/2,level-1)
  }
  arch(0,word.length,Math.log2(word.length)-1)
  const progress=Math.max(0,Math.min(1,(now-start)/1300))
  function tracks(letters,top,gap,left,right){
    let signal=bit
    const path=[]
    for(let i=0;i<letters.length;i++){
      const a=left+(right-left)*i/letters.length,b=a+(right-left)/letters.length
      const k=letters[i]
      for(const src of [1-signal,signal]){
        const dest=rails[k][src], y=top+src*gap,z=top+dest*gap
        const points=[[a,y],[a+(b-a)*.16,y],[(a+b)/2,(y+z)/2],[b-(b-a)*.16,z],[b,z]]
        if(src===signal){
          pen.line(points,{col:Pyro.tint('ember',.34),w:12})
          pen.tube(points,2.4,{knots:false})
          path.push(...points.slice(0,-1))
        }else pen.line(points,{w:2,a:.56})
        pen.knot(a,y,4);pen.knot(b,z,4)
      }
      signal=rails[k][signal]
    }
    path.push([right,top+signal*gap])
    const f=progress*(path.length-1), j=Math.min(path.length-2,Math.floor(f))
    const [u,v]=path[j].map((p,i)=>p+(path[j+1][i]-p)*(f-j))
    pen.knot(u,v,10);pen.knot(u,v,6,1)
    for(let i=0;i<2;i++){label(i,left-26,top+i*gap+8);label(i,right+26,top+i*gap+8)}
  }
  const displayed=word.slice(0,cut)+edit+word.slice(cut)
  const step=620/displayed.length
  for(let i=0;i<displayed.length;i++){
    const u=70+step*(i+.5)
    label(displayed[i],u,141,25,i===cut?'#a43d15':'#412312')
    if(i===cut){pen.circle(u,132,19);label('cut',u,313,20,'#a43d15')}
  }
  tracks(displayed,176,98,70,690)
  pen.thread([36,335],[724,335],{sag:4})
  const map=fold(tree(word)), short=kinds.split('').find(k=>String(rails[k])===String(map))
  label('Folded   ·   '+short,380,373,24)
  tracks(short,402,63,225,535)
  if(progress<1)frame=requestAnimationFrame(draw)
}
canvas.onclick=e=>{
  const r=canvas.getBoundingClientRect(), i=Math.floor(((e.clientX-r.left)*760/r.width-70)*(word.length+1)/620)
  if(i<0||i>word.length||(e.clientY-r.top)*500/r.height>335)return
  if(i===cut)change(word,cut,kinds[(kinds.indexOf(edit)+1)%4])
  else cycle(i>cut?i-1:i)
}
const presets=document.querySelectorAll('button[data-path]')
for(const button of presets)button.onclick=()=>change(button.dataset.path,1,edit)
$('source').onclick=()=>{bit=1-bit;refresh()}
$('send').onclick=$('world').onchange=refresh
$('edit').onchange=$('cut').onchange=()=>change(word,+$('cut').value,$('edit').value)
$('double').onclick=()=>change(word+word,word.length,'I')
$('undo').onclick=()=>set(...historyStack.pop())
$('reset').onclick=()=>{bit=0;change('XX',1,'I')}
$('save').onclick=()=>{
  const a=document.createElement('a')
  a.href='data:application/json;charset=utf-8,'+encodeURIComponent($('dna').textContent)
  a.download='relation.json';a.click()
}
set(word,cut,edit)
new ResizeObserver(refresh).observe(canvas)
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
