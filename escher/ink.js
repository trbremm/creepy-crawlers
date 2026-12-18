window.addEventListener("DOMContentLoaded",()=>{
  const {studies}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="ink";
  panel.innerHTML=`<h2>One wing, one ink budget</h2>
  <p>Each wing starts with 15,008 dark pixels. Choose a half-ink trial to take away 7,504 after turn 24. The body is a separate mount. DaVinci divides the largest space. Escher looks for room between lines. One guide asks whether a faint mark separates two spaces and flags spare ink. The other predicts room for future marks in the smallest of three new spaces. Both use supplied rules.</p>
  <p><label>Question <select id="study"><option value="relation">Does it separate?</option><option value="future">Will there be room?</option><option value="inquiry">Half ink, always draw</option><option value="rest">Half ink, allow rests</option></select></label> <label>Right wing <select id="exchange"></select></label>
  <label>Turns <select id="turns"><option>0</option><option>8</option><option>24</option><option selected>48</option></select></label>
  <label>Left wing <select id="reference"><option>Original</option><option>Unguided</option><option>Mirror</option></select></label>
  <label><input id="smallPrint" type="checkbox"> Quarter scale</label></p>
  <p id="inkGuide" aria-live="polite"></p>\n  <canvas width="1280" height="1000" style="width:100%;height:auto" aria-label="Two recorded Comet wings at equal ink"></canvas>
  <p>Recorded Comet trial, seed 11. Numbers count enclosed spaces of at least 12 pixels at the indicated print size. Only the separation guide knows the quarter-size grid. Wrong advice mirrors a location or shifts a forecast by four angles. Change the timing or give the guide a mirror image to see what survives.</p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id),menu=el("exchange"),c=panel.querySelector("canvas"),g=c.getContext("2d");
  const names={both:"Guided pair",free:"Unguided pair",wrong:"Wrong advice",both4:"Guided in fours",free4:"Unguided in fours",last:"Final pass only",soloD:"Guided DaVinci",soloE:"Guided Escher"};
  for(const [key,name] of Object.entries(names))menu.add(new Option(name,key));
  function dot(x,y,r,color){
    g.fillStyle=color;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();
  }
  function mount(){
    g.save();g.translate(640,0);g.strokeStyle="#402c21";g.lineWidth=5;
    for(const sign of [-1,1]){
      g.beginPath();g.moveTo(sign*8,290);g.bezierCurveTo(sign*22,230,sign*83,217,sign*102,123);g.stroke();
      dot(sign*102,123,7,"#402c21");
      for(const [x,y] of [[48,338],[48,396],[80,456]]){
        g.beginPath();g.moveTo(0,y-18);g.lineTo(sign*x,y);g.stroke();
      }
    }
    for(let i=0;i<11;i++)dot(0,440+26*i,22-i*.98,"#493120");
    for(let i=0;i<10;i++)dot(-3,445+26*i,6-i*.27,"#bc813a");
    g.fillStyle="#3c2b21";g.beginPath();g.ellipse(0,372,31,86,0,0,Math.PI*2);g.fill();
    dot(0,285,26,"#3c2b21");dot(-9,277,5,"#e3bf74");dot(8,277,5,"#e3bf74");
    g.restore();
  }
  async function unpack(s){
    const stream=new Blob([Uint8Array.from(atob(s),x=>x.charCodeAt(0))]).stream();
    return new Uint8Array(await new Response(stream.pipeThrough(new DecompressionStream("deflate"))).arrayBuffer());
  }
  let serial=0;
  async function draw(){
    const study=el("study").value;
    const {plates:trials,scores}=studies[study];
    const half=study==="inquiry"||study==="rest";
    const labels=half?{tree:"Recursive",cut:"Upward cut",flat:"Flat sum",scramble:"Scrambled",...(study==="rest"?{clock:"Stop at 32"}:{})}:names;
    if(menu.dataset.study!==study){
      menu.dataset.study=study;
      menu.replaceChildren();
      for(const [key,name] of Object.entries(labels))menu.add(new Option(name,key));
      const steps=half?["0","8","24","Ink cut","32","48"]:["0","8","24","48"];
      el("turns").replaceChildren(...steps.map(s=>new Option(s,s)));
      el("turns").selectedIndex=steps.length-1;
      el("reference").options[1].text=half?"Upward cut":"Unguided";
      el("reference").selectedIndex=half?1:0;
    }
    const turn=++serial,k=el("smallPrint").checked?4:1,j=el("turns").selectedIndex;
    const mode=menu.value,ref=el("reference").selectedIndex;
    const pair=[[ref===2?mode:half?"cut":"free",ref?j:0],[mode,j]];
    el("inkGuide").textContent=half?"Each patch reports where a boundary may close or open at one-third scale. The recursive guide also passes local losses upward. Compare it with the flat total, a cut return path or feedback sent to the wrong fork. These are supplied rules. "+(study==="rest"&&j===5?"Turns skipped on the right — "+studies[study].rests[mode]+".":""):"";
    const masks=await Promise.all(pair.map(([key,t])=>unpack(trials[key].snap[t].ink)));
    if(turn!==serial)return;
    const paper=g.createRadialGradient(640,430,10,640,430,780);
    paper.addColorStop(0,"#fff1c9");paper.addColorStop(1,"#e0b778");
    g.fillStyle=paper;g.fillRect(0,0,c.width,c.height);mount();
    g.textAlign="center";g.fillStyle="#402818";
    pair.forEach(([key,t],side)=>{
      const {w,h}=trials[key],mask=masks[side],row=scores[key][t];
      for(let y=0;y<h;y+=k)for(let x=0;x<w;x+=k){
        let n=0;
        for(let a=0;a<k;a++)for(let b=0;b<k;b++)n+=mask[(y+b)*w+x+a];
        if(n*3>=k*k)g.fillRect(side?656+2*x:624-2*x-2*k,82+2*y,2*k,2*k);
      }
      const label=t?labels[key]+"  /  "+(row.t===24.5?"ink cut":row.t+" turns"):"Original";
      g.font="bold 34px Georgia";g.fillText(label,320+640*side,60);
      g.font="27px Georgia";g.fillText(row.cells[k===1?1:2]+" cells at "+(k===1?"one-third":"quarter")+" scale",320+640*side,928);
    });
    g.font="bold 21px Georgia";const budgets=pair.map(([key,t])=>scores[key][t].budget||15008);
    g.fillText("C O M E T     /     "+(budgets[0]===budgets[1]?budgets[0].toLocaleString("en-US")+" ink pixels per wing":budgets.join(" vs ")+" ink pixels"),640,977);
    c.dataset.frame=[study,mode,j,ref,k].join("-");
  }
  panel.onchange=draw;draw();
});
