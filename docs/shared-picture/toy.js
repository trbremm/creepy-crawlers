(() => {
  const ui=id=>document.getElementById(id);
  const menus=["animal","frame","dot"].map(ui);
  const [animals,frames,dots]=picture.terms;
  menus.forEach((s,i)=>picture.terms[i].forEach(t=>s.add(new Option(t||"none"))));
  const pupil=picture.open();
  const paper=document.createElement("canvas");
  paper.width=paper.height=80;
  const ctx=paper.getContext("2d",{willReadFrequently:true});
  const board=ui("plate").getContext("2d"), kit=Pyro.kit(board);
  let replacement=1;
  function show(rgb){
    const im=ctx.createImageData(80,80);
    for(let i=0;i<6400;i++) {
      for(let j=0;j<3;j++)im.data[4*i+j]=rgb[3*i+j];
      im.data[4*i+3]=255;
    }
    ctx.putImageData(im,0,0);
    kit.ground(860,580);
    kit.line([[181,39],[677,42],[679,538],[183,540],[181,39]],{w:2,seed:3});
    board.imageSmoothingEnabled=false;
    board.drawImage(paper,190,50,480,480);
    ui("speech").textContent="Ready to describe.";
  }
  function pixels(){
    return Array.from(ctx.getImageData(0,0,80,80).data).filter((v,i)=>i%4!==3);
  }
  function describe(){
    const [a,b,c]=pupil.describe(pixels()).ports;
    ui("speech").textContent=[a,b,c].includes(null)?"Unresolved.":
      "A "+animals[a]+(b?" in a "+frames[b]+" frame":"")+
      (c?" with a dot on the "+dots[c]:"")+".";
  }
  function draw(){
    const ids=menus.map(s=>s.selectedIndex);
    replacement=(ids[0]+1)%animals.length;
    show(pupil.draw(ids));
  }
  ui("draw").onclick=draw;
  ui("read").onclick=describe;
  ui("clear").onclick=()=>show(Array(19200).fill(255));
  function filter(keep){
    const rgb=pixels();
    for(let i=0;i<rgb.length;i+=3){
      const green=rgb[i+1]-Math.max(rgb[i],rgb[i+2])>15;
      if(green!==keep)rgb.fill(255,i,i+3);
    }
    show(rgb);
  }
  ui("keep").onclick=()=>filter(true);
  ui("remove").onclick=()=>filter(false);
  ui("swap").onclick=()=>{
    const old=pixels(), donor=pupil.draw([replacement,0,0]);
    replacement=(replacement+1)%animals.length;
    for(let y=8;y<72;y++)for(let x=8;x<72;x++){
      const i=3*(80*y+x);
      for(let j=0;j<3;j++)old[i+j]=donor[i+j];
    }
    show(old);
  };
  draw();
  describe();
})();
