<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:0 5% 28px;max-width:1000px;font-size:16.5px;line-height:1.5}
h1{font:700 clamp(32px,6vw,54px)/1.05 var(--serif);margin:6px 0}small{letter-spacing:.16em;color:var(--sea);font-weight:700}
p{color:var(--mute);margin:8px 0 18px;max-width:70ch}button,select{font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:7px 14px;margin:3px 4px 3px 0;max-width:100%}
button{cursor:pointer}button:hover{border-color:var(--acc);color:var(--acc)}svg{background:radial-gradient(ellipse at 50% 45%,#efdcb2 35%,#dcc193 100%);border-radius:12px;width:100%;display:block;margin:16px 0;filter:url(#pyro-wobble)}
#verdict{font-size:1.22rem;font-weight:600}.a{color:var(--sea)}.b{color:var(--ember)}.c{color:var(--plum)}#meta{font-variant-numeric:tabular-nums}h2{margin-top:36px}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<small>BOLT &nbsp; / &nbsp; SIMULATION LEAD</small><h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<select id="trial" aria-label="Recorded trial"></select>
<select id="act" aria-label="Action"><option value="move">@@AG:fields:option@@</option><option value="rock">@@AG:fields:option-2@@</option><option value="wait">@@AG:fields:option-3@@</option></select>
<button id="miss">@@AG:fields:button@@</button><button id="next">@@AG:fields:button-2@@</button>
<svg id="map" viewBox="0 0 760 345" role="img" aria-label="Overhead view of two listening positions, vibration axes, and true source"></svg>
<div id="verdict"></div><p id="meta"></p>
<p><b class="a">First axis</b> · <b class="b">Second axis</b> · <b class="c">Actual source ✦</b> · Each grid square is 10 cm. A missing line means insufficient evidence. The source is shown only for scoring.</p>
<p>@@AG:fields:p-2@@</p>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@</p>
<svg id="plot" viewBox="0 0 760 225" role="img" aria-label="Pitch traces after a simulated kick"></svg>
<p>@@AG:fields:p-4@@ &nbsp; <b class="a">Mint · fast local reference</b> &nbsp; <b class="b">Orange · learned remote</b></p>
<p>@@AG:fields:p-5@@</p>
<script>
const data=@@AG:measurements:trials@@;
const el=id=>document.getElementById(id), sel=el('trial'), action=el('act');
const mint='#2f6e78', orange='#b4461a', grey='#6b4c33';   // sea and ember washes, burnt ink (docs/style/SITE.md)
const line=(x,y,u,v,color,width=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+'" stroke-width="'+width+'"/>';
const label=(x,y,t,c)=>'<text x="'+x+'" y="'+y+'" font-size="15" fill="'+c+'">'+t+'</text>';
const dot=(x,y,c)=>'<circle cx="'+x+'" cy="'+y+'" r="9" fill="'+c+'" stroke="#3a2210" stroke-width="3"/>';
data.trials.forEach((r,i)=>sel.add(new Option(r.seed+' · '+r.interval*1000+' ms · '+(r.grip==='0.45'?'normal':'slick'),i)));
function render(){
 const r=data.trials[sel.selectedIndex], a=r[action.value], y=230-a.y*500;
 let s='';
 for(let x=30;x<760;x+=50)s+=line(x,0,x,345,'rgba(58,34,21,.18)',1);
 for(let k=30;k<345;k+=50)s+=line(0,k,760,k,'rgba(58,34,21,.18)',1);
 function axis(angle,h,c){
   if(angle===null)return;
   const u=800*Math.cos(angle),v=800*Math.sin(angle);
   s+=line(380-u,h+v,380+u,h-v,c,2.5);
 }
 axis(r.first.axis,230,mint);axis(a.second.axis,y,orange);
 s+=line(380,230,380,y,'white',3)+dot(380,230,mint)+dot(380,y,orange);
 const x=380+500*r.source[0],h=230-500*r.source[1];
 s+='<path d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4Z" transform="translate('+x+' '+h+')" fill="#7a3d5c"/>';
 s+=label(18,24,'LEFT',grey)+label(692,24,'RIGHT',grey);
 el('map').innerHTML=s;
 el('verdict').textContent=a.guess?(a.guess>0?'Right':'Left')+' side · '+(a.outcome==='right'?'correct':'wrong'):'Unresolved';
 el('meta').textContent=(r.first.request?'Attention requested':'No attention request')+' · '+(100*a.y).toFixed(2)+' cm traveled · '+(r.interval*1000)+' ms sampling';
}
sel.onchange=action.onchange=render;
el('next').onclick=()=>{sel.selectedIndex=(sel.selectedIndex+1)%data.trials.length;render()};
el('miss').onclick=()=>{sel.selectedIndex=data.trials.findIndex(r=>r.move.outcome==='wrong');action.value='move';render()};
sel.selectedIndex=data.trials.findIndex(r=>r.move.outcome==='right'); render();
const max=Math.ceil(Math.max(...Object.values(data.angles).flat().map(Math.abs)));
let p='';
for(const k of [-max,0,max])p+=line(55,105-83*k/max,733,105-83*k/max,'rgba(58,34,21,.3)',1)+label(10,110-83*k/max,k+'°',grey);
for(const [j,c] of [grey,mint,orange].entries()){
 const points=Object.values(data.angles)[j].map((v,i)=>(55+678*i/399)+','+(105-83*v/max)).join(' ');
 p+='<polyline fill="none" stroke="'+c+'" stroke-width="2.4" points="'+points+'"/>';
}
el('plot').innerHTML=p+label(55,213,'0 s',grey)+label(382,213,'1 s',grey)+label(710,213,'2 s',grey);
</script>