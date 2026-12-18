"use strict";
(()=>{
  const $=id=>document.getElementById(id);
  const c=$("board").getContext("2d"),p=Pyro.kit(c);
  const access=Instruments.keys,engine=Hive.engine(Instruments.adapters);
  const red="#a64929",blue="#396f72",dark="#58391f";
  const point=(n,r)=>[334+r*Math.sin(n*Math.PI/6),374-r*Math.cos(n*Math.PI/6)];
  const label=(s,x,y,size=23,col=dark)=>p.label(s,x,y,{align:"center",size,bold:true,col});
  const buttons=[...document.querySelectorAll("[data-tool]")];
  const eye="shield/east/eye";
  let tool=access[0],last;
  function see(parent,child){
    const bitmap=Instruments.adapters[0].emit(child);
    return {parent,child:engine.read("draw@1",bitmap,access),sign:1};
  }
  let evidence=[see(2,3)];
  function model(r,shared){
    return Hive.edit(Hive.example(),shared?"source":"use",shared?"mark":eye,r);
  }
  function mark(n,color,r,ghost=false){
    const [x,y]=point(n,r);
    p.circle(x,y,22,{w:2,a:.65});
    p.ball(x,y,16,{fill:ghost?"#f6deb1":color,w:1.6});
    if(ghost)label("?",x,y+8,23,red);
    else p.ball(x-3,y-4,4,{fill:"#ffedcc"});
  }
  function plate(t,answers,west){
    p.ground(960,760);
    label("The turning shield",334,56,31);
    p.ball(334,374,235,{fill:"#d8ac71",w:3,n:1000});
    p.ball(334,374,212,{fill:"#f1d6a5",w:2,n:600});
    for(let i=0;i<12;i++){
      const [x,y]=point(i,270);
      label(String(i),x,y+8,24);
      p.ball(...point(i,224),4,{fill:dark});
      p.seg(...point(i,196),...point(i,210),{w:1.6});
      p.seg(...point(i,44),...point(i,188),{a:.18,w:1});
    }
    for(const n of [t-2,t+2]){
      p.tube([[334,374],point(n,90),point(n,145)],8);
      p.knot(...point(n,145),8);
    }
    p.tube([[334,374],point(t,105),point(t,193)],10);
    p.ball(...point(t,193),10,{fill:dark});
    p.ball(334,374,39,{fill:"#c78c42",w:2});
    label(String(t),334,383,26);
    if(west!==null)mark(west,blue,108);
    for(const n of new Set(answers))mark(n,red,172,answers.length!==1);
    label("Study mark",214,706,21,red);label("Mirrored copy",449,706,21,blue);
    p.seg(635,90,635,668,{a:.42});
  }
  function instrument(raw,n){
    const labels=["Pointer ink","After 12 ticks","Interval from C"];
    label(labels[access.indexOf(tool)],797,166,25);
    if(raw===null){
      label("?",795,400,86,red);
      label("Waiting for evidence",797,584,20);
    }else{
      if(tool===access[2]){
        p.circle(797,366,110,{w:2});
        label(raw,797,374,25,red);
      }else{
        const side=Math.sqrt(raw.length),dx=258/side;
        p.plate(658,226,278,278);
        for(let i=0;i<raw.length;i++) if(raw[i]==="1"){
          p.knot(668+(i%side+.5)*dx,236+(Math.floor(i/side)+.5)*dx,dx*.54);
        }
      }
      label("Read back  "+n,797,584,24,red);
    }
  }
  function show(){
    const t=+$("turn").value,shared=$("both").checked;
    const lesson=Hive.infer(evidence);
    $("degrees").textContent=(t*30)+"°";
    buttons.forEach(b=>b.setAttribute("aria-pressed",b.dataset.tool===tool));
    const selected=lesson.status==="resolved"?lesson.candidates[0]:null;
    const answers=lesson.candidates.map(r=>Hive.pos(r,Hive.mod(t+2)));
    let west=shared?null:Hive.mod(t-3),raw=null,n=null;
    last=null;
    if(selected){
      const d=model(selected,shared);
      last=engine.run(d,t,tool,access);
      raw=last.output.find(x=>x.path===eye).data;
      n=engine.read(tool,raw,access);
      west=engine.read(tool,last.output.at(-1).data,access);
      $("tree").textContent=Hive.expand(d,t).map(row=>
        "  ".repeat(row.path.split("/").length-1)+row.path.split("/").at(-1)+" → "+row.name+" · "+row.position).join("\n");
    }else $("tree").textContent="shield → rim → mark\n"+lesson.candidates.map(r=>r.mode+" "+r.value).join("  or  ");
    plate(t,answers,west);
    instrument(raw,n);
    const conflict=lesson.status==="conflict";
    $("repair").hidden=!conflict;
    $("lesson").textContent=conflict?"Neither rule fits. Was another mechanism moving the mark? Correct the lesson or forget it.":
      selected?(selected.mode==="follow"?"The mark follows the rim.":"The mark stays at a fixed position.")+" Change your answer to correct the lesson.":
      "At rest both marks fit position 3. After a quarter turn, is the red mark at 6 or still at 3?";
    $("home").textContent=conflict?"The half-turn fooled the reader. It predicted 5 at a quarter turn. The reverse-moving mark reached 11.":
      selected?"The selected tool reads position "+n+". "+(shared?"Both copies use this rule.":"Only the study mark was edited."):
      "Two explanations remain. "+(answers[0]===answers[1]?"Turn the shield to separate them.":"The possible positions are "+answers.join(" and ")+".");
    $("why").textContent=["The reader compares a tiny ink image with twelve possible pointers.",
      "A position sets the start of a moving pattern. The reader sees only the final grid.",
      "Each position maps to an upward interval from C in semitones. No audio or note sequence."][access.indexOf(tool)];
    $("save").disabled=!last;
    for(const id of ["paint","light"])$(id).setAttribute("aria-pressed",selected?.mode===(id==="paint"?"follow":"fixed"));
  }
  function teach(data){
    evidence=data;
    $("receipt").textContent="";show();
  }
  $("paint").onclick=()=>teach([see(2,3),see(5,6)]);
  $("light").onclick=()=>teach([see(2,3),see(5,3)]);
  $("clear").onclick=()=>teach([see(2,3)]);
  $("counter").onclick=()=>teach([see(0,2),see(6,8),see(3,11)]);
  $("extra").onclick=()=>{
    const result=Hive.investigate({
      models:[1,0,-1],examples:evidence.map(s=>({input:s.parent,observed:s.child})),
      probes:[1,2],predict:(slope,turn)=>Hive.mod(evidence[0].child+slope*turn)
    });
    const check=see(7,7);
    const prediction=Hive.mod(evidence[0].child+result.candidates[0]*check.parent);
    $("receipt").textContent=result.status==="resolved" && prediction===check.child?
      "Reverse motion fits. At parent 7 it predicted 7 and the new drawing matched. This extra rule is still experimental.":
      "This explanation failed the new observation.";
  };
  $("both").onchange=show;
  $("turn").oninput=show;
  buttons.forEach(b=>b.onclick=()=>{tool=b.dataset.tool;show();});
  $("save").onclick=()=>{
    if(!last)return;
    const body=JSON.stringify({schema:1,evidence,shared:$("both").checked,record:last});
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([body],{type:"application/json"}));
    a.download="hive-lesson.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  $("open").onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    try{
      if(f.size>100000)throw Error("Lesson too large");
      const data=JSON.parse(await f.text());
      if(data.schema!==1||typeof data.shared!=="boolean")throw Error("Unsupported lesson");
      const fit=Hive.infer(data.evidence);
      const replay=engine.replay(data.record,access),r=replay.receipt;
      if(fit.status!=="resolved"||JSON.stringify(model(fit.candidates[0],data.shared))!==JSON.stringify(r.description))
        throw Error("The observation and description disagree");
      tool=r.key;$("turn").value=r.turn;$("both").checked=data.shared;
      evidence=fit.evidence;show();
      $("receipt").textContent="Verified and restored. Try a new turn.";
    }catch(err){$("receipt").textContent="Rejected. "+err.message;}
    e.target.value="";
  };
  show();
})();
