(async()=>{
  const el=id=>document.getElementById(id);
  const ctx=el("plate").getContext("2d"), kit=Pyro.kit(ctx);
  const exposure=await makeCamera(contest.puppy);
  const train=[];
  for(let i=0;i<4;i++)for(let j=0;j<3;j++)for(let k=0;k<3;k++)
    if((i+j)%3!==k)train.push(exposure(i,j,k,false));
  const indices=r=>{
    const i=160*Math.floor(r/40)+2*(r%40);
    return [i,i+1,i+80,i+81];
  };
  function stream(seed){
    return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  }
  const rng=stream(1011);
  const locations=Array.from({length:1600},(_,i)=>i).filter(r=>{
    const ix=indices(r);
    return train.every(row=>[0,1,2].every(k=>{
      const v=ix.map(i=>row.rgb[3*i+k]);
      return Math.max(...v)-Math.min(...v)<=.12*255;
    }));
  });
  for(let i=locations.length-1;i>0;i--){
    const j=Math.floor(rng()*(i+1));
    [locations[i],locations[j]]=[locations[j],locations[i]];
  }
  const mask=locations.slice(0,360), signs=mask.map(()=>+(rng()<.5));
  function camera(rows,noise,move=false,seed=2011){
    const random=stream(seed);
    return rows.map(({ports,rgb})=>{
      const image=move?rgb.map((v,i)=>i%240<3?255:rgb[i-3]):rgb.slice();
      mask.forEach((r,s)=>{
        const flip=noise==="flicker"?+(random()<.5):noise==="linked"?ports[0]%2:0;
        indices(r).forEach((i,j)=>{
          const v=noise==="neutral"?127:254*(signs[s]^flip^+(j===1||j===2));
          image.fill(v,3*i,3*i+3);
        });
      });
      return {ports,rgb:image};
    });
  }
  const target=camera([exposure(0,0,0,false)],"neutral")[0].rgb;
  function paint(x,title,arm,rows,views){
    const pupil=contest.open(arm);
    const update=pupil.practice(views?{rows,views}:rows);
    const used=mask.reduce((sum,r)=>sum+update.leaves[r],0);
    const drawing=pupil.draw([0,0,0]);
    const error=drawing.reduce((s,v,i)=>s+Math.abs(v-target[i]),0)/drawing.length;
    const small=document.createElement("canvas");
    small.width=small.height=80;
    const paper=small.getContext("2d"), im=paper.createImageData(80,80);
    for(let i=0;i<6400;i++){
      for(let j=0;j<3;j++)im.data[4*i+j]=drawing[i*3+j];
      im.data[4*i+3]=255;
    }
    paper.putImageData(im,0,0);
    ctx.imageSmoothingEnabled=false;
    ctx.drawImage(small,x,72,400,400);
    kit.line([[x,72],[x+400,72],[x+400,472],[x,472],[x,72]],{w:2,seed:x});
    kit.label(title,x+200,40,{size:26,align:"center"});
    kit.seg(x,506,x+400,506);
    ctx.fillStyle="#854526";ctx.fillRect(x,500,400*used/360,12);
    kit.label(used+" / 360 checker regions",x+200,548,{size:22,align:"center"});
    return error.toFixed(2);
  }
  function trial(){
    const rule=el("rule").value, view=el("view").value;
    const rows=camera(train,el("noise").value);
    const other=view==="repeat"?rows:camera(train,"flicker",view==="moving",6011);
    kit.ground(920,600);
    const left=paint(32,"Strongest contrast","peak",rows);
    const title={agreement:"Check for change",average:"Average both",predict:"One view"}[rule];
    const right=paint(488,title,rule,rows,rule==="predict"?null:other.map(r=>r.rgb));
    el("verdict").textContent="Puppy drawing error · "+left+" on the left and "+right+" on the right. Lower is better.";
  }
  function run(){
    const panel=document.querySelectorAll("#panel select,#panel button");
    panel.forEach(e=>e.disabled=true);
    el("verdict").textContent="Teaching two newborn pupils…";
    setTimeout(()=>{
      try{trial();}
      finally{
        panel.forEach(e=>e.disabled=false);
        el("view").disabled=el("rule").value==="predict";
      }
    },45);
  }
  el("train").onclick=run;
  for(const name of ["noise","view","rule"])el(name).onchange=run;
  run();
})();
