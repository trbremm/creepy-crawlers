'use strict';
const $=id=>document.getElementById(id), letters='ABCD', canvas=document.querySelector('canvas');
const g=canvas.getContext('2d'), pen=Pyro.kit(g), pos=[[270,100],[440,270],[270,440],[100,270]];
g.scale(2,2);
const original='In the middle of the', token=w=>w===' '?'space':w.trim()||JSON.stringify(w);
let state, selected=0, wires=[0,0,0,0], busy=false, playing=false, timer, historyRows=[], prompts, cancelled;
async function post(path,data){
  const res=await fetch('/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const json=await res.json();
  if(!res.ok) throw Error(json.error||'Local request failed');
  return json;
}
for(const [i,name] of [...letters].entries()){
  const b=document.createElement('button');b.textContent=name;b.onclick=()=>choose(i);$('pick').append(b);
  const label=document.createElement('label'),input=document.createElement('input');
  label.textContent=name;input.value=original;input.maxLength=160;label.append(input);$('contexts').append(label);
}
function choose(i){
  selected=i;
  [...$('pick').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
  $('edge').textContent=letters[i]+' → '+letters[(i+1)%4];
  $('angle').value=wires[i]??'cut';
  render();
}
function draw(){
  pen.ground(540,540);
  pen.circle(270,270,251,{a:.42});pen.circle(270,270,246,{a:.2});
  const label=(s,x,y,size)=>pen.label(s,x,y,{align:'center',size});
  pos.forEach(([x,y],i)=>{
    const [u,v]=pos[(i+1)%4], dx=(u-x)/240,dy=(v-y)/240;
    const midX=(x+u)/2,midY=(y+v)/2;
    if(wires[i]===null){
      pen.seg(x+dx*65,y+dy*65,midX-dx*16,midY-dy*16);
      pen.seg(midX+dx*16,midY+dy*16,u-dx*65,v-dy*65);
    }else{
      pen.tube([[x+dx*64,y+dy*64],[midX,midY],[u-dx*83,v-dy*83]],[3,4,3]);
      pen.arrow(u-dx*82,v-dy*82,u-dx*65,v-dy*65,{head:10,w:2});
    }
    label(wires[i]===null?'cut':wires[i]+'°',midX+dy*26,midY-dx*26+5,16);
    const c=state?.cells[i], level=Math.min(1,Math.log1p(c?.rms||0)/2);
    if(i===selected)pen.circle(x,y,71,{w:2.4});
    pen.circle(x,y,63,{fill:Pyro.tint('ember',.05+level*.5),w:1.9,seed:i+1});
    pen.stipple(x,y,61,{a:.34,n:450,seed:i+3});
    label(letters[i],x,y-27,19);
    const word=c?token(c.top[0][0]):'…';
    label(word.slice(0,12),x,y+8,Math.min(26,158/word.length));
    label(c?c.top[0][1]+'%':'',x,y+35,16);
  });
  label('Tick '+(state?.tick??0),270,236,23);
  pen.seg(204,270,336,270,{a:.35});
  state?.cells[selected].values.slice(0,32).forEach((v,i)=>{
    pen.seg(208+i*4,270,208+i*4,270-22*Math.tanh(v/3),{w:2});
  });
  label(letters[selected]+' · signal',270,316,16);
}
function render(){
  draw();
  if(!state)return;
  const c=state.cells[selected];
  $('phrase').textContent=prompts.contexts[selected]+'…';
  $('probs').replaceChildren();
  for(const [w,p] of c.top){
    const row=$('probs').insertRow(), baseline=c.rest.find(t=>t[0]===w);
    for(const text of [JSON.stringify(w),baseline?baseline[1]+'%':'outside top 3',p+'%']) row.insertCell().textContent=text;
  }
  $('signal').textContent=c.values.length+' numbers · RMS '+c.rms.toFixed(4);
  $('values').textContent=c.values.map(v=>v.toFixed(4)).join('  ');
}
function pause(){playing=false;clearTimeout(timer);$('run').textContent='Run'}
function record(action){
  const words=state.cells.map((c,i)=>letters[i]+' '+JSON.stringify(token(c.top[0][0]))).join('  ');
  const line=state.tick+' · '+action+' · '+words;
  historyRows.push({line,wires:[...wires],gain:+$('gain').value,cells:state.cells.map(c=>({top:c.top,rms:c.rms}))});
  const entry=document.createElement('div');entry.textContent=line;$('trace').prepend(entry);
  if($('trace').children.length>80)$('trace').lastChild.remove();
}
const inputs=[...document.querySelectorAll('#contexts input')];
async function move(action){
  if(busy)return;
  busy=true;
  const controls=['fire','step','reset','apply','example','angle','gain','pass','save','pulse'].map($).concat(inputs);
  controls.forEach(c=>c.disabled=true);
  try{
    if(action==='reset'){
      pause();
      const next={contexts:inputs.map(i=>i.value),pulse:$('pulse').value};
      state=await post('reset',next);prompts=next;
      historyRows=[];$('trace').replaceChildren();
    }else{
      if(!state||$('pulse').value!==prompts.pulse||inputs.some((c,i)=>c.value!==prompts.contexts[i]))
        throw Error('Apply your prompts before stepping.');
      state=await post('step',{tick:state.tick,wires,gain:+$('gain').value,fire:action==='pulse'});
    }
    record(action);render();
    $('status').textContent='Tick '+state.tick+' · '+state.device.toUpperCase()+' · '+(state.tick?'Signal measured':'Ready. Send a pulse, then step or run.');
  }catch(e){pause();$('status').textContent=e.message}
  finally{
    busy=false;controls.forEach(c=>c.disabled=false);
    if(playing)timer=setTimeout(()=>move('step'),650);
  }
}
$('angle').onchange=e=>{wires[selected]=e.target.value==='cut'?null:+e.target.value;draw()};
$('gain').oninput=e=>$('amount').textContent=(+e.target.value).toFixed(2);
canvas.onclick=e=>{
  const rect=canvas.getBoundingClientRect();
  pos.forEach(([x,y],i)=>{if(Math.hypot((e.clientX-rect.left)*540/rect.width-x,(e.clientY-rect.top)*540/rect.height-y)<75)choose(i)});
};
$('fire').onclick=()=>{pause();move('pulse')};
$('step').onclick=()=>{pause();move('step')};
$('reset').onclick=$('apply').onclick=()=>move('reset');
$('example').onclick=()=>{
  wires.fill(0);$('gain').value=.9;$('amount').textContent='0.90';$('pulse').value='Once upon a';
  inputs.forEach(c=>c.value=original);choose(0);move('reset');
};
$('run').onclick=()=>{if(playing)return pause();playing=true;$('run').textContent='Pause';move('step')};
$('save').onclick=()=>{
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify({prompts,historyRows})],{type:'application/json'}));
  a.download='whisper-'+Date.now()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
