'use strict';
const byId=id=>document.getElementById(id);
const paths={
  grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  chat:'M20 11a8 8 0 0 1-8 8H8l-5 3 1.5-6A9 9 0 1 1 20 11Z M8 10h8 M8 14h5',
  stack:'M3 6l9-4 9 4-9 4z M3 11l9 4 9-4 M3 16l9 5 9-5',
  lab:'M8 3h8 M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3 M7 15h10',
  history:'M3 11a9 9 0 1 1 2 7 M3 5v6h6 M12 7v5l4 2',
  shelf:'M3 4v16 M8 4v16 M12 5l5 15 M17 4l5 15',
  bolt:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M3 12q9 7 18 0 M8 9h.1 M12 9h.1 M16 9h.1',
  server:'M3 4h18v6H3z M3 14h18v6H3z M6 7h1 M6 17h1',
  out:'M6 18 18 6 M8 6h10v10',right:'M4 12h16 M14 6l6 6-6 6',
  refresh:'M20 10a8 8 0 0 0-14-4L3 10 M3 4v6h6 M4 14a8 8 0 0 0 14 4l3-4 M21 20v-6h-6',
  battery:'M3 6h16v12H3z M22 10v4 M7 10v4 M11 10v4',
  send:'M12 20V4 M5 11l7-7 7 7',
  pulse:'M2 12h4l3-8 5 16 3-8h5',
  eye:'M2 12Q12-3 22 12 12 27 2 12Z M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0'
};
function icon(node,key){
  node.setAttribute('aria-hidden','true');
  node.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[key]+'"/></svg>';
}
document.querySelectorAll('i[data-icon]').forEach(n=>icon(n,n.dataset.icon));
const filter=byId('stateFilter');
filter.onchange=()=>{
  for(const item of records.children)item.hidden=!!filter.value&&item.dataset.state!==filter.value;
  byId('noRows').hidden=!!records.querySelector(':scope > details:not([hidden])');
};
byId('clear').onclick=()=>{
  if(busy)return;
  byId('conversation').querySelectorAll('article').forEach(el=>el.remove());
  choices=[];
  byId('emptyChat').hidden=false;
  input.focus();
};
document.addEventListener('keydown',e=>{
  if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.target.matches('input,select,textarea')){
    if(location.protocol==='https:')return;
    e.preventDefault();
    if(byId('composer').hidden)selectView('chat');
    input.focus();
  }
});
let sessions=[],lastPower=null;
function sessionList(){
  const target=byId('sessionList');
  target.replaceChildren();
  const full=document.querySelector('main').dataset.active==='sessions';
  for(const run of sessions.slice(0,full?sessions.length:3)){
    const row=add(target,'a','');
    row.className='session';
    row.href='/bolt#run-'+run.id;
    icon(add(row,'i',''),run.mode==='observe'?'eye':'pulse');
    const info=add(row,'div','');
    add(info,'strong',run.robot+' · '+({pulse:'Motor pulse',observe:'Stationary check',deploy:'Deployment',controller:'Heading control'}[run.mode]||run.mode));
    add(info,'span',run.failed?'Interrupted':run.samples+' samples · '+run.peak.toFixed(3)+' mm peak');
    const date=new Date(run.timestamp*1000);
    const stamp=add(row,'time',date.toLocaleDateString(undefined,{day:'numeric',month:'short'}));
    stamp.title='Recorded locally '+date.toLocaleString();
    add(stamp,'span',date.toLocaleTimeString(undefined,{hour:'2-digit',minute:'2-digit',hour12:false}));
    icon(add(row,'i',''),'right');
  }
  if(!sessions.length)add(target,'p','No recordings yet. Start with a stationary observation in the hardware host.');
}
document.addEventListener('click',e=>{
  const btn=e.target.closest('[data-go],[data-view]');
  if(!btn)return;
  if(btn.dataset.go)selectView(btn.dataset.go);
  sessionList();
});
const human=s=>s?s[0]+s.slice(1).toLowerCase().replaceAll('_',' '):'Unknown';
function showPower(run){
  const read=lastPower?.id===run.id?lastPower:null;
  byId('batteryValue').textContent=human(read?read.state:run.battery);
  byId('chargerValue').textContent=human(read?read.charger:run.charger);
  const volts=read?read.voltage:run.volts;
  byId('condition').textContent=(read?'Checked '+new Date(read.at*1000).toLocaleTimeString():'Last recorded session')+
    (volts?' · '+volts.toFixed(2)+' V':' · No voltage reading');
}
async function refresh(){
  byId('reload').disabled=true;
  const service=byId('service');
  if(location.protocol!=='https:')refreshNeeds();
  try{
    const response=await fetch('/workbench');
    if(!response.ok)throw Error();
    const data=await response.json();
    sessions=data.sessions;
    notebook(data.discovery);
    service.textContent=location.protocol==='https:'?'LAN viewer':'Local server';
    service.classList.add('ok');
    byId('count').textContent=data.size.toLocaleString()+' catalog entries';
    sessionList();
    loadDiagram(sessions[0]);
    const run=sessions[0];
    if(!run)return;
    byId('robotType').textContent=run.model;
    byId('robotName').textContent=run.robot;
    byId('readout').hidden=false;
    byId('sessionCount').textContent=sessions.filter(r=>r.robot===run.robot).length;
    byId('checkBattery').hidden=run.model!=='Sphero BOLT';
    const link=byId('replay');
    link.href='/bolt#run-'+run.id;
    link.textContent='Latest replay';
    icon(add(link,'i',''),'right');
    showPower(run);
  }catch{
    loadDiagram();
    service.textContent='Refresh failed';
    service.classList.remove('ok');
  }finally{byId('reload').disabled=false}
}
byId('reload').onclick=refresh;
byId('checkBattery').onclick=async function(){
  const run=sessions[0];
  const note=byId('powerNote');
  this.disabled=true;
  note.textContent='Reading '+run.robot+' using the computer’s Bluetooth…';
  try{
    const res=await fetch('/battery',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:run.id})});
    if(!res.ok)throw Error();
    lastPower={...await res.json(),id:run.id};
    showPower(sessions[0]);
    note.textContent=lastPower.state==='UNKNOWN'?'Battery status unavailable.':'';
  }catch{note.textContent='No new reading. Check the computer’s Bluetooth and disconnect other apps.'}
  finally{this.disabled=false}
};
if(location.protocol==='https:'){
  document.body.classList.add('viewer');
  document.querySelectorAll('[data-q]').forEach(button=>button.hidden=true);
}
refresh();



