(async()=>{
  const el=id=>document.getElementById(id);
  const [animals,frames,dots]=organism.terms;
  const prompts=[[0,0,0],[0,2,2],[1,2,0],[2,1,0],[3,0,0]];
  function sentence([a,b,c]){
    if([a,b,c].includes(null))return "Unresolved.";
    return "A "+animals[a]+(b?" in a "+frames[b]+" frame":"")+
      (c?" with a dot on the "+dots[c]:"")+".";
  }
  prompts.forEach(p=>el("subject").add(new Option(sentence(p))));
  const board=el("plate").getContext("2d"), kit=Pyro.kit(board);
  let child=organism.open();
  function show(){
    const rgb=child.draw(prompts[el("subject").selectedIndex]);
    const paper=document.createElement("canvas");
    paper.width=paper.height=80;
    const ctx=paper.getContext("2d"), im=ctx.createImageData(80,80);
    for(let i=0;i<6400;i++){
      for(let j=0;j<3;j++)im.data[4*i+j]=rgb[3*i+j];
      im.data[4*i+3]=255;
    }
    ctx.putImageData(im,0,0);
    const pixels=Array.from(ctx.getImageData(0,0,80,80).data).filter((_,i)=>i%4!==3);
    el("speech").textContent=sentence(child.describe(pixels).ports);
    const {age,leaves}=child.save();
    kit.ground(920,510);
    board.imageSmoothingEnabled=false;
    board.drawImage(paper,32,34,400,400);
    board.fillStyle="#f8efd9";board.fillRect(488,34,400,400);
    leaves.forEach((v,i)=>{
      board.fillStyle=v?"#734428":"#e6d3ac";
      const x=488+i%40*10,y=34+Math.floor(i/40)*10;
      if(v)for(let k=0;k<4;k++)board.fillRect(x+k%2*5,y+Math.floor(k/2)*5,4,4);
      else board.fillRect(x,y,9,9);
    });
    for(const x of [32,488])kit.line([[x,34],[x+400,34],[x+400,434],[x,434],[x,34]],{w:2,seed:x});
    kit.label("The drawing",232,474,{size:25,align:"center"});
    kit.label("The mesh",688,474,{size:25,align:"center"});
    const count=1600+3*leaves.reduce((s,n)=>s+n,0);
    el("size").textContent=(9*count).toLocaleString("en-US")+" sites  ·  "+
      (48*count).toLocaleString("en-US")+" contacts  ·  "+age+" examples";
  }
  function change(msg){el("change").textContent=msg;show();}
  el("subject").onchange=show;
  el("birth").onclick=()=>{child=organism.open(null);change("Newborn. Give it a clear lesson.");};
  el("restart").onclick=()=>{
    child=organism.open(JSON.parse(JSON.stringify(child.save())));
    change("The same anatomy, quiet clocks and learned contacts are back.");
  };
  show();
  // Only lesson construction uses references. The pupil sees numerical exposures.
  const puppy=new Image();
  puppy.src="data:image/gif;base64,"+organism.puppy;
  await puppy.decode();
  function exposure(a,b,c,soft){
    const sheet=document.createElement("canvas");
    sheet.width=sheet.height=80;
    const ctx=sheet.getContext("2d",{willReadFrequently:true});
    ctx.fillStyle="white";ctx.fillRect(0,0,80,80);
    if(a===0){
      const h=64*puppy.height/puppy.width;
      ctx.imageSmoothingQuality="high";
      ctx.drawImage(puppy,8,40-h/2,64,h);
    }else{
      ctx.font='52px "Segoe UI Emoji"';ctx.fillStyle="black";
      const token=["","🐕","🐈","🐇"][a],m=ctx.measureText(token);
      ctx.fillText(token,40+(m.actualBoundingBoxLeft-m.actualBoundingBoxRight)/2,
                    40+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);
    }
    const rgb=Array.from(ctx.getImageData(0,0,80,80).data).filter((_,i)=>i%4!==3);
    for(let y=0;y<80;y++)for(let x=0;x<80;x++){
      const i=3*(80*y+x);
      let color=null;
      if(b&&Math.min(x,y,79-x,79-y)<3)color=b===1?[210,48,57]:[36,98,190];
      if(c&&(x-(c===1?13:66))**2+(y-5)**2<=4)color=[28,24,17];
      if(color)for(let j=0;j<3;j++)rgb[i+j]=color[j];
    }
    if(soft)for(let y=0;y<80;y+=2)for(let x=0;x<80;x+=2)for(let j=0;j<3;j++){
      const i=3*(80*y+x)+j;
      rgb[i]=rgb[i+3]=rgb[i+240]=rgb[i+243]=Math.round((rgb[i]+rgb[i+3]+rgb[i+240]+rgb[i+243])/4);
    }
    return {ports:[a,b,c],rgb};
  }
  for(const key of ["sharp","soft"])el(key).onclick=()=>{
    const controls=document.querySelectorAll("#panel button,#panel select");
    controls.forEach(node=>node.disabled=true);
    el("change").textContent="Practising…";
    setTimeout(()=>{
      try{
        const rows=[];
        for(let i=0;i<4;i++)for(let j=0;j<3;j++)for(let k=0;k<3;k++)
          if((i+j)%3!==k)rows.push(exposure(i,j,k,key==="soft"));
        const event=child.practice(rows);
        change(event.splits+" regions split. "+event.merges+" rejoined. "+
          event.protectedCount+" kept their differences.");
      }finally{controls.forEach(node=>node.disabled=false);}
    },40);
  };
})();
