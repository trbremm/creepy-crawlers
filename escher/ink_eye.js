window.addEventListener("DOMContentLoaded",()=>{
  const {inkEye,scale,sketch:old}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const box=document.createElement("section");
  box.className="cc-stage";box.id="ink-eye";
  box.innerHTML=`<h2>Spend a stroke or take a look?</h2>
    <p>A second look costs one stroke. One press leaves no ink and another raises a false alarm. The pen can pay to inspect five pixels, try again, move on or stop.</p>
    <label>Energy <input type="number" min="1" max="40" value="17"></label>
    <label>Dry press <select></select></label>
    <label>Eye <select><option value="live">Learned choice</option><option value="always">Always look</option><option value="never">Never look</option><option value="sham">Misleading view</option><option value="cut">Disconnect return</option></select></label>
    <button type="button">Draw</button>
    <p><canvas width="336" height="252" style="max-width:100%;height:auto" aria-label="Ink actually left on paper"></canvas></p>
    <label>Replay <input type="range" min="0" max="0" value="0"></label>
    <p aria-live="polite">Press Draw to begin.</p>
    <p>The older pen supplies 14 planned moves. The new eye follows the tip and decides when to inspect it. The two cheap signals can disagree. A retry is reliable. Try press 11 to see what happens where two lines overlap.</p>`;
  document.querySelector("main").append(box);
  const [energy,step]=box.querySelectorAll("input"),[dry,mode]=box.querySelectorAll("select");
  for(let n=14;n>=1;n--)dry.add(new Option(String(n),n));
  const canvas=box.querySelector("canvas"),g=canvas.getContext("2d"),status=box.querySelector("[aria-live]");
  const eyes={broad:old.eyes,local:scale.piece.eyes};
  let result;
  function show(){
    if(!result)return;
    const p=Array(432).fill(0),events=result.events.slice(0,+step.value);
    for(const e of events)if(["ink","retry"].includes(e.kind))mark(p,24,e.m);
    p.forEach((v,i)=>{
      g.fillStyle=["#f6e8cc","#dfc49c","#b69c7e","#87746a","#594d54","#332d37"][Math.round(5*v)];
      g.fillRect(i%24*14,Math.floor(i/24)*14,14,14);
    });
    const e=events.at(-1),count=k=>events.filter(v=>v.kind===k).length;
    const label={ink:"Drew",dry:"No ink",retry:"Pressed again",look:"Looked"};
    status.textContent=(e?label[e.kind]:"Blank")+" · "+(e?.left??result.scene.budget)+" left · "+
      count("look")+" looks · "+count("retry")+" retries";
    canvas.dataset.paper=JSON.stringify(p);
  }
  step.oninput=show;
  box.querySelector("button").onclick=()=>{
    const n=+dry.value,budget=Math.min(40,Math.max(1,Math.floor(+energy.value)));
    energy.value=budget;
    const scene={dry:n,alarm:n===14?5:14,fault:1,mode:mode.value,price:1,budget};
    result=run({...inkEye,scene,eyes});
    step.max=step.value=String(result.events.length);
    step.value=step.max;
    show();
  };
  if(location.hash==="#ink-eye")box.scrollIntoView();
});
