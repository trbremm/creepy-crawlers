window.addEventListener("DOMContentLoaded",()=>{
  const {log,eyes}=JSON.parse(document.getElementById("trial-data").textContent).data.sketch;
  const brains=eyes.map(({organ,state})=>develop(organ,state));
  const box=document.createElement("section");
  box.className="cc-stage";
  box.id="sketch";
  box.innerHTML=`<h2>Which stroke makes a rock?</h2>
  <p>Escher saw a shaded rock and started with blank paper. Each move cost a little of the reward for recognition. Replay the shortest of three drawings. Try removing the last stroke and then the fifth.</p>
  <label>Strokes <input type="range" min="0" max="${log.length-1}" value="${log.length-1}"></label>
  <label>Leave out <select><option value="0">None</option></select></label>
  <label><input type="checkbox"> Scatter ink inside each camera cell</label>
  <p><canvas width="336" height="252" style="max-width:100%;height:auto" aria-label="Recorded pen strokes on a blank sheet"></canvas></p>
  <p aria-live="polite"></p>
  <p>Three frozen brains read the new picture through a five by five camera. They practised on complete pictures of the same four objects and blank paper. The pen learnt how long to draw in advance. You control the replay.</p>`;
  document.querySelector("main").append(box);
  const c=box.querySelector("canvas"),g=c.getContext("2d"),sel=box.querySelector("select");
  const [step,scatter]=box.querySelectorAll("input");
  for(let i=1;i<log.length;i++)sel.add(new Option(String(i),i));
  function paint(){
    const paper=Array(432).fill(0);
    for(let i=0;i<+step.value;i++)if(i+1!==+sel.value)mark(paper,24,log[i].move);
    if(scatter.checked){
      const bins=Array.from({length:25},()=>[]);
      paper.forEach((v,i)=>bins[Math.floor(i%24*5/24)+5*Math.floor(Math.floor(i/24)*5/18)].push(i));
      let s=19;
      for(const row of bins)for(let i=row.length-1;i>0;i--){
        s=(1664525*s+1013904223)>>>0;
        const a=row[i],b=row[s%(i+1)];
        [paper[a],paper[b]]=[paper[b],paper[a]];
      }
    }
    paper.forEach((ink,i)=>{
      g.fillStyle=["#f6e8cc","#dfc49c","#b69c7e","#87746a","#594d54","#332d37"][Math.round(ink*5)];
      g.fillRect(i%24*14,Math.floor(i/24)*14,14,14);
    });
    const votes=brains.map(brain=>brain.look(camera(paper)).action);
    c.dataset.votes=JSON.stringify(votes);
    box.querySelector("[aria-live]").textContent="Step "+step.value+" of "+(log.length-1)+" · "+
      votes.map(i=>["blank","rock","ball","block","peak"][i]).join(" / ");
  }
  box.addEventListener("input",paint);
  paint();
  if(location.hash==="#sketch")box.scrollIntoView();
});

window.addEventListener("DOMContentLoaded",()=>{
  const {sketch,scale}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const load=({organ,state})=>develop(organ,state);
  const broad=sketch.eyes.map(load);
  const box=document.createElement("section");
  box.className="cc-stage";box.id="scale";
  box.innerHTML=`<h2>When is a line broken?</h2>
  <p>These are recorded movements. Six frozen readers vote again after each edit. The broad view asks which object it is. The close view asks whether the marks resemble intact paths.</p>
  <label>Drawing <select><option value="outline">First outline</option><option value="join">Small breaks lesson</option><option value="tips">Sense line ends</option><option value="waves">Ink pulses</option><option value="late">Finer pulse scale</option><option value="piece">Small pieces</option><option value="old">Earlier pen</option></select></label>
  <label>Close view <select><option value="outline">Trained on scatter</option><option value="join">Also trained on small breaks</option><option value="waves">Follow ink pulses</option><option value="late">Separate 95% from 80%</option><option value="piece">Trained on small pieces</option></select></label>
  <label>Remove <select></select></label>
  <label><input type="checkbox"> Scatter ink</label>
  <p><canvas width="336" height="252" style="max-width:100%;height:auto" aria-label="Edited pen replay"></canvas></p>
  <p aria-live="polite"></p>
  <p>The first extra receptors count nearby ink and straight runs. The last measure how much ink a pulse can reach in 8, 16, 24 and 32 steps. Practice used rectangles. Two lessons earned no reward and left the sheet blank. A vote for intact can still miss a gap.</p>`;
  document.querySelector("main").append(box);
  const [drawing,eye,drop]=box.querySelectorAll("select");
  const canvas=box.querySelector("canvas"),g=canvas.getContext("2d");
  function paint(){
    const moves=drawing.value==="old"?sketch.log.slice(0,-1).map(r=>r.move):scale[drawing.value].moves;
    if(drop.length!==moves.length+1){
      drop.replaceChildren(new Option("None",0));
      moves.forEach((m,j)=>drop.add(new Option(String(j+1),j+1)));
    }
    let p=Array(432).fill(0);
    moves.forEach((m,j)=>{if(j+1!==+drop.value)mark(p,24,m);});
    if(box.querySelector("input").checked)p=scatter(p,19);
    p.forEach((ink,i)=>{
      g.fillStyle=["#f6e8cc","#dfc49c","#b69c7e","#87746a","#594d54","#332d37"][Math.round(ink*5)];
      g.fillRect(i%24*14,Math.floor(i/24)*14,14,14);
    });
    const coarse=broad.map(r=>r.look(camera(p)).action);
    const signal=detail(p,["waves","late","piece"].includes(eye.value)?eye.value:eye.value==="join");
    const close=scale[eye.value].eyes.map(load).map(r=>r.look(signal).action);
    canvas.dataset.votes=JSON.stringify({coarse,close});
    const count=a=>a.filter(v=>v===1).length;
    box.querySelector("[aria-live]").textContent=moves.length+" recorded moves · rock "+count(coarse)+"/3 · intact "+count(close)+"/3";
  }
  box.addEventListener("input",paint);paint();
  if(location.hash==="#scale")box.scrollIntoView();
});
