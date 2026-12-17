() => {
  const check=(v,m)=>{if(!v) throw Error(m);};
  const turn=([x,y],[a,b],[u,v])=>(a-x)*(v-y)-(b-y)*(u-x);
  const crossing=(a,b,c,d)=>turn(a,b,c)*turn(a,b,d)<0&&turn(c,d,a)*turn(c,d,b)<0;
  let count=0;
  for(const amount of [0,.25,.5,.75,1]) {
    const forms=composeContours(amount);
    for(const [name,{strokes}] of Object.entries(forms)) {
      const p=strokes[0].points;
      check(JSON.stringify(p[0])===JSON.stringify(p.at(-1)),name+' seam');
      let area=0;
      for(let i=1;i<p.length;i++) {
        area+=turn([0,0],p[i-1],p[i]);
        for(let j=i+2;j<p.length;j++) {
          check(!crossing(p[i-1],p[i],p[j-1],p[j]),name+' crossed at '+amount+' edge '+i+' '+j);
        }
      }
      check(area>0,name+' winding');
      count++;
    }
  }
  const metrics={count}, images={};
  const sheet=surface(1120,808);
  const g=surface(1200,780);
  const delta=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
  const pixels=()=>new Uint32Array(g.getImageData(0,0,1200,780).data.buffer);
  function cell(row,col,title) {
    const x=col*560,y=row*404;
    sheet.fillStyle='#f8eaca';
    sheet.fillRect(x,y,560,404);
    sheet.fillStyle='#542f1d';
    sheet.font='bold 20px Georgia';
    sheet.fillText(title,x+22,y+27);
    sheet.drawImage(g.canvas,x,y+40,560,364);
  }
  const tool=studio(g.canvas,liveAssets);
  const s=tool.settings;
  function shape(v) {
    byId('curve').value=v;contours();
  }
  for(const name of ['moth','fish','barbell']) {
    const m=metrics[name]={};
    shape(.65);
    Object.assign(s,{time:0,bend:0,sun:225,cut:''});
    tool.useRig(rigs[name]);
    const pose=()=>JSON.stringify(tool.draw().subjects[0].rigPose.frames);
    const frame=pose(), pic=pixels();
    if(name==='moth') images.moth=g.canvas.toDataURL();
    else cell(name==='fish'?0:1,1,name==='fish'?'Scales and forked fin':'Bevelled plates and grip');
    s.sun=45;
    check(pose()===frame,'lamp drift');
    m.light=delta(pic,pixels());
    s.sun=225;s.cut='detail';
    pose();m.detail=delta(pic,pixels());
    s.cut='';
    shape(0);check(pose()===frame,'flat drift');
    const zero=pixels();
    shape(1);check(pose()===frame,'deep drift');
    m.curve=delta(zero,pixels());
    shape(.65);pose();
    check(!delta(pic,pixels()),'restore');
    check(Math.min(m.light,m.detail,m.curve)>0,'invisible change');
    if(name!=='moth') {
      tool.useRig(DrawingRig.grow(drawingCards[name],drawingForms));
      check(pose()===frame,'original pose drift');
      m.original=delta(pic,pixels());
      cell(name==='fish'?0:1,0,'Original '+name);
      tool.useRig(rigs[name]);
    }
    m.margins=[];
    for(const bend of [-4,4]) for(const time of [0,1.8,3.8]) {
      Object.assign(s,{bend,time,travel:name==='barbell'?time/3:0});
      const {top,bottom,left,right}=tool.draw().subjects[0];
      m.margins.push(Math.min(left-150,1050-right,top-10,770-bottom));
    }
    check(Math.min(...m.margins)>1,name+' crop');
  }
  images.shapes=sheet.canvas.toDataURL();
  return {images,metrics};
}
