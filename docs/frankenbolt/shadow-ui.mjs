// Bundled offline by pandora.shadow_page. Replaying inputs also restores the twin's integrator.
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx);
ctx.scale(2,2);
const seed=701, zoom=545;
let board,pair,variant,delay,history=[],saved,paused=false,view=null,hand=null,age=0;
let originRest,inputs=[],outcome='',manual=false,large=false,note='',rng;
const meanValue=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
let released=false;
document.querySelector('[data-material]').addEventListener('materialclear',()=>{released=true;});
function start(rests){
  released=false;
  originRest=rests;
  rng=random(seed*883);
  pair=rests.map(rest=>habitat(board,seed,rest,.35,30));
  inputs=[];history=[];view=null;hand=null;outcome='';age=0;
  $('genes').textContent=JSON.stringify(specimens.cards[variant],null,2);
  $('lineage').textContent=note;
}
function growPair(){
  variant=+$('gene').value;delay=+$('delay').value;
  board=specimens.boards[variant];
  note='Seed 701 · '+board.body.tag*1000+' ms · delay '+delay/10+' s\n16 shadows and 16 brakes each';
  const long=$('long').checked;
  note+=long?' · extended shade':' · brief shade';
  start([true,false].map(flag=>(long?extended:childhood)(board,seed,flag,delay).brain.rest));
  resumeLive();stepLive();
}
function advance(input){
  if(input.clear) pair.forEach(h=>Object.assign(h.brain,birth(board,seed,h.brain.rest)));
  const frames=pair.map((h,i)=>{
    if(input.released) HyperBench.forget(h.brain.strain);
    if(!input.freeze) HyperBench.springs(h.brain,board.material.contraction);
    const shadow=input.hand?.[i];
    const frame=h.tick({lamp:input.lamp,noise:input.noise,shadow,depth:shadow ? .65 : 0,grip:input.age===12&&!!shadow},
      {freeze:input.freeze});
    return {...frame,shadow,state:structuredClone(h.brain)};
  });
  if(input.hand&&input.age===12) outcome=frames.map((f,i)=>(i?'B':'A')+(f.caught?' held':' clear')+' · '+Math.round(f.clearance*100)+' cm').join('     ');
  inputs.push(input);history.push({frames,outcome,age:input.age});
  if(history.length>600) history.shift();
}
function stepLive(clear=false){
  const noise=$('quiet').checked?0:2*rng()-1;
  advance({hand,age,noise,lamp:+$('lamp').value,freeze:$('freeze').checked,clear,released});
  released=false;
  if(hand&&++age>16) hand=null;
  render();
}
function resumeLive(){
  view=null;paused=false;$('pause').textContent='Pause';
}
function reach(dx=0,dy=0){
  resumeLive();age=0;outcome='';
  hand=pair.map(h=>{const [x,y]=h.position();return [x+dx,y+dy];});
}
function pointer(e){
  const box=canvas.getBoundingClientRect();
  const x=(e.clientX-box.left)*760/box.width,y=(e.clientY-box.top)*540/box.height%270;
  if(large||x>500)return;
  reach((x-250)/zoom,(y-143)/zoom);
}
canvas.onpointerdown=e=>{manual=true;canvas.setPointerCapture(e.pointerId);pointer(e);};
canvas.onpointermove=e=>{if(manual)pointer(e);};
canvas.onlostpointercapture=()=>manual=false;

