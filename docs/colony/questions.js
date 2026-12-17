'use strict';
const $=id=>document.getElementById(id);
const triples=Colony.rows(3), names=['00','01','10','11'];
let scale=1, serial=1, spent=0, events=[], tests=[], answers=[], remote=false, saved;
let gene=structuredClone(Inquiry.gene), selected=0, proposal=-1, note='Tap a question above or ask the beetle to pick.';
const board=$('board'), ctx=board.getContext('2d'), pen=Pyro.kit(ctx);
ctx.scale(2,2);
const body=()=>Colony.anatomy[scale-1];
const world=()=>Colony.world(scale);
const exposed=t=>t.consume(0)!==t.consume(1);
function allowed(i){
  const t=world().sense(triples[i]);
  return {all:true,masked:!exposed(t),same:triples[i][0]===triples[i][1],diff:triples[i][0]!==triples[i][1]}[$('access').value];
}
const menu=()=>triples.filter((_,i)=>allowed(i));
const seen=()=>[0,1].filter(w=>tests[w]!==undefined);
const fits=()=>names.filter(g=>answers.every((a,w)=>a===+g[w]));
const verdict=()=>tests.includes(false)?'Neighbour failed':seen().length===2?'I trust this neighbour':seen().length?'One trial still missing':'No revealing trial yet';
const left=()=>+$('budget').value-spent;
function trace(mind,animal,observer=mind){
  events.unshift({mind,animal,observer});
}
function select(i){
  selected=i;
  $('pick').value=i;
}
function reset(reason){
  events=[]; tests=[]; answers=[]; spent=0; proposal=-1;
  note=reason;
  select(triples.findIndex((_,i)=>allowed(i)));
  render();
}
function choose(){
  const rows=menu(), guess=selected;
  if(remote && left()<rows.length){
    note='Too little left to ask the other colony.';
    render();return;
  }
  const [source,sink]=body();
  const result=Inquiry.choose(remote?Inquiry.gene:gene,rows,seen(),sink,source,remote);
  spent+=result.calls;
  proposal=result.index<0?-1:triples.indexOf(rows[result.index]);
  if(proposal<0){
    note=seen().length===2?'Both inputs tested. You can still retest.':'No allowed question tests a missing input.';
  }else{
    select(proposal);
    note=(guess===proposal?'You called it! ':'Your pick was '+triples[guess].join('')+'. ')+
      'I pick '+triples[proposal].join('')+'. Change it or try it.';
  }
  trace((remote?'Other colony · '+result.calls+' requests. ':'Local. ')+note,'');
  render();
}
function ask(){
  const price=+$('price').value;
  if(left()<price){note='Insufficient budget for one trial.';render();return}
  const bits=triples[selected], t=world().sense(bits), w=t.wire[0];
  const id='P'+serial, rule=$('provider').value;
  const session=Colony.session([{id,gene:rule,online:rule!=='off'}],{price,budget:left()});
  const response=session.ask(id,t.wire);
  spent+=session.cost;
  const description=bits.join('')+' → wire '+w;
  const how=proposal<0?'Manual':proposal===selected?'Chosen':'Overruled';
  if(!session.valid(response)){
    note='No reply. The previous evidence stays.';
    trace(description+' · no reply','No reply');
  }else{
    const flipped=$('lie').checked;
    $('lie').checked=false;
    const raw=response.output ^ Number(flipped);
    const ok=t.accept(raw), open=exposed(t), visible=!$('blind').checked;
    const prior=tests[w];
    if(visible && answers[w]!==undefined && answers[w]!==raw) delete tests[w];
    if(visible) answers[w]=raw;
    else if(open && prior!==ok) delete answers[w];
    if(open) tests[w]=ok;
    const animal='Output '+t.consume(raw)+' · '+(ok?'passed':'failed');
    const mind=how+' '+description+(visible?' · reply '+raw:'')+' · '+(ok?'passed':'failed')+(open?'':' under cover');
    trace(mind,animal,mind+' · '+id+' ['+rule+'] sent '+response.output+(flipped?' (flipped)':'')+' · goal '+t.goal);
    note=(open&&prior!==undefined&&prior!==ok?'Revision! ':'')+(open?mind:'The outcome is fixed here. '+(visible?'The reply is still visible.':'No reply is visible.'));
  }
  if(session.valid(response)&&!exposed(t)&&gene[0]==='00000101'){
    gene=structuredClone(Inquiry.gene);
    note+=' Wasted trial. I’ll check whether a reply can matter next time.';
  }
  session.close();proposal=-1;render();
}
// The full sweep belongs exclusively to the owner's view.
function inspect(){
  const rule=$('provider').value;
  if(rule==='off')return 'Neighbour absent.';
  const misses=triples.filter(row=>{
    const t=world().sense(row);
    return !t.accept(Colony.read([rule,'x'],t.wire));
  });
  const mistaken=misses.length && seen().length===2 && !tests.includes(false);
  return 'P'+serial+' · '+rule+' now passes '+(8-misses.length)+'/8. '+
    (mistaken?'False trust! Retest '+misses[0].join('')+'. ':'')+
    'Changing this rule keeps the old notes.';
}
function render(){
  const lens=$('lens').value, observer=lens==='observer', animal=lens==='animal';
  $('hiddenWorld').hidden=!observer;
  $('hint').hidden=observer;
  $('status').textContent=animal?'Receiving beetle · '+(events.find(e=>e.animal)?.animal||'waiting'):'P'+serial+' · '+verdict();
  $('message').textContent=animal?'I see the outcome and the verdict.':note;
  $('knowledge').textContent=animal?'The experimenter keeps the notes.':
    'Tables fitting visible replies · '+fits().join(' / ')+'. Tested wires · '+(seen().join(', ')||'none')+'.';
  $('truth').textContent=observer?inspect():'';
  $('trace').replaceChildren();
  for(const entry of events) if(entry[lens]){
    const row=document.createElement('li');row.textContent=entry[lens];$('trace').append(row);
  }
  $('priceVal').textContent=$('price').value;
  $('budgetVal').textContent=$('budget').value;
  $('cost').textContent=spent+' / '+$('budget').value+' spent';
  $('ask').textContent='Try '+triples[selected].join('');
  $('connect').disabled=remote;
  $('cut').disabled=!remote;
  $('choose').textContent=remote?'Ask other colony':'Pick a question';
  $('grow').disabled=!saved;
  $('tree').textContent='Local · '+(gene[0]==='00000101'?'new wire':'new wire with visible effect')+' · '+gene[0]+'\n'+(saved?'Saved in this tab · '+saved:'No genome saved yet.');
  $('taskText').textContent=scale===1?'Match the first two bits or let the last one switch the light on.':'Light only when the first two differ and the last is on.';
  for(const option of $('pick').options) option.disabled=!allowed(+option.value);
  draw();
}
for(const [i,row] of triples.entries()) $('pick').add(new Option(row.join(''),i));
$('pick').onchange=()=>{select(+$('pick').value);render()};
$('choose').onclick=choose;
$('ask').onclick=ask;
$('lens').onchange=render;
$('access').onchange=()=>{
  proposal=-1;
  if(!allowed(selected))select(triples.findIndex((_,i)=>allowed(i)));
  note='The menu changed. Pick again.';render();
};
for(const id of ['budget','price']) $(id).oninput=render;
$('provider').onchange=()=>{trace('','','P'+serial+' now uses '+$('provider').value);render()};
$('new').onclick=()=>{
  serial++;
  $('provider').value=names[(names.indexOf($('provider').value)+3)%4];
  reset('A new stranger. No shared notes.');
};
$('task').onclick=()=>{scale=4-scale;reset('New task. Try the same method.')};
$('connect').onclick=()=>{remote=true;note='A neighbouring specialist is listening.';render()};
$('cut').onclick=()=>{remote=false;proposal=-1;note='Disconnected. Pick again for a local choice.';render()};
$('save').onclick=()=>{saved=JSON.stringify(gene);render()};
$('grow').onclick=()=>{
  gene=JSON.parse(saved);
  remote=false;serial++;$('lie').checked=false;
  reset('New population. Only the selector came along.');
};
$('reset').onclick=()=>location.reload();
function label(s,x,y,size=23){
  pen.label(s,x,y,{align:'center',size,bold:true});
}
function beetle(x,y,r,color,turn,t){
  ctx.save();ctx.translate(x,y);ctx.rotate(turn);ctx.scale(r,r);
  pen.smudge(5,12,53,43,{a:.23});
  for(const side of [-1,1]){
    for(let i=-1;i<=1;i++){
      const d=Math.sin(t+i+side)*3;
      pen.leg([[side*16,i*14],[side*(40-5*i*i),i*30-7],[side*(55+d),i*41+7],[side*(60+d),i*42+6]],[3,2.4,1,.6]);
    }
    pen.curve([[side*6,-34],[side*12,-54],[side*30,-53+Math.cos(t)*4]]);
  }
  pen.ball(0,-29,14,{wash:Pyro.tint('rust')});
  for(let s of [-1,1]){
    pen.knot(s*7,-35,3);
    pen.ball(s*12,6,14,{ry:31,wash:Pyro.tint(color,.42)});
    for(let j=0;j<4;j++)pen.knot(s*(9+j%2*7),j*11-10,3);
  }
  pen.ball(0,-17,20,{ry:10,wash:Pyro.tint('clay')});ctx.restore();
}

