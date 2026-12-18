// Replay measured projections from escher/wing_modes.py. No creature controls.
(()=>{
  const el=id=>document.getElementById(id);
  const {trials,pictures}=JSON.parse(el("trial-data").textContent).data;
  const ctx=el("trial").getContext("2d"), kit=Pyro.kit(ctx);
  function choose(label, options){
    const l=document.createElement("label"), node=document.createElement("select");
    l.textContent=label;
    options.forEach((v,i)=>node.add(new Option(v,i)));
    l.append(node);el("settings").append(l);
    return node;
  }
  const rate=choose("Extra ripple",["5 cycles · separate","1 cycle · like shoulder","2 cycles · like bend","4½ cycles · partial"]);
  const phase=choose("Starting phase",["Ahead","Behind"]);
  const specimen=choose("Specimen",Object.keys(pictures));
  const l=document.createElement("label"), time=document.createElement("input");
  l.textContent="Moment in the cycle";
  Object.assign(time,{type:"range",min:"0",max:"63",defaultValue:"16"});
  l.append(time);el("settings").append(l);
  el("mode").textContent="Recorded motion · 64 samples";
  el("instruction").textContent="The shoulder sweeps once and the tip bends twice. Remove one extra ripple. Slide through the cycle. Faint ink shows the desired pose. Try matching each joint’s rate.";
  const rad=Math.PI/180;
  function show(){
    const t=trials[rate.selectedIndex+4*phase.selectedIndex], i=+time.value;
    const rows=Object.values(pictures)[specimen.selectedIndex];
    ctx.reset();kit.ground(900,510,21);
    ctx.textAlign="center";
    for(const [j,key] of ["globalMode","localMode"].entries()){
      const x0=57+450*j;
      const a=t.angles.shoulder[i]*rad;
      function at(x,y,b){
        const p=Math.min(8,x),q=x-p;
        return [x0+20*(p*Math.cos(a)+q*Math.cos(b)),235+8*(y-9)-14*(p*Math.sin(a)+q*Math.sin(b))];
      }
      function paint(angle,color){
        const b=angle*rad;
        ctx.fillStyle=color;
        rows.forEach((line,y)=>Array.from(line,(v,x)=>{
          if(v!=="#")return;
          ctx.beginPath();
          for(const [dx,dy] of [[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
            ctx.lineTo(...at(x+dx,y+dy,b));
          ctx.fill();
        }));
      }
      paint(t.angles.goal[i],"#4b322844");
      paint(t.angles[key][i],j?"#265b55":"#a43d19");
      ctx.fillStyle="#482713";ctx.font="bold 29px Georgia";
      ctx.fillText(j?"Filter at the joint":"Filter the whole motion",225+j*450,49);
      ctx.font="25px Georgia";
      ctx.fillText(t.errors[key].degrees.toFixed(2)+"° RMS error",225+j*450,470);
      for(const x of [0,8]){
        ctx.fillStyle="#edb65f";ctx.strokeStyle="#482713";ctx.lineWidth=2;
        ctx.beginPath();ctx.arc(...at(x,9,0),6,0,Math.PI*2);ctx.fill();ctx.stroke();
      }
    }
    el("reading").textContent="Sample "+(i+1)+" of 64 · "+t.rate+" cycles · Before filtering, "+
      t.errors.raw.degrees.toFixed(2)+"° RMS error. "+["Both edits recover the bend.",
      "The whole-motion edit loses the sweep.","Both edits lose the intended bend.",
      "A single frequency leaves some ripple."][rate.selectedIndex];
  }
  el("settings").oninput=show;
  el("restore").onclick=()=>{el("settings").reset();show();};
  show();
})();
