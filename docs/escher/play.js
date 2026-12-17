const byId=id=>document.getElementById(id);
const paper=byId('paper'), art=studio(paper,apprentice), state=art.settings;
const ctx=paper.getContext('2d');
let running=!matchMedia('(prefers-reduced-motion: reduce)').matches, last=0;
function redraw() {
  const view=art.draw(), a=state.sun*Math.PI/180;
  const x=600+545*Math.cos(a), y=390+335*Math.sin(a);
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
  byId('reading').textContent='Light '+state.sun+'°'+(state.pair?' · Ink gap '+view.gap+' px':' · One creature');
  byId('joint').value=state.mount;
  byId('pause').textContent=running?'Pause':'Play';
  return view;
}
function tick(now) {
  if(running && now-last>32) {
    state.time+=Math.min(.08,(now-last)/1000);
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
redraw();
requestAnimationFrame(tick);
