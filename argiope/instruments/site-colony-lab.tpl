<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
.cc-side h2,.cc-side p{margin:0} .cc-side{min-width:0}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:6px;border-bottom:1px solid var(--line)}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker"><a href="./">Colony observatory</a> · live lab · <a href="questions.html">Try a question</a></p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="grid" width="1360" height="780" aria-label="Eight input triples for each way of asking"></canvas>
</div><div class="cc-side">
<label>@@AG:fields:label@@ <output id="rate"></output> <input id="price" type="range" min="0" max="40" value="@@AG:initial:price@@"></label>
<div class="cc-row"><button class="cc-btn" id="order">@@AG:fields:button@@</button><button class="cc-btn" id="bond" aria-pressed="false">@@AG:fields:button-2@@</button></div>
<table class="cc-claims"><thead><tr><th>Rule</th><th>Right</th><th>Silent</th><th>Spent</th></tr></thead><tbody id="counts"></tbody></table>
<p>@@AG:fields:p-2@@</p>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-5@@</p>
<table class="cc-claims"><thead><tr><th>Next choice</th><th>000 first</th><th>111 first</th></tr></thead>
<tbody><tr><td>Repeat</td><td>0</td><td>0</td></tr><tr><td>Next unused row</td><td>0</td><td>0</td></tr>
<tr><td>New wire</td><td>120</td><td>0</td></tr><tr><td>Rival predictions</td><td>120</td><td>120</td></tr>
<tr><td>Inherited gate</td><td>120</td><td>120</td></tr></tbody></table>
<p>@@AG:fields:p-6@@</p>
<p><a href="questions.html">Try 011 after 000</a> and watch a new wire tell the receiver nothing.</p>
<a href="./">Try one input at a time →</a>
</div></div></main>
<script src="../style/pyro.js"></script><script src="colony.js"></script>
<script>
const $=id=>document.getElementById(id);
const ctx=$('grid').getContext('2d'), pen=Pyro.kit(ctx);ctx.scale(2,2);
let keep=false, reverse=false;
function test(){
  const price=+$('price').value;
  $('rate').textContent=price;
  $('counts').replaceChildren();pen.ground(680,390);
  const label=(s,x,y)=>pen.label(s,x,y,{align:'center',size:22,bold:true});
  label('x y z',92,49);
  const make=(id,gene)=>({id,gene,offer:true,online:true});
  const pair=[make('false','11'),make('good','10')];
  if(reverse)pair.reverse();
  const rows=[['Assisted','probe',[make('helper','10')]],['Search','probe',pair],['Offer','advert',pair],['No messages','off',pair]];
  rows.forEach(([name,mode,providers],i)=>{
    let right=0,silent=0,spent=0,link=null;
    const y=100+i*66;label(name,92,y+7);
    for(let n=0;n<8;n++){
      const bits=[n>>2,(n>>1)&1,n&1], x=204+n*62;
      const r=Colony.run({bits,providers,price,budget:32,link:keep?link:null,mode,scale:1});
      link=r.link;spent+=r.cost;
      const ok=r.value===r.goal;
      right+=ok;silent+=r.value==null;
      if(!i)label(bits.join(''),x,49);
      pen.ball(x,y,21,{wash:Pyro.tint(ok?'moss':'ember',.34)});
      label(r.value==null?'–':ok?'✓':'×',x,y+8);
    }
    const tr=$('counts').insertRow();
    for(const text of [name,right+'/8',silent,spent])tr.insertCell().textContent=text;
  });
  label('✓  right               ×  wrong               –  silent',340,363);
}
$('price').oninput=test;
$('order').onclick=()=>{reverse=!reverse;$('order').textContent=reverse?'Flipper first':'False offer first';test()};
$('bond').onclick=()=>{keep=!keep;$('bond').setAttribute('aria-pressed',keep);test()};
test();
</script><script src="../style/pin.js" data-pin=".cc-stage"></script></body></html>
