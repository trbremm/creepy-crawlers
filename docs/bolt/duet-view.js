import {duet, starts} from './duet.js';

const $=id=>document.getElementById(id);
const canvas=$('arena'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx);
const colors=['#185875','#a43d18'], names=['BOLT','SPRK+'];
let seed=11, poses=starts(seed), game, drag=null, debt=0, last=performance.now();
let paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
const point=e=>{
  const r=canvas.getBoundingClientRect();
  return [clamp(2*(e.clientX-r.left)/r.width,.1,1.9),clamp(1.5*(e.clientY-r.top)/r.height,.1,1.4)];
};
function restart(){
  game=duet(BoltTwin,TapLab,{poses,first:Number($('first').value),
    surface:$('surface').value,protocol:$('protocol').value});
  debt=0;
  $('case').textContent=seed===null?'Custom positions':'Starting layout '+seed;
  draw();
}
function draw(){
  pen.ground(960,720,7);
  for(let i=1;i<8;i++)pen.seg(i*120,0,i*120,720,{a:.11,ends:false});
  for(let i=1;i<6;i++)pen.seg(0,i*120,960,i*120,{a:.11,ends:false});
  if($('surface').value==='uneven'){
    for(let i=6;i<960;i+=12)for(let j=6;j<720;j+=12){
      const gain=Math.sin(17*i/480)*Math.cos(14*j/480);
      ctx.fillStyle=Pyro.ink(.13);
      ctx.beginPath();ctx.arc(i,j,1.65*(1+gain),0,7);ctx.fill();
    }
  }
  for(const w of game.waves){
    ctx.globalAlpha=Math.max(0,.8-w.radius*.34);
    pen.circle(w.pos[0]*480,w.pos[1]*480,w.radius*480,{w:3,col:colors[w.id],wob:.001});
    ctx.globalAlpha=1;
  }
  game.pair.forEach((p,i)=>{
    const col=colors[i], [x,y]=p.ball.pos.map(v=>v*480);
    if(p.trail.length>1){
      ctx.globalAlpha=.72;
      pen.line(p.trail.map(q=>q.map(v=>v*480)),{col,w:2.4,ends:false});
      ctx.globalAlpha=1;
    }
    pen.circle(poses[i][0]*480,poses[i][1]*480,10,{col,w:2});
    const angle=p.ball.th;
    pen.ball(x,y,18,{fill:'#f8eed3',w:2.5});
    pen.circle(x,y,14,{col,w:3});
    pen.ball(x+6*Math.cos(angle),y+6*Math.sin(angle),6,{fill:col});
    pen.arrow(x+19*Math.cos(angle),y+19*Math.sin(angle),x+35*Math.cos(angle),y+35*Math.sin(angle),{col,w:2.5});
    const sign=i===0?-1:1;
    pen.label(names[i],clamp(x+sign*48,48,910),clamp(y+sign*37,26,706),{align:'center',size:24,col,bold:true});
    $('note'+i).textContent=p.note;
    $('meter'+i).value=Math.min(1,p.strength);
    $('heard'+i).textContent=p.heard+' pairs heard · '+(p.heard?p.strength.toFixed(2)+' strength':'waiting');
    $('choice'+i).textContent=(p.verdict||'No comparison yet')+' · '+p.moves+' steps';
  });
  const state=game.status;
  $('status').textContent=state==='rest'?(game.separation<=.20?'They met!':'False meeting · too far apart'):
    state==='quiet'?'No reply':state==='limit'?'Search limit reached':paused?'Paused':'Trading knocks';
  $('apart').textContent=Math.round(100*game.separation)+' cm apart';
  $('time').textContent=game.seconds.toFixed(1)+' s';
  const cost=key=>game.pair.reduce((s,p)=>s+p.energy[key],0).toFixed(1);
  $('energy').textContent=cost('driveJoules')+' J drive · '+cost('supplyJoules')+' J total';
  $('steps').textContent=game.moves+' steps';
  $('pause').textContent=state!=='active'?'Again':paused?'Play':'Pause';
}
function tick(now){
  if(game.status==='active'&&!paused&&drag===null){
    debt+=Math.min(.1,(now-last)/1000)*Number($('speed').value);
    while(debt>=BoltTwin.dt&&game.status==='active'){game.step();debt-=BoltTwin.dt;}
    draw();
  }
  last=now;
  requestAnimationFrame(tick);
}
$('pause').onclick=()=>{
  if(game.status!=='active'){paused=false;restart();}
  else{paused=!paused;draw();}
};
$('reset').onclick=restart;
$('shuffle').onclick=()=>{seed=(seed??11)+7919;poses=starts(seed);restart();};
for(const id of ['protocol','surface','first'])$(id).onchange=restart;
$('odd').onclick=()=>{
  seed=14;poses=starts(seed);
  $('protocol').value='hold';$('surface').value='uneven';$('first').value='0';
  restart();
};
canvas.onpointerdown=e=>{
  const q=point(e);
  const i=game.pair.findIndex(p=>Math.hypot(p.ball.pos[0]-q[0],p.ball.pos[1]-q[1])<.14);
  if(i<0||drag!==null)return;
  drag=i;
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove=e=>{
  if(drag===null)return;
  const [x,y]=point(e),other=game.pair[1-drag].ball.pos;
  if(Math.hypot(x-other[0],y-other[1])<.12)return;
  seed=null;
  poses=game.pair.map(p=>[...p.ball.pos,p.ball.th]);
  poses[drag]=[x,y,poses[drag][2]];
  restart();
};
canvas.onlostpointercapture=()=>{drag=null;};
restart();
requestAnimationFrame(tick);
