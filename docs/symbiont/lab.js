"use strict";
const el = id => document.getElementById(id);
const kit = Pyro.kit(el("board").getContext("2d"));
const side = i => i ? "right" : "left";
const label = (s,x,y,size=26,bold=false) => kit.label(String(s),x,y,{size,align:"center",bold});
const settings = () => Object.fromEntries([...document.querySelectorAll("main select, main input")]
  .map(e=>[e.id,e.type==="checkbox"?e.checked:e.value]));

// Only generated binary schedules. Python remains the compiler.
function stepThrough(program,pair,raw,ask) {
  let prev = [], current;
  for(let t=0;t<5;t++){
    current = [];
    const input = {write:t===0,a:t?0:pair[0],b:t?0:pair[1],query:t===4&&raw,ask:t===4&&ask};
    for(const [key,[slot]] of Object.entries(program.inputs)) current[slot]=input[key];
    for(const [dest,op,args] of program.steps){
      const [x,y,z] = args.map(([slot,delay,init]) =>
        slot<0 || t<delay ? Number(init) : (delay?prev:current)[slot]);
      if(op==="select") current[dest]=x?y:z;
      else if(op==="nonzero") current[dest]=Number(x!==0);
      else throw Error(op);
    }
    prev=current;
  }
  return Object.fromEntries(Object.entries(program.outputs).map(([k,[slot]])=>[k,current[slot]]));
}

function measure(s){
  const pair=[...s.pair].map(Number), goal=Number(s.goal), secret=Number(s.secret);
  const raw=goal ^ Number("BD".includes(s.host));
  const program=frozen.programs[s.adapter+Number(s.memory)+s.policy];
  const state=stepThrough(program,pair.map(v=>v^Number(s.stale)),raw^Number(s.reverse),!s.local);
  const fallback=s.local?pair[goal]:0;
  const value=state.send?state.reply^Number("CD".includes(s.host)):fallback;
  return {state,raw,truth:pair[goal]^secret,answer:value^secret,alone:fallback^secret,
    steps:program.steps.length*5};
}

function beetle(x,y,dir,seed){
  for(const sign of [-1,1]){
    for(let i=-1;i<=1;i++){
      const a=x+dir*i*47, b=y+sign*50;
      kit.tube([[a,b],[a-dir*23,b+sign*37],[a-dir*54,b+sign*(54+i*8)]],[6,4,1],{seed:seed+i});
    }
    kit.thread([x+dir*80,y+sign*12],[x+dir*140,y+sign*72],{seed});
  }
  kit.ball(x-16*dir,y,85,{ry:68,seed});
  kit.scribble(x-17*dir,y,54,{n:65,seed});
  kit.ball(x+66*dir,y,39,{ry:42,seed});
  for(const sign of [-1,1]) kit.knot(x+dir*85,y+sign*14,6);
}

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(s,r){
  repaintDraw = () => draw(s, r);
  const m=r.state;
  kit.ground(900,570,11);
  label("Host "+s.host,166,63,36,true);
  label("Symbiont",728,63,36,true);
  label("asks for "+side(+s.goal),166,103);
  label("socket "+s.adapter,728,103);
  beetle(158,265,1,6);
  beetle(735,265,-1,17);
  kit.ball(143,265,39);
  label(+s.secret?"flip":"keep",143,273,27,true);
  for(let j=0;j<2;j++){
    const x=711+j*77;
    if(j===m.index) kit.circle(x,265,38,{w:4});
    kit.ball(x,265,31,{wash:j===m.index?Pyro.tint("moss",.46):null});
    label(j?m.b:m.a,x,277,36,true);
    label(j?"R":"L",x,203,22);
  }
  kit.arrow(310,213,590,213,{w:3,head:15});
  label("request  "+r.raw,450,190,30,true);
  label(s.reverse?"wire reversed":"read "+side(m.index),450,273);
  if(m.send) kit.arrow(590,318,310,318,{w:3,head:15});
  else kit.thread([310,318],[590,318]);
  label(m.send?"reply  "+m.reply:"silence",450,360,30,true);
  kit.thread([46,412],[854,412]);
  for(const [x,name,v] of [[164,"Alone",r.alone],[450,"Together",r.answer],[736,"Needed",r.truth]]){
    label(name,x,461,27);
    label(v,x,525,53,true);
  }
}

let previous, count=0;
function play(s){
  previous=s;
  const r=measure(s), m=r.state, ok=r.answer===r.truth;
  draw(s,r);
  el("verdict").textContent=(ok?"Correct. ":"Miss. ")+
    (r.answer===r.alone?"Same decision alone. ":ok?"The reply rescued the decision. ":"The reply spoiled a correct decision. ")+
    (s.guess!==""?(+s.guess===r.answer?"You called it.":"Your prediction differed."):"");
  el("status").textContent="Live · five ticks · "+r.steps+" circuit operations · "+m.send+" reply bit";
  const item=document.createElement("li");
  item.textContent=s.host+" / "+s.adapter+" · "+s.pair+" · "+side(+s.goal)+" → "+r.answer+(ok?" ✓":" ×");
  const history=el("history");
  history.prepend(item);
  history.start=++count;
  if(history.children.length>5) history.lastChild.remove();
  el("message").textContent="Write "+s.pair+(s.stale?" inverted":"")+", wait three ticks, then read "+
    side(m.index)+" = "+m.read+". Host "+(s.local?"has its own copy.":"needs a reply.");
  el("genes").textContent=JSON.stringify({...frozen.genomes[s.adapter],retention:s.memory,assist:s.policy},null,2)+
    "\nProbe survivors  "+frozen.profiles[s.adapter].map(p=>p.surviving.length).join(" → ");
  const a=frozen.scores[s.host];
  el("record").textContent="Host "+s.host+" on 16 reserved trials. Alone "+a.alone[0]+
    ", fitted "+a.compiled[0]+", reversed "+a.wrong[0]+", direct lookup "+a.direct[0]+".";
}
el("play").onclick=()=>play(settings());
el("again").onclick=()=>{
  for(const [k,v] of Object.entries(previous)) el(k)[typeof v==="boolean"?"checked":"value"]=v;
  play(previous);
};
el("repair").onclick=()=>{
  el("adapter").value=el("host").value;
  el("reverse").checked=false;
  el("memory").checked=true;
  el("policy").value="asked";
  play(settings());
};
document.querySelector("main").onchange=()=>el("status").textContent="Changes ready. Run the next exchange.";
play(settings());
