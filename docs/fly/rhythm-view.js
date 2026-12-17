'use strict';
(()=>{
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
const P=Pyro.kit(ctx), {ink,tint}=Pyro;
const W=760,H=580,scale=1100;
const point=([x,y])=>[380-scale*y,245-scale*x];
let world=makeLampFlight(), paused=false, drag=-1;
const colors=['ember','ash'];
function lamp(p,i){
  const [x,y]=point(p), color=colors[i], age=world.ms-world.last[i];
  const glow=Math.max(0,1-age/80);
  ctx.save();ctx.translate(x,y);
  P.smudge(5,9,38,25,{a:.21});
  if(glow) P.smudge(0,0,66,66,{a:.72*glow,tint:color});
  for(let k=0;k<12;k++){
    ctx.rotate(Math.PI/6);
    P.curve([[-5,-13],[-12,-26],[1,-35],[11,-25],[5,-13]],{close:true,seed:k+11,fill:tint(color,.08+.26*glow),w:1.2});
    P.seg(0,-19,1,-29,{a:.55,w:1,seed:k});
    if(glow) P.seg(0,-39,0,-40-12*glow,{a:glow,w:1.7});
  }
  P.ball(0,0,17,{wash:tint(color,.31+.34*glow),n:28});
  P.label('AB'[i],0,7,{align:'center',size:22,bold:true});
  ctx.restore();
}
function insect(){
  const f=world.fly,[x,y]=point(f.p),yaw=Math.atan2(f.R[1][0],f.R[0][0]);
  ctx.save();ctx.translate(x,y);ctx.rotate(-yaw);
  P.smudge(9,15,34,48,{a:.29});
  P.scribble(8,19,17,{n:40,a:.14,flat:1.5});
  for(const s of [-1,1]){
    ctx.save();ctx.scale(s,1);
    for(const [k,leg] of [[[7,-9],[21,-16],[19,-27],[27,-32]],[[10,-3],[26,1],[32,-9],[40,-9]],[[8,7],[20,15],[23,31],[30,39]]].entries()){
      P.leg(leg,1.3,{seed:k+1});
      for(let j=0;j<3;j++)P.seg(leg[2][0]-j,leg[2][1]-j,leg[2][0]+3-j,leg[2][1]-4-j,{w:.75});
    }
    P.curve([[3,-22],[5,-33],[12,-37]],{w:1.7});
    P.knot(12,-37,1.5);
    ctx.restore();
  }
  P.ball(0,18,11,{ry:20,wash:tint('rust',.28)});
  for(let k=0;k<6;k++){
    const r=10-Math.abs(2-k)*1.3;
    P.curve([[-r,6+k*5],[0,11+k*5],[r,6+k*5]],{w:3,a:.85,seed:k});
  }
  P.ball(0,-1,13,{ry:15});
  P.scribble(0,0,11,{n:112});
  P.ball(0,-18,12,{ry:9});
  for(const s of [-1,1]){
    ctx.save();ctx.scale(s,1);
    P.ball(9,-19,6,{ry:8,wash:tint('ember',.64),n:40});
    const angle=Math.sin(world.ms*.081)*.23;
    P.smudge(28,12,35,17,{rot:.45,a:.17});
    ctx.rotate(angle);
    const wing=[[8,-5],[27,-4],[51,6],[59,18],[51,25],[31,22],[12,7],[8,-5]];
    P.curve(wing,{close:true,fill:'rgba(250,236,205,.49)'});
    P.nervous(wing,{w:1,a:.6});
    P.curve([[9,-4],[29,7],[52,21]],{w:1});
    P.line([[17,1],[34,2],[43,7],[54,10]],{w:.8});
    P.line([[33,3],[31,9],[26,19]],{w:.7});
    ctx.restore();
  }
  if(world.strength>.08){
    const [u,v]=world.cue;
    P.arrow(-v*38,-u*38,-v*83,-u*83,{col:tint('ember',.95),w:3,head:12});
  }
  ctx.restore();
}
function draw(){
  P.ground(W,H,17);
  for(const y of [15,474])P.thread([16,y],[744,y],{a:.55});
  for(const x of [16,744])P.thread([x,15],[x,474],{a:.5});
  P.trail(world.trail.map(point),{w:2.7,a:.83});
  world.lamps.forEach(lamp);
  insect();
  for(let i=0;i<2;i++){
    const y=510+i*38;
    P.label('AB'[i],24,y+6,{size:21,bold:true});
    P.thread([50,y],[533,y],{a:.45});
    for(const [t,l] of world.flashes){
      const x=533-(world.ms-t)*.38;
      if(l===i&&x>51)P.seg(x,y-10,x,y+10,{w:4,col:tint(colors[i],.93),seed:t});
    }
  }
  P.label('Rhythm',560,516,{size:21});
  P.label(Math.round(world.strength*100)+'%',735,516,{align:'right',size:21});
  P.thread([560,544],[735,544],{a:.55});
  P.hatch(560,536,175*world.strength,16,{gap:3,a:.9});
  $('height').value='Height '+(100*world.fly.p[2]).toFixed(1)+' cm';
  $('status').value=world.end || (world.ms/1000).toFixed(2)+' s';
}
new ResizeObserver(()=>{
  const d=Math.min(3,devicePixelRatio||1);
  canvas.width=Math.round(canvas.clientWidth*d);
  canvas.height=Math.round(canvas.clientHeight*d);
  ctx.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);draw();
}).observe(canvas);
function locationOf(e){
  const box=canvas.getBoundingClientRect();
  return [(e.clientX-box.left)*W/box.width,(e.clientY-box.top)*H/box.height];
}
function move(e){
  if(drag<0)return;
  const [x,y]=locationOf(e);
  world.lamps[drag]=[(245-Math.max(58,Math.min(430,y)))/scale,(380-Math.max(60,Math.min(700,x)))/scale,.2];
  draw();
}
canvas.onpointerdown=e=>{
  if(!e.isPrimary)return;
  const [x,y]=locationOf(e);
  if(y>475)return;
  const ds=world.lamps.map(p=>{const [a,b]=point(p);return Math.hypot(x-a,y-b)});
  drag=ds[0]<ds[1]?0:1;
  canvas.setPointerCapture(e.pointerId);
  move(e);
};
canvas.onpointermove=e=>{if(e.isPrimary)move(e)};
canvas.onlostpointercapture=()=>{drag=-1};
function mode(name){
  world.mode=name;
  for(const b of $('modes').children)b.setAttribute('aria-pressed',b.dataset.mode===name);
}
for(const b of $('modes').children)b.onclick=()=>mode(b.dataset.mode);
function pause(value){paused=value;$('pause').textContent=value?'Resume':'Pause'}
for (const [id,dz] of [['lift',.02],['lower',-.02]]) {
  $(id).onclick=()=>{
    if (!world.end) { world.fly.p[2]+=dz; draw(); }
  };
}
$('pause').onclick=()=>pause(!paused);
$('launch').onclick=()=>{world.launch();pause(false)};
$('hungry').onchange=()=>{world.hunger=Number($('hungry').checked)};
$('forget').onchange=()=>{world.forget=$('forget').checked};
$('gap').oninput=()=>{world.gap=+$('gap').value;$('timing').value=world.gap+' / '+(200-world.gap)+' ms'};
$('speed').onchange=()=>{world.speed=+$('speed').value};
$('reset').onclick=()=>{
  world=makeLampFlight();mode('A');pause(false);
  $('hungry').checked=true;
  $('speed').value='.35';$('gap').value=65;$('gap').oninput();$('forget').onchange();
};
let last=performance.now(),carry=0;
function frame(now){
  if(!paused){
    carry+=Math.min(65,now-last)*world.speed;
    while(carry>=1){world.step();carry--}
    draw();
  }
  last=now;requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
})();
