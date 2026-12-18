// An Escher description plate. All 128 readings run clockwise from the top.
({worlds,sites,seed})=>{
  const canvas=document.createElement("canvas"), c=canvas.getContext("2d");
  canvas.width=2400;canvas.height=1600;c.scale(2,2);
  const tau=Math.PI*2, gold="#e9bc72", ivory="#fff2cf", mint="#88dace";
  let s=278;
  const rng=()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296);
  const bg=c.createLinearGradient(0,0,0,800);
  bg.addColorStop(0,"#101a2b");bg.addColorStop(.52,"#112937");bg.addColorStop(1,"#081420");
  c.fillStyle=bg;c.fillRect(0,0,1200,800);
  const dot=(x,y,r,f)=>{c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,tau);c.fill()};
  const ring=(x,y,r,f,w=.7)=>{c.beginPath();c.arc(x,y,r,0,tau);c.lineWidth=w;c.strokeStyle=f;c.stroke()};
  const line=(x,y,a,b,f,w=.65)=>{c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.stroke()};
  const type=(t,x,y,font,color=ivory,space=0)=>{
    c.font=font;c.fillStyle=color;c.textAlign="center";c.letterSpacing=space+"px";c.fillText(t,x,y);c.letterSpacing="0px";
  };
  for(let i=0;i<2400;i++)dot(1200*rng(),800*rng(),.2+.65*rng(),"#fff2cb32");
  for(let i=0;i<90;i++)dot(1200*rng(),800*rng(),.6+rng(),"#ffde9880");
  c.strokeStyle="#cda66890";c.strokeRect(16,16,1168,768);
  c.strokeStyle="#cda66844";c.strokeRect(21,21,1158,758);
  function star(x,y,r){
    c.save();c.translate(x,y);
    for(let i=0;i<4;i++){c.rotate(tau/4);c.fillStyle=gold;c.beginPath();c.moveTo(-r*.21,0);c.lineTo(0,r);c.lineTo(r*.21,0);c.fill()}
    c.restore();
  }
  for(const x of [44,1156])for(const y of [44,756])star(x,y,10);
  type("G E N E S I S     /     N I G H T    "+String(seed).padStart(2,"0"),600,53,"12px Georgia",gold,1.3);
  type("What the twins dreamed",600,104,"italic 50px Georgia");
  line(174,89,299,89,gold);line(901,89,1026,89,gold);star(160,89,8);star(1040,89,8);
  const tones=["#f7bd60","#71d8ce","#e6decb"];
  const tone=e=>e.pick===0?0:e.pick===3?1:2;
  const words=["gold","teal","white"];
  const motifs=["feather","ribbon","stem","vine"];
  const ornaments=["barbs","stars","leaves","rings"];
  function instrument(o,x,y,k,angle){
    c.save();c.translate(x,y);c.rotate(angle);c.scale(k,k);c.translate(-600,-390);
    const layer=[];
    drawDescription(o,c,0,225,layer);
    c.restore();
    return layer[0];
  }
  const descriptions=[];
  function disk(cx,cy,trace,side){
    c.save();c.translate(cx,cy);
    const glow=c.createRadialGradient(0,0,35,0,0,253);
    glow.addColorStop(0,"#264550");glow.addColorStop(.75,"#162f3a");glow.addColorStop(1,"#0c182596");
    dot(0,0,252,glow);
    for(const r of [74,121,176,208,218,250,255])ring(0,0,r,"#e7c58555",r===250?1:.5);
    for(let i=0;i<16;i++){
      c.save();c.rotate((i-.5)*tau/16);
      line(0,-59,0,-216,"#f4daa235");
      dot(0,-208,1.7,gold);c.restore();
    }
    for(let i=0;i<trace.length;i++){
      const e=trace[i],a=tau*i/128;
      c.save();c.rotate(a);
      const h=sites.indexOf(e.site);
      line(0,-222,0,-(228+h*4),tones[tone(e)],2.3);
      if((e.start===0)!==(e.direction===1))ring(0,-244,1.8,ivory,1.1);
      c.restore();
    }
    star(0,-254,7);
    for(let i=0;i<16;i++){
      const e=trace[i],a=tau*i/16,kind=sites.indexOf(e.site),color=words[tone(e)];
      c.save();c.rotate(a);
      // One radial shoot per event. Its six ornaments are the six simultaneous echoes.
      const phrase="Draw a "+color+(kind===3?" thick ":" ")+motifs[kind]+" bending "+(e.direction===1?"right":"left")+
        " with "+e.echo.length+" "+ornaments[kind]+" on the "+(e.start===0?"left":"right")+".";
      const plan=describe(phrase);
      descriptions.push(phrase);
      const hollow=instrument(plan,0,-128,.222,0);
      const [x,y]=hollow.tip;
      const xx=(x-600)*.222,yy=(y-390)*.222-128;
      const bloom=describe("A "+color+" flower with "+e.echo.length+" petals.");
      const size=[.067,.076,.085,.094][kind];
      c.shadowColor=tones[tone(e)];c.shadowBlur=6;
      instrument(bloom,xx,yy,size,a*.5);
      c.shadowBlur=0;dot(xx,yy,3,tones[tone(e)]);
      if((e.start===0)!==(e.direction===1))ring(xx,yy,232*size+3,ivory,.9);
      c.restore();
    }
    // A decorative eclipse. Its phases distinguish the two readings of the night.
    dot(0,0,65,"#0c1a28");ring(0,0,63,gold);ring(0,0,58,"#d1a96c88");
    for(let i=0;i<48;i++)dot(53*Math.sin(i*tau/48),53*Math.cos(i*tau/48),i%4?1:1.75,gold);
    const m=c.createRadialGradient(-12,-19,0,0,0,45);
    m.addColorStop(0,ivory);m.addColorStop(1,"#d79e53");dot(0,0,43,m);
    c.save();c.beginPath();c.arc(0,0,43,0,tau);c.clip();
    for(let i=0;i<300;i++)dot(rng()*86-43,rng()*86-43,rng()*1.7,"#75442122");
    dot(side*19,-6,42,"#173346");
    star(side*16,-6,12);star(side*28,12,4);star(side*3,-23,4);
    c.restore();ring(0,0,43,gold);
    c.restore();
  }
  disk(321,395,worlds.A.dream.trace,1);
  disk(879,395,worlds.B.dream.trace,-1);
  for(const [x,t] of [[321,"TWIN  A"],[879,"TWIN  B"]])type(t,x,683,"bold 14px Georgia",gold,4);
  star(600,395,9);line(600,219,600,372,"#e9bc7266");line(600,418,600,571,"#e9bc7266");
  type("Sixteen shoots open the night. The rim follows all 128 pulses clockwise.",600,720,"italic 19px Georgia");
  for(const [x,f,t] of [[318,tones[0],"Endpoint 0"],[491,tones[1],"Endpoint 3"],[645,tones[2],"Tie"],[795,null,"New combination"]]){
    if(f)dot(x,750,5,f);else ring(x,750,5,ivory,1.25);
    c.textAlign="left";c.fillStyle=ivory;c.font="15px Georgia";c.fillText(t,x+13,755);
  }
  return {url:canvas.toDataURL(),descriptions};
}
