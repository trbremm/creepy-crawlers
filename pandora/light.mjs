import {actions,select,predict,observation,attribute} from './light_mind.mjs';
import {simulate,random} from './light_world.mjs';
import {explorer} from './first_want.mjs';

const $=id=>document.getElementById(id);
const show=(id,s)=>$(id).textContent=s;
const fmt=x=>(x>0?'+':'')+x.toFixed(2);
const pct=x=>(100*x).toFixed(1)+'%';
const P=Pyro.kit($('wood').getContext('2d')), B=Pyro.kit($('brain').getContext('2d'));
let data,pool,trial,history,angle,frames,forecast,obs,env,timer,original,alternate;
function draw(){
  const n=+$('frame').value, f=frames[n];
  show('time',f.t.toFixed(1)+' s / 3.6 s');
  P.ground(1040,730,37);
  const label=(s,x,y)=>P.label(s,x,y,{align:'center',size:28,bold:true});
  const phi=env.angle*Math.PI/180;
  const lx=520+380*Math.cos(phi),ly=213-148*Math.sin(phi);
  if(env.gradient){
    P.smudge(lx,ly,139,92,{tint:'ember',a:.33});
    P.circle(lx,ly,23);
    for(let i=0;i<10;i++){
      const c=Math.cos(i*.628),s=Math.sin(i*.628);
      P.seg(lx+c*31,ly+s*31,lx+c*44,ly+s*44,{w:3});
    }
  }else label('Uniform light',520,46);
  const track=frames.slice(0,n+1).map(q=>[520+q.x*800,213-q.y*800]);
  P.circle(520,213,39,{a:.42});
  if(n)P.line(track,{w:5});
  const [x,y]=track.at(-1);
  P.ball(x,y,30,{wash:Pyro.tint('ember',.55),seed:11});
  P.seg(x,y,x+30*Math.cos(f.yaw),y-30*Math.sin(f.yaw),{w:5});
  P.seg(30,420,1010,420);
  label('Forecast  · · ·',295,466);
  label('Observed  ━━━',741,466);
  const m=Math.max(1,...[...obs.trace,...forecast.trace].map(Math.abs));
  const graph=(v,i)=>[125+24*i,590-92*v/m];
  label('+'+m.toFixed(1),62,505);
  label('0',62,590);
  label('−'+m.toFixed(1),62,675);
  P.seg(125,590,989,590,{a:.4});
  forecast.trace.forEach((v,i)=>P.knot(...graph(v,i),4));
  if(n)P.line(obs.trace.slice(0,n+1).map(graph),{w:3});
  P.knot(...graph(obs.trace[n],n),8);
  P.seg(125+24*n,490,125+24*n,690,{a:.45});
}
function stop(){clearInterval(timer);timer=null;show('play','Replay')}
function step(){
  $('frame').value=(+$('frame').value+1)%37;
  draw();
  if(+$('frame').value===36)stop();
}
$('play').onclick=()=>{
  if(timer)return stop();
  if(+$('frame').value===36)step();
  timer=setInterval(step,100);show('play','Pause');
};
$('frame').oninput=()=>{stop();draw()};
$('step').onclick=()=>{stop();step()};
let mind,menu,storeKey,episodes;
function showInterest(saved=true){
  const scores=menu.map(a=>a.name+' '+mind.rank(a).toFixed(2)).join(' · ');
  const n=Object.values(mind.memory).reduce((s,row)=>s+row.visits,0);
  show('interest',n+' observations · next choice '+mind.choose(menu).name+'. Priorities by action — '+scores+(saved?'':' (session only)'));
  $('episodes').replaceChildren(...episodes.map(s=>{
    const li=document.createElement('li');li.textContent=s;return li;
  }));
}
function restore(clear=false){
  if(!data.drive)return;
  storeKey='pandora.explore.v1.'+$('trial').value+'.'+JSON.stringify(data.drive.plan);
  menu=pool.filter(a=>a.name==='wait'||(a.slot===30&&['east','north'].includes(a.name)));
  let state={},saved=true;
  try{
    if(clear)localStorage.removeItem(storeKey);
    state=JSON.parse(localStorage.getItem(storeKey)??'{}');
  }catch{saved=false}
  episodes=state.episodes??[];
  mind=explorer(data.drive,state.memory);
  $('want').hidden=false;
  showInterest(saved);
}
function run(auto=false,preview=false){
  stop();
  const count=mind?Object.values(mind.memory).reduce((s,row)=>s+row.visits,0):history.length;
  const seed=trial.seed+count*7919;
  const a=auto?(mind?mind.choose(menu):select(pool,history,trial.plan,random(seed))):pool[+$('action').value];
  $('action').value=pool.findIndex(q=>q.name===a.name&&q.slot===a.slot);
  forecast=predict(trial.model,a,data.programs);
  env={...trial.env};
  if(angle!=null)env.angle=angle;
  else if($('lamp').value==='turn')env.angle+=180;
  else if($('lamp').value==='flat')Object.assign(env,{gradient:0,directional:0,occlusion:0,tiltGain:0});
  else if($('lamp').value==='off'){env.baseline*=.6;env.gradient*=.6}
  if($('delay').value!=='normal')env.lag=+$('delay').value;
  env.drag=({sticky:2.5,slick:.08})[$('floor').value]??env.drag;
  const event=$('event').value;
  if(event==='shadow')env.shadow=7;
  if(event==='lamp')env.lampChange=6;
  const command=event==='push'&&!a.seconds?{...a,seconds:1}:a;
  const intervention={block:event==='block',shove:event==='push'};
  const result=simulate(command,env,seed,intervention);
  original=env;
  alternate=false;
  show('alias','Make the lamp mimic this move');
  $('alias').disabled=!result.truth.some(v=>Math.abs(v.motion)>.01);
  show('ambiguity','A lamp can produce the same readings as movement. The estimate assumes the room still behaves as learned.');
  frames=result.frames;
  obs=observation(a,frames);
  const v=attribute(trial.model,forecast,obs);
  if(!preview){
    history.push(obs);
    if(mind){
      const score=mind.observe(a,obs.trace);
      episodes.unshift(a.name+' · error '+score.error.toFixed(2)+' · progress '+fmt(score.progress));
      episodes=episodes.slice(0,24);
      let saved=true;
      try{localStorage.setItem(storeKey,JSON.stringify({memory:mind.memory,episodes}))}catch{saved=false}
      showInterest(saved);
    }
  }
  const mm=frames.slice(1).reduce((d,q,i)=>d+1000*Math.hypot(q.x-frames[i].x,q.y-frames[i].y),0);
  show('kind',(preview?'Preview':'Virtual trial '+(count+1))+' · '+a.name);
  show('expected',fmt(forecast.delta));
  show('actual',fmt(obs.dy));
  show('travel',mm.toFixed(1)+' mm');
  const cause={unknown:'Uncertain',mixed:'Movement and outside change',self:'Movement',outside:'Outside change',quiet:'Little detectable change'};
  show('explain',cause[v.cause]+' is the model’s estimate. '+(v.band==null?'Too little evidence.':'Estimated light change from the move '+fmt(v.effect)+', residual '+fmt(v.outside)+'.'));
  show('change',(auto?'Pandora chose ':'You selected ')+a.name+'. Each trial starts at the same mark. The numbers compare the final four readings with the first three.');
  const end=k=>result.truth.slice(-4).reduce((s,q)=>s+q[k]/4,0);
  const actual='Simulated pose effect '+fmt(end('motion'))+' and lamp change '+fmt(end('external'))+' before sensor noise.'+(event==='push'?' An outside push contributed to the pose.':'');
  show('truth',actual);
  $('alias').onclick=()=>{
    alternate=!alternate;
    env=alternate?{...original,gradient:0,directional:0,occlusion:0,tiltGain:0}:original;
    // Retain the same delay and any existing shadow. Substitute at the source.
    const lampTrace=simulate(command,{...original,lag:0},seed,intervention).truth.map(v=>v.motion);
    const paired=alternate?simulate(command,env,seed,{...intervention,lampTrace}):result;
    const identical=JSON.stringify(paired.frames)===JSON.stringify(result.frames);
    if(paired.frames.some((f,i)=>Math.abs(f.light-result.frames[i].light)>1e-10))throw Error('Replay mismatch');
    frames=paired.frames;
    show('alias',alternate?'Restore original cause':'Make the lamp mimic this move');
    show('truth',alternate?'Pose effect 0. The lamp supplied the whole change before noise.':actual);
    const match=identical?'exactly':'to sensor precision';
    show('ambiguity',alternate?'All 37 samples match '+match+'. Only outside lighting changed the light here. Pandora cannot tell these two histories apart.':'Original room restored. The same observations support both explanations.');
    draw();
  };
  $('frame').value=36;draw();
}
function reset(){
  trial=data.trials[+$('trial').value];
  history=[];angle=null;
  for(const key of ['lamp','event','floor','delay'])$(key).selectedIndex=0;
  $('action').value=22;
  const e=trial.exam;
  show('metrics','Mean error on ordinary moves '+e.ordinaryMAE.toFixed(2)+' versus '+e.ordinaryStill.toFixed(2)+' assuming no change. Across 96 tests '+e.mae.toFixed(2)+' versus '+e.still.toFixed(2)+'. Balanced accuracy after observing the result was '+pct(e.balanced)+'.');
  show('review',data.reviews?.[Math.floor(+$('trial').value/3)]??'');
  show('genes','Frozen inputs include '+trial.model.gene.join(', ')+'. Your trials inform the next choice and leave these weights intact.');
  show('choices','Reassigning the readings to different moves changed '+trial.changed+' of 29 choices in this investigation.');
  B.ground(680,222);
  const weights=trial.model.light;
  weights.forEach((w,i)=>{
    const y=18+i*185/Math.max(1,weights.length-1);
    B.seg(60,y,338,111,{w:1+5*Math.abs(w)/Math.max(.01,...weights.map(Math.abs))});
    B.knot(60,y,6);
  });
  B.ball(338,111,25);B.arrow(370,111,454,111);
  B.label('Light change',470,117,{size:26});
  $('journal').replaceChildren(...trial.journal.map(j=>{
    const li=document.createElement('li');
    li.textContent=j.action.name+' · predicted '+fmt(j.expected)+' · saw '+fmt(j.observed)+(j.grew?' · inputs changed':'');
    return li;
  }));
  restore();run(false,true);
}
$('wood').onclick=e=>{
  const r=e.currentTarget.getBoundingClientRect();
  const y=(e.clientY-r.top)*730/r.height;
  if(y>420)return;
  angle=Math.atan2(213-y,(e.clientX-r.left)*1040/r.width-520)*180/Math.PI;
  $('lamp').value='custom';run();
};
$('lamp').onchange=()=>{angle=null;run()};
$('go').onclick=()=>run();
$('auto').onclick=()=>run(true);
$('series').onclick=()=>{for(let i=0;i<12;i++)run(true)};
$('forget').onclick=()=>{restore(true);reset()};
$('trial').onchange=$('reset').onclick=reset;
async function open(){
  data=await (await fetch('/light/evidence')).json();
  if(!data)return show('loading','No verified offline experiment is available yet.');
  pool=actions(data.table);
  pool.forEach((a,i)=>$('action').add(new Option(a.name+(a.slot?' · '+a.slot+' / '+a.seconds+' s':''),i)));
  data.trials.forEach((t,i)=>$('trial').add(new Option('Seed '+t.seed+' · room '+(i%3+1),i)));
  const custom=new Option('Tapped position','custom');custom.disabled=true;$('lamp').add(custom);
  for(const row of data.physical){
    const link=document.createElement('a');
    link.href='/bolt#run-'+row.id;
    link.textContent='Run '+row.id+' · '+row.frames.length+' samples';
    $('replays').append(link);
  }
  show('lead',data.qualified?'Virtual tests passed. Physical evidence remains open.':'Open question · Can I predict what my movement will do to the light?');
  reset();$('loading').hidden=true;$('lab').hidden=false;
}
open().catch(e=>{show('loading','Could not open the notebook. '+e.message);console.error(e)});

