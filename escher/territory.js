window.addEventListener("DOMContentLoaded",async()=>{
  const {patch}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="territory";
  panel.innerHTML=`<h2>Whose paper is it?</h2>
  <p>Click a white spot on Reed. Try a narrow gap beside a vein and then the middle of a large space. The amber pixels are closer to your point than to any existing ink, inside a radius of 16 pixels. The detail on the right shows this piece of the Voronoi diagram. Each ink pixel counts as a site.</p>
  <p><label>Drawing <select id="when"><option>Just after the cut</option><option>After 32 turns</option></select></label>
  <label><input id="sever" type="checkbox"> Disconnect the motor</label>
  <button class="cc-btn" id="forkCentre">Return to the proposed fork</button></p>
  <canvas width="1120" height="700" style="width:100%;height:auto" aria-label="Reed wing and magnified nearest-point territory"></canvas>
  <p id="routeReadout" aria-live="polite"></p>
  <p>This is seed 47, chosen because it used all three actions. The print is recorded. Moving the point runs the frozen Voice contacts again at that print pressure. Comet supplied the lessons. Reed supplied this test. The studio supplies the fork geometry and the review of eight options. The pupil chooses whether to request it.</p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id),canvas=panel.querySelector("canvas"),g=canvas.getContext("2d");
  const {board,brain,w,h,frames}=patch;
  const masks=await Promise.all(frames.map(async f=>{
    const stream=new Blob([Uint8Array.from(atob(f.ink),c=>c.charCodeAt(0))]).stream();
    return new Uint8Array(await new Response(stream.pipeThrough(new DecompressionStream("deflate"))).arrayBuffer());
  }));
  let x,y;
  const scale=Math.min(524/w,552/h);
  function paint(reset){
    const j=el("when").selectedIndex,q=frames[j],ink=masks[j];
    if(reset){x=q.x;y=q.y;}
    const points=[];
    const area=territory(ink,w,x,y,16,(a,b)=>points.push([a,b]));
    const normal=(k,s)=>(s-brain.units[k][0])/brain.units[k][1];
    const gate=artist(board,brain,{raw:true,equal:false,motor:el("sever").checked});
    const [active]=gate.pair(normal("pressure",q.pressure),1);
    const [review]=gate.pair(normal("area",area),1,1,2);
    const route=active<=0?"rest":review>0?"up":"local";
    const label={rest:"Rest",up:"Ask the wing",local:"Draw locally"}[route];
    g.fillStyle="#f5deb2";g.fillRect(0,0,1120,700);
    g.fillStyle="#402818";g.font="bold 32px Georgia";g.textAlign="center";
    g.fillText("Reed   /   "+(j?"turn 33":"turn 25"),277,53);
    g.fillText("Local territory",838,53);
    const draw=(a,b,color)=>{
      g.fillStyle=color;
      g.fillRect(20+a*scale,86+b*scale,scale+.2,scale+.2);
      if(Math.abs(a-x)<=20&&Math.abs(b-y)<=20)g.fillRect(572+13*(20+a-x),89+13*(20+b-y),13,13);
    };
    for(let i=0;i<ink.length;i++)if(ink[i])draw(i%w,Math.floor(i/w),"#402818");
    for(const [a,b] of points)draw(x+a,y+b,"#db972a");
    draw(x,y,"#a32e27");
    g.strokeStyle="#a32e27";g.lineWidth=2;g.strokeRect(20+(x-20)*scale,86+(y-20)*scale,41*scale,41*scale);
    g.fillStyle="#402818";g.font="bold 28px Georgia";
    g.fillText("6,984 ink pixels",277,669);
    g.fillText(area+" pixels   /   "+label,838,669);
    el("routeReadout").textContent=label+". The print pressure is "+q.pressure+" out of 4095. The red point owns "+area+" pixels. Ties stay with the old ink.";
    canvas.dataset.state=JSON.stringify({area,route,active,review,x,y});
  }
  canvas.onclick=e=>{
    const r=canvas.getBoundingClientRect();
    const a=Math.floor(((e.clientX-r.left)*1120/r.width-20)/scale);
    const b=Math.floor(((e.clientY-r.top)*700/r.height-86)/scale);
    if(a>=0&&a<w&&b>=0&&b<h){x=a;y=b;paint(false);}
  };
  el("sever").onchange=()=>paint(false);
  el("when").onchange=el("forkCentre").onclick=()=>paint(true);
  paint(true);
});