// The transparent sketch travels with the page, including on an already
// running viewer. The original notebook photographs are never served.
async function portrait(){
  const ink=byId('beetleInk').content.textContent.trim();
  const bytes=Uint8Array.from(atob(ink),c=>c.charCodeAt(0));
  const image=await createImageBitmap(new Blob([bytes],{type:'image/webp'}));
  byId('portrait').getContext('2d').drawImage(image,0,0);
  image.close();
}
portrait();

const mapContext=byId('map').getContext('2d');
mapContext.scale(2,2);
const sketch=Pyro.kit(mapContext);
let brainModule, engineModule, motorBoard, controller, replayFrames=[], previewFrames=[];
let displayMode, cursor=0, clock=null, requestNo=0, session;
function pauseDiagram(){
  clearInterval(clock);
  clock=null;
  byId('brainPlay').textContent='Play';
}
function paintDiagram(){
  const watching=displayMode==='observer';
  const event=byId('brainEvent');
  event.hidden=false;
  if(watching){
    const r=replayFrames[cursor];
    brainModule.drawObserver(sketch,replayFrames,cursor);
    byId('brainSource').textContent=session.robot+' · Observer replay';
    byId('signal').textContent=r.pending?'Waiting for travel':'No pending drive';
    byId('brainReadout').textContent='Motor '+(r.motor??'—')+' · '+r.mm.toFixed(3)+' mm from start. '+
      (Number.isFinite(r.light)?'Ambient light '+r.light.toFixed(1)+' (sensor reading).':'The observer reads the recording and remembers an unanswered drive.');
    event.textContent='Jump to drive';
    event.hidden=!replayFrames.some(f=>f.motor>0);
    byId('brainLink').href='/bolt#run-'+session.id;
    byId('brainLink').textContent='Inspect recording →';
    byId('brainStep').disabled=cursor===replayFrames.length-1;
  }else{
    const r=previewFrames.at(-1), m=r.mind;
    sketch.ground(720,360,32);
    brainModule.drawMotorBrain(sketch,r,previewFrames);
    byId('brainSource').textContent='Simulation · Frame '+r.frame;
    byId('signal').textContent=m.reverse?'Reverse on the next beat':'Forward on the next beat';
    byId('brainReadout').textContent='Left '+r.left+' · Right '+r.right+' · Locator '+Math.round(r.x*100)+' cm. Cross a mark to change the direction stored for the next pulse.';
    event.textContent='Cross mark';
    byId('brainLink').href='/bolt';
    byId('brainLink').textContent='Edit in Frankenbolt →';
    byId('brainStep').disabled=false;
  }
  byId('map').setAttribute('aria-label',byId('brainSource').textContent+' · '+byId('signal').textContent+' · '+byId('brainReadout').textContent);
}
function advanceBrain(cross=false){
  if(displayMode==='observer'){
    cursor=cross?replayFrames.findIndex(r=>r.motor>0):Math.min(cursor+1,replayFrames.length-1);
    if(cursor===replayFrames.length-1)pauseDiagram();
  }else{
    const last=previewFrames.at(-1);
    const x=cross?(last?.mind.reverse?-.26:.26):(last?.x??0);
    const frame=(last?.frame??-1)+1;
    previewFrames.push({frame,t:frame/10,x,...controller({position:[x]},frame)});
    if(previewFrames.length>20)previewFrames.shift();
  }
  paintDiagram();
}
function resetDiagram(){
  pauseDiagram();
  if(displayMode==='observer'){cursor=0;paintDiagram();return}
  controller=brainModule.createBrain(motorBoard,engineModule);
  previewFrames=[];
  advanceBrain();
}
function selectDiagram(mode){
  displayMode=mode;
  byId('observerMode').setAttribute('aria-pressed',String(mode==='observer'));
  byId('motorMode').setAttribute('aria-pressed',String(mode==='motor'));
  resetDiagram();
  if(mode==='observer'&&replayFrames.some(f=>f.motor>0))advanceBrain(true);
}
byId('motorMode').onclick=()=>selectDiagram('motor');
byId('observerMode').onclick=()=>selectDiagram('observer');
byId('brainReset').onclick=resetDiagram;
byId('brainStep').onclick=()=>{pauseDiagram();advanceBrain()};
byId('brainEvent').onclick=()=>{pauseDiagram();advanceBrain(true)};
byId('brainPlay').onclick=()=>{
  if(clock!==null)return pauseDiagram();
  if(displayMode==='observer'&&cursor===replayFrames.length-1)resetDiagram();
  byId('brainPlay').textContent='Pause';
  clock=setInterval(()=>advanceBrain(),300);
};
document.addEventListener('visibilitychange',()=>{if(document.hidden)pauseDiagram()});
document.addEventListener('click',e=>{if(e.target.closest('[data-view],[data-go],[data-q]'))pauseDiagram()});
document.querySelector('form').addEventListener('submit',pauseDiagram);
async function loadDiagram(latest){
  const id=++requestNo;
  pauseDiagram();
  byId('brainButtons').hidden=true;
  byId('motorMode').disabled=true;
  byId('observerMode').hidden=true;
  const run=latest&&sessions.find(s=>s.robot===latest.robot&&s.mode==='pulse'&&!s.failed);
  const json=async response=>{if(!response.ok)throw Error('Unavailable');return response.json()};
  try{
    const [module,engine,board,record]=await Promise.all([
      import('/brain.mjs'),import('/engine.mjs'),
      fetch('/bolt/build',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({goal:'patrol',period:12,distance:25,power:12})}).then(json).catch(()=>null),
      run?fetch('/recording/'+run.id).then(json).catch(()=>null):null
    ]);
    if(id!==requestNo)return;
    session=run;
    brainModule=module;
    engineModule=engine;
    motorBoard=board;
    replayFrames=record?.body?.observer && record.frames.every(r=>typeof r.pending==='boolean')?record.frames:[];
    if(!board&&!replayFrames.length)throw Error('No circuit');
    byId('observerMode').hidden=!replayFrames.length;
    byId('motorMode').disabled=!board;
    selectDiagram(replayFrames.length?'observer':'motor');
    byId('brainButtons').hidden=false;
  }catch{
    byId('brainSource').textContent='Diagram unavailable';
    byId('signal').textContent='Refresh to retry';
    byId('brainReadout').textContent='';
    mapContext.clearRect(0,0,720,360);
  }
}


