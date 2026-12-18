// The studio owns the recorded pen. The investigator has a one-bit shutter.
window.addEventListener("DOMContentLoaded",()=>{
  const {board,memory,rank}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";
  panel.innerHTML=`<h2>One drawing, eight journeys</h2>
  <p>Every loop is drawn out along one edge and back along the other.
  The first joint is hidden. Escher can check two distant joints three times.
  Switch the first stroke, then slide through the recovered journey.</p>
  <p><label>First stroke <select id="side"><option>Low</option><option>High</option></select></label>
  <label>Loops <select id="loops"><option>Unequal</option><option>Equal first two</option></select></label>
  <label>Eye <select id="shutter"><option>Distant joints</option><option>All joints</option></select></label></p>
  <canvas width="900" height="620" id="journey" style="width:100%;height:auto" aria-label="Ink on paper above, pen path through time below"></canvas>
  <p><button class="cc-btn" id="playPen">Play</button>
  <label>Tick <input id="tickPen" type="range" min="0" value="18"></label>
  <output id="clockPen"></output></p><p id="probes"></p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id);
  const g=el("journey").getContext("2d"),tick=el("tickPen"),play=el("playPen");
  let reply,outline,loop,clock;
  const label=(s,x,y,size=23)=>{
    g.fillStyle="#492914";g.font="bold "+size+"px Georgia";g.fillText(s,x,y);
  };
  function render(){
    const t=Number(tick.value),last=outline.length-1;
    el("clockPen").textContent=t+" / "+last;
    const bg=g.createLinearGradient(0,0,0,620);
    bg.addColorStop(0,"#e8c999");bg.addColorStop(.52,"#f6e5bb");bg.addColorStop(1,"#e1c192");
    g.fillStyle=bg;g.fillRect(0,0,900,620);
    g.lineWidth=1;
    for(let i=0;i<180;i++){
      g.strokeStyle="#7739120d";g.beginPath();
      g.moveTo(0,i*3.5);g.quadraticCurveTo(400,i*3.5+12*Math.sin(i),900,i*3.5);g.stroke();
    }
    const xy=([x,y])=>[77+24*x,184-y*21];
    const space=([x,y],i)=>[77+21*x+116*i/last,338-13*y+207*i/last];
    const line=(pts,color,width)=>{
      g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
      g.lineWidth=width;g.lineJoin="round";g.lineCap="round";g.strokeStyle=color;g.stroke();
    };
    const dot=([x,y],c,r)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();};
    label("The sheet",42,43,29);label("The pen through time",42,270,29);
    label("out",665,43);label("back",785,43);
    dot([648,36],"#116660",8);dot([768,36],"#a43816",8);
    line(outline.map(xy),"#9e7b53",3);
    for(let j=1;j<=3;j++)dot(xy([j*10,0]),"#634022",5);
    if(!reply.path){
      label(reply.left+" possible journeys",225,416,34);
      label("These glimpses leave the first stroke undecided.",157,463);
      return;
    }
    const path=reply.path,turn=path.findIndex(([x])=>x===30);
    for(let i=0;i<=last;i+=4){
      const p=space(path[i],i);
      line([p,space(path[i],last)],"#71401633",1);
    }
    line(path.map(space),"#8c684778",3);
    for(let i=1;i<=t;i++){
      const c=i<=turn?"#116660":"#a43816";
      for(const view of [xy,space]){
        const end=view(path[i],i);
        line([view(path[i-1],i-1),end],c,5);dot(end,c,4);
      }
    }
    for(const point of [xy(path[t]),space(path[t],t)]){
      dot(point,"#48260d",11);dot(point,"#f9c444",7);
    }
    label("start",35,375,20);label("finish",160,586,20);
    label("tick "+t,731,586,24);
  }
  function stop(){clearInterval(clock);clock=null;play.textContent="Play";}
  function runTime(){
    stop();
    loop=el("loops").selectedIndex?[3,3,2]:[5,3,2];
    const source=itinerary(loop,[el("side").selectedIndex,1,0]);
    outline=itinerary(loop,[0,0,0]);
    reply=search(board,memory,rank,loop,{hidden:!el("shutter").selectedIndex,resolve:true})
      .follow((j,t)=>Number(source.slice(0,t+1).some(([x,y])=>x===10*j&&y===0)));
    el("probes").textContent=reply.log.map(q=>"Joint "+q.j+" at tick "+q.t+
      (q.got?" had ink":" was bare")).join(" · ")+" · "+reply.left+" possible";
    play.disabled=tick.disabled=!reply.path;tick.max=outline.length-1;render();
  }
  play.onclick=()=>{
    if(clock)return stop();
    if(tick.value===tick.max)tick.value=0;
    clock=setInterval(()=>{tick.stepUp();render();if(tick.value===tick.max)stop();},85);
    play.textContent="Pause";
  };
  tick.oninput=()=>{stop();render();};
  for(const node of panel.querySelectorAll("select"))node.onchange=runTime;
  runTime();
});
