// The studio owns the identical mounts, paper, wing wash and body.
// Each active recipe is evaluated by the same frozen Voice pupil as the duet.
window.addEventListener("DOMContentLoaded",()=>{
  const {butterfly:plate,regions,duet:{board,saved}}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="butterfly";
  panel.innerHTML=`<h2>One wing, three controls</h2>
    <p>DaVinci traces the Comet pixels. Escher edits only the right wing.
    Contour controls fine bends, material controls mean pen pressure and texture
    controls fine pressure variation. Both wings start with the same supplied nib pattern. Try Bold above and Bold below to swap the two regional recipes. The root stays unchanged.</p>
    <p><label>Right wing <select id="butterflyMode"></select></label></p>
    <canvas id="cometPlate" width="1280" height="960" style="width:100%;height:auto"
    aria-label="Mirrored Comet wings with a fixed reference on the left"></canvas>
    <p id="cometStats" aria-live="polite"></p>`;
  document.querySelector("main").append(panel);
  const menu=panel.querySelector("select"),canvas=panel.querySelector("canvas");
  const names={split:"Bold above",swap:"Bold below",upper:"Upper only",lower:"Lower only",base:"Original",contour:"Contour × 0",jagged:"Contour × 2",material:"Material × 1.55",
    light:"Material × 0.55",texture:"Texture × 0",grain:"Texture × 1.6"};
  for(const [key,name] of Object.entries(names))menu.add(new Option(name,key));
  function perform(mode){
    const xy=structuredClone(plate.xy);
    let pressure;
    for(const job of plate.jobs){
      const recipe={...job.recipe,...plate.modes[mode]};
      const ink=run({board,saved,cut:{power:true},painting:{recipe,channels:job.channels}});
      if(job.axis===2)pressure=ink.map(r=>r[1]);
      else job.vertices.forEach((v,i)=>{xy[v][job.axis]+=ink[i][0]-job.channels[i][0];});
    }
    return {xy,pressure};
  }
  const base=perform("base"),g=canvas.getContext("2d");
  const edges=plate.paths.flatMap(p=>p.slice(1).map((b,i)=>[p[i],b]));
  // Walk bounded graph faces once for a fixed translucent paper wash.
  const neighbors=plate.xy.map(()=>[]);
  for(const [a,b] of edges){neighbors[a].push(b);neighbors[b].push(a);}
  neighbors.forEach((ns,i)=>{
    const [x,y]=plate.xy[i];
    const angle=j=>Math.atan2(plate.xy[j][1]-y,plate.xy[j][0]-x);
    ns.sort((a,b)=>angle(a)-angle(b));
  });
  const faces=[],seen=new Set();
  for(const [a,b] of edges.concat(edges.map(([a,b])=>[b,a]))){
    let u=a,v=b,area=0;
    const ring=[];
    while(!seen.has(u+"/"+v)){
      seen.add(u+"/"+v);ring.push(u);
      const [x,y]=plate.xy[u],[xx,yy]=plate.xy[v];
      area+=x*yy-xx*y;
      const ns=neighbors[v];
      [u,v]=[v,ns[(ns.indexOf(u)+ns.length-1)%ns.length]];
    }
    if(area>1)faces.push(ring);
  }
  function dot(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
  function label(msg,x,y,size,color="#483020"){
    g.fillStyle=color;g.textAlign="center";g.font="bold "+size+"px Georgia";g.fillText(msg,x,y);
  }
  function wing(ink,side){
    const pts=ink.xy.map(([x,y])=>[640+side*(42+31*x),144+31*y]);
    for(const ring of faces){
      const far=Math.max(...ring.map(i=>plate.xy[i][0]));
      g.fillStyle=far>=15?"#22797738":far>11?"#c480303d":"#f1ae394a";
      g.beginPath();ring.forEach(i=>g.lineTo(...pts[i]));g.closePath();g.fill();
    }
    for(const [j,[a,b]] of edges.entries()){
      const [x,y]=pts[a],[xx,yy]=pts[b];
      const at=t=>[x+t*(xx-x),y+t*(yy-y)];
      for(let k=0;k<4;k++){
        g.beginPath();g.moveTo(...at(k/4));g.lineTo(...at((k+1)/4));
        g.lineWidth=ink.pressure[4*j+k]*16;
        g.strokeStyle="#402c21";g.stroke();
      }
    }
  }
  function body(){
    g.save();g.translate(640,0);g.strokeStyle="#402c21";g.lineWidth=5;
    for(const sign of [-1,1]){
      g.beginPath();g.moveTo(sign*8,235);g.bezierCurveTo(sign*22,184,sign*82,174,sign*95,104);g.stroke();
      dot(sign*95,104,7,"#402c21");
      for(const y of [327,410,483]){
        g.beginPath();g.moveTo(0,y);g.lineTo(sign*44,y+33);g.stroke();
      }
    }
    for(let i=0;i<11;i++)dot(0,395+26*i,22-i*.98,"#493120");
    for(let i=0;i<10;i++)dot(-3,400+26*i,6-i*.27,"#bc813a");
    g.fillStyle="#3c2b21";g.beginPath();g.ellipse(0,319,31,86,0,0,Math.PI*2);g.fill();
    dot(0,232,26,"#3c2b21");dot(-9,224,5,"#e3bf74");dot(8,224,5,"#e3bf74");
    g.restore();
  }
  function regional(mode){
    const ink=structuredClone(base);
    regions.modes[mode].forEach((key,i)=>{
      if(key==="base")return;
      const part=regions.parts[i===0?"upper":"lower"],p=part.recipes[key];
      for(const index of part.jobs){
        const job=plate.jobs[index];
        const recipe={...p,route:job.recipe.route};
        const output=run({board,saved,cut:{power:true},painting:{recipe,channels:job.channels}});
        job.vertices.forEach((v,j)=>{ink.xy[v][job.axis]=plate.xy[v][job.axis]+output[j][0]-job.channels[j][0];});
      }
      const channels=part.samples.map(j=>plate.jobs.at(-1).channels[j]);
      const output=run({board,saved,cut:{power:true},painting:{recipe:p,channels}});
      part.samples.forEach((v,j)=>{ink.pressure[v]=output[j][1];});
    });
    return ink;
  }
  function show(){
    const ink=regions.modes[menu.value]?regional(menu.value):menu.value==="base"?base:perform(menu.value);
    canvas.dataset.measurement=JSON.stringify(ink);
    g.lineCap="round";g.lineJoin="round";
    const bg=g.createLinearGradient(0,0,0,960);
    bg.addColorStop(0,"#ead1a0");bg.addColorStop(.54,"#f8eaca");bg.addColorStop(1,"#e8c994");
    g.fillStyle=bg;g.fillRect(0,0,1280,960);
    g.lineWidth=1;g.strokeStyle="#80480c0e";
    for(let i=0;i<390;i++){
      const y=i*2.5;
      g.beginPath();g.moveTo(0,y);g.bezierCurveTo(420,y+14*Math.sin(i),750,y-11*Math.sin(i/5),1280,y);g.stroke();
    }
    label("Comet",640,65,46);
    label("Reference",328,80,34);
    label(names[menu.value],952,80,34,"#145951");
    wing(base,-1);wing(ink,1);body();
    label("DaVinci   /   58 linked runs",323,923,27);
    label("Escher   /   592 pressure samples",950,923,27);
    const changed=ink.xy.filter(([x,y],i)=>Math.hypot(x-base.xy[i][0],y-base.xy[i][1])>1e-8).length;
    const avg=ink.pressure.reduce((a,b)=>a+b)/ink.pressure.length;
    panel.querySelector("#cometStats").textContent=changed+" points moved · 40 fixed anchors · mean pressure "+avg.toFixed(2);
  }
  menu.onchange=show;menu.value="split";show();
});
