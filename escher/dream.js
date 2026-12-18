window.addEventListener("DOMContentLoaded",()=>{
  const el=id=>document.getElementById(id);
  const {board,artists,rooms,rest}=JSON.parse(el("trial-data").textContent).data;
  const paint=plate(el("trial").getContext("2d"),artists);
  const form=el("settings");
  function choose(label,entries){
    const l=document.createElement("label"), node=document.createElement("select");
    l.textContent=label;
    entries.forEach((v,i)=>node.add(new Option(v,i)));
    l.append(node);form.append(l);
    return node;
  }
  const room=choose("Dreamscape",["Room I","Room II"]);
  const study=choose("Experience",["Eight taps","Only watch","Four taps","Eight with a stuck pad"]);
  const question=choose("Intervention",["Light A · hold B dark","Light A alone","Light B · hold A dark","Two overlapping pulses"]);
  const time=choose("Time",Array.from({length:12},(_,i)=>"Tick "+(i+1)));
  time.options[0].defaultSelected=false;
  time.options[2].defaultSelected=true; time.selectedIndex=2;
  const reveal=document.createElement("button");
  reveal.type="button";reveal.className="cc-btn";form.append(reveal);
  const letters="ABCD";
  el("mode").textContent="Live inquiry · seed 11";
  el("instruction").textContent="Try A alone in both rooms. Now hold B dark. Rings mark held lights. Arrows show a direct effect when the other lights are held dark. A dashed arrow takes two ticks. A question mark means unresolved.";
  function ask(){
    const seq=Array.from({length:13},(_,t)=>[
      [1,0,null,null],[1,null,null,null],[0,1,null,null],
      [Number(t%3===0),Number(t%5<2),null,null]][question.selectedIndex]);
    return {steps:12,clamps:seq[0],background:0,program:seq};
  }
  // Recover the map from responses to isolated hypothetical taps.
  // Never look inside a pupil or a world to draw an edge.
  function map(answer){
    const links=[];
    for(let i=0;i<4;i++)for(let j=0;j<4;j++)if(i!==j){
      const clamps=[0,0,0,0];clamps[j]=null;clamps[i]=1;
      const response=answer({background:0,clamps,steps:2});
      const t=response.findIndex(row=>row[j]===1);
      if(t>=0)links.push([i,j,t+1]);
    }
    return links;
  }
  function observe(q){
    const history=[q.clamps.map(x=>x??q.background)];
    for(let i=1;i<=q.steps;i++)
      history.push(world.tick(rooms[room.selectedIndex],history,q.background,q.program?.[i]??q.clamps));
    return history.slice(1);
  }
  const describe=row=>row.map((v,i)=>letters[i]+" "+(v===null?"?":v?"on":"off")).join(" · ");
  let forecast,opened=false;
  function show(){
    const q=ask(),t=time.selectedIndex;
    const frame=opened?observe(q)[t]:forecast.frames[t];
    const edges=opened?map(observe):forecast.edges;
    const heading=(opened?"Observed":"Predicted")+"  ·  "+room.options[room.selectedIndex].text+"  ·  Tick "+(t+1);
    const caption=opened?"Predicted   "+describe(forecast.frames[t]):"Pandora’s taps   "+(forecast.path||"none");
    const footer=opened?"Observed   "+describe(frame):"Solid · one tick      Dashed · two ticks      Ring · held";
    paint({frame,edges,locks:q.program[t+1],title:heading,caption,footer});
    el("reading").textContent=heading+" · "+describe(frame)+" · "+
        (edges.map(([a,b,d])=>letters[a]+"→"+letters[b]+" ("+d+")").join(", ")||"No links resolved");
    reveal.textContent=opened?"Return to prediction":"Reveal outcome";
  }
  function dream(){
    const specimen=rooms[room.selectedIndex];
    const passive=world.run({board,world:specimen,mode:"passive",backgrounds:rest});
    const practice=world.run({board,world:specimen,saved:passive.saved,
      mode:study.selectedIndex===3?"stuck":"active",
      backgrounds:[rest.concat(rest),[],rest,rest.concat(rest)][study.selectedIndex]});
    const mind=investigator(board,practice.saved);
    forecast={frames:mind.predict(ask()),edges:map(mind.predict),
              path:practice.log.map(r=>letters[r.port]).join("  ")};
    opened=false;show();
  }
  reveal.onclick=()=>{opened=!opened;show();};
  form.onchange=dream;
  el("restore").onclick=()=>{form.reset();dream();};
  dream();

  // A separate experiment. Only the bench sees the chosen response sequence.
  const {search,prior}=JSON.parse(el("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.innerHTML=`<h3>Six questions in four rooms</h3>
    <p>One key lights each room. Pandora can add one key at a time.
    She expects the light to stay as she last saw it. Move the faulty
    switch and see which room she returns to.</p>
    <label>Fault in <select id="where"><option>C</option><option>B</option>
    <option>A</option><option>D</option></select></label>
    <label>First failure <select id="when"><option>Two keys</option>
    <option>Three keys</option></select></label>
    <p id="next"></p><button type="button" class="cc-btn" id="step">Try it</button>
    <ol id="history"></ol>`;
  el("reading").after(panel);
  let pupil,action,n;
  const state=v=>v?"lit":"dark";
  function prepare(){
    action=n<6?pupil.choose(6-n):null;
    el("step").textContent=action?"Try it":"Run again";
    el("next").textContent=action?
      `Next question · ${letters[action.i]} with ${action.keys.length} keys. Prediction · ${state(pupil.forecast(action.i,action.keys))}.`:
      "Six questions spent. Did she reach the fault?";
  }
  function begin(){
    n=0;pupil=searchMind(search,prior);
    el("history").replaceChildren();prepare();
  }
  panel.onchange=begin;
  el("step").onclick=()=>{
    if(!action)return begin();
    const {i,keys}=action;
    const pattern=letters[i]===el("where").value?(el("when").selectedIndex?"101":"010"):"111";
    const bit=Number(pattern[keys.length-2]);
    const result=pupil.learn(action,bit);
    const line=document.createElement("li");
    line.textContent=`${letters[i]} · ${keys.length} keys · ${state(bit)} · ${result.error?"surprise":"as expected"}`;
    el("history").append(line);n++;prepare();
  };
  begin();
});
