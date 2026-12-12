import {replay} from './light-loop.js';
import {pool} from './mood-memory.js';

const $=id=>document.getElementById(id);
const pen=Pyro.kit($('room').getContext('2d')),chart=Pyro.kit($('light').getContext('2d'));
const blue='#185875',amber='#a84215',ink='#302317',red='#b41932';
let seed=251,room,project,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
let index=paused?300:0;

function reset(){
  const drift=Number($('drift').value);
  $('rate').textContent=drift+'°';
  room=replay({seed,scene:$('scene').value,drift},$('mode').value);
  const pts=[[0,0],[5,4],...room.path.flatMap(f=>[f.pos,f.raw,f.fixed])];
  const ranges=[0,1].map(i=>{
    const v=pts.map(p=>p[i]);
    return [Math.min(...v),Math.max(...v)];
  });
  const [[l,r],[t,b]]=ranges,scale=Math.min(830/(r-l),580/(b-t));
  project=([x,y])=>[450+(x-(l+r)/2)*scale,325+(y-(t+b)/2)*scale];
  render();
}

function floor({off,dark,sun,extra,daylight}){
  pen.ground(900,650,3);
  const [left,top]=project([0,0]),[right,bottom]=project([5,4]);
  const ctx=pen.ctx;
  if(dark||daylight){
    ctx.save();
    if(dark){
      ctx.fillStyle='#19234460';
      ctx.fillRect(left,top,right-left,bottom-top);
    }
    const light=ctx.createLinearGradient(left,0,right,0);
    light.addColorStop(0,'#fffada');
    light.addColorStop(1,sun?'#fffada33':'#fffada');
    ctx.fillStyle=light;
    ctx.globalAlpha=sun||daylight/500;
    ctx.fillRect(left,top,right-left,bottom-top);
    ctx.restore();
  }
  const edge=(a,b,w=1)=>pen.seg(...project(a),...project(b),{w,a:w===1 ? .15 : .7,ends:false});
  for(let x=0;x<=5;x++)edge([x,0],[x,4],x===0||x===5?3:1);
  for(let y=0;y<=4;y++)edge([0,y],[5,y],y===0||y===4?3:1);
  if($('scene').value==='uniform')return;
  const sources=extra?[...room.lamps,room.extraLamp]:room.lamps;
  sources.forEach((lamp,i)=>{
    const [x,y]=project(lamp);
    if(dark||(off&&i===0)){
      pen.seg(x-10,y-10,x+10,y+10,{col:red,w:4});
      pen.seg(x-10,y+10,x+10,y-10,{col:red,w:4});
      return;
    }
    const c=pen.ctx,r=lamp[2]*.48,g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'#ffb81b99');g.addColorStop(1,'#ffbb2200');
    c.save();c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore();
    pen.ball(x,y,11,{fill:'#fff6ac',w:2});
    for(let j=0;j<8;j++){
      const dx=Math.cos(j*Math.PI/4),dy=Math.sin(j*Math.PI/4);
      pen.seg(x+16*dx,y+16*dy,x+24*dx,y+24*dy,{col:amber,w:2,ends:false});
    }
  });
}

