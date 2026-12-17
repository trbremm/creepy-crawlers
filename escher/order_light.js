// Read the unmodified studio's returned frame. Only the contact sheet is new.
rows => {
  const g=surface(1200,780), sheet=surface(1200,770);
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const delta=(a,b)=>a.reduce((n,x,i)=>n+(x!==b[i]),0);
  const capture=()=>new Uint32Array(g.getImageData(0,0,1200,780).data.buffer);
  const assets=JSON.stringify(apprentice);

  // Local grid in world units. Even at the largest measured displacement,
  // both patches must clear the full 10-unit shaft plus a 3-unit margin.
  function sample(subject,pixels) {
    const [ox,oy]=subject.head, s=subject.scale;
    const readings={};
    for(const [name,x,y,,,a] of subject.skeleton) {
      if(name!=='plate') continue;
      const key=x<0?'left':'right';
      const halves=[];
      for(const sign of [-1,1]) {
        const values=[];
        for(let i=-16;i<=16;i++) for(let j=60;j<=116;j++) {
          const u=i/4,v=sign*j/4;
          const X=x+u*Math.cos(a)-v*Math.sin(a),Y=y+u*Math.sin(a)+v*Math.cos(a);
          if(Math.abs(Y)<8) throw Error('shaft intrusion');
          const index=Math.floor(oy+s*Y)*1200+Math.floor(ox+s*X);
          values.push(255-(pixels[index]&255));
        }
        halves.push(values);
      }
      readings[key]={x,y,angle:a,halves};
    }
    return readings;
  }
  const mean=v=>v.reduce((a,b)=>a+b,0)/v.length;
  function compare(a,b) {
    const result={};
    for(const key of ['left','right']) {
      const first=a[key],second=b[key];
      const A=first.halves.map(mean),B=second.halves.map(mean);
      result[key]={x:first.x,y:first.y,angle:first.angle,upperLeftLamp:A,lowerRightLamp:B,
        bottomMinusTop:[A[1]-A[0],B[1]-B[0]],
        relightByHalf:first.halves.map((v,k)=>mean(v.map((x,i)=>Math.abs(x-second.halves[k][i]))))};
    }
    return result;
  }
  const inputs=[rows,[rows[0],rows[2],rows[1]]];
  function run(order,bend,show) {
    const art=studio(g.canvas,{...apprentice,rows:inputs[order]});
    Object.assign(art.settings,{time:1.5,bend});
    function render(sun,col) {
      art.settings.sun=sun;
      const frame=art.draw().subjects[0], pixels=capture();
      if(show && col!==null) {
        const x=600*col,y=385*order;
        sheet.fillStyle='#f6e5c4';sheet.fillRect(x,y,600,385);
        sheet.fillStyle='#542f1d';sheet.font='bold 19px Georgia';
        sheet.fillText((order?'Left weight first':'Right weight first')+'   /   Light from '+(col?'lower right':'upper left'),x+22,y+32);
        sheet.drawImage(g.canvas,180,158,840,464,x,y+52,600,332);
      }
      return {pixels,frame,readings:sample(frame,pixels)};
    }
    const a=render(225,0),b=render(45,1),c=render(225,null);
    const fixed=equal(a.frame.skeleton,b.frame.skeleton) && equal(a.frame.skeleton,c.frame.skeleton);
    const reset=delta(a.pixels,c.pixels);
    if(!fixed||reset) throw Error('pose or restart drift');
    return {measure:{fixed,reset,lampPixels:delta(a.pixels,b.pixels),
      weights:compare(a.readings,b.readings)},frames:[a,b]};
  }
  const crossed=inputs.map((_,i)=>run(i,0,true).measure);
  // Null just the second plate's angular drive through the public bend setting.
  const neutral=-.054*Math.sin(1.5*1.65-.42)/.025;
  const aligned=inputs.map((_,i)=>run(i,neutral,false));
  const orderPixels=aligned[0].frames.map((a,i)=>delta(a.pixels,aligned[1].frames[i].pixels));
  if(JSON.stringify(apprentice)!==assets) throw Error('asset drift');
  return {png:sheet.canvas.toDataURL(),crossed,neutral,orderPixels,
    aligned:aligned.map(r=>r.measure)};
}
