'use strict';
function lock(on){
  for(const id of ['start','file','sim','extra','freq'])$(id).disabled=on;
  $('cancel').disabled=!on;
}
function clear(){
  saved=[];buffer=[];
  if($('next')){
    scene=null;
    $('prev').disabled=$('next').disabled=true;
    $('explain').textContent='';
  }
  $('save').disabled=$('clear').disabled=true;
  $('file').value='';
  board('Waiting for motion');
  $('result').textContent='Ready to listen';
  $('cue').textContent=$('info').textContent='';
}
function motion(e){
  const a=e.accelerationIncludingGravity;
  const t=(performance.now()-begin)/1000;
  if(t<0||t>=10||!a||![a.x,a.y,a.z].every(Number.isFinite)||t<=buffer.at(-1)?.t)return;
  buffer.push({t,x:a.x,y:a.y,z:a.z});
}
function finish(message){
  clearInterval(timer);timer=null;
  window.removeEventListener('devicemotion',motion);
  lock(false);
  if(!message){
    try{report(buffer,'Phone motion');buffer=[];return;}
    catch(e){message=buffer.length?e.message:'No motion received. Try a CSV instead.';}
  }
  clear();$('cue').textContent=message;
}
function promptMotion(){
  const t=(performance.now()-begin)/1000;
  if(t>=10){finish();return;}
  const phase=t<0?'Settle the phone':t<1?'Stay still':t<5?'Teach · tap the table':t<6?'Pause':'Test · tap the table';
  if($('cue').textContent!==phase)$('cue').textContent=phase;
  board('Phone motion   /   '+buffer.length+' samples');
  label(phase,60,182,43);
  P.seg(60,302,660,302);
  P.ball(60+600*(t+2)/12,302,16,{wash:Pyro.tint('ember',.75)});
  label(Math.ceil(10-t)+' seconds left',60,379,28);
}
$('start').onclick=async()=>{
  const E=window.DeviceMotionEvent;
  if(!isSecureContext||!E){$('cue').textContent='Motion unavailable. Use HTTPS or load a CSV.';return;}
  $('start').disabled=true;
  try{
    if(E.requestPermission&&await E.requestPermission()!=='granted')throw Error();
  }catch{
    $('cue').textContent='Motion permission unavailable. You can load a CSV.';
    $('start').disabled=false;return;
  }
  clear();lock(true);
  begin=performance.now()+2000;
  window.addEventListener('devicemotion',motion);
  timer=setInterval(promptMotion,100);
  promptMotion();
};
$('cancel').onclick=()=>finish('Cancelled');
document.addEventListener('visibilitychange',()=>{if(document.hidden&&timer)finish('Stopped while hidden');});
$('clear').onclick=clear;
$('file').onchange=async e=>{
  const file=e.target.files[0];
  if(!file)return;
  try{
    if(file.size>5000000)throw Error('Choose a CSV smaller than 5 MB.');
    const lines=(await file.text()).trim().split(/\r?\n/);
    const rows=lines.map(l=>{
      const [t,x,y,z]=l.replace(/"/g,'').split(/[,;\t]/).map(s=>s.trim()?Number(s):NaN);
      return {t,x,y,z};
    });
    if(!Number.isFinite(rows[0].t))rows.shift();
    report(rows,'Imported motion');
  }catch(err){$('cue').textContent=err.message;}
  $('file').value='';
};
$('save').onclick=()=>{
  const csv=['time_s,x,y,z',...saved.map(({t,x,y,z})=>[t,x,y,z].join(','))].join('\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
  a.download='frankenbolt-motion.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