function render(){
  const frames=room.path.slice(0,index+1),f=frames.at(-1);
  const hits=frames.filter(v=>v.match!==undefined);
  floor(f);
  for(const [key,col,r] of [['pos',ink,13],['raw',amber,10],['fixed',blue,7]]){
    if(index)pen.line(frames.map(v=>project(v[key])),{col,w:4,ends:false,wob:0});
    pen.ball(...project(f[key]),r,{fill:col,w:1});
  }
  for(const v of hits)pen.circle(...project(v.fixed),6,{col:v.alias?red:blue,w:3});
  if(f.match!==undefined){
    const target=project(room.path[f.match].pos),col=f.alias?red:blue;
    pen.seg(...project(f.pos),...target,{col,w:3});
    pen.circle(...target,17,{col,w:4});
  }
  chart.ground(520,150,2);
  for(const pass of new Set([0,f.pass])){
    const start=pass*100;
    const scale=132/Math.max(825,...frames.map(v=>v.reading.lux));
    const points=frames.slice(start, start+101).map((v,i)=>[10+i*5,142-v.reading.lux*scale]);
    if(points.length>1)chart.line(points,{col:pass?blue:amber,w:3,wob:0,ends:false});
  }
  $('step').value=index;
  $('pause').textContent=index===300?'Again':paused?'Play':'Pause';
  $('pass').textContent=['Pass 1 · Survey','Pass 2 · Return','Pass 3 · Return'][f.pass];
  $('case').textContent='Room seed '+seed+' · Sample '+index+'/300';
  $('raw').textContent='Drift · '+Math.round(100*f.before)+' cm';
  $('fixed').textContent='Corrected · '+Math.round(100*f.error)+' cm';
  $('lux').textContent=Math.round(f.reading.lux)+' lx';
  const lamps=f.dark?0:f.off?2:f.extra?4:3;
  $('conditions').textContent=$('scene').value==='uniform'?'Uniform lighting':
    $('scene').value==='cloud'&&f.pass===1?(f.sun<1?'Cloud shadow':'Open sky')+' · +'+Math.round(f.daylight)+' lx':
    lamps+' lamps · '+(f.sun?(f.dark?'Window only':index<120?'Dawn':index<150?'Morning':index===150?'Noon':index>=180?'Dusk':'Afternoon')+
      ' · +'+Math.round(f.daylight)+' lx':f.daylight?'Diffuse +100 lx':'Night');
  $('guess').textContent=!f.pass?'Recording':f.nomination===undefined?'—':f.feeling?.calls===0?'No search':
    f.nomination<0?'Unfamiliar':'#'+f.nomination+(f.match===undefined?' · held':' · used');
  $('count').textContent=hits.length;
  const percent=x=>Math.round(x*100)+'%';
  const mood=$('mode').value==='mood',feeling=f.feeling;
  const learned=['pascal','recent','equal','zeta','harmonic'].includes($('mode').value);
  $('levels').hidden=!learned;
  if(learned)showLevels(frames);
  $('compare').textContent=learned?'Compare scripted mood':mood?'Compare learned mood':'Try learned mood';
  $('mind').hidden=!learned&&!['mood','reactive'].includes($('mode').value);
  if(!$('mind').hidden){
    $('action').textContent=feeling?.action??(f.pass?'Gathering samples':'Surveying');
    $('work').textContent=frames.reduce((n,v)=>n+(v.feeling?.calls??0),0)+' survey scans';
    const values=feeling?.state??[0,0,0];
    document.querySelectorAll('#votes b').forEach((el,i)=>el.textContent=percent(values[i]));
    document.querySelectorAll('#strip i').forEach((el,i)=>el.style.width=percent(values[i]));
    $('reason').textContent=!feeling?'The first comparison needs twelve new samples.':
      feeling.learned?learnedReason(feeling):
      feeling.dim?'Below the simulated sensor floor. Relying on motion alone.':
      !feeling.calls?'Skipping this search. Travel still accumulates.':
      feeling.action==='Resting'?'No clear pattern yet. Checking again in three samples.':
      !feeling.settled?'Waiting for a match that agrees with recent travel.':
      feeling.action==='Familiar'?'Checking the original light trail against the new search.':
      'Estimated brightness shift '+Math.round(feeling.offset)+' lx. Comparing the shape of the trail.';
  }
  $('gains').textContent=f.decision?.use?
    percent(f.decision.position)+' / '+percent(f.decision.heading):'—';
  $('bad').textContent=hits.filter(v=>v.alias).length;
  $('message').textContent=f.alias?'False match. The red ring marks the place BOLT thinks it revisited at survey sample '+f.match+'. Switch to fixed lights to compare this instant.':
    !f.pass?'The ball is recording its first route. Both estimates drift together.':
    f.decision&&!f.decision.use?'The recognizer suggested survey sample '+f.nomination+'. The ball kept its current estimate.':
    f.off?'One lamp has gone dark. Can the ball tell that the room changed?':
    mood&&seed===220174&&index===187&&$('scene').value==='day'?'A match at dusk looks plausible but disagrees with recent travel. Choose “A mistake at dusk” to see the earlier controller.':
    'Rings on the blue route mark corrections. Red marks a match more than 40 cm away from the actual place.';
}

