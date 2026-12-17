import { Startle } from './startle.js';
import { Terrain } from './terrain.js?v=sound1';
import { SoundMap, ListeningTrip } from './sound-map.js';
import { makeAxis } from './axis.js';
import { Feelings } from './feelings.js';
import axisModels from './axis-weights.js';
import { makePace, ghostPace } from './energy-pace.js';
import energyWeights from './energy-pace-weights.js';
import { centerMotor } from './center-motor.js';
import { arenaView } from './arena-view.js?v=sound1';
import { Runner, onIce, stones, stoneRadius } from './course.js?v=feel1';
import experience from './experience-school.js';
import { approachScene, practiceOnce, randomStream } from './experience.js';

const banks={fresh:[0,0],ahead:experience.memories.ahead.slice(),behind:experience.memories.behind.slice()};
const practiceCount={ahead:0,behind:0};
const baselines={ahead:0,behind:0};
let practicing=false;

const $ = id=>document.getElementById(id);
let feelings=new Feelings();
function configureLessons(){
  const p=pilots[0],mode=$('feel-mode').value;
  const available=p.axis&&!$('axis-swap').checked;
  p.feelings=available&&mode!=='school'?feelings:null;
  p.learning=mode==='learn'&&Boolean(p.feelings);
  $('feel-mode').disabled=!available||$('axis').disabled;
}
$('feel-mode').onchange=()=>{configureLessons();draw();};
$('clear-lessons').onclick=()=>{feelings=new Feelings();configureLessons();draw();};
$('repeat-trip').onclick=()=>{
  const target=course[0].slice();
  reset();
  course.push(target);
  $('run').disabled=false;
  toggle();
  draw();
};
const ports = {anticipate:true, ...BoltTwin, SensorRig:BoltSensors.SensorRig, MotorVolume:BoltMotorVolume.MotorVolume,
  weights:centerMotor(BoltMotorWeights.find(m=>m.recurrent && m.relief && m.seed===11))};
