import load from '../tentacle/mujoco.js';
import {grow,restore,save,phases,radius} from './lagoon.mjs';
import {artist} from './garden_art.mjs';
const $=id=>document.getElementById(id);
const show=(id,msg)=>{if($(id).textContent!==msg)$(id).textContent=msg};
const txt=t=>(t/50).toFixed(2)+' s';
const hints={
  food:'Tap to move a red morsel. It feeds him when it reaches the centre of the arms.',
  scent:'Tap to release scent without food for two seconds. Watch the purple trace drift.',
  pull:'Press a joint and drag gently. Let go to release the arm.',
  move:'Drag food, a green tip or a shell. Let go to feel its spring or weight.'
};
async function start(){
  const [mj,seed]=await Promise.all([load(),fetch('./lagoon-birth.json').then(r=>r.json())]);
  const art=artist($('view'),$('nerves'));
  let sea=grow(mj,seed),twin=null,paused=false,mode='food',drag=null,delay=0;
  let ui={wide:false,plume:true,arm:0,water:[0,0]},marks=[],observer;
  const status=m=>show('status',m);
  const count=()=>sea.brain.lobes.reduce((n,l)=>n+(l.tree?.filter(b=>b.bud).length??0),0);
  function paint(){
    art.draw(sea,twin,ui);
    show('clock',txt(sea.t));
    show('phase',phases[sea.environment.phase]);
    show('vitals','Energy '+Math.round(sea.energy*100)+'%  ·  '+count()+' added cells');
    show('meals','Meals '+sea.meals);
    if(twin){
      const diff=Math.max(...sea.arms.map((arm,i)=>Math.hypot(...arm[8].map((x,j)=>x-twin.arms[i][8][j]))));
      show('status','Twin in outline · largest tip gap '+(100*diff).toFixed(2)+' cm');
    }
    show('note',observer.text);
  }
  function stop(v){
    paused=v;show('pause',paused?'Resume':'Pause');delay=0;
  }
  function controls(){
    const w=sea.environment.settings;
    for(const id of ['current','sun'])$(id).value=w[id];
    for(const id of ['scarce','source'])$(id).checked=!!w[id];
    $('season').value=w.phase;
    $('kind').value=sea.environment.kind;
    $('start').value=ui.start;
    $('smell').value=['meanOnly','contrastOnly','cutBulb'].find(k=>sea.brain.cut[k])??'full';
    $('noRing').checked=!!sea.brain.cut.noRing;
    show('force',w.current.toFixed(1)+'×');show('lamp',w.sun.toFixed(1)+'×');
    show('zoom',ui.wide?'Follow him':'Whole pool');
    $('plume').setAttribute('aria-pressed',String(ui.plume));
  }
  function inspect(){
    const at=txt(sea.t),cells=count(),contact=sea.last.touch.findIndex(r=>r.some(Boolean));
    const grew=cells-observer.n;
    if(sea.meals>observer.meals)observer.text=at+' · A meal reached the mouth.';
    else if(contact>=0&&observer.touch<0)observer.text=at+' · Arm '+(contact+1)+' felt contact.';
    else if(sea.t%75===0&&grew)observer.text=at+' · '+Math.abs(grew)+(grew>0?' more':' fewer')+' cells over the last 1.5 s.';
    if(sea.t%75===0)observer.n=cells;
    observer.meals=sea.meals;observer.touch=contact;
  }
  function tick(){
    sea.step();if(twin)twin.step();
    ui.water=ui.water.map((v,i)=>v+.02*sea.environment.current[i]);
    inspect();
    if(sea.energy===0&&sea.t%20===0)observer.text='Energy depleted. Move food to the centre of the arms.';
  }
  function endFork(){
    twin?.close();twin=null;show('fork','Fork');
  }
  function take(){
    return {version:'tidal-1',story:save(sea),ui:structuredClone(ui),observer:{...observer}};
  }
  function remember(){
    const item=take();
    marks.push(item);if(marks.length>5)marks.shift();
    $('marks').replaceChildren(...marks.map((x,i)=>{
      const b=document.createElement('button');b.className='cc-btn';b.textContent=(i+1)+' · '+txt(x.story.body.t);
      b.onclick=()=>recall(x);return b;
    }));
    $('undo').disabled=false;
    status('Saved '+txt(sea.t)+' in this tab. The last five moments stay here.');
  }
  function recall(item){
    if(item.version!=='tidal-1'||item.story.body.q.length!==sea.d.qpos.length||
      item.story.extra.environment.plume.length!==4096)throw Error('Different garden');
    const story=item.story,extra=story.extra,env=extra.environment;
    const allowed=Object.keys(sea.save());
    if(!['new','joined','fixed'].includes(item.ui.start)||typeof item.observer.text!=='string'||
       !['rich','quiet','chaotic'].includes(env.kind)||!Number.isInteger(env.settings.phase)||
       env.settings.phase< -1||env.settings.phase>4||
       ![env.settings.sun,env.settings.current].every(x=>Number.isFinite(x)&&x>=0&&x<=2)||
       Object.keys(story.body).some(k=>!allowed.includes(k))||
       Object.keys(env).some(k=>typeof sea.environment[k]==='function'||k==='__proto__'))throw Error('Invalid save');
    const candidate=grow(mj,seed);
    try{
      restore(candidate,item.story);
      candidate.hand=null;
      const snapshot=save(candidate);
      candidate.step();
      if(!candidate.center.every(Number.isFinite))throw Error('Invalid pose');
      restore(candidate,snapshot);
    }catch(err){candidate.close();throw err}
    endFork();sea.close();sea=candidate;drag=null;
    ui=structuredClone(item.ui);observer={...item.observer};
    controls();stop(true);paint();status('Back at '+txt(sea.t)+'. Resume or change the water.');
  }
  function begin(){
    if(observer)remember();
    endFork();sea.close();sea=grow(mj,seed);
    ui.start=$('start').value;ui.water=[0,0];
    sea.environment.kind=$('kind').value;
    if(ui.start==='joined')sea.brain.lobes=structuredClone(seed.joined);
    sea.brain.cut.noGrowth=ui.start==='fixed';
    observer={n:count(),touch:-1,meals:0,text:'Watching for the first contact.'};
    drag=null;stop(false);controls();paint();
    status('A fork leaves an unedited twin swimming in outline.');
  }
  $('reset').onclick=begin;
  $('pause').onclick=()=>stop(!paused);
  $('step').onclick=()=>{stop(true);tick();paint()};
  $('mark').onclick=remember;
  $('undo').onclick=()=>recall(marks.at(-1));
  $('fork').onclick=()=>{
    if(twin){endFork();status('Twin released. Your swimmer continues.')}
    else{remember();twin=grow(mj,seed);restore(twin,save(sea));show('fork','End fork')}
    paint();
  };
  $('export').onclick=()=>{
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify(take())],{type:'application/json'}));
    a.download='kraken-'+sea.t+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
  };
  $('import').onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    try{
      if(f.size>3000000)throw Error('Oversize');
      const v=JSON.parse(await f.text());
      recall(v);
    }catch{status('Could not read this garden save. Use a moment downloaded here.')}
    e.target.value='';
  };
  for(const id of ['current','sun'])$(id).oninput=()=>{
    sea.environment.settings[id]=Number($(id).value);
    show(id==='sun'?'lamp':'force',Number($(id).value).toFixed(1)+'×');
  };
  for(const id of ['source','scarce'])$(id).onchange=()=>sea.environment.settings[id]=$(id).checked;
  $('season').onchange=()=>sea.environment.settings.phase=Number($('season').value);
  $('noRing').onchange=()=>sea.brain.cut.noRing=$('noRing').checked;
  $('smell').onchange=()=>{
    for(const k of ['meanOnly','contrastOnly','cutBulb'])sea.brain.cut[k]=$('smell').value===k;
  };
  $('zoom').onclick=()=>{ui.wide=!ui.wide;show('zoom',ui.wide?'Follow him':'Whole pool');paint()};
  $('plume').onclick=()=>{ui.plume=!ui.plume;$('plume').setAttribute('aria-pressed',String(ui.plume));paint()};
  function tool(which){
    mode=which;show('hint',hints[mode]);
    for(const b of $('tools').children)b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
  }
  for(const b of $('tools').children)b.onclick=()=>tool(b.dataset.mode);
  $('nerves').onclick=e=>{
    const b=$('nerves').getBoundingClientRect();
    ui.arm=Math.min(7,Math.max(0,Math.round(((e.clientX-b.left)*900/b.width-172)/95)));paint();
  };
  const cv=$('view');
  cv.onpointerdown=e=>{
    if(drag||!e.isPrimary)return;
    const p=art.point(e),w=sea.environment;
    if(Math.hypot(...p)>radius){show('hint','Tap inside the bank.');return}
    show('hint',hints[mode]);
    if(mode==='food')w.feed(sea,p);
    if(mode==='scent'){
      if(!w.settings.source){show('hint','Turn on scent release first.');return}
      w.scentDrops.push({p,life:100});
      if(w.scentDrops.length>10)w.scentDrops.shift();
    }
    if(mode==='move'||mode==='pull'){
      const d=q=>Math.hypot(q[0]-p[0],q[1]-p[1]);
      let best=ui.wide?.55:.33;
      if(mode==='move')w.points(sea).forEach((q,i)=>{if(d(q)<best){best=d(q);drag={i}}});
      else sea.arms.forEach((row,i)=>row.slice(0,8).forEach((q,k)=>{
        if(d(q)<best){best=d(q);drag={i,k}}
      }));
      if(!drag){show('hint','Start closer to '+(mode==='pull'?'an arm.':'a loose object.'));return}
      cv.setPointerCapture(e.pointerId);
      if(mode==='pull'){ui.arm=drag.i;sea.hand={...drag,p,load:0}}
    }
    paint();
  };
  cv.onpointermove=e=>{
    if(!drag||!e.isPrimary)return;
    const p=art.point(e);
    if(sea.hand)sea.hand.p=p;else sea.environment.put(sea,drag.i,p);
    paint();
  };
  cv.onlostpointercapture=cv.onpointercancel=cv.onpointerup=()=>{drag=null;sea.hand=null};
  begin();tool('food');$('actions').inert=false;
  let last=performance.now();
  function frame(now){
    if(!paused&&!document.hidden){
      delay=Math.min(60,delay+(now-last)*Number($('speed').value));
      if(delay>=20){while(delay>=20){tick();delay-=20}paint()}
    }
    last=now;requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
start().catch(e=>{show('hint','The water could not start. '+e.message);$('actions').inert=false;console.error(e)});
