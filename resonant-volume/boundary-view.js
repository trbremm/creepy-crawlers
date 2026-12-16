const fs=require('fs')
const {windows,waves}=require('./boundaries.json')
fs.mkdirSync('outputs',{recursive:true})
fs.writeFileSync('outputs/Boundaries.html',`<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Boundary study</title>
<style>
body{background:#713e27;color:#272a24;font:18px Georgia;margin:4vw}
main{max-width:780px;margin:auto;background:#fff2d6;padding:4vw;box-shadow:0 12px 30px #37180588}
h1{font-weight:400;margin:0}h2{font-weight:400;border-top:1px solid;padding-top:15px}
canvas{width:100%;display:block}input{accent-color:#933f24}input[type=range]{width:100%}
output{display:block;font:16px monospace;margin:14px 0;color:#833417}label{margin-right:20px}
</style>
<main><h1>Resonant Volume · Boundaries</h1>
<h2>How much can the receiver see?</h2>
Move through eleven square windows around the same point. The line joins measured samples of the mean drive. The dashed line marks zero.
<canvas id="area" width="900" height="210"></canvas>
<input id="size" aria-label="Window index" type="range" min="0" max="10" value="2">
<output id="result"></output>
<h2>When does the end matter?</h2>
<p>One impulse at sheet 8. Compare a free chain in <b style="color:#993e24">rust</b> with a closed ring in <b style="color:#146865">teal</b>. Switch to the whole stack and watch the traces coincide.</p>
<label><input type="checkbox" id="weak">Weak link</label>
<label><input type="checkbox" id="all">Whole stack</label>
<canvas id="wave" width="900" height="270"></canvas>
<input id="time" aria-label="Time index" type="range" min="0" max="320" value="192">
<output id="reading"></output>
<small>Displacement over 40 simulation units · 33 sheets · 64 integration steps per unit</small></main>
<script>
const W=${JSON.stringify(windows.slice(-12,-1))},D=${JSON.stringify(waves.slice(4).map(w=>w.trace))}
const el=id=>document.getElementById(id)
function plot(id,sets,idx,lo,hi){
 const c=el(id),g=c.getContext('2d'),y=v=>12+(hi-v)/(hi-lo)*(c.height-24)
 g.clearRect(0,0,900,c.height)
 g.setLineDash([6,6]);g.strokeStyle='#857967';g.lineWidth=1;g.beginPath();g.moveTo(0,y(0));g.lineTo(900,y(0));g.stroke();g.setLineDash([])
 sets.forEach((s,k)=>{
   g.lineWidth=3;g.strokeStyle=g.fillStyle=k?'#146865':'#993e24'
   g.beginPath();s.forEach(([a,b])=>g.lineTo(10+880*a,y(b)));g.stroke()
   const [a,b]=s[idx];g.beginPath();g.arc(10+880*a,y(b),7,0,Math.PI*2);g.fill()
 })
}
function draw(){
 const i=+el('size').value,j=+el('time').value,k=el('weak').checked?2:0,m=el('all').checked?4:1
 plot('area',[W.map(p=>[p.h/.8,p.drive])],i,-.15,.3)
 el('result').textContent='Half-width '+W[i].h+'  ·  Drive '+W[i].drive.toFixed(5)+' cycles/s'
 plot('wave',D.slice(k,k+2).map(s=>s.map(p=>[p[0]/40,p[m]])),j,-.85,.1)
 el('reading').textContent='Time '+j/8+'  ·  Free minus ring '+(D[k][j][m]-D[k+1][j][m]).toFixed(6)
}
document.oninput=draw
draw()
if(location.hash==='#test'){
 el('size').value=4;el('size').dispatchEvent(new Event('input',{bubbles:true}))
 if(!el('result').textContent.includes('0.10509'))throw Error()
 el('weak').click()
 if(!el('reading').textContent.includes('-0.190672'))throw Error()
 el('all').click()
 if(el('reading').textContent.includes('0.000000'))document.title='PANEL PASS'
}
</script>`)
