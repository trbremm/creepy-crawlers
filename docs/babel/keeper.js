"use strict";
function newKeeper(practice) {
  const {program,cut,prepare,createStepper}=KeeperBoard;
  const p=prepare(program,[]), slot=k=>program.inputs[k][0];
  const buy=program.outputs.buy[0];
  let pending=null, sender, truth, reply, pulse;
  // Deliver the two external messages only after the compiled choice.
  p.steps.splice(cut,0,
    [slot("reply"), pay => (reply=pay ? sender(1) : null) ?? 0, [[buy,0,0]]],
    [slot("pulse"), () => pulse=sender(truth), [[buy,0,0]]]);
  const step=createStepper(p);
  function turn(door,scout,mode) {
    truth=door;
    sender=scout==="mirror" ? x=>1-x : ()=>1;
    const out=step([[slot("seen"),Number(pending!==null)],[slot("miss"),pending??0]]);
    const get=k=>Number(out[Object.keys(program.outputs).indexOf(k)]);
    const picked=get("door"), paid=get("buy"), miss=Number(picked!==door);
    pending=mode==="none" || (mode==="paid" && !paid) ? null : miss ^ Number(mode==="flip");
    return {history:[..."abcde"].map(get).join(""),paid,picked,miss,pulse,reply,door,pending};
  }
  for(const d of practice) turn(+d,"one","hit");
  return turn;
}

function view() {
  const el=id=>document.getElementById(id);
  const ctx=document.querySelector("canvas").getContext("2d");
  ctx.scale(2,2);
  const P=Pyro.kit(ctx);
  const label=(s,x,y,size=23,bold=false)=>P.label(String(s),x,y,{size,align:"center",bold});
  let turn, n, fees, misses;
  let repaintPaint;
  globalThis.addEventListener?.('davinci-redraw', () => repaintPaint?.());
  function paint(row) {
    repaintPaint = () => paint(row);
    P.ground(660,420);
    label(row ? "Memory used this turn" : "Practice doors",330,42,26,true);
    const word=row?.history ?? el("start").value;
    P.thread([92,94],[568,94],{sag:4,w:1.6});
    for(let i=0;i<5;i++){
      const x=158+i*86;
      P.ball(x,94,27,{wash:Pyro.tint(+word[i]?"moss":"ochre",.22),seed:i+5});
      label(word[i],x,102,25,true);
    }
    label("old",66,102);label("new",596,102);
    for(const side of [0,1]){
      const x=side?528:132, open=side===row?.picked;
      P.smudge(x,342,83,9);
      P.nervous([[x-61,340],[x-61,208],[x-38,178],[x+38,178],[x+61,208],[x+61,340],[x-61,340]],{w:2});
      for(let j=0;j<4;j++)P.seg(x-49+33*j,216,x-49+33*j,333,{a:.23,seed:j});
      if(side===row?.door){
        P.ball(x,312,17,{ry:22,wash:Pyro.tint("moss",.42)});
        P.line([[x,295],[x+1,279],[x+12,271]]);
        P.ball(x+16,270,9,{ry:5});
      }
      if(open)P.arrow(330+(side?69:-69),261,x+(side?-72:72),261,{w:3});
      label(side,x,213,28,true);
      label(open?"picked":side?"right":"left",x,384,24,open);
    }
    label(row ? row.paid ? "Asked · "+row.reply : "Waited" : "Keeper",330,181,24,true);
    P.smudge(330,310,71,10);
    for(const k of [-1,1])for(let i=-1;i<=1;i++)
      P.leg([[330+k*12,256+i*15],[330+k*44,246+i*24],[330+k*60,268+i*34]],2.5);
    for(let i=2;i>=0;i--)P.ball(330,236+i*20,24+i*2,{ry:21,seed:i+3,n:130});
    for(const k of [-1,1]){
      P.line([[330+k*8,222],[330+k*20,206],[330+k*40,202]]);
      P.knot(330+k*40,202,3);P.knot(330+k*10,230,4);
    }
    if(row)label("Pulse "+row.pulse,330,350,24);
  }
  function play(door) {
    const row=turn(door,el("scout").value,el("feedback").value);
    n++;fees+=row.paid;misses+=row.miss;
    paint(row);
    const message=(row.miss?"Miss. ":"Hit. ")+(row.pending===null?"No news for the next turn.":"The keeper hears “"+(row.pending?"miss":"hit")+"”.");
    el("result").textContent=message;
    el("cost").textContent="Questions "+fees+" · Misses "+misses+" · Total cost "+(fees+20*misses);
    const li=document.createElement("li");
    li.textContent=row.history+" · "+(row.paid?"asked":"waited")+" · picked "+row.picked+" · seed "+door;
    const trail=el("trail");trail.prepend(li);trail.start=n;
    if(trail.children.length>5)trail.lastChild.remove();
  }
  function reset(){
    turn=newKeeper(el("start").value);n=fees=misses=0;
    el("trail").replaceChildren();el("cost").textContent="";
    el("result").textContent="Hide a seed to start.";
    paint(null);
  }
  el("left").onclick=()=>play(0);el("right").onclick=()=>play(1);
  el("start").onchange=el("reset").onclick=reset;
  reset();
}
if(typeof document!=="undefined")view();
