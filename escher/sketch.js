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
