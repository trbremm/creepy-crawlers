"use strict";
const by=id=>document.getElementById(id);
const studies=[
  ["A reed is a green straight stem with five leaves on the left.",
   "A sun is a gold flower with eight petals.",
   "A lantern is a reed with a sun at its tip.",
   "A gate is a lantern beside a mirrored lantern.",
   "Draw a gate beside a lantern.",
   "Make the third reed teal."],
  ["A frond is a purple tentacle curling right with four suckers on the left.",
   "A fan is a mirrored frond beside a frond.",
   "Draw a fan.", "Give the second frond 7 suckers."],
  ["A comet is a red triangle.","A moon is a blue circle.",
   "A comet feels warm.","A moon feels cool.",
   "Draw the cool one beside the warm one."],
  ["A bud is a pink flower with nine petals.",
   "A shell is a teal star.","Draw a shell beside a bud."]
];
// Change only the middle count. All three still inherit the first colour.
studies.push([...studies[0].slice(0,-1), "Give the second reed 3 leaves."]);
const hints=[
 "Change five to seven. All three stems grow more leaves. Then try “Give the second reed 3 leaves.”",
 "Change the number on one arm. Try a second mirror. Does it undo the first?",
 "Exchange warm and cool in the definitions. The same final sentence will now draw a different arrangement.",
 "Try a one-name memory. In the live lab, insert “Wait.” after the second sentence. Which name survives?",
 "Try changing the first green to red and draw. Reset this study, choose Describe ink, then Draw description. Change only the first green again. What happens to the middle stem?"
];
const paper=by("paper"),ink=paper.getContext("2d",{willReadFrequently:true});
const button=by("run"),memory=by("memory"),words=by("words");
if(typeof window.capacityTrace==="function"){
  memory.add(new Option("Live volume","live"));
  memory.add(new Option("Live · input cut","cut"));
  memory.value="live";
}
function status(text,error=false){
  by("status").dataset.error=error?"yes":"no";
  by("status").textContent=text;
}
function busy(value){
  document.querySelectorAll("#controls button,#controls input,#controls select,textarea").forEach(e=>e.disabled=value);
  if(!value){by("again").disabled=!by("caption").dataset.text;voice();}
}
function resetCaption(){
  by("caption").textContent="";
  delete by("caption").dataset.text;
  by("again").disabled=true;
}
function line(parent,key,value){
  const p=document.createElement("p"),b=document.createElement("b");
  b.textContent=key+"   ";p.append(b,value);parent.append(p);
}
async function run(){
  busy(true);
  try{
    const text=by("print").checked?PrintReader.channel(words.value):words.value;
    const steps=Garden.parse(text),mode=memory.value;
    status("Reading "+steps.length+" sentences…");
    const slots=["cut","live"].includes(mode)?
      await window.capacityTrace(steps.map(s=>s.line),mode==="cut"):
      steps.map(()=>mode==="one"?1:24);
    const plan=Garden.compile(steps,slots);
    const draft=document.createElement("canvas");
    draft.width=1200;draft.height=780;draft.getContext("2d",{willReadFrequently:true});
    const result=Garden.render(draft,plan,by("fit").checked);
    ink.drawImage(draft,0,0);
    resetCaption();
    const levels=by("levels");levels.replaceChildren();
    const subject=steps.find(s=>s.id)?.id||"draw";
    const glyph=PrintReader.print(subject[0]);
    const path=document.createElement("p");
    path.append(glyph," → "+subject+" → "+plan.items.map(x=>x.labels.join(" / ")||x.scene[0].kind).join("  ·  "));
    levels.append(path);
    line(levels,"Ink",result.map(t=>t.pins.length+" marks").join("  ·  "));
    line(levels,"Fit",result.filter(t=>t.scale<t.proposed).length+" of "+result.length+" resized after measuring");
    by("steps").replaceChildren();
    for(const [i,s] of steps.entries()){
      const li=document.createElement("li");
      li.textContent=s.line+"  ·  "+plan.history[i].kept.length+" / "+slots[i]+" names";
      by("steps").append(li);
    }
    status("Drawn from "+steps.length+" sentences. Try describing the ink.");
  }catch(e){status(e.message+" Last paper kept.",true);}
  finally{busy(false);}
}
async function study(){
  const i=+by("example").selectedIndex;
  words.value=studies[i].join("\n");
  by("hint").textContent=hints[i];
  await run();
}
button.onclick=run;
by("example").onchange=study;
by("read").onclick=async()=>{
  busy(true);resetCaption();status("Testing possible descriptions against the ink…");
  try{
    const answer=await describeInk(ink.getImageData(0,0,1200,780));
    by("caption").textContent=by("caption").dataset.text=answer.text;
    status("Exact redraw after "+answer.attempts+" trials. Names are invented. The paper cannot tell me how it felt.");
  }catch(e){status(e.message,true);}
  finally{busy(false);}
};
by("again").onclick=()=>{
  words.value=by("caption").dataset.text;
  run();
};
by("file").onchange=async e=>{
  const file=e.target.files[0];if(!file)return;
  try{
    const image=await createImageBitmap(file);
    if(image.width!==1200||image.height!==780)throw Error("Choose a 1200 by 780 Garden PNG.");
    ink.clearRect(0,0,1200,780);ink.drawImage(image,0,0);image.close();
    resetCaption();by("levels").replaceChildren();by("steps").replaceChildren();
    status("Paper loaded. Try Describe ink.");
  }catch(e){status(e.message,true);}
};
by("save").onclick=()=>{
  const link=document.createElement("a");
  link.download="garden.png";link.href=paper.toDataURL();link.click();
};
function voice(){
  const local=window.speechSynthesis?.getVoices().find(v=>v.localService && /^en/i.test(v.lang));
  by("speak").disabled=!local;
  if(local) by("speak").onclick=()=>{
    speechSynthesis.cancel();
    const phrase=new SpeechSynthesisUtterance(by("caption").dataset.text||words.value);
    phrase.voice=local;speechSynthesis.speak(phrase);
  };
}
window.speechSynthesis?.addEventListener("voiceschanged",voice);
voice();
study();
