window.addEventListener("DOMContentLoaded",()=>{
  const {stone,observer}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="look";
  panel.innerHTML=`<h2>Look first, then move the light</h2>
  <p>These eight rocks have the same outline. Each of three patches can rise or sink. Cajal can measure the difference between two pixels across a patch or ask for the sum of those differences. Escher shades the reported shape under the opposite lamp.</p>
  <p><label>Rock <select id="rockNumber"></select></label>
  <label>Relief <select id="rockDepth"><option value="3">Strong</option><option value="1">Shallow</option></select></label>
  <label>Evidence <select id="rockCut"><option value="live">Normal</option><option value="outline">No measurements</option><option value="swap">Exchange A and B</option><option value="erase">Forget each earlier look</option><option value="split">Cut the mesh</option></select></label></p>
  <canvas width="936" height="284" style="width:100%;height:auto" aria-label="Observed rock, prediction and target under the other lamp"></canvas>
  <p id="lookRead" aria-live="polite"></p>
  <p>Try rock 1 with shallow relief. The model knows where it can look. We supply the three patch locations, their depth and the rule that turns a report into slopes. Cajal gets only measurements from the first view. All eight alternatives share the same background shape.</p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id),canvas=panel.querySelector("canvas"),g=canvas.getContext("2d");
  for(let i=0;i<8;i++)el("rockNumber").add(new Option(String(i+1),i));
  const pen=artist(stone.board,stone.frozen,{raw:true});
  const tones=v=>Math.max(0,Math.min(4,Math.floor(2.5+2.7*v)));
  function slopes(code,height){
    return stone.ids.map((i,j)=>{
      const [a,b]=stone.signals[j],z=Math.sqrt(1-a*a-b*b);
      let u=a/z,v=b/z;
      observer.points.forEach((p,k)=>{
        const x=i%24-p%24,y=Math.floor(i/24)-Math.floor(p/24);
        const t=(code&(1<<k)?-1:1)*height*4/9*Math.max(0,1-(x*x+y*y)/9);
        u+=t*x;v+=t*y;
      });
      const length=Math.hypot(u,v,1);
      return [u/length,v/length];
    });
  }
  function show(){
    const code=Number(el("rockNumber").value),height=Number(el("rockDepth").value);
    const cut=el("rockCut").value;
    const surface=slopes(code,height);
    const view=surface.map(([a,b])=>tones(-.8*a-.6*b));
    const paper=Array(432).fill(0);
    stone.ids.forEach((id,j)=>paper[id]=view[j]);
    const {report,probes}=look(observer.board,observer.saved,paper,observer.points,{[cut]:true});
    const made=slopes(report,height).map(([a,b])=>tones(pen.pair(a,b)[1]));
    const target=surface.map(([a,b])=>tones(.8*a-.6*b));
    const errors=made.filter((v,j)=>v!==target[j]).length;
    const palette=["#332d37","#594d54","#87746a","#b69c7e","#dfc49c"];
    g.fillStyle="#f6e8cc";g.fillRect(0,0,936,284);
    [view,made,target].forEach((list,k)=>{
      stone.ids.forEach((i,j)=>{
        g.fillStyle=palette[list[j]];
        g.fillRect(12+312*k+12*(i%24),8+12*Math.floor(i/24),12,12);
      });
      g.textAlign="center";g.font="bold 23px Georgia";g.fillStyle=palette[0];
      g.fillText(["First light","Prediction","Second light"][k],156+312*k,255);
    });
    const trace=probes.map(([a])=>["A","B","C","Sum"][a]).join(" → ")||"No readings";
    el("lookRead").textContent=trace+". The pupil chose rock "+(report+1)+". "+errors+" of 221 tones differ.";
    canvas.dataset.result=JSON.stringify({report,probes,errors});
  }
  panel.onchange=show;show();
});