function drawHand(x,y){
  ctx.save();ctx.translate(x,y);
  pen.smudge(0,0,136,136,{a:.6});
  pen.circle(0,0,60,{w:1.6,a:.6});
  const outline=[[-32,-165],[-41,-95],[-62,-49],[-63,-17],[-53,-12],[-40,-35],
    [-39,9],[-30,16],[-24,9],[-20,-21],[-17,22],[-7,26],[0,18],[1,-15],
    [6,17],[16,21],[22,14],[22,-23],[29,2],[38,6],[44,0],[46,-55],[30,-100],[32,-165]];
  pen.hatchPoly(outline,{a:.32,spacing:4});pen.nervous(outline,{w:1.7});
  ctx.restore();
}
function cloud(s,cx,cy,r){
  const pts=board.geometry.xyz.map(([x,y,z])=>[cx+r*(x+.28*(z-1.6)),cy+r*(y*.7+.54*(z-1.6))]);
  board.bonds.forEach(([i,j],k)=>{
    const retained=s.rest[k]/.06, elastic=Math.min(1,s.strain[k]/.1);
    ctx.strokeStyle=elastic>.12?Pyro.tint('ash',.35+.6*elastic):Pyro.tint('ember',.09+.9*retained);
    ctx.lineWidth=.6+retained*2+elastic*2;
    ctx.beginPath();ctx.moveTo(...pts[i]);ctx.lineTo(...pts[j]);ctx.stroke();
  });
  pts.forEach(([x,y],i)=>pen.ball(x,y,2+Math.min(7,Math.abs(s.activity[i])*16),
    {wash:Pyro.tint(s.activity[i]>0?'ember':'ash',.5),seed:i}));
}
function render(){
  const idx=view??history.length-1, item=history[idx];
  if(!item)return;
  pen.ground(760,540,41);
  const metrics=[];
  item.frames.forEach(({position,action,light,state:s,shadow,restrained},i)=>{
    ctx.save();ctx.translate(0,i*270);ctx.beginPath();ctx.rect(0,0,760,270);ctx.clip();
    const toScreen=([x,y])=>[250+(x-position[0])*zoom,143+(y-position[1])*zoom];
    if(!large){
      for(let k=0;k<10;k++){
        const x=(k*55-position[0]*zoom%55);
        pen.seg(x,0,x,270,{a:.09});pen.seg(0,x,490,x,{a:.09});
      }
      pen.trail(history.slice(Math.max(0,idx-39),idx+1).map(h=>toScreen(h.frames[i].position)),{w:4,a:.7});
      if(shadow)drawHand(...toScreen(shadow));
      pen.smudge(255,154,38,19);pen.ball(250,143,20,{wash:Pyro.tint(i?'ash':'ember',.28)});
      pen.nervous([[231,139],[240,143],[253,144],[269,138]]);
      for(const x of [243,257]) pen.ball(x,135,2.7,{wash:Pyro.ink(.9)});
      pen.arrow(250,143,250+action.speed*310*Math.cos(action.heading),143+action.speed*310*Math.sin(action.heading));
      pen.seg(488,12,488,258,{a:.45});pen.seg(25,232,25+.1*zoom,232);
      pen.label('10 cm',25,253,{size:16});
    }
    cloud(s,large?380:622,139,large?112:81);
    pen.label(i?'B   /   Unrelated':'A   /   Paired',20,31,{size:23,bold:true});
    pen.label((restrained?'Held  ·  ':'')+light.toFixed(1)+' light  /  '+(100*action.speed).toFixed(1)+' cm/s',large?520:260,250,{size:17});
    pen.label('Memory   '+(100*meanValue(s.rest)/.06).toFixed(1)+'%',large?554:545,30,{size:18});
    metrics.push((i?'B':'A')+'   pulse '+s.dose.toFixed(2)+' · response '+s.prediction.toFixed(2)+'\n    '+s.rest.filter(v=>v>=.06).length+' / '+s.rest.length+' bonds saturated');
    ctx.restore();
  });
  pen.nervous([[0,269],[375,270],[760,269]]);
  $('metrics').textContent=metrics.join('\n');
  $('event').textContent=item.outcome||(item.frames[0].shadow?'Closing in '+((12-item.age)/10).toFixed(1)+' s':'A and B · tracking each ball');
  $('scrub').max=history.length-1;$('scrub').value=idx;
  $('time').textContent=view===null?'Live':((idx-history.length+1)/10).toFixed(1)+' s';
  $('level').textContent=$('lamp').value;
}
$('pause').onclick=()=>{if(paused)resumeLive();else{paused=true;$('pause').textContent='Resume';}};
$('reach').onclick=()=>reach();
$('interrupt').onclick=()=>{hand=null;outcome='Hand lifted';};
$('dim').onclick=()=>{$('lamp').value=+$('lamp').value>35?21:60;resumeLive();};
$('lamp').oninput=resumeLive;
$('anatomy').onclick=()=>{large=!large;$('anatomy').textContent=large?'Show habitat':'Magnify tissue';render();};
$('grow').onclick=growPair;
$('clear').onclick=()=>{resumeLive();stepLive(true);};
$('birth').onclick=()=>{note='Newborn pair · '+board.body.tag*1000+' ms';start([null,null]);resumeLive();stepLive();};
$('scrub').oninput=()=>{paused=true;view=+$('scrub').value;$('pause').textContent='Resume';render();};
$('live').onclick=resumeLive;
$('save').onclick=()=>{
  saved=structuredClone({originRest,inputs,released,hand,age,variant,delay,note,lamp:$('lamp').value,freeze:$('freeze').checked,quiet:$('quiet').checked});
  $('restore').disabled=false;
};
$('restore').onclick=()=>{
  variant=saved.variant;delay=saved.delay;board=specimens.boards[variant];note=saved.note;
  $('gene').value=variant;$('delay').value=delay;$('lamp').value=saved.lamp;$('freeze').checked=saved.freeze;
  $('quiet').checked=saved.quiet;
  start(saved.originRest);saved.inputs.forEach(input=>{if(input.noise!==0)rng();advance(input);});hand=saved.hand;age=saved.age;released=saved.released;
  paused=true;$('pause').textContent='Resume';render();
};
growPair();
setInterval(()=>{if(!paused)stepLive();},100);