const learnedPace=makePace(energyWeights.trials.find(trial=>trial.seed===energyWeights.selected).weights);
const drawArena = arenaView($('arena'), ports.arena);
let pilots, course, running=false, last=0, debt=0, frame;
const storageKey='bolt.drive-and-practice.v1';
let savedResponse=[1,1],lastSavedAt=0, storageAvailable=true;
const validPair=(v,min,max)=>Array.isArray(v)&&v.length===2&&v.every(n=>Number.isFinite(n)&&n>=min&&n<=max);
try{
  const saved=JSON.parse(localStorage.getItem(storageKey));
  if(saved){
    if(validPair(saved.response,0.45,1.3))savedResponse=saved.response;
    for(const side of ['ahead','behind']){
      if(saved.centerPractice && validPair(saved.banks?.[side],-0.3,0.3))banks[side]=saved.banks[side];
      if(saved.centerPractice && Number.isFinite(saved.baselines?.[side]))baselines[side]=saved.baselines[side];
      if(saved.centerPractice && Number.isSafeInteger(saved.count?.[side])&&saved.count[side]>=0)practiceCount[side]=saved.count[side];
    }
    if(['balanced','left','right'].includes(saved.body))$('drive-body').value=saved.body;
    if(['learn','freeze','off'].includes(saved.mode))$('drive-mode').value=saved.mode;
    if(saved.history==='auto'||Object.hasOwn(banks,saved.history))$('history').value=saved.history;
  }
}catch{ /* Missing or unreadable storage starts a fresh session. */ }
function save(){
  if(!pilots)return;
  savedResponse=pilots[0].tuner.response.slice();
  try{
    localStorage.setItem(storageKey,JSON.stringify({centerPractice:true,response:savedResponse,banks,baselines,count:practiceCount,
      body:$('drive-body').value,mode:$('drive-mode').value,history:$('history').value}));
  }catch{storageAvailable=false;}
  $('save-status').textContent=storageAvailable?'Training saved in this browser.':'Training retained for this session only.';
}
const newTerrain=()=>new Terrain(MEMBRAIN,MEMPARTS,BoltPlaceMemory.PlaceRegister,TreeCore);
let terrain=newTerrain();
let sound=new SoundMap(terrain,BoltPlaceMemory.PlaceRegister),source=null,planting=false;
function armPlant(on){
  planting=on;
  $('plant').setAttribute('aria-pressed',String(on));
  $('plant').textContent=on?'Cancel placement':'Plant thumper';
  $('arena-hint').textContent=on?'Tap clear ground for a new thumper.':'Tap to place a target.';
}
function listenAgain(){
  reset();
  const pilot=pilots[0];
  pilot.listening=new ListeningTrip(sound,Thumper,pilot.ball.pos);
  pilot.vibration=Thumper.wave(source,'flat',{offset:.05});
  pilot.listening.tune(pilot.vibration);
  course=pilot.listening.course;
  $('run').disabled=false;
  toggle();
  draw();
}
$('plant').onclick=()=>{
  if(editing)editStones(false);
  armPlant(!planting);
  draw();
};
$('return-sound').onclick=listenAgain;
$('erase-sound').onclick=()=>{sound.clear();reset();};
$('lift-sound').onclick=()=>{source=null;sound.clear();reset();};
function showSound(places){
  const p=pilots[0],trip=p.listening;
  const busy=running||Boolean(trip&&!pilots.every(b=>b.finished(course.length)));
  const bypass=!p.terrain;
  $('plant').disabled=busy||bypass;
  $('return-sound').disabled=busy||bypass||!source||planting||editing;
  $('erase-sound').disabled=busy||!places.length;
  $('lift-sound').disabled=busy||!source;
  if(!source){
    $('sound-state').textContent=bypass?'Enable contact memory to map sounds.':
      planting?'Tap the field to start listening.':'Plant a thumper, then tap clear ground.';
    $('sound-detail').textContent='The ear samples two legs before choosing a destination. Return uses the places it heard. Forget sound keeps obstacle memories.';
    return;
  }
  const done=trip&&p.index===course.length;
  const stage=!trip?'Ready to return':trip.recalled?'Recalled':trip.fit?'Estimated':trip.attempted?'No reliable fix':'Surveying';
  $('sound-state').textContent=stage+' · '+places.length+' places · '+sound.reads+' retrieved'+
    (done?' · ended '+Math.round(100*Math.hypot(p.ball.pos[0]-source[0],p.ball.pos[1]-source[1]))+' cm away':'');
  $('sound-detail').textContent=trip?.last?
    'Ear '+(10+trip.offset).toFixed(3)+' Hz · '+trip.last.cycles.toFixed(2)+' cycles gained · '+(trip.fit?'fit error '+(100*trip.fit.rms).toFixed(1)+' cm':'waiting for two legs'):
    'Return replays this source. Placing another clears the sound layer.';
}
const selfMemory=new Startle(HabitEngine,HABIT);
$('forget-startle').onclick=()=>{selfMemory.clear();draw();};
const layout=stones.slice();
let editing=false;
function editStones(on){
  editing=on;
  $('edit-stones').setAttribute('aria-pressed',String(on));
  $('edit-stones').textContent=on?'Done editing':'Edit obstacles';
  $('arena-hint').textContent=on?'Tap ground to add a stone or a stone to remove it.':'Tap to place a target.';
  $('arena').style.cursor=on?'crosshair':'pointer';
  $('stones').disabled=on;
}
$('edit-stones').onclick=()=>{
  armPlant(false);
  if(!$('stones').checked){
    $('stones').checked=true;
    forgetTerrain();
  }
  editStones(!editing);
  message(editing?'Editing obstacles · '+layout.length+' stones':'Choose a target');
};
const disturbances=[...document.querySelectorAll('[data-disturb]')];
let side=1;
for(const button of disturbances)button.onclick=()=>{
  const pilot=pilots[0];
  if(!running || pilot.finished(course.length) || pilot.outOfEnergy)return;
  pilot.disturb(button.dataset.disturb,side);
  if(button.dataset.disturb!=='slip')side=-side;
  message(button.textContent+' · memory pilot');
};
$('balance').onchange=()=>{pilots[0].balance=$('balance').checked;draw();};
function configureEnergy(){
  pilots[0].balance=$('balance').checked;
  pilots[0].axis=$('axis').checked ? makeAxis($('axis-swap').checked ? axisModels.map(([x,v,a,b])=>[x,v,b,a]) : axisModels) : null;
  configureLessons();
  terrain.mode=$('tree-mode').value;
  pilots[0].terrain=$('remember-contact').checked ? terrain : null;
  if(!pilots[0].terrain)armPlant(false);
  const budget=Number($('drive-budget').value);
  for(const [index,pilot] of pilots.entries()){
    pilot.reflex=$('reflex').checked;
    pilot.rememberContact=$('remember-contact').checked;
    pilot.stones=$('stones').checked ? layout : [];
    pilot.driveBudget=budget;
    pilot.pace=$('energy-pacing').checked ? (index===0 ? learnedPace : ghostPace) : null;
  }
}
for(const id of ['drive-budget','energy-pacing','axis','axis-swap','remember-contact','tree-mode','reflex'])$(id).onchange=()=>{configureEnergy();draw();};
$('terrain-level').onchange=()=>draw();
function forgetTerrain(){
  terrain=newTerrain();
  sound=new SoundMap(terrain,BoltPlaceMemory.PlaceRegister);
  configureEnergy();
  draw();
}
$('stones').onchange=forgetTerrain;
$('forget-terrain').onclick=forgetTerrain;
function configureDrive(){
  const body=$('drive-body').value;
  for(const pilot of pilots)pilot.bodyResponse=[body==='left'?0.65:1,body==='right'?0.65:1];
  pilots[0].calibrate=$('drive-mode').value!=='off';
  pilots[0].freezeCalibration=$('drive-mode').value==='freeze';
}
for(const id of ['drive-body','drive-mode'])$(id).onchange=()=>{
  if(id==='drive-body'){
    feelings=new Feelings();
    pilots[0].lesson=null;
    configureLessons();
  }
  configureDrive();save();draw();
};
window.addEventListener('pagehide',save);
function message(text){$('status').textContent=text;}
function reset(){
  stop();
  if(pilots)save();
  pilots=[new Runner(ports,true,savedResponse),new Runner(ports,false)];
  pilots[0].selfMemory=selfMemory;
  configureDrive();
  configureEnergy();
  $('drive-budget').disabled=false;
  $('balance').disabled=$('reflex').disabled=$('edit-stones').disabled=$('tree-mode').disabled=$('forget-terrain').disabled=$('remember-contact').disabled=$('stones').disabled=$('axis-swap').disabled=$('axis').disabled=$('energy-pacing').disabled=false;
  applyHistory();
  configureLessons();
  editStones(false);
  armPlant(false);
  course=[];debt=0;side=1;
  $('swap').setAttribute('aria-pressed','false');$('swap').textContent='Swap outcomes';
  $('run').textContent='Start run';$('run').disabled=true;message('Choose a target');draw();
}
function stop(){
  running=false;cancelAnimationFrame(frame);
  for(const button of disturbances)button.disabled=true;
}
function toggle(){
  if(running){stop();$('run').textContent='Resume';message('Paused');return;}
  if(pilots.every(p=>p.finished(course.length)))return;
  $('drive-budget').disabled=true;
  $('balance').disabled=$('reflex').disabled=$('edit-stones').disabled=$('tree-mode').disabled=$('forget-terrain').disabled=$('remember-contact').disabled=$('stones').disabled=$('axis-swap').disabled=$('axis').disabled=$('energy-pacing').disabled=true;
  running=true;last=performance.now();$('run').textContent='Pause';message('Running');
  $('feel-mode').disabled=$('clear-lessons').disabled=$('repeat-trip').disabled=true;
  frame=requestAnimationFrame(tick);
}
function tick(now){
  if(!running)return;
  debt+=Math.min(0.1,(now-last)/1000);last=now;
  while(debt>=ports.dt){
    for(const pilot of pilots){
      const before=pilot.index;
      pilot.step(course);
      if(before!==pilot.index)message((pilot===pilots[0]?'Memory pilot':'Ghost')+
        (pilot.index===course.length?' finished in '+pilot.time.toFixed(2)+' s':' cleared beacon '+pilot.index));
    }
    debt-=ports.dt;
  }
  draw();
  if(now-lastSavedAt>=1000){save();lastSavedAt=now;}
  if(pilots.every(p=>p.finished(course.length))){
    stop();$('run').disabled=true;$('run').textContent='Start run';
    showSound(source?sound.display():[]);
    showLessons();
    message(pilots.every(p=>p.index===course.length) ? 'Both arrived. Choose another target.' :
      'A pilot spent its drive budget. Reset for a new budget.');
  }else frame=requestAnimationFrame(tick);
}