function showLevels(frames){
  const n=Math.min(8,frames.slice(0,-1).filter(v=>v.feeling?.calls).length);
  const kind=$('mode').value,zeta=kind==='zeta';
  $('focus').style.display=zeta?'block':'none';
  const factor=zeta?Number($('factor').value):1;
  const key=[kind,n,factor].join('/');
  if($('ages').dataset.key===key)return;
  $('ages').dataset.key=key;
  const weights=n?pool(Array.from({length:n},(_,i)=>
    Array.from({length:n},(_,j)=>Number(i===j))),kind):[];
  $('ages').replaceChildren(...weights.map((w,i)=>{
    const bar=document.createElement('div'),stem=document.createElement('span');
    stem.style.height=Math.round(w*120)+'px';
    if((i+1)%factor)bar.className='other';
    bar.append(Math.round(w*100)+'%',stem,String(i+1));
    return bar;
  }));
  $('levelNote').textContent=!n?'Waiting for the first search.':
    zeta?'Each age gets a contribution from every level that divides it.':'Weights used for the next search choice.';
}

function learnedReason(f){
  if(!f.calls)return 'The learned policy skipped this search. Motion still updates the estimate.';
  if(f.proposed===undefined)return 'The selected search found no candidate.';
  if(f.index<0)return 'The second network held back survey sample '+f.proposed+'.';
  return 'Sent sample '+f.index+' to the trust controller'+
    (f.adjusted?' after removing a shift of '+Math.round(f.offset)+' lx.':'.');
}

function restart(){index=0;paused=false;render();}
$('restart').onclick=restart;
$('pause').onclick=()=>{if(index===300)return restart();paused=!paused;render();};
$('step').oninput=e=>{index=Number(e.target.value);paused=true;render();};
for(const id of ['scene','mode','drift'])$(id).oninput=reset;
$('new').onclick=()=>{seed+=97;reset();};
function incident(sample){
  if(!['trust','learned','trail'].includes($('mode').value))$('mode').value='trust';
  seed=1609;index=sample;paused=true;
  $('scene').value='outage';$('drift').value=12;reset();
}
$('failure').onclick=()=>incident($('mode').value==='trail'?124:119);
$('recover').onclick=()=>{
  if(!['day','cloud','dark','window','extra','diffuse','permanent'].includes($('scene').value))return incident(211);
  if($('scene').value==='permanent')$('scene').value='extra';
  reset();
  const first=room.path.findIndex(f=>f.pass===2&&f.match!==undefined);
  index=first<0?300:first;paused=true;render();
};
$('dusk').onclick=()=>{
  seed=220174;index=187;paused=true;
  $('scene').value='day';$('mode').value='trust';$('drift').value=12;reset();
};
$('compare').onclick=()=>{
  paused=true;
  $('mode').value=['pascal','recent','equal','zeta','harmonic'].includes($('mode').value)?'mood':'pascal';
  reset();
};
$('factor').oninput=render;
const requested=new URLSearchParams(location.search).get('mood');
if(requested){
  seed=220174;index=187;paused=true;
  $('mode').value=requested==='zeta'?'zeta':'pascal';$('scene').value='day';
}
reset();
setInterval(()=>{if(!paused&&index<300){index++;render();}},50);
