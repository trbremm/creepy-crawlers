<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:#f8efdf;color:#43270f;font:16px/1.5 system-ui}
main{width:min(1190px,94%);margin:18px auto 80px}h1,h2{font: bold 2em/1.1 Georgia;margin:.4em 0}
h1{font-size:clamp(34px,5vw,58px);letter-spacing:-.04em}h2{font-size:1.55em}
section{display:grid;grid-template-columns:1.6fr 1fr;gap:3%;align-items:start}
figure{margin:0;position:sticky;top:10px;background:#fffaef;border:1px solid #c9ab7c;border-radius:16px;overflow:hidden}
canvas{display:block;width:100%}footer,details{padding:12px;border-top:1px solid #cfb78e}
small,a,summary{color:#804622;font-weight:650}summary{cursor:pointer}button,input,select{font:inherit;color:inherit;background:#fff9ed;border:1px solid #b69263;border-radius:8px;padding:8px;max-width:100%}
input{width:100%;margin:4px 0 12px}button{cursor:pointer;font-weight:600;margin:3px 4px 3px 0}
button:hover{background:#f6d5aa}button.main{background:#843912;color:white;padding:9px 18px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}aside{min-width:0}p{margin:.65em 0 1em}
#out{background:#eee0c7;padding:12px;border-radius:8px}#status{font-size:14px}label{display:block}
@media(max-width:820px){section{display:block}figure{position:relative;top:0;margin-bottom:16px}}
</style></head><body>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a><main>
<small>HIVE LAB &nbsp; / &nbsp; COMMUNICATION SCHOOL</small>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<section>
<figure id="stage">
<canvas id="map" width="720" height="370" aria-label="Two reader paths join at the receiver"></canvas>
<footer aria-live="polite">
<small id="source"></small>
<pre id="packet"></pre>
<div id="out"></div>
</footer>
</figure>
<aside>
<div data-material="Note channels">Try loading twice, waiting and reversing.</div><div data-receiver="Editable start and signed change, divided by 100. Missing channels stay silent."></div>
<h2>@@AG:fields:h2@@</h2>
<label>@@AG:fields:label@@
<select id="kind"><option value="toy">@@AG:fields:option@@</option><option value="trace">@@AG:fields:option-2@@</option></select></label>
<div id="editor">
<label>@@AG:fields:label-2@@ <b id="a"></b> ms<input id="before" type="range" min="10" max="99" value="@@AG:initial:before@@"></label>
<label>@@AG:fields:label-3@@ <b id="b"></b> ms<input id="after" type="range" min="10" max="99" value="@@AG:initial:after@@"></label>
<label>@@AG:fields:label-4@@
<select id="wire"><option value="delta">@@AG:fields:option-3@@</option><option value="both">@@AG:fields:option-4@@</option><option value="anchor">@@AG:fields:option-5@@</option></select></label>
<p><button class="main" id="shift">@@AG:fields:button@@</button><button id="learn">@@AG:fields:button-2@@</button><button id="forget">@@AG:fields:button-3@@</button></p>
<small id="memory"></small>
</div>
<label id="archive" hidden>@@AG:fields:label-5@@
<select id="mode"><option value="A">@@AG:fields:option-6@@</option><option value="B">@@AG:fields:option-7@@</option><option value="C">@@AG:fields:option-8@@</option><option value="D">@@AG:fields:option-9@@</option><option value="raw">@@AG:fields:option-10@@</option><option value="exact">@@AG:fields:option-11@@</option><option value="shared">@@AG:fields:option-12@@</option><option value="duplicate">@@AG:fields:option-13@@</option></select></label>
<h2>@@AG:fields:h2-2@@</h2>
<select id="ask" aria-label="Late question" style="width:100%">
<option>@@AG:fields:option-14@@</option><option>@@AG:fields:option-15@@</option>
<option>@@AG:fields:option-16@@</option><option>@@AG:fields:option-17@@</option>
</select>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<a href="reread.html?lab">Explore a second message experiment →</a>
</aside>
</section>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script><script src="hive-trace.js"></script>
<script>
const $=id=>document.getElementById(id)
const canvas=$('map'),ctx=canvas.getContext('2d'),P=Pyro.kit(ctx)
let memory=''
function draw(a,b,left,right,trace){
 const scale=Math.max(1,canvas.clientWidth*devicePixelRatio/720)
 canvas.width=Math.round(720*scale);canvas.height=Math.round(370*scale)
 ctx.setTransform(scale,0,0,scale,0,0);P.ground(720,370)
 const label=(s,x,y,size=23)=>P.label(s,x,y,{align:'center',size,bold:true})
 const knots=[[97,183],[358,81],[358,283],[623,183]]
 for(const [i,on] of [[1,left],[2,right]]){
  const [x,y]=knots[i]
  for(const [u,v] of [knots[0],knots[3]]){
    const mid=[(x+u)/2,(y+v)/2+18]
    if(on) P.leg([[u,v],mid,[x,y]],3)
    else P.thread([u,v],[x,y],{a:.28})
  }
 }
 for(const [i,[x,y]] of knots.entries()){
  P.circle(x,y,38);P.circle(x,y,33)
  if(i===1&&!left||i===2&&!right){P.seg(x-15,y-15,x+15,y+15);continue}
  P.stipple(x+6,y+9,21)
  label([a,trace?'I':a,trace?'II':(b>=a?'+':'')+(b-a),'?'][i],x,y+8,26)
 }
 label('Pip',97,123);label(a+' → '+b,97,253)
 label(trace?'Channel I':'Start',358,29);label(trace?'Channel II':'Change',358,350)
 label('Receiver',623,123);label('Late read',623,253)
}
function update(){
 const trace=$('kind').value==='trace',mode=$('mode').value
 $('editor').hidden=trace;$('archive').style.display=trace?'block':'none'
 const a=trace?68:+$('before').value,b=trace?82:+$('after').value
 $('a').textContent=a;$('b').textContent=b
 $('shift').disabled=Math.max(a,b)>94 && Math.min(a,b)<15
 $('shift').textContent=Math.max(a,b)>94?'Subtract 5 from both':'Add 5 to both'
 $('learn').disabled=$('wire').value==='both'
 const start=$('wire').value!=='delta'||memory==='anchor'
 const delta=$('wire').value!=='anchor'||memory==='delta'
  HyperReceiver.sample(trace?null:()=>[start?a/100:0,delta?(b-a)/100:0]);
 const i=$('ask').selectedIndex,truth=[String(a),b<a?'YES':'NO',String(b),'UNKNOWN']
 const note=[start?'before = '+a:'',delta?'change = '+(b-a):''].filter(Boolean).join('     ')
 const known=[start,delta,start&&delta,false]
 const answer=trace?recorded[mode][1][i]:known[i]?truth[i]:'UNKNOWN'
 $('source').textContent=trace?'RECORDED · QWEN3 1.7B · DEV 11 · TIMING 0':'EDITABLE · ARITHMETIC REFERENCE'
 $('packet').textContent=trace?recorded[mode][0]:note
 $('memory').textContent=memory?'Remembered path · '+memory:'No remembered path.'
 $('out').textContent='Answer  '+answer+'     ·     Evidence  '+truth[i]+(answer===truth[i]?'     ✓':'     — mismatch')
 draw(a,b,trace||start,trace?['D','shared','duplicate'].includes(mode):delta,trace)
}
$('shift').onclick=()=>{const d=Math.max(+$('before').value,+$('after').value)>94?-5:5
 if(Math.min(+$('before').value,+$('after').value)+d<10)return
 for(const n of ['before','after'])$(n).value=+$(n).value+d
 update()}
$('learn').onclick=()=>{memory=$('wire').value==='delta'?'anchor':$('wire').value==='anchor'?'delta':'';update()}
$('forget').onclick=()=>{memory='';update()}
document.addEventListener('input',update);new ResizeObserver(update).observe($('stage'));update()
</script><script src="../style/pin.js" data-pin="#stage"></script></body></html>