function drawScores(){
  for(const [i,p] of pilots.entries()){
    const name=i===1?'baseline':'auto';
    $(name+'-count').textContent=p.index+' / '+course.length;
    $(name+'-stats').textContent=p.time.toFixed(1)+' s · '+(!course.length?'Ready':p.retreat?'Backing away':p.contact?'Contact':p.detour?'Trying a flank':p.index===course.length?'Finished':p.outOfEnergy?'Budget spent':onIce(p.ball.pos)?'Low grip':'Firm floor')+
      ' · Motors '+p.applied.join(' / ');
    $(name+'-energy').textContent=p.reserve.toFixed(2)+' J left / '+p.energy.driveJoules.toFixed(2)+' J used';
  }
}
function showLessons(){
  const p=pilots[0],last=feelings.last;
  const busy=running||!pilots.every(b=>b.finished(course.length));
  $('repeat-trip').disabled=busy||course.length!==1||Boolean(p.listening);
  $('clear-lessons').disabled=busy||!feelings.count;
  const status=!p.axis||$('axis-swap').checked?'Use the ordinary trained axis to learn':
    !p.feelings?'School only':p.retreat||p.detour?'Recovery · school only':
    p.lessonTarget&&feelings.reason?feelings.reason:'Ready';
  $('feel-state').textContent=status+' · '+feelings.count+(feelings.count===1?' lesson':' lessons')+
    (last?' · Last '+(last.arrived?'arrival':'interruption')+' '+last.seconds.toFixed(2)+' s, '+
      last.drive.toFixed(2)+' J, '+last.hits+' bumps · cost '+last.cost.toFixed(2):'');
}
function draw(){
  showLessons();
  $('calibration').textContent='Learned response · Left '+Math.round(100*pilots[0].tuner.response[0])+'% · Right '+Math.round(100*pilots[0].tuner.response[1])+'%';
  const layer=Number($('terrain-level').value);
  const places=source?sound.display():[];
  drawArena(pilots,course,terrain.levels[layer],source?{source,places}:null);
  showSound(places);
  const counts=terrain.levels.map(cells=>cells.size);
  $('terrain-count').textContent=counts[0]+' places · '+counts[1]+' patches · '+counts[2]+' regions';
  const warning=terrain.lastWarning;
  $('tree-state').textContent=warning ?
    'Last bump · region '+(warning.root>0?'on':'off')+' · patches '+
    warning.patches.map(x=>x>0?'●':'○').join(' ')+' · '+terrain.reads+' places queried on the last approach' :
    'Waiting for a bump';
  $('terrain-state').textContent=!pilots[0].terrain ? 'Map bypassed' :
    pilots[0].predicted ? 'Recalled a blocked place before contact' :
    pilots[0].retries ? 'Blocked approach stored for the next trip' :
    terrain.clock ? 'Explored ground retained' : 'Unexplored';
  drawScores();
  const r=pilots[0].recall,sum=r.activity[0]+r.activity[1];
  const percent=sum?Math.round(100*r.activity[0]/sum):50;
  $('bar').style.width=percent+'%';
  $('firm').textContent='Firm '+(sum?percent+'%':'—');$('slick').textContent='Slick '+(sum?(100-percent)+'%':'—');
  const pilot=pilots[0];
  const mark=selfMemory.last;
  $('self-mark').textContent=mark ?
    (pilot.easing?'Easing up · ':'')+(mark.turn?'I corrected my turn':'I changed my drive')+
    ' · startle '+Math.round(100*mark.strength)+'%' : 'No reflex remembered';
  const reaction=pilot.midroll;
  for(const button of disturbances)button.disabled=!running || pilot.finished(course.length) ||
    pilot.outOfEnergy || pilot.ball.speed<.015 || reaction.cooldown>0;
  $('reaction').textContent=!pilot.balance?'Mid-roll reflexes off':
    reaction.count?reaction.label+' · '+reaction.count+(reaction.count===1?' response':' responses'):
    running?'Waiting for a disturbance':'Start rolling to try a disturbance.';
  const automatic=$('history').value==='auto';
  const finished=course.length>0&&pilot.index===course.length;
  $('stone-state').textContent=pilot.stones.length ?
    'Stone contacts · memory '+pilot.contacts+' / ghost '+pilots[1].contacts+
    ' · retries '+pilot.retries : '';
  $('axis-choice').textContent=!pilot.axis?'Original pilot':!pilot.axisGoal?'Waiting for a target':pilot.reverse?'Other end leads':'Original frame';
  const active=automatic ? (pilot.useFront ? 'ahead' : 'fresh') : $('history').value;
  $('writes').textContent=automatic && (finished||pilot.approachGoal!==course[pilot.index]||!pilot.approachSide) ?
    'Memory is chosen from the first bearing to each target.' :
    (automatic ? (active==='ahead' ? 'Ahead · ' : 'Behind · ') : '')+
      'Approach writes '+banks[active].map(v=>(v*100).toFixed(2)+' cm').join(' / ');
  $('signal').textContent=r.write===undefined?'Waiting for motion.':
    (r.cue==null?'Awaiting acceleration':r.cue.toFixed(2)+' m/s² forward')+' · Recall '+(r.write>=0?'+':'')+(100*r.write).toFixed(1)+' cm along heading';
}
function applyHistory(){
  const bank=$('history').value;
  pilots[0].frontHistory=bank==='auto'?banks.ahead:null;
  pilots[0].acquired=banks[bank==='auto'?'fresh':bank];
  $('practice').disabled=practicing || bank==='fresh' || bank==='auto';
}
$('history').onchange=()=>{applyHistory();save();draw();};
$('practice').onclick=async()=>{
  const side=$('history').value;
  if(practicing || side==='fresh' || side==='auto')return;
  practicing=true;applyHistory();
  try{
    const random=randomStream(2101+practiceCount[side]++);
    let writes=banks[side].slice();
    for(let i=0;i<16;i++){
      $('practice-status').textContent='Practicing targets '+side+' ('+(i+1)+' / 16)';
      await new Promise(resolve=>setTimeout(resolve,0));
      const next=practiceOnce(ports,approachScene(random,side),writes,baselines[side],random,experience.school);
      writes=next.writes;baselines[side]=next.baseline;
    }
    banks[side]=writes;
    save();
    $('practice-status').textContent='Updated the '+side+' history from 16 individual approaches.';
  }finally{practicing=false;applyHistory();draw();}
};
$('run').onclick=toggle;$('reset').onclick=reset;
$('swap').onclick=()=>{
  const p=pilots[0];p.swap=!p.swap;
  $('swap').setAttribute('aria-pressed',String(p.swap));$('swap').textContent=p.swap?'Restore outcomes':'Swap outcomes';
};
$('arena').onclick=e=>{
  if(!planting&&pilots.every(p=>p.outOfEnergy)){message('Drive budgets spent. Reset for a new budget.');return;}
  const bounds=e.currentTarget.getBoundingClientRect();
  const inside=(v,limit)=>Math.max(ports.arena.radius,Math.min(limit-ports.arena.radius,v));
  const goal=[inside((e.clientX-bounds.left)/bounds.width*2,2),inside((e.clientY-bounds.top)/bounds.height*1.5,1.5)];
  if(editing){
    const distance=([x,y])=>Math.hypot(goal[0]-x,goal[1]-y);
    const hit=layout.findIndex(p=>distance(p)<=stoneRadius);
    if(hit>=0)layout.splice(hit,1);
    else{
      if(Math.min(goal[0],goal[1],2-goal[0],1.5-goal[1])<stoneRadius ||
          distance(pilots[0].ball.pos)<stoneRadius+ports.arena.radius+.02 ||
          layout.some(p=>distance(p)<stoneRadius*2)){
        message('Leave room around the pilot, edges and other stones');return;
      }
      layout.push(goal);
    }
    forgetTerrain();
    message((hit>=0?'Removed':'Added')+' a stone · '+layout.length+' on the floor');
    return;
  }
  if(pilots[0].stones.some(([x,y])=>Math.hypot(goal[0]-x,goal[1]-y)<stoneRadius+ports.arena.radius+.02)){
    message('Choose a target clear of the stones');return;
  }
  if(planting){
    source=goal;
    sound.clear();
    listenAgain();
    return;
  }
  if(pilots[0].listening){message('Reset for targets, or Return for another listening trip.');return;}
  course.push(goal);
  const idle=$('run').disabled;
  $('run').disabled=false;
  if(idle)toggle();
  draw();message('Target '+course.length+' placed');
};
window.addEventListener('blur',()=>{if(running)toggle();});
$('live-arena').addEventListener('bolt:tabhide',()=>{if(running)toggle();});
reset();
window.addEventListener('davinci-redraw', draw);
