window.addEventListener("DOMContentLoaded",()=>{
  const el=id=>document.getElementById(id);
  const {board,pen,eye}=JSON.parse(el("trial-data").textContent).data;
  const ctx=el("trial").getContext("2d"), kit=Pyro.kit(ctx);
  const names=["Square","Stairs","Cup","Coil"];
  function field(text, choices){
    const label=document.createElement("label"), node=document.createElement("select");
    label.textContent=text;
    choices.forEach((v,i)=>node.add(new Option(v,i)));
    label.append(node);el("settings").append(label);
    return node;
  }
  const cue=field("Drawing",names);
  const sight=field("What the pen sees",["Ink and tip","Tip only","Cut the tissue"]);
  const flip=field("Change the reader’s paper",["No change",...Array.from({length:16},(_,i)=>
    "Row "+(1+(i>>2))+" · column "+(1+i%4))]);
  el("mode").textContent="Two live volumes · seed 11";
  el("instruction").textContent="Hide the ink. Can the pen stop? Restore it and flip one cell on the right. Only the reader sees your edit.";
  function show(){
    const result=run({board,saved:pen,cue:cue.selectedIndex,
      cut:{dry:sight.selectedIndex===1,split:sight.selectedIndex===2}});
    const pixels=result.paper.slice(), i=flip.selectedIndex-1;
    const at=i<0?-1:i%4+5*(i>>2);
    if(at>=0) pixels[at]^=1;
    const reader=develop(board,eye).look(pixels).action;
    ctx.reset();kit.ground(900,510,21);
    ctx.textAlign="center";ctx.fillStyle="#482713";ctx.font="bold 32px Georgia";
    ctx.fillText("Pen movements",225,60);ctx.fillText("Reader’s view",675,60);
    const x=t=>87+t%5*92, y=t=>122+Math.floor(t/5)*92;
    for(let t=0;t<20;t++)if(t%5<4){
      ctx.fillStyle="#91532f44";ctx.beginPath();ctx.arc(x(t),y(t),6,0,Math.PI*2);ctx.fill();
      ctx.fillStyle=pixels[t]?"#59301f":"#cea36444";
      ctx.fillRect(x(t)+413,y(t)-37,74,74);
      if(t===at){ctx.strokeStyle="#bf501b";ctx.lineWidth=6;ctx.strokeRect(x(t)+413,y(t)-37,74,74);}
    }
    const tips=result.trace.map(t=>t.tip);
    if(result.end==="limit") tips.push(tips.at(-1)+[0,1,5,-1,-5][result.trace.at(-1).action]);
    ctx.strokeStyle="#542719";ctx.lineWidth=13;ctx.lineJoin="round";ctx.lineCap="round";
    ctx.beginPath();tips.forEach(t=>ctx.lineTo(x(t),y(t)));ctx.stroke();
    ctx.fillStyle="#bd4f22";ctx.beginPath();ctx.arc(x(tips.at(-1)),y(tips.at(-1)),14,0,2*Math.PI);ctx.fill();
    const end={stop:"Stopped",edge:"Hit edge",limit:"Time limit"}[result.end];
    const label=reader?names[reader-1]:"Blank";
    ctx.fillStyle="#482713";ctx.font="28px Georgia";
    ctx.fillText(end+" · "+(tips.length-1)+" moves",225,480);ctx.fillText("Read as "+label,675,480);
    el("reading").textContent=names[cue.selectedIndex]+" requested. "+end+" after "+(tips.length-1)+" moves. Reader chose "+label+".";
  }
  el("settings").onchange=show;
  el("restore").onclick=()=>{el("settings").reset();show();};
  show();
});
