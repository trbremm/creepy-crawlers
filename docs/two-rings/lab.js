"use strict";
(() => {
  const el=id=>document.getElementById(id);
  const ctx=el("plate").getContext("2d"), pen=Pyro.kit(ctx);
  for(const id of ["a","b","q"]) for(let n=1;n<=15;n++) el(id).add(new Option(n,n));
  el("b").value=2;
  let left,right,frames,stored,animation;
  function draw(){
    const t=+el("tick").value;
    el("time").value=t;
    pen.ground(880,510);
    const title=(s,x,y,size=26)=>pen.label(s,x,y,{align:"center",size,bold:true});
    title(stored+"     /     cue "+el("q").value,440,40,30);
    const outputs=frames.map((trace,k)=>{
      const x=52+440*k,y=96,mid=x+168;
      title(k?"First number":"Association",mid,79);
      pen.plate(x,y,336,336);
      if(!trace){title("Released",mid,270);return null;}
      for(let j=1;j<3;j++){
        pen.seg(x+j*112,y,x+j*112,y+336,{a:.23});
        pen.seg(x,y+j*112,x+336,y+j*112,{a:.23});
      }
      pen.wash(g=>g.rect(x,y,112,112),"ember",.19);
      trace[t].forEach((v,i)=>{
        if(v) pen.ball(x+3.5+i%48*7,y+3.5+Math.floor(i/48)*7,3.3);
      });
      const n=Rings.read(trace[t]);
      title(n===null?"In motion":"Slot 1  =  "+n,mid,478);
      return n;
    });
    const [answer,signal]=outputs;
    el("reply").textContent=![96,192].includes(t) ? "Tick "+t+" of 192. Read at 96 or 192." :
      "Reply "+answer+"  ?  "+(!right?"First number unknown":signal===0?"Cue matches the first trace":"Cue differs from the first trace");
  }
  function probe(){
    cancelAnimationFrame(animation);
    frames=[left,right].map(g=>{
      if(!g) return null;
      const trace=[];
      Rings.ask(g,+el("q").value,192,trace);
      return trace;
    });
    el("tick").value=96;
    draw();
  }
  function store(){
    const a=+el("a").value,b=+el("b").value;
    if(a===b){el("reply").textContent="Choose two different numbers.";return;}
    stored="Stored "+a+" and "+b;
    left=Rings.write(a,b);
    if(right!==null) right=Rings.write(a,0);
    probe();
  }
  el("store").onclick=store;
  el("q").onchange=probe;
  el("tick").oninput=()=>{cancelAnimationFrame(animation);draw();};
  el("cut").onclick=()=>{
    right=right?null:Rings.blank();
    el("cut").textContent=right?"Release second ring":"Add empty ring";
    el("swap").disabled=!right;
    probe();
  };
  el("swap").onclick=()=>{right=Rings.write(4,0);probe();};
  el("play").onclick=()=>{
    cancelAnimationFrame(animation);
    const start=performance.now();
    function frame(now){
      const t=Math.max(0,Math.min(96,Math.floor((now-start)/32)));
      el("tick").value=t;draw();
      if(t<96) animation=requestAnimationFrame(frame);
    }
    animation=requestAnimationFrame(frame);
  };
  store();
})();
