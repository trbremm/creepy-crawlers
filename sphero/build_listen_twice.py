"""Build an offline viewer from saved trials without rerunning or selecting a model."""
from pathlib import Path
import json
from rocking import evaluate,worlds
import numpy as np
root=Path(__file__).parent
def load(name):
    return json.loads((root/'results'/f'{name}-v1.json').read_text())
data=load('investigate')
model=load('balance-reflex')[0]
body=worlds(908721,240)
data['angles']={}
for mode in ['passive','local','remote']:
    w=np.array([model['weights']]) if mode=='remote' else None
    trace=evaluate(body,mode,w,True)[2]
    data['angles'][mode]=[round(r[3]*180/np.pi,4) for r in trace]
html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BOLT Â· Listen twice</title>
<style>
*{box-sizing:border-box}body{background:#101b24;color:#edf5f8;margin:0 auto;padding:28px 5%;max-width:1000px;font:16px/1.5 system-ui}
h1{font-size:clamp(30px,6vw,54px);letter-spacing:-.045em;margin:6px 0}small{letter-spacing:.16em;color:#72dcca}
p{color:#b8cbd8;margin:8px 0 18px}button,select{font:inherit;background:#223847;color:inherit;border:1px solid #527080;border-radius:6px;padding:8px;margin:3px 4px 3px 0;max-width:100%}
button{cursor:pointer}button:hover{border-color:#72dcca}svg{background:#142734;border-radius:12px;width:100%;display:block;margin:16px 0}
#verdict{font-size:1.22rem;font-weight:600}.a{color:#74e1ce}.b{color:#ffa876}.c{color:#c0a2ff}#meta{font-variant-numeric:tabular-nums}h2{margin-top:36px}
</style>
<small>BOLT &nbsp; / &nbsp; SIMULATION LEAD</small><h1>Listen twice</h1>
<p>A knock leaves a line with two possible ends. Change the movement between knocks to see whether a second line gives the ball a direction.</p>
<select id="trial" aria-label="Recorded trial"></select>
<select id="act" aria-label="Action"><option value="move">Move across</option><option value="rock">Rock</option><option value="wait">Wait</option></select>
<button id="miss">Show the wrong turn</button><button id="next">Next trial</button>
<svg id="map" viewBox="0 0 760 345" role="img" aria-label="Overhead view of two listening positions, vibration axes, and true source"></svg>
<div id="verdict"></div><p id="meta"></p>
<p><b class="a">First axis</b> Â· <b class="b">Second axis</b> Â· <b class="c">Actual source âœ¦</b> Â· Each grid square is 10 cm. A missing line means insufficient evidence. The source is shown only for scoring.</p>
<p>Across 144 simulated pairs the move condition gave 83 correct sides, one wrong and 60 unresolved. Waiting and rocking stayed below the readerâ€™s minimum displacement of 1 mm.</p>
<h2>How much does the body rock?</h2>
<p>One matched kick from the separate balance exam. Pitch in degrees over two seconds. The remote neuron uses seed 11. The local rule has ideal angular velocity and updates every 5 ms.</p>
<svg id="plot" viewBox="0 0 760 225" role="img" aria-label="Pitch traces after a simulated kick"></svg>
<p>Grey Â· passive &nbsp; <b class="a">Mint Â· fast local reference</b> &nbsp; <b class="b">Orange Â· learned remote</b></p>
<p>These are assumed dynamics. The local rule is a simulation proxy for comparison. No BOLT hardware was measured.</p>
<script>
const data=PAYLOAD;
const el=id=>document.getElementById(id), sel=el('trial'), action=el('act');
const mint='#74e1ce', orange='#ffa876', grey='#9ab2c5';
const line=(x,y,u,v,color,width=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+'" stroke-width="'+width+'"/>';
const label=(x,y,t,c)=>'<text x="'+x+'" y="'+y+'" font-size="15" fill="'+c+'">'+t+'</text>';
const dot=(x,y,c)=>'<circle cx="'+x+'" cy="'+y+'" r="9" fill="'+c+'" stroke="#122635" stroke-width="3"/>';
data.trials.forEach((r,i)=>sel.add(new Option(r.seed+' Â· '+r.interval*1000+' ms Â· '+(r.grip==='0.45'?'normal':'slick'),i)));
function render(){
 const r=data.trials[sel.selectedIndex], a=r[action.value], y=230-a.y*500;
 let s='';
 for(let x=30;x<760;x+=50)s+=line(x,0,x,345,'#27414f',1);
 for(let k=30;k<345;k+=50)s+=line(0,k,760,k,'#27414f',1);
 function axis(angle,h,c){
   if(angle===null)return;
   const u=800*Math.cos(angle),v=800*Math.sin(angle);
   s+=line(380-u,h+v,380+u,h-v,c,2.5);
 }
 axis(r.first.axis,230,mint);axis(a.second.axis,y,orange);
 s+=line(380,230,380,y,'white',3)+dot(380,230,mint)+dot(380,y,orange);
 const x=380+500*r.source[0],h=230-500*r.source[1];
 s+='<path d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4Z" transform="translate('+x+' '+h+')" fill="#c0a2ff"/>';
 s+=label(18,24,'LEFT',grey)+label(692,24,'RIGHT',grey);
 el('map').innerHTML=s;
 el('verdict').textContent=a.guess?(a.guess>0?'Right':'Left')+' side Â· '+(a.outcome==='right'?'correct':'wrong'):'Unresolved';
 el('meta').textContent=(r.first.request?'Attention requested':'No attention request')+' Â· '+(100*a.y).toFixed(2)+' cm traveled Â· '+(r.interval*1000)+' ms sampling';
}
sel.onchange=action.onchange=render;
el('next').onclick=()=>{sel.selectedIndex=(sel.selectedIndex+1)%data.trials.length;render()};
el('miss').onclick=()=>{sel.selectedIndex=data.trials.findIndex(r=>r.move.outcome==='wrong');action.value='move';render()};
sel.selectedIndex=data.trials.findIndex(r=>r.move.outcome==='right'); render();
const max=Math.ceil(Math.max(...Object.values(data.angles).flat().map(Math.abs)));
let p='';
for(const k of [-max,0,max])p+=line(55,105-83*k/max,733,105-83*k/max,'#425967',1)+label(10,110-83*k/max,k+'Â°',grey);
for(const [j,c] of [grey,mint,orange].entries()){
 const points=Object.values(data.angles)[j].map((v,i)=>(55+678*i/399)+','+(105-83*v/max)).join(' ');
 p+='<polyline fill="none" stroke="'+c+'" stroke-width="2.4" points="'+points+'"/>';
}
el('plot').innerHTML=p+label(55,213,'0 s',grey)+label(382,213,'1 s',grey)+label(710,213,'2 s',grey);
</script>"""
(root.parent/'docs/bolt/listen-twice.html').write_text(html.replace('PAYLOAD',json.dumps(data,separators=(',',':'))),encoding='utf8')