function tab(text){
  pause();$('lab').hidden=text;$('shelf').hidden=!text;
  $('tensors').setAttribute('aria-pressed',!text);$('texts').setAttribute('aria-pressed',text);
}
$('tensors').onclick=()=>tab(false);$('texts').onclick=()=>tab(true);
$('pass').onclick=()=>{
  $('record').value='Top tokens by tick. Pulse prompt '+JSON.stringify(prompts.pulse)+'\n'+historyRows.slice(-10).map(r=>r.line).join('\n');
  tab(true);window.scrollTo(0,0);
};
$('cancel').onclick=()=>{cancelled=true;$('cancel').disabled=true};
$('board').onchange=()=>{
  $('mode').disabled=$('board').value==='direct';
  if($('mode').disabled)$('mode').selectedIndex=0;
};
$('ask').onclick=async()=>{
  const board=$('board').value,separate=$('mode').selectedIndex>0;
  const keep=board!=='direct'&&$('mode').selectedIndex===2;
  const inputs={request:$('question').value,record:$('record').value};
  $('reply').replaceChildren();cancelled=false;$('cancel').disabled=false;
  const fields=['ask','question','record','board','mode','stop'].map($);
  fields.forEach(c=>c.disabled=true);
  try{
    if(keep){
      inputs.goal=inputs.request;
      $('reply').textContent='Goal copied verbatim · '+inputs.goal;
    }
    for(let i=keep?1:0;!cancelled;i++){
      $('progress').textContent='Running '+board+' · call '+(i+(keep?0:1))+' on CPU…';
      const result=await post('text',{board,separate,index:i,inputs});
      inputs[result.name]=result.text;
      const h=document.createElement('h2'),p=document.createElement('p');
      h.textContent=result.name;p.textContent=result.text;$('reply').append(h,p);
      if(i+1===result.count)break;
    }
    $('progress').textContent=cancelled?'Stopped':'Local reply';
  }catch(e){$('progress').textContent=e.message}
  finally{fields.forEach(c=>c.disabled=false);$('board').onchange();$('cancel').disabled=true}
};
$('stop').onclick=async()=>{pause();await post('stop',{});document.body.textContent='Lab shut down. You can close this tab.'};
choose(0);move('reset');