function notebook(d){
  byId('discovery').hidden=!d;
  if(!d)return;
  const text=(key,msg)=>byId(key).textContent=msg||'';
  const describe=p=>p.units?p.units+' units · '+p.duration_ms+' ms':'Wait';
  const [sensor,cutoff,window,count]=d.gene;
  const names={radius_mm:'distance from start (mm)',speed_mm_s:'speed (mm/s)',pitch_degrees:'absolute pitch (degrees)'};
  text('trialState',d.released?'Released · see sessions':d.reader_passed&&d.field_effect&&d.changed.held?'Proposal only':'Needs work');
  text('trialGap',d.gap);
  text('trialPlan',describe(d.proposal));
  text('trialWhy','Predicted final position · '+d.proposal.prediction+'. '+(d.hypothesis||''));
  text('trialGene','Reader · '+names[sensor]+' ≥ '+cutoff+' in '+count+' of the last '+window+
    ' samples. '+(d.reader_passed?'Passed the return versus stay comparison.':'Could not verify the distinction between returning and staying.'));
  const tabs=byId('trials'), canvas=byId('trail');
  tabs.replaceChildren();
  const max=Math.max(1,...d.trials.map(t=>t.peak_mm));
  function display(t,selected){
    for(const button of tabs.children)button.setAttribute('aria-pressed',String(button===selected));
    const P=Pyro.kit(canvas.getContext('2d'));
    P.ground(840,280,48);
    const points=t.distance_mm_over_time.map((v,i)=>[50+740*i/(t.flags.length-1),209-v*134/max]);
    P.seg(50,209,790,209,{a:.46});
    P.line(points,{w:3});
    points.forEach(([x,y],i)=>{
      if(t.flags[i])P.smudge(x,y,24,24,{tint:'ember',a:.7});
      P.knot(x,y,t.flags[i]?7:3);
    });
    P.label('Distance from start',50,40,{size:26,bold:true});
    P.label('First sample',50,253,{size:23});
    P.label('Last sample',790,253,{align:'right',size:23});
    const result=t.peak_mm.toFixed(2)+' mm peak · '+t.last_mm.toFixed(2)+' mm at the end. Reader finished '+(t.flags.at(-1)?'on.':'off.');
    text('trailResult',result);
    canvas.setAttribute('aria-label',result);
  }
  for(const t of d.trials){
    const button=add(tabs,'button',t.units+' units · #'+t.id);
    button.onclick=()=>display(t,button);
  }
  tabs.lastElementChild.click();
  const drag=byId('drag');
  function compare(high){
    const scene=d.simulation[high?'2.4':'0.24'];
    drag.setAttribute('aria-pressed',String(high));
    drag.textContent=high?'Restore normal drag':'Increase drag';
    text('twinResult',(high?'High':'Normal')+' drag · '+scene.end_mm.toFixed(2)+' mm from start in simulation. Next hive choice · '+describe(scene.next)+'.');
  }
  drag.onclick=()=>compare(drag.getAttribute('aria-pressed')!=='true');
  compare(false);
  text('trialControls','Removing the sensor '+(d.changed.sensor_cut?'changed':'did not change')+
    ' the choice. Replacing the return with a stationary finish '+(d.changed.held?'changed':'did not change')+' it.');
  text('trialReview',d.review);
  text('trialGrowth',d.generations?'Hive genes · '+d.generations.map(g=>g[0].split('_')[0]+' ≥ '+g[1]+' ('+g[3]+'/'+g[2]+')').join(' → '):'');
  const probe=byId('finishProbe'), select=byId('finishDistance');
  probe.hidden=true;
  if(d.board && sensor==='radius_mm')import('/engine.mjs').then(engine=>{
    const make=program=>engine.createStepper(engine.prepare(program,[]));
    const {reader,policy}=d.board;
    select.onchange=()=>{
      const step=make(reader);
      let signal;
      for(const x of [0,1,2,3,...Array(8).fill(Number(select.value))]){
        [signal]=step([[reader.inputs.x[0],x]]);
      }
      const inputs={seen:true,available:true,signal};
      const values=make(policy)(Object.entries(policy.inputs).map(([k,[slot]])=>[slot,inputs[k]]));
      const choice=Object.fromEntries(Object.keys(policy.outputs).map((k,i)=>[k,values[i]]));
      text('finishDecision','Synthetic · reader '+(signal?'on':'off')+' → '+(choice.activation?
        'activation '+choice.activation+' for '+choice.duration_ms+' ms':'wait')+'. No hardware connection.');
    };
    select.onchange();
    probe.hidden=false;
  });
}

