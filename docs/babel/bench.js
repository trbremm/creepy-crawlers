"use strict";
const $ = id => document.getElementById(id);
const ctx = document.querySelector("canvas").getContext("2d");
ctx.scale(2,2);
const P = Pyro.kit(ctx);
let pair, other, saved=[1,0], tick, rng, timer, x, prev, inverted, cut, adapter, history, note;
const table = a => a.join("");
const describe = a => table(a.slice(0,2))+" → "+table(a.slice(2));
const action = (p,i,last,mirror=adapter) => {
  const vote = j => p[j] ^ ($("scale").selectedIndex>0 && +$("hurt").value>=2);
  const sent=vote(i);
  let wire = $("delay").checked ? vote(last) : sent;
  wire ^= inverted;
  if($("force").value!=="") wire=+$("force").value;
  if(cut) wire=0;
  const heard=wire^mirror, door=p[2+heard], goal=i^$("opposite").checked;
  return {sent,wire,heard,door,goal,hit:Number(door===goal)};
};
function score(p){
  let hits=0, cost=0;
  for(const i of [0,1]) for(const j of [0,1]){
    const f=action(p,i,j);
    hits+=f.hit; cost+=f.sent*Number($("price").value);
  }
  return {hits,value:(hits-cost)/2};
}
function propose(p,state){
  const next=(Math.imul(state,1664525)+1013904223)>>>0;
  const q=p.slice(); q[next>>>30]^=1;
  const change=score(q).value-score(p).value;
  return [change>0 || (change===0 && !$("strict").checked) ? q : p,next];
}
function stop(){clearInterval(timer);timer=null;$("play").textContent="Watch them learn"}
function clean(){
  inverted=cut=adapter=0;
  for(const id of ["opposite","delay"]) $(id).checked=false;
  $("price").value=$("hurt").value=0;
  $("scale").selectedIndex=0;$("force").value="";
}
let encounter=0;
function reset(seed){
  encounter=0;$("event").textContent="";
  stop();clean();pair=[0,0,0,0];rng=seed;tick=x=prev=0;other=null;
  history=["0   "+describe(pair)];note="Both start silent.";render();
}
function done(p){return score(p).hits===4 && +$("price").value===0}
function advance(){
  if(!done(pair)){
    const old=pair; [pair,rng]=propose(pair,rng);tick++;
    prev=x;x^=1;
    note=old===pair?"Change rejected.":"Change kept.";
    history.push(tick+"   "+describe(pair)+"   "+note);
  }
  if(done(pair)){stop();note="Both doors work."}
  else if(tick%64===0){stop();note="64 proposals finished."}
  render();
}
function isolated(seed){
  let p=[0,0,0,0];
  for(let i=0;i<64&&!done(p);i++) [p,seed]=propose(p,seed);
  return p;
}
function bind(id,fn){$(id).onclick=()=>{stop();note="";fn();render()}}
$("play").onclick=()=>{if(timer)return stop();$("play").textContent="Pause";timer=setInterval(advance,530)};
bind("step",advance);
bind("reset",()=>reset(Math.floor(Math.random()*4294967296)));
bind("first",()=>reset(1));
bind("restart",()=>reset(1));
bind("encounter",()=>{
  if(encounter>=draws.length){$("event").textContent="End of stream. Begin silent to repeat.";return}
  const [seed,a,b]=draws[encounter++];
  prev=x;x=seed;
  const f=action(pair,x,prev);
  const both=$("both").checked;
  if(!f.hit){
    if(a||both)pair[x]^=1;
    if(b||both)pair[2+f.heard]^=1;
  }
  $("event").textContent="Encounter "+encounter+" · seed "+x+" sent "+f.sent+
    " · door "+f.door+(f.hit?" opened.":" missed. " + ((both||a)?"Scout changed. ":"")+((both||b)?"Keeper changed.":""));
  history.push("Encounter "+encounter+"   "+describe(pair));
  note="Showing the next response.";
});
bind("seed",()=>{prev=x;x^=1});
bind("flip",()=>inverted^=1);
bind("cut",()=>cut^=1);
bind("clear",()=>{inverted=cut=adapter=0;$("force").value="";$("delay").checked=false});
bind("apart",()=>{
  reset(1);$("strict").checked=false;
  pair=isolated(1);other=isolated(6);
  history.push("A   "+describe(pair),"B   "+describe(other));note="Two valleys grew separately.";
});
bind("meet",()=>{
  if(!other)other=[0,1,0,1];
  for(const i of [0,1])[pair[i],other[i]]=[other[i],pair[i]];
  adapter=0;note="Scouts crossed.";history.push("Swap   "+describe(pair));
});
bind("join",()=>{adapter=1-action(pair,0,0,0).hit;note="Tried seed 0."});
bind("save",()=>saved=pair.slice(0,2));
bind("grow",()=>{pair=[...saved,...pair.slice(2)];note="A new scout grew."});
for(const el of document.querySelectorAll("input,select")) el.oninput=()=>{stop();note="";render()};
function text(s,x,y,size=19,bold=false){P.label(String(s),x,y,{size,align:"center",bold})}
function bug(cx,cy,dir,scale,active){
  ctx.save();ctx.translate(cx,cy);ctx.scale(dir*scale,scale);
  P.smudge(-14,47,80,10);
  for(const k of [-1,1])for(let i=-1;i<=1;i++){
    const u=i*30;
    P.leg([[u,0],[u*1.65,k*(42+7*i)],[u*2.15-18,k*56]],2.2,{seed:7+i});
  }
  for(let i=3;i>=0;i--)P.ball(10-i*16,0,21-i,{ry:27-i,seed:i+1,n:100});
  for(const k of [-1,1]){
    P.line([[35,k*8],[62,k*30],[78,k*27]],{seed:12+k});P.knot(78,k*27,3);
  }
  P.ball(35,0,18,{wash:active?Pyro.tint("ember",.32):null});
  for(const k of [-1,1])P.knot(44,k*8,3);
  ctx.restore();
}
globalThis.addEventListener?.('davinci-redraw', () => render());
function render(){
  const f=action(pair,x,prev), hidden=$("hide").checked;
  const multi=$("scale").selectedIndex, n=+$("hurt").value;
  P.ground(720,470);
  if(multi===2)P.circle(360,165,325,{ry:117});
  text(multi?multi===1?"the council":"sensory cells":"the scout",145,43,23,true);
  text(multi===2?"motor cell":"the keeper",575,43,23,true);
  P.thread([202,166],[518,166],{sag:12,w:1.6});
  if(multi){
    for(let i=0;i<3;i++) {
      P.thread([155,100+i*66],[230,166]);
      bug(133,100+i*66,1,.48,pair[x]^(i<n));
    }
  } else bug(145,166,1,1.04,pair[x]);
  bug(575,166,-1,1.04,f.door);
  P.ball(360,171,33,{wash:f.wire?Pyro.tint("ember",.45):null});
  text(cut?"×":f.wire,360,182,34,true);
  text(cut?"cut":$("delay").checked?"one tick late":inverted?"reversed":"wire",360,113,20);
  text("seed "+x+"   →   "+f.sent,145,272,22);
  text(f.heard+"   →   door "+f.door,575,272,22);
  text(adapter?"mirror fitted":"straight",360,237,17);
  P.thread([32,299],[688,299],{sag:2});
  text(f.hit?"The right door lifted":"The seed was missed",360,340,26,true);
  for(const i of [0,1]){
    const a=action(pair,i,prev),u=190+340*i;
    text("seed "+i+"    ·    "+a.sent+"  →  "+a.heard+"    ·    door "+a.door,u,389,20,i===x);
    text(a.hit?"open":"miss",u,424,19);
  }
  $("story").textContent="Proposal "+tick+" · "+score(pair).hits+"/4 histories · return "+score(pair).value.toFixed(1)+" / 2. "+note;
  $("flip").setAttribute("aria-pressed",!!inverted);$("cut").setAttribute("aria-pressed",!!cut);
  $("cost").textContent=$("price").value;$("injury").textContent=n;$("hurt").disabled=!multi;
  $("genes").hidden=hidden;
  $("valley").textContent=hidden?"":("Here "+describe(pair)+(other?" · Away "+describe(other):"")+
    ". The keeper lifts door "+pair[3]+" when it hears 1.");
  $("dna").textContent=JSON.stringify({send:pair.slice(0,2),read:pair.slice(2),mirror:adapter});
  $("kept").textContent="Stored scout "+table(saved);
  $("past").textContent=hidden?"":history.slice(-16).join("\n");
  const i=+$("third").value;
  $("time").textContent=["00","01","10"][i]+" → door "+($("forget").checked?i%2:i);
}
reset(1);
