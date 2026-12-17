<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#stage{width:100%;height:auto;display:block;border-radius:8px}
#reply{font-variant-numeric:tabular-nums}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage"><canvas id="stage" width="800" height="600" aria-label="Response by timing of a small test signal, compared with the original rhythm"></canvas></div>
<div class="cc-side">
<div class="cc-controls">
<div class="cc-row"><label for="phase">@@AG:fields:label@@</label><select id="phase" class="cc-btn">
<option value="0">@@AG:fields:option@@</option><option value="1" selected>@@AG:fields:option-2@@</option><option value="2">@@AG:fields:option-3@@</option><option value="3">@@AG:fields:option-4@@</option></select></div>
<div class="cc-row"><label for="mode">@@AG:fields:label-2@@</label><select id="mode" class="cc-btn">
<option value="swim">@@AG:fields:option-5@@</option><option value="reset">@@AG:fields:option-6@@</option><option value="replay">@@AG:fields:option-7@@</option></select></div>
<div class="cc-row"><label for="part">@@AG:fields:label-3@@</label><select id="part" class="cc-btn">
<option value="3">@@AG:fields:option-8@@</option><option value="4">@@AG:fields:option-9@@</option></select></div>
<div class="cc-row"><label for="beat">@@AG:fields:label-4@@</label><select id="beat" class="cc-btn"><option value="-1">@@AG:fields:option-10@@</option></select></div>
</div>
<p id="reply" aria-live="polite"></p>
<p>@@AG:fields:p-3@@</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p></details>
<p><a href="./">Back to the free swimmer</a></p>
</div></div>
<section id="tips">
<p>@@AG:fields:p-6@@ <a href="../journal/index.html#tip-match">follow-up with matched signal sizes</a> found one swim where weak touches reinforced each other. The controls below replay the original signals.</p>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-7@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="pair" width="800" height="620" style="width:100%;height:auto;display:block" aria-label="Average contributions from arms five and seven at three timings"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<div class="cc-row"><label for="pairMode">@@AG:fields:label-5@@</label><select class="cc-btn" id="pairMode">
<option value="live">@@AG:fields:option-11@@</option><option value="fixed">@@AG:fields:option-12@@</option></select></div>
<div class="cc-row"><label for="pairKey">@@AG:fields:label-6@@</label><select class="cc-btn" id="pairKey">
<option value="motor">@@AG:fields:option-13@@</option><option value="field">@@AG:fields:option-14@@</option><option value="tip">@@AG:fields:option-15@@</option><option value="motorSolo">@@AG:fields:option-16@@</option></select></div>
<div class="cc-row"><label for="pairBeat">@@AG:fields:label-7@@</label><select class="cc-btn" id="pairBeat"><option value="0">@@AG:fields:option-17@@</option></select></div>
</div><p id="pairText" aria-live="polite"></p>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@</p>
</div></div></section><section id="trace">
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-10@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="pathway" width="800" height="630" style="width:100%;height:auto;display:block" aria-label="Separate changes added together compared with simultaneous response in cells 7, 5 and 6"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<div class="cc-row"><label for="strength">@@AG:fields:label-8@@</label><select class="cc-btn" id="strength">
<option value="matched">@@AG:fields:option-18@@</option><option value="natural">@@AG:fields:option-19@@</option><option value="raw">@@AG:fields:option-20@@</option>
<option>@@AG:fields:option-21@@</option><option>@@AG:fields:option-22@@</option><option>@@AG:fields:option-23@@</option></select></div>
<div class="cc-row"><label for="sites">@@AG:fields:label-9@@</label><select class="cc-btn" id="sites">
<option value="77">@@AG:fields:option-24@@</option><option value="66">@@AG:fields:option-25@@</option><option value="76">@@AG:fields:option-26@@</option></select></div>
<div class="cc-row"><label for="cell">@@AG:fields:label-10@@</label><select class="cc-btn" id="cell"></select></div>
<div class="cc-row"><label for="stepNo">@@AG:fields:label-11@@</label><select class="cc-btn" id="stepNo"></select></div>
</div><p id="cellReply" aria-live="polite"></p>
<details><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-11@@</p>
<p>@@AG:fields:p-12@@</p></details>
</div></div></section><section id="recovery"><h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-13@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="delayMap" width="800" height="620" style="width:100%;height:auto;display:block" aria-label="Recovery time across six beats or interference by route and delay"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<div class="cc-row"><label for="viewTime">@@AG:fields:label-12@@</label><select class="cc-btn" id="viewTime">
<option value="shift">@@AG:fields:option-27@@</option><option value="arms">@@AG:fields:option-28@@</option><option value="routes">@@AG:fields:option-29@@</option></select></div>
<div class="cc-row"><label for="timeArm">@@AG:fields:label-13@@</label><select class="cc-btn" id="timeArm"></select></div>
<div class="cc-row"><label for="tolerance">@@AG:fields:label-14@@</label><select class="cc-btn" id="tolerance"></select></div>
</div><p id="timingText" aria-live="polite"></p>
<details><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-14@@</p>
<p>@@AG:fields:p-15@@</p>
<p>@@AG:fields:p-16@@</p></details>
</div></div></section><section id="river"><h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-17@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="sourcePlot" width="800" height="600" style="width:100%;height:auto;display:block" aria-label="Prediction difference during a reversal or prediction error after two routes merge"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<div class="cc-row"><label for="riverMode">@@AG:fields:label-15@@</label><select class="cc-btn" id="riverMode"><option value="glands">@@AG:fields:option-30@@</option><option value="fixed">@@AG:fields:option-31@@</option></select></div>
<div class="cc-row"><label for="riverSite">@@AG:fields:label-16@@</label><select class="cc-btn" id="riverSite"><option value="-1">@@AG:fields:option-32@@</option><option value="0">@@AG:fields:option-33@@</option><option value="1">@@AG:fields:option-34@@</option></select></div>
</div><p id="riverReply" aria-live="polite"></p>
<details><summary>@@AG:fields:summary-4@@</summary><p>@@AG:fields:p-18@@</p>
<p>@@AG:fields:p-19@@</p></details>
<details id="cajal"><summary>@@AG:fields:summary-5@@</summary>
<p>@@AG:fields:p-20@@</p>
<p>@@AG:fields:p-21@@</p>
<p>@@AG:fields:p-22@@</p></details>
</div></div></section>
<section id="watch"><h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-23@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="watchPlot" width="800" height="940" style="width:100%;height:auto;display:block" aria-label="Arm chosen in each window and the later signal of the most visited cell"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<div class="cc-row"><label for="watchRun">@@AG:fields:label-17@@</label><select class="cc-btn" id="watchRun"><option value="first">@@AG:fields:option-35@@</option><option value="rotate">@@AG:fields:option-36@@</option></select></div>
<div class="cc-row"><label for="watchEye">@@AG:fields:label-18@@</label><select class="cc-btn" id="watchEye"><option value="0">@@AG:fields:option-37@@</option><option value="1">@@AG:fields:option-38@@</option><option value="2">@@AG:fields:option-39@@</option></select></div>
</div><p id="watchReply" aria-live="polite"></p>
<p>@@AG:fields:p-24@@</p>
</div></div></section>
<section id="lag"><h2>@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-25@@</p>
<div class="cc-toy"><div class="cc-stage">
<canvas id="lagPlot" width="800" height="710" style="width:100%;height:auto;display:block" aria-label="Two arm signals and Cajal's average response to shifting arm five"></canvas></div>
<div class="cc-side"><div class="cc-controls">
<label for="lagShift">@@AG:fields:label-19@@</label>
<input id="lagShift" type="range" min="0" max="23" value="@@AG:initial:lagShift@@" style="width:100%">
</div><p id="lagReply" aria-live="polite"></p>
<p>@@AG:fields:p-26@@</p>
<p>@@AG:fields:p-27@@ <a href="./?brain=curious">Try the live gland</a>.</p>
</div></div></section></main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script src="phase-data.js"></script>
<script>
const el=id=>document.getElementById(id),P=Pyro.kit(el('stage').getContext('2d'));
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
for(let n=0;n<6;n++)el('beat').add(new Option('Beat '+(n+1),n));
function draw(){
 const q=+el('phase').value,k=+el('part').value,b=+el('beat').value;
 const all=phaseData[el('mode').value].map(a=>a.filter(r=>b<0||r[0]===b));
 const response=a=>mean(a.map(r=>r[k])),ratio=response(all[q])/response(all[0]);
 const wins=all[q].filter((r,i)=>r[k]>all[0][i][k]).length;
 const curves=all.map(a=>Array.from({length:24},(_,j)=>response(a.filter(r=>Math.floor(24*r[1]/r[2])===j))));
 const max=Math.max(...curves.flat()),X=j=>68+680*j/24,Y=v=>490-310*v/max;
 P.ground(800,600);
 P.label(ratio.toFixed(2)+'× the original mean',48,65,{size:36,bold:true});
 for(const [x,title,style] of [[56,'Original',{a:.52,w:3}],[345,'Selected timing',{w:6}]]){
   P.seg(x,115,x+54,115,style);P.label(title,x+68,123,{size:26});
 }
 for(let j=0;j<=24;j+=6){
   P.thread([X(j),165],[X(j),490],{a:.28,sag:0});
   P.label(['Start','¼','½','¾','End'][j/6],X(j),527,{size:24,align:'center'});
 }
 P.seg(68,490,748,490,{a:.6});
 for(const [i,w,a] of [[0,3,.52],[q,5,.95]]){
   const pts=curves[i].map((v,j)=>[X(j+.5),Y(v)]);
   P.line(pts,{w,a,seed:3});for(const [x,y] of pts)P.knot(x,y,w,a);
 }
 P.label('When the test signal arrived',400,574,{size:25,align:'center'});
 el('reply').textContent=q===0?'Original timing. Choose an offset to compare.':
   'The response grew at '+wins+' of '+all[q].length+' starting moments. The mean went from '+response(all[0]).toFixed(5)+' to '+response(all[q]).toFixed(5)+' per unit of test signal.';
}
document.querySelectorAll('select').forEach(s=>s.onchange=draw);draw();
</script><script src="tip-data.js"></script>
<script>
const pen=Pyro.kit(el('pair').getContext('2d'));
for(let i=1;i<=6;i++)el('pairBeat').add(new Option('Beat '+i,i));
el('pairBeat').add(new Option('11.46 seconds',7));
el('pairBeat').value='7';
function drawPair(){
 const s=tipData[el('pairMode').value][el('pairKey').value][+el('pairBeat').value];
 const max=Math.max(...s.means.flat());
 pen.ground(800,620);
 pen.label('Two tips, one listener',44,61,{size:40,bold:true});
 pen.label(['Arm 6 commands','Lobe 6, cell 7','First tip response','Arm 6 commands, solo'][el('pairKey').selectedIndex],44,105,{size:28});
 s.means.forEach((v,i)=>{
   const y=157+i*137;
   pen.label(['Original rhythm','5 ahead, 7 behind','7 ahead, 5 behind'][i],44,y,{size:29,bold:true});
   v.forEach((z,k)=>{
     const h=y+33+k*38;
     pen.label('Arm '+(5+2*k),44,h+8,{size:25});
     pen.seg(148,h,148+449*z/max,h,{a:k?.53:.95,w:14});
     pen.label(z.toPrecision(3),625,h+8,{size:25});
   });
 });
 pen.label(s.n===1?'One moment at 11.46 seconds':'Stronger side switched at '+s.flips+' of '+s.n+' starts',44,591,{size:29,bold:true});
 el('pairText').textContent=s.n===1?'The larger response came from '+s.means.map(([a,b])=>a>b?'arm 5':'arm 7').join(', then ')+'. Choose six beats to see how often it switched.':'When we reversed the timing, the stronger side switched at '+s.flips+' of '+s.n+' starts. The advanced side won both ways at '+s.ahead+' starts and the delayed side at '+(s.flips-s.ahead)+'.';
}
for(const id of ['pairMode','pairKey','pairBeat'])el(id).onchange=drawPair;
drawPair();
</script><script src="cell-data.js"></script>
<script>
const ink=Pyro.kit(el('pathway').getContext('2d'));
for(let i=0;i<32;i++)el('cell').add(new Option(i,i));
for(let i=1;i<=10;i++)el('stepNo').add(new Option(i,i-1));
el('cell').value='6';el('stepNo').value='3';
function drawTrace(){
 const mode=el('strength').value,original=mode==='natural';
 if(original)el('sites').value='77';
 el('sites').disabled=original;
 const data=cellData[original?mode:mode+'-'+el('sites').value];
 const num=x=>Math.abs(x)<1e-10?'0':x.toPrecision(4);
 ink.ground(800,630);
 ink.label('Two touches in lobe 6',42,56,{size:40,bold:true});
 ink.label(el('strength').selectedOptions[0].text+'  /  '+el('sites').selectedOptions[0].text+'  /  11.46 s',42,103,{size:26});
 [[1,7],[2,5],[3,6]].forEach(([n,j],i)=>{
   const [a,b,z]=data.cells[n][j],y=166+i*141;
   ink.label('Cell '+j+'   /   update '+(n+1),42,y,{size:30,bold:true});
   const max=Math.max(Math.abs(a+b),Math.abs(z),1e-10);
   [Math.abs(a+b),Math.abs(z)].forEach((v,k)=>{
     const h=y+36+40*k;
     ink.label(k?'Together':'Sum',42,h+9,{size:26});
     if(v)ink.seg(185,h,185+415*v/max,h,{a:k?.96:.44,w:15});
     ink.label(num(v),624,h+9,{size:25});
   });
 });
 ink.label('Change from baseline  /  each row scaled separately',42,600,{size:25});
 const [x,y,z,e]=data.cells[el('stepNo').value][el('cell').value];
 el('cellReply').textContent='At 11.46 s the separate changes were '+num(x)+' and '+num(y)+'. Together they gave '+num(z)+'. Across 160 starts the RMS difference from addition was '+num(e)+'. Each signal kept '+(100*data.ratio).toFixed(1)+'% of its solo effect on arm commands on average.';
}
for(const id of ['strength','sites','cell','stepNo'])el(id).onchange=drawTrace;
drawTrace();
</script><script src="recovery-data.js"></script>
<script>
const clockPen=Pyro.kit(el('delayMap').getContext('2d'));
const labels={
 shift:[['shift7','Delay by 140 ms'],['shiftnull','Remove contact'],['shift0','Original']],
 arms:[['to5','7 then 5'],['to7','5 then 7'],['erase','Reset expectation'],['carry','Carry expectation only'],['probe0.4','Direct pulse 0.4'],['probe0.2','Direct pulse 0.2']],
 routes:recoveryData.routes.map(([a,b],i)=>[i,'Channels '+a+' and '+b])
};
function timeOptions(){
 const mode=el('viewTime').value;
 el('timeArm').replaceChildren(...labels[mode].map(([v,n])=>new Option(n,v)));
 const names=mode==='shift'?['Relative 10%','Fixed 10%']:mode==='arms'?['Cell 6 at 10%','Cell 6 at 5%','Cell 6 at 15%','One sample at 10%','Commands at 10%']:['Matched arrival'];
 el('tolerance').replaceChildren(...names.map((n,i)=>new Option(n,i)));
 drawTime();
}
function drawTime(){
 const p=clockPen,mode=el('viewTime').value,id=el('timeArm').value,k=+el('tolerance').value;
 const title=el('timeArm').selectedOptions[0].text;
 const label=(s,x,y,size=26,bold=false)=>p.label(s,x,y,{size,bold});
 p.ground(800,620);
 if(mode==='routes'){
  const [a,b,v]=recoveryData.routes[id],best=v.indexOf(Math.max(...v));
  label('Where signals meet',42,65,41,true);label(title+'   /   mean interaction',42,116);
  v.forEach((z,i)=>{
   const y=182+i*74;
   label((i-2)*20+' ms',45,y);p.seg(164,y-8,164+447*z/.09,y-8,{w:18,a:i===best?1:.45});label(z.toFixed(4),640,y);
  });
  label('Delay of the second signal relative to the first',42,571);
  el('timingText').textContent='Peak at '+(best-2)*20+' ms. Both signals alone change cell 6 by 0.22 on arrival. The bars measure the departure from addition divided by 0.22. Negative delays send the second signal earlier.';
  return;
 }
 const v=recoveryData[id][k],orig=recoveryData.shift0[k],compare=mode==='shift';
 const top=Math.max(...v,...(compare?orig:[]))>15?28:15;
 const X=i=>115+i*4,Y=n=>490-310*n/top;
 label('Cell 6 recovery',40,62,43,true);
 label(compare?'Arm 4 contact   /   '+title:title+'   /   '+el('tolerance').selectedOptions[0].text,40,107,28);
 for(const n of top===15?[0,3,6,9,12,15]:[0,7,14,21,28]){
  label(n===28?'>540':String(n*20),35,Y(n)+7,22);p.seg(112,Y(n),758,Y(n),{a:.18});
 }
 recoveryData.beats.forEach((b,i)=>{
  if(i===0||recoveryData.beats[i-1]!==b){
   p.seg(X(i),172,X(i),490,{a:.32});label(String(b+1),X(i)+43,526,26);
  }
 });
 const line=(arr,a,w)=>p.line(arr.map((n,i)=>[X(i),Y(n)]),{a,w,seed:4});
 if(compare)line(orig,.4,9);
 line(v,.98,4);
 label('ms',35,147,23);label('Beat of the original jet pulse',198,583,28);
 if(compare){p.seg(275,143,330,143,{a:.4,w:9});label('Original',344,151,23);p.seg(516,143,571,143,{w:4});label('Selected',585,151,23);}
 el('timingText').textContent=v.filter(n=>n<=3).length+' of 160 starts recovered within 60 ms. '+(compare?'The pale line keeps the original contact timing. Try a fixed tolerance to see how much the changing solo response matters.':'Each start uses the same recorded background for its paired comparisons.');
}
el('viewTime').onchange=timeOptions;el('timeArm').onchange=el('tolerance').onchange=drawTime;timeOptions();
</script><script src="river-data.js"></script>
<script>
const riverPen=Pyro.kit(el('sourcePlot').getContext('2d'));
function drawRiver(){
 const p=riverPen,m=el('riverMode').value,s=+el('riverSite').value;
 const label=(v,x,y,size=25,bold=false)=>p.label(v,x,y,{size,bold});
 p.ground(800,600);
 label(s<0?'Which touch predicts the next?':'Two sources, one crossing',39,57,38,true);
 label(el('riverMode').selectedOptions[0].text+'   /   '+el('riverSite').selectedOptions[0].text,40,107,27);
 if(s<0){
   const X=i=>98+i*28,Y=v=>320-v*151;
   for(const v of [-1,0,1]){label(String(v),42,Y(v)+7);p.seg(90,Y(v),752,Y(v),{a:.35});}
   p.seg(420,151,420,479,{a:.6,w:3});
   label('First cue',131,210,24,true);label('Other cue',524,438,24,true);
   const v=riverData.kraken[m].curve;
   p.line(v.map((a,i)=>[X(i),Y(a)]),{w:4});
   v.forEach((a,i)=>p.knot(X(i),Y(a),5,.92));
   label('12 rounds',159,519);label('12 rounds',514,519);
   label('The reliable side switches at the centre.',56,569,27);
   el('riverReply').textContent='The prediction difference reached '+v[11].toFixed(2)+' before the switch. It changed sign after '+(1+v.slice(12).findIndex(a=>a<0))+' more rounds. Pooling the two learned inputs erased the difference.';
 }else{
   const a=riverData.switch[m][s];
   a.forEach((v,i)=>{
     const y=188+110*i;
     label(['Before the change','Old learning after the change','After more practice'][i],45,y,26,true);
     if(v>.0001)p.seg(45,y+35,45+1030*v,y+35,{w:16,a:.85});
     label(v<.0001?'<0.0001':v.toFixed(3),625,y+43);
   });
   label('Mean squared error   /   lower is better',45,540,28);
   el('riverReply').textContent=s?'Both sources now cross here almost every time. More practice helps, but a constant half guess scores 0.250.':'Here the two sources remain distinct even when the downstream routes merge.';
 }
}
el('riverMode').onchange=el('riverSite').onchange=drawRiver;drawRiver();
</script><script src="watch-data.js"></script><script src="watch.js"></script><script src="lag-data.js"></script><script src="lag.js"></script></body></html>
