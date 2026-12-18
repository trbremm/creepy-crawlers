// Display only. The ink mask and pigment field are measured before mounting.
function tile(g,p,ink,color){
  const c=document.createElement("canvas");
  c.width=g.w;c.height=g.h;
  const ctx=c.getContext("2d"),im=ctx.createImageData(g.w,g.h),rgba=im.data;
  const clamp=x=>Math.min(1,Math.max(0,x));
  const mix=(a,b,t)=>a.map((x,j)=>x+(b[j]-x)*clamp(t));
  let seed=942;
  for(let i=0;i<g.n;i++){
    const inside=g.labels[i]>1;
    if(!ink[i]&&(!inside||!color))continue;
    let rgb=[56,32,20];
    if(color){
      const x=i%g.w,y=Math.floor(i/g.w),d=g.d[i],u=p.phase[i],wave=2*Math.PI*u;
      const r=Math.hypot(x-32,y-340);
      const fine=((seed=(1664525*seed+1013904223)>>>0)/4294967296-.5);
      const shimmer=Math.cos(wave*13+.2*Math.sin(x/6))*.06+fine*.33;
      const band=Math.sin(r/57-y/165+u*.85);
      const glow=.5-.39*Math.cos(wave*2.35)+shimmer;
      const blue=mix([8,37,69],[16,182,193],glow*1.17);
      const jade=mix(blue,[169,248,213],(glow-.58)*1.8);
      const gold=mix([142,47,19],[255,182,58],glow*1.6);
      const pearl=mix(gold,[255,246,183],(glow-.54)*2.1);
      const base=mix(jade,pearl,(band-.34)*4.5);
      rgb=mix([14,18,38],base,.11+.94*clamp(d/10)+shimmer*.45);
      const pigment=p.pigment?.[i]||0;
      rgb=mix(rgb,[253,234,157],(pigment-.09)*3.2);
      if(ink[i])rgb=mix([10,14,30],[48,44,54],.23+fine*.23+.48*pigment);
      if(!inside&&d<1.6)rgb=[9,14,25];
    }
    rgba.set([...rgb,255],4*i);
  }
  ctx.putImageData(im,0,0);return c;
}

