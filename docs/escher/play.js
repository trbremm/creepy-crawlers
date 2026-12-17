const byId=id=>document.getElementById(id);
const liveAssets={...apprentice,strokes:{...apprentice.strokes},radii:{...apprentice.radii}};
const liveForms={...drawingForms}, liveCards=structuredClone(drawingCards);
function contours() {
  const forms=composeContours(+byId('curve').value);
  for(const [name,{strokes,radius}] of Object.entries(forms)) {
    liveForms[name]=name;
    liveAssets.strokes[name]=strokes;
    liveAssets.radii[name]=radius;
  }
}
contours();
liveCards.moth=makeMoth();
for(const card of [liveCards.fish,liveCards.barbell]) for(const part of card.parts)
  part.form=({fin:'fork',head:'gill',spine:'scute',shaft:'grip',weight:'sleeve'})[part.role]||part.form;
const paper=byId('paper'), art=studio(paper,liveAssets), state=art.settings;
byId('curve').oninput=()=>{contours();redraw();};
const ctx=paper.getContext('2d'), optics=materialStudy(ctx), medium=optics.scene;
function syncMedium() {
  byId('medium').value=medium.mode;
  byId('waterControls').hidden=medium.mode!=='water';
  byId('sizeRow').hidden=byId('plainRow').hidden=medium.mode==='paper';
  byId('separation').value=medium.gap;
  byId('reverse').checked=medium.reverse;
  byId('plain').checked=medium.plain;
}
byId('medium').onchange=e=>{
  Object.assign(medium,{mode:e.target.value,reverse:false,gap:210,plain:false});
  syncMedium();redraw();
};
byId('size').oninput=e=>{medium.radius=+e.target.value;redraw();};
byId('separation').oninput=e=>{medium.gap=+e.target.value;redraw();};
byId('reverse').onchange=e=>{medium.reverse=e.target.checked;redraw();};
byId('plain').onchange=e=>{medium.plain=e.target.checked;redraw();};
byId('cancel').onclick=()=>{
  Object.assign(medium,{gap:0,reverse:true});
  syncMedium();redraw();
};
let running=!matchMedia('(prefers-reduced-motion: reduce)').matches, last=0;
const subject=byId('subject');
const initialHint=byId('hint').textContent;
const rigs=Object.fromEntries(Object.entries(liveCards).map(([key,dna])=>
  [key,DrawingRig.grow(dna,liveForms)]));