const pos=i=>[90+180*(i%4),55+90*Math.floor(i/4)];
board.onclick=e=>{
  const rect=board.getBoundingClientRect();
  const x=(e.clientX-rect.left)*720/rect.width,y=(e.clientY-rect.top)*440/rect.height;
  const i=triples.findIndex((_,i)=>Math.hypot(x-pos(i)[0],y-pos(i)[1])<42);
  if(i>=0&&allowed(i)){select(i);render()}
};
globalThis.addEventListener?.('davinci-redraw', () => draw());
function draw(){
  const animal=$('lens').value==='animal';
  pen.ground(720,440,13);
  if(animal){
    beetle(360,190,2,'moss',0,1);
    label(events.find(e=>e.animal)?.animal||'Waiting for a trial',360,372,31);
    return;
  }
  for(const [i,row] of triples.entries()){
    const [x,y]=pos(i);
    ctx.save();if(!allowed(i))ctx.globalAlpha=.22;
    pen.thread([x,y],[360,255],{w:i===selected?3:.8,sag:0,a:i===selected?.85:.22});
    pen.ball(x,y,36,{wash:Pyro.tint(i===selected?'ember':proposal===i?'moss':'ochre',i===selected?.78:.3)});
    label(row.join(''),x,y+8,26);
    if(i===proposal)pen.circle(x,y,41,{w:2});
    ctx.restore();
  }
  pen.thread([113,255],[601,255],{w:2});
  beetle(105,255,.92,'sea',Math.PI/2,1);
  beetle(615,255,.92,'moss',-Math.PI/2,2);
  label(remote?'Specialist':'Socket',105,335);
  label('P'+serial,615,335);
  pen.ball(360,255,42,{wash:Pyro.tint('moss',.33)});
  label('wire '+world().sense(triples[selected]).wire[0],360,262,24);
  label('Replies still possible',360,340,26);
  for(const [i,g] of names.entries()){
    const x=90+180*i;
    ctx.save();if(!fits().includes(g))ctx.globalAlpha=.23;
    pen.ball(x,390,36,{wash:Pyro.tint('sea',.35)});
    label(g,x,399,29);ctx.restore();
  }
}
render();

$('hatch').onclick=()=>{
  gene=['00000101','x','y','z'];
  remote=false;serial++;
  reset('A novice wants to try a new wire.');
};
