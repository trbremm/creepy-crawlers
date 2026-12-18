// Graph layers are compiled by DaVinci. Timing and mode edits run locally.
window.addEventListener("DOMContentLoaded",()=>{
  const {board,saved,art}=JSON.parse(document.getElementById("trial-data").textContent).data.duet;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="duet";
  panel.innerHTML=`<h2>Which thread takes the ink?</h2>
  <p>Two strokes cross four times. Compare the smoothest route with the route
  recovered from timing. Swap the starting strand or change just its texture.</p>
  <p><label>Route <select id="basis"><option>Read timing</option><option>Smoothest</option>
  <option>Flip crossing 2</option></select></label>
  <label>Strand <select id="strand"><option>A</option><option>B</option></select></label>
  <label>Edit <select id="gain"><option>All three</option><option>Contour</option>
  <option>Material</option><option>Texture</option></select></label></p>
  <canvas id="braid" width="920" height="510" style="width:100%;height:auto"
  aria-label="Two crossing strokes before and after the edit"></canvas>
  <p id="routeInfo" aria-live="polite"></p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id),g=el("braid").getContext("2d");
  const {layers,xy,channels,windows,smooth,starts}=art;
  const setup={board,saved,cut:{power:true}};
  function draw(){
    const basis=el("basis").selectedIndex,side=el("strand").selectedIndex;
    const flips=basis===1?smooth:run({...setup,gates:windows});
    if(basis===2)flips[1]^=1;
    let lane=layers[0].findIndex(p=>p[1]===starts[side]);
    const route=[],selected=[];
    layers.forEach((pair,j)=>{
      if(j)lane^=flips[j-1];
      selected.push(pair[lane]);
      route.push(...pair[lane].slice(1,-1));
    });
    const recipe={format:"artist-render-v1",route,...art.gains};
    const gain=el("gain").selectedIndex;
    ["contour","material","texture"].forEach((k,i)=>{if(gain&&gain!==i+1)recipe[k]=1;});
    const result=run({...setup,painting:{channels,recipe}});
    el("braid").dataset.measurement=JSON.stringify({recipe,result});
    g.lineCap="round";
    const wash=g.createLinearGradient(0,0,0,510);
    wash.addColorStop(0,"#edd3a5");wash.addColorStop(.6,"#f7e6bf");wash.addColorStop(1,"#e7c894");
    g.fillStyle=wash;g.fillRect(0,0,920,510);
    for(let i=0;i<180;i++){
      const y=i*3;
      g.strokeStyle="#96541a12";g.lineWidth=1;g.beginPath();g.moveTo(0,y);
      g.bezierCurveTo(320,y+9*Math.sin(i),530,y-10*Math.sin(i/3),920,y);g.stroke();
    }
    function label(s,x,y,size,color="#4f2c18"){
      g.fillStyle=color;g.font="bold "+size+"px Georgia";g.fillText(s,x,y);
    }
    label("The same ink",42,50,31);
    label("Strand "+(side?"B":"A")+"   /   "+el("gain").selectedOptions[0].text,42,283,31);
    label(el("basis").selectedOptions[0].text,648,283,23,"#10645b");
    for(const y of [145,381]){
      const data=y===145?channels:result;
      for(const path of layers.flat()){
        const on=y===381&&selected.includes(path);
        const point=i=>[51+1.63*xy[i][0],y+2.06*xy[i][1]+3*data[i][0]];
        for(let j=1;j<path.length;j++){
          const a=path[j-1],b=path[j],w=(data[a][1]+data[b][1])/2;
          g.beginPath();g.moveTo(...point(a));g.lineTo(...point(b));
          g.strokeStyle=on?"#10645b":"#6c4228";g.lineWidth=1+11*w;g.stroke();
          if(on){g.strokeStyle="#ffeda4";g.lineWidth=1;g.stroke();}
        }
      }
      for(const id of [layers[0][0][0],...layers.map(p=>p[0].at(-1))]){
        g.beginPath();g.arc(51+1.63*xy[id][0],y+3*data[id][0],7,0,2*Math.PI);
        g.fillStyle="#492813";g.fill();
      }
    }
    label("Fixed joints",42,487,20);
    label(route.length+" edited sites",710,487,20,"#10645b");
    el("routeInfo").textContent="Teal marks the selected route. Contour adjusts fine bends. Material changes average pressure. Texture changes fine pressure differences.";
  }
  panel.onchange=draw;draw();
});
