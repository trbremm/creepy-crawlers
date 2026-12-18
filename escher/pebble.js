window.addEventListener("DOMContentLoaded",()=>{
  const {stone}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="pebble";
  panel.innerHTML=`<h2>A small rock in two lights</h2>
  <p>One 24 by 18 grid, five tones. The left lamp shines from the upper left and the right lamp from the upper right. The rock stays still.</p>
  <label>Contact <select id="stoneMode"><option>Trained</option><option>Before practice</option><option>Cut the mesh</option></select></label>
  <canvas width="768" height="288" style="width:100%;height:auto" aria-label="One stone under two lighting directions"></canvas>
  <p id="stoneReading" aria-live="polite"></p>
  <p>We supplied the silhouette and surface tilts. The pupil practised the brightness response on two axis tilts. Each lamp reads one motor output. No cast shadow is added.</p>`;
  document.querySelector("main").append(panel);
  const c=panel.querySelector("canvas"),g=c.getContext("2d"),menu=panel.querySelector("select");
  function paint(){
    const k=menu.selectedIndex;
    const pupil=artist(stone.board,k===1?stone.birth:stone.frozen,{raw:true,split:k===2});
    const palette=["#332d37","#594d54","#87746a","#b69c7e","#dfc49c"];
    g.fillStyle="#f6e8cc";g.fillRect(0,0,c.width,c.height);
    const tones=stone.signals.map(([x,y],j)=>{
      const i=stone.ids[j];
      return pupil.pair(x,y).map((value,lamp)=>{
        const tone=Math.max(0,Math.min(4,Math.floor(2.5+2.7*value)));
        g.fillStyle=palette[tone];
        g.fillRect(384*lamp+16*(i%24),16*Math.floor(i/24),16,16);
        return tone;
      });
    });
    c.dataset.tones=JSON.stringify(tones);
    document.getElementById("stoneReading").textContent=tones.filter(([a,b])=>a!==b).length+
      " of the "+tones.length+" stone pixels change tone.";
  }
  menu.onchange=paint;paint();
});