let sketch=null;
function changeSubject() {
  const detailed=subject.value==='sketch';
  byId('pair').hidden=byId('bones').parentElement.hidden=byId('depth').parentElement.hidden=detailed;
  byId('crowd').hidden=detailed||!state.pair;
  if(detailed) {
    for(const id of ['curveRow','releaseRow','travelRow','editor']) byId(id).hidden=true;
    for(const id of ['mount','bend']) byId(id).parentElement.hidden=true;
    state.time=0;
    byId('hint').textContent='Change the description and press Draw. Try switching left to right or changing a count.';
    redraw();return;
  }
  const insect=subject.value==='insect',rig=rigs[subject.value], dna=rig?.save();
  const rod=subject.value==='barbell', custom=subject.value==='custom';
  const moth=subject.value==='moth';
  byId('curveRow').hidden=insect;
  byId('curveRow').querySelector('label').textContent=rod?'Bevel':moth?'Scallops':custom?'Contour':'Tail fork';
  byId('bend').parentElement.querySelector('label').textContent=moth?'Wing tilt':'Spine bend';
  const driven=dna?.drive.some(v=>v!==0);
  const locks=dna?.joints.filter(j=>j.kind==='lock' && j.between[0]===dna.root) || [];
  byId('releaseRow').hidden=!driven || !locks.length;
  byId('travelRow').hidden=!driven;
  byId('travelRow').querySelector('label').textContent=rod?'Turn the rod':'Motion';
  byId('release').replaceChildren(new Option(rod?'Neither weight':'None',''));
  for(const j of locks) {
    const id=j.between[1];
    byId('release').add(new Option(rod?(id==='left'?'Left weight':'Right weight'):id,id));
  }
  byId('editor').hidden=insect;
  byId('message').textContent='';
  byId('gene').value=insect?'':JSON.stringify(dna,null,2);
  byId('mount').parentElement.hidden=!insect;
  byId('bend').parentElement.hidden=!insect && !dna.joints.some(j=>j.kind==='hinge');
  byId('release').value='';
  byId('travel').value=0;
  state.time=0;
  art.useRig(insect?null:rigs[subject.value]);
  byId('hint').textContent=insect?initialHint:moth?'Pause and slide Scallops to change the edges. Follow the eyespots as the two pairs of wings move on separate hinges.':custom?'Show the joints to check your drawing. Each orange dot marks a hinge or a released joint.':rod?
    'Choose a weight to release. Drag the turn slider to scrub the motion. Show the joints to see the gap open.':
    'Show the joints and bend the spine. The tail fin turns around the last orange joint. Pale joints hold the eyes in place.';
  redraw();
}
subject.onchange=changeSubject;
byId('apply').onclick=()=>{
  let next;
  try {
    next=DrawingRig.grow(JSON.parse(byId('gene').value),liveForms);
  } catch {
    byId('message').textContent='Check the JSON, forms and joint anchors. The current drawing is unchanged.';
    return;
  }
  if(!rigs.custom) subject.add(new Option('My drawing','custom'));
  rigs.custom=next;
  subject.value='custom';
  changeSubject();
  byId('message').textContent='Drawing updated.';
};
byId('release').onchange=e=>{
  state.release=e.target.value||null;
  state.time=0;state.travel=0;byId('travel').value=0;
  redraw();
};
byId('travel').oninput=e=>{
  running=false;
  state.travel=+e.target.value;
  state.time=Math.acos(1-state.travel/.75)/1.4;
  redraw();
};
function redraw() {
  const view=subject.value==="sketch"?drawDescription(sketch,ctx,state.time,state.sun):art.draw(), a=state.sun*Math.PI/180;
  optics.apply(state.time,view.dark);
  const x=600+545*Math.cos(a), y=390+335*Math.sin(a);
  if(subject.value!=='sketch') {
  ctx.save();
  ctx.translate(x,y);
  ctx.strokeStyle='#a6531b';
  ctx.fillStyle=Pyro.tint('ochre',.48);
  ctx.lineWidth=3;
  ctx.beginPath();ctx.arc(0,0,15,0,2*Math.PI);ctx.fill();ctx.stroke();
  for(let i=0;i<12;i++) {
    ctx.rotate(Math.PI/6);ctx.beginPath();ctx.moveTo(21,0);ctx.lineTo(30,0);ctx.stroke();
  }
  ctx.restore();
  }
  byId('reading').textContent='Light '+state.sun+'°'+(state.pair?' · Ink gap '+view.gap+' px':' · One drawing');
  byId('joint').value=state.mount;
  byId('pause').textContent=running?'Pause':'Play';
  return view;
}
function tick(now) {
  if(running && now-last>32) {
    state.time+=Math.min(.08,(now-last)/1000);
    if(!byId('travelRow').hidden) {
      state.travel=.75*(1-Math.cos(state.time*1.4));
      byId('travel').value=state.travel;
    }
    last=now;
    redraw();
  }
  requestAnimationFrame(tick);
}
for(const key of ['sun','mount','bend','depth']) byId(key).oninput=event=>{
  state[key]=+event.target.value; redraw();
};
function shine(event) {
  const rect=paper.getBoundingClientRect();
  if(medium.mode!=='paper') {
    medium.x=Math.round(1200*(event.clientX-rect.left)/rect.width);
    medium.y=Math.round(780*(event.clientY-rect.top)/rect.height);
    medium.x=Math.max(0,Math.min(1200,medium.x));
    medium.y=Math.max(0,Math.min(780,medium.y));
    redraw();return;
  }
  const a=Math.atan2(((event.clientY-rect.top)/rect.height-.5)*780/335,
                     ((event.clientX-rect.left)/rect.width-.5)*1200/545);
  state.sun=Math.round((360+a*180/Math.PI)%360);
  byId('sun').value=state.sun;
  redraw();
}
paper.onpointerdown=e=>{paper.setPointerCapture(e.pointerId);shine(e);};
paper.onpointermove=e=>{if(paper.hasPointerCapture(e.pointerId)) shine(e);};
byId('bones').onchange=e=>{state.bones=e.target.checked;redraw();};
byId('pause').onclick=()=>{running=!running;redraw();};
byId('pair').onclick=()=>{
  state.pair=!state.pair;
  art.reset();
  byId('pair').textContent=state.pair?'Draw alone':'Add a friend';
  byId('crowd').hidden=!state.pair;
  byId('depth').disabled=!state.pair;
  redraw();
};
byId('crowd').onclick=()=>{art.reset(180,42);redraw();};
if(location.hash==='#moth'||location.hash==='#fish'||location.hash==='#barbell') subject.value=location.hash.slice(1);
if(['#glass','#silver','#water'].includes(location.hash)) {
  subject.value='moth';medium.mode=location.hash.slice(1);
}
syncMedium();
changeSubject();
requestAnimationFrame(tick);
