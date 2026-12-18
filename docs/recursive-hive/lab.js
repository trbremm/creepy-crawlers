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
  let tool=access[0],last,search=null;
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
  function discover(data){
    if(data.some(s=>s.sign!==1))throw Error("Expected unmirrored training data");
    return Discovery.infer(data.map(s=>[s.parent,s.child]),[0,1,2,3,4,6,8,10]);
  }
  function formula(code){
    const stack=[];
    for(const t of code){
      if(t==="+"||t==="*"){
        const b=stack.pop(),a=stack.pop();
        stack.push("("+a+t+b+")");
      }else stack.push(String(t));
    }
    return stack[0];
  }
  function discovered(r){return {mode:"expression",value:r.program};}
  function show(){
    const t=+$("turn").value,shared=$("both").checked;
    const lesson=Hive.infer(evidence);
    $("degrees").textContent=(t*30)+"°";
    buttons.forEach(b=>b.setAttribute("aria-pressed",b.dataset.tool===tool));
    const selected=search?(search.program?discovered(search):null):lesson.status==="resolved"?lesson.candidates[0]:null;
    const answers=search?search.options[Hive.mod(t+2)]:lesson.candidates.map(r=>Hive.pos(r,Hive.mod(t+2)));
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

    $("lesson").textContent=conflict?"Neither rule fits. Was another mechanism moving the mark? Correct the lesson or forget it.":
      selected?(selected.mode==="follow"?"The mark follows the rim.":"The mark stays at a fixed position.")+" Change your answer to correct the lesson.":
      "At rest both marks fit position 3. After a quarter turn, is the red mark at 6 or still at 3?";
    $("home").textContent=conflict?"The half-turn fooled the reader. It predicted 5 at a quarter turn. The mark reached 11.":
      selected?"The selected tool reads position "+n+". "+(shared?"Both copies use this rule.":"Only the study mark was edited."):
      "Two explanations remain. "+(answers[0]===answers[1]?"Turn the shield to separate them.":"The possible positions are "+answers.join(" and ")+".");
    $("why").textContent=["The reader compares a tiny ink image with twelve possible pointers.",
      "A position sets the start of a moving pattern. The reader sees only the final grid.",
      "Each position maps to an upward interval from C in semitones. No audio or note sequence."][access.indexOf(tool)];
    if(search){
      if(selected){
        const y=Array.from({length:12},(_,x)=>Discovery.run(selected.value,x));
        const steps=new Set(y.map((v,i)=>Hive.mod(y[(i+1)%12]-v)));
        const shift=steps.size===1?[...steps][0]:null;
        const motion=shift===null?"The step varies.":shift===0?"The mark stays still.":
          "Each rim step moves the mark "+Math.min(shift,12-shift)+(shift===1||shift===11?" step ":" steps ")+(shift>6?"counterclockwise.":"clockwise.");
        $("lesson").textContent=motion+" One program fits within the search language.";
        $("tree").textContent+="\n\nx = rim position\n"+formula(selected.value)+" mod 12";
        $("home").textContent="Rim "+Hive.mod(t+2)+" → observed mark "+n+". Turn the shield to try another position.";
      }else{
        $("lesson").textContent=search.count?"Still ambiguous. No program saved.":"No arithmetic program fits these observations.";
        $("tree").textContent="Unresolved";
        $("home").textContent=search.count?search.count+" possible behaviours remain.":"The recording falls outside the search language.";
        if(search.rejected){$("lesson").textContent="The fit failed on unseen data.";$("home").textContent="Rejected. No rule saved.";}
      }
    }
    $("save").disabled=$("twice").disabled=$("thrice").disabled=!last;
    $("relay").textContent="";
    for(const id of ["paint","light"])$(id).setAttribute("aria-pressed",selected?.mode===(id==="paint"?"follow":"fixed"));
  }
  function teach(data){
    search=null;$("trace").textContent="";evidence=data;
    $("receipt").textContent="";show();
  }
  $("paint").onclick=()=>teach([see(2,3),see(5,6)]);
  $("light").onclick=()=>teach([see(2,3),see(5,3)]);
  $("clear").onclick=()=>teach([see(2,3)]);
  $("counter").onclick=()=>{
    const source=$("recording").value.trim().split(/[,\s]+/).map(Number);
    if(source.length!==12||source.some(v=>!Number.isInteger(v)||v<0||v>11)){
      $("receipt").textContent="Enter twelve whole positions between 0 and 11.";return;
    }
    const view=x=>see(x,source[x]);
    const pairs=[0,6,3].map(view),trail=[];
    let fit=discover(pairs);
    trail.push(fit.total+" behaviours → "+fit.count+" after three views");
    const cap=$("limit").checked?1:5;
    for(let i=0;i<cap && fit.status==="ask";i++){
      const x=fit.ask;
      pairs.push(view(x));
      fit=discover(pairs);
      trail.push("Probe "+x+" → "+fit.count+" left");
    }
    evidence=pairs;search=fit;
    $("trace").textContent=trail.join(". ")+".";
    $("receipt").textContent="";
    if(fit.program){
      const sealed=[5,7,9,11];
      const predictions=sealed.map(x=>Discovery.run(fit.program,x));
      const hits=sealed.filter((x,i)=>view(x).child===predictions[i]).length;
      $("receipt").textContent=hits+"/4 sealed views predicted. "+(hits===4?"Ready to transfer.":"Rule failed. The fit is rejected.");
      if(hits!==4){search={...fit,rejected:true,program:null,count:0,options:fit.options.map(()=>[])};}
    }
    show();
  };
  $("both").onchange=show;
  $("turn").oninput=show;
  buttons.forEach(b=>b.onclick=()=>{tool=b.dataset.tool;show();});
  function relay(depth){
    if(!last)return;
    const desc=last.receipt.description;
    const path=x=>{
      const steps=[x];
      for(let i=0;i<depth;i++){
        const rec=engine.run(desc,Hive.mod(x-2),tool,access);
        x=engine.read(tool,rec.output.find(v=>v.path===eye).data,access);
        steps.push(x);
      }
      return steps;
    };
    const seen=[];
    let fit=discover(seen);
    while(fit.status==="ask"){
      const x=fit.ask;
      seen.push({parent:x,child:path(x).at(-1),sign:1});
      fit=discover(seen);
    }
    const start=Hive.mod(+$("turn").value+2);
    const trail=path(start).join(" → ");
    if(!fit.program){$("relay").textContent=trail+". Still unresolved.";return;}
    const hits=[5,7,9,11].filter(x=>Discovery.run(fit.program,x)===path(x).at(-1)).length;
    const same=Array.from({length:12},(_,x)=>Discovery.run(fit.program,x)===x).every(Boolean);
    $("relay").textContent=trail+". "+seen.length+" questions. "+hits+"/4 sealed views. "+
      (same?"The final position equals the start. The intermediate steps are hidden.":"The final rule is "+formula(fit.program)+" mod 12.");
  }
  $("twice").onclick=()=>relay(2);
  $("thrice").onclick=()=>relay(3);
  $("save").onclick=()=>{
    if(!last)return;
    const body=JSON.stringify({schema:search?2:1,evidence,shared:$("both").checked,record:last});
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([body],{type:"application/json"}));
    a.download="hive-lesson.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  $("open").onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    try{
      if(f.size>100000)throw Error("Lesson too large");
      const data=JSON.parse(await f.text());
      if(![1,2].includes(data.schema)||typeof data.shared!=="boolean")throw Error("Unsupported lesson");
      const fit=Hive.infer(data.evidence);
      const candidate=data.schema===2?discover(data.evidence):null;
      const binding=candidate?(candidate.program?discovered(candidate):null):
        fit.status==="resolved"?fit.candidates[0]:null;
      const replay=engine.replay(data.record,access),r=replay.receipt;
      if(!binding||JSON.stringify(model(binding,data.shared))!==JSON.stringify(r.description))
        throw Error("The observation and description disagree");
      tool=r.key;$("turn").value=r.turn;$("both").checked=data.shared;
      evidence=fit.evidence;search=candidate;$("trace").textContent="";show();
      $("receipt").textContent="Verified and restored. Try a new turn.";
    }catch(err){$("receipt").textContent="Rejected. "+err.message;}
    e.target.value="";
  };
  show();
})();