function mountMoth(ctx,color){
  const line=color?"#d5af66":"#472616",dark=color?"#101426":"#432414";
  const accent=color?"#54cfbf":"#bf8e52";
  const oval=(x,y,w,h,fill,rot=0)=>{
    ctx.beginPath();ctx.ellipse(x,y,w,h,rot,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();
  };
  ctx.lineCap="round";
  function arc(x,y,a,b,c,d,e,f,width,tint){
    ctx.strokeStyle=tint;ctx.lineWidth=width;ctx.beginPath();
    ctx.moveTo(x,y);ctx.bezierCurveTo(a,b,c,d,e,f);ctx.stroke();
  }
  for(const s of [-1,1]){
    ctx.save();ctx.scale(s,1);
    arc(6,250,10,174,86,138,100,35,3.8,line);
    oval(99,41,4,16,line,.2);
    for(let i=0;i<3;i++)arc(6,302+i*30,22,279+42*i,38,290+i*46,64,298+46*i,7,dark);
    ctx.restore();
  }
  for(let j=12;j>=0;j--){
    const r=19-10*(j/12)**1.6,y=399+j*18;
    oval(0,y,r+1,19,line);oval(0,y-2,r,18,dark);
    oval(0,y+3,r*.25,6,accent);
    for(let s of [-1,1])oval(s*r*.69,y+2,1.7,5,line,s*.12);
  }
  oval(0,263,23,26,line);oval(0,264,22,25,dark);
  oval(0,339,33,78,line);oval(0,339,31,76,dark);
  for(const s of [-1,1]){
    oval(s*16,253,6,9,accent,s*.33);
    oval(s*17,251,2.4,3.2,"#ffdf9a");
    for(let i=0;i<30;i++){
      const y=275+i*4.2,x=32*Math.sin((i+1)*Math.PI/31)**.6;
      arc(s*3,y,s*x*.5,y+3,s*x*.7,y-14,s*x,y-10,1.4,i%4===0?accent:color?line:"#eac985");
    }
  }
  for(let i=0;i<9;i++)oval(0,282+i*13,2.6,4.2,line);
}

function atlas(canvas,left,right,color,title="C O M E T"){
  const g=canvas.getContext("2d");
  const paper=g.createRadialGradient(700,430,10,700,460,840);
  paper.addColorStop(0,color?"#304457":"#fff0c8");
  paper.addColorStop(1,color?"#080f20":"#dcb579");
  g.fillStyle=paper;g.fillRect(0,0,1400,1000);
  g.save();g.translate(700,left.height===672?140:75);
  const gold=color?"#dfb874":"#81542e";
  for(const s of [-1,1]){
    g.save();g.scale(s,1);
    const pic=s===1?right:left;
    g.shadowColor=color?"#02030a":"transparent";g.shadowBlur=color?32:0;
    g.shadowOffsetY=8;g.drawImage(pic,6,0);
    g.shadowBlur=0;g.shadowOffsetY=0;
    if(color){
      g.shadowColor="#e9b457";g.shadowBlur=2;
      for(let j=0;j<3;j++)g.drawImage(pic,6,0);
    }
    g.restore();
  }
  mountMoth(g,color);
  g.restore();
  g.lineWidth=1;g.strokeStyle=gold;g.fillStyle=gold;
  g.globalAlpha=.52;g.strokeRect(29.5,29.5,1341,941);g.globalAlpha=1;
  for(const x of [30,1370])for(const y of [30,971]){
    g.save();g.translate(x,y);g.rotate(Math.PI/4);g.fillRect(-4,-4,8,8);g.restore();
  }
  g.font="24px Georgia";g.textAlign="center";
  g.fillText(title+"     ·     D A   V I N C I     +     E S C H E R",700,935);
}

window.addEventListener("DOMContentLoaded",()=>{
  const {butterfly,reedPrints}=JSON.parse(document.getElementById("trial-data").textContent).data;
  const panel=document.createElement("section");
  panel.className="cc-stage";panel.id="atlas";
  panel.innerHTML=`<h2>Can a vein move a pattern?</h2>
  <p>Choose Comet and bend one vein on the right wing. Compare growing the pattern again with leaving it where it was. Switch off colour to see the measured ink alone.</p>
  <p><label>Drawing <select id="atlasSource">
  <option value="comet">Comet</option><option value="move">Comet · bend and regrow</option><option value="held">Comet · bend and hold</option>
  <option value="reed">Reed</option><option value="motor">Reed · motor cut on left</option><option value="timing">Reed · local hand on left</option></select></label>
  <label>Pattern <select id="atlasTime"><option value="bare">Veins alone</option><option value="wave">Bands</option><option value="grain">Radial marks</option><option value="growth" selected>400 steps</option><option value="flow">Long waves · 1,200 steps</option></select></label>
  <label><input type="checkbox" id="atlasColour" checked> Colour</label>
  <button type="button" class="cc-btn" id="atlasStart">Print wings</button></p>
  <p id="atlasRead" aria-live="polite"></p>
  <canvas width="1400" height="1000" hidden style="width:100%;height:auto" aria-label="Two wings with patterns grown inside their veins"></canvas>
  <p>The numerical studio grows a pattern from a distance field and two interacting quantities. It supplies the rules, palette and body. Comet uses the original graph. Reed uses the recorded seed 47 marks. On the left you can disable the pupil's motor or give a local hand the same active turns. The right keeps the recorded pupil.</p>`;
  document.querySelector("main").append(panel);
  const el=id=>panel.querySelector("#"+id),canvas=panel.querySelector("canvas");
  const cache=new Map();
  async function substrate(key){
    if(key==="comet"||key==="move")return grounds(butterfly,key==="move"?-40:0);
    const {w,h,ink}=reedPrints[key];
    const packed=new Blob([Uint8Array.from(atob(ink),c=>c.charCodeAt(0))]).stream();
    const mask=new Uint8Array(await new Response(packed.pipeThrough(new DecompressionStream("deflate"))).arrayBuffer());
    const pixels=new Uint8Array(w*h*4);
    for(let i=0;i<pixels.length;i++)pixels[i]=mask[Math.floor(i/(4*w))*w+Math.floor(i%(2*w)/2)];
    return regions(pixels,w*2,h*2);
  }
  async function field(key,stage,turn){
    const id=key+"-"+stage;
    if(!cache.has(id)){
      const g=await substrate(key);
      const seed=tides(g,stage==="growth"?"grain":stage);
      let p=seed;
      if(stage==="growth"||stage==="flow"){
        const steps=stage==="growth"?400:1200;
        const sim=developTide(g,seed,steps);
        for(let frame=sim.next();;frame=sim.next()){
          if(turn!==serial)return null;
          if(frame.done){p=frame.value;break;}
          el("atlasRead").textContent="Growing the print · "+frame.value+" of "+steps+" steps";
          await new Promise(resolve=>requestAnimationFrame(resolve));
        }
      }
      if(cache.size>=4)cache.delete(cache.keys().next().value);
      cache.set(id,{g,p});
    }
    return cache.get(id);
  }
  let serial=0;
  async function print(){
    const turn=++serial,source=el("atlasSource").value,stage=el("atlasTime").value;
    const colour=el("atlasColour").checked&&stage!=="bare";
    const reed=["reed","motor","timing"].includes(source);
    const budget=reed?55872:60032;
    const left=reed?(source==="reed"?"area":source==="timing"?"sameTime":"motor"):"comet";
    const right=reed?"area":source==="comet"?"comet":"move";
    delete canvas.dataset.frame;
    el("atlasRead").textContent="Growing the print…";
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const a=await field(left,stage,turn);
    if(turn!==serial)return;
    const b=source==="held"?{g:await substrate("move"),p:a.p}:await field(right,stage,turn);
    if(turn!==serial)return;
    const first=printTide(a.g,a.p,budget),second=printTide(b.g,b.p,budget);
    const diff=first.reduce((s,v,i)=>s+(v!==second[i]),0);
    canvas.hidden=false;
    atlas(canvas,tile(a.g,a.p,first,colour),tile(b.g,b.p,second,colour),colour,reed?"R E E D":"C O M E T");
    el("atlasRead").textContent=budget.toLocaleString("en-US")+" dark pixels per wing before colour at twice the original resolution. "+diff.toLocaleString("en-US")+" mask pixels differ after aligning the wings.";
    canvas.dataset.diff=diff;
    canvas.dataset.frame=[source,stage,Number(colour)].join("-");
  }
  panel.onchange=print;
  el("atlasStart").onclick=print;
  if(location.hash==="#atlas")print();
});
