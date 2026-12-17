// An examiner. All drawing of subjects is by the pinned studio.
({card,shape})=>{
  const plan=DaVinci.build(DaVinci.fish({card,shape},{
    segments:9,head:{length:.65,width:.68},spine:{piece_length:.21,tail_fin:6}
  }));
  const [head,...spine]=plan.pieces;
  const unit=70, shift=unit*spine.length*spine[0].length/2;
  const fish=spine.map(p=>[p.kind,shift+p.at[0]*unit,0,p.length*unit/20,
    unit*Math.max(p.width,.36*p.drag*2*p.length)/39,0]);
  fish.push(['head',shift,0,head.length*unit/34,head.width*unit/36,0]);
  for(const sign of [-1,1])
    fish.push(['eye',shift+.28*head.length*unit,sign*.4*head.width*unit,1,1,0]);
  const bar=[['shaft',0,0,164/34,10/36,0],
    ['weight',55,0,24/20,82/39,0],['weight',-55,0,24/20,82/39,0]];
  const alias={spine:'plate',head:'skull',weight:'plate',shaft:'skull'};
  const result={pieces:plan.pieces,tests:{}};
  const sheet=document.createElement('canvas');
  sheet.width=1120;sheet.height=830;
  const ctx=sheet.getContext('2d');
  const g=surface(1200,780);
  const fingerprints=JSON.stringify(apprentice);
  const run=rows=>studio(g.canvas,{...apprentice,rows});
  const capture=()=>new Uint32Array(g.getImageData(0,0,1200,780).data.buffer);
  const delta=(a,b)=>a.reduce((n,x,i)=>n+(x!==b[i]),0);
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function cardView(x,y,title) {
    ctx.fillStyle='#f7eaca';
    ctx.fillRect(x,y,560,415);
    ctx.drawImage(g.canvas,x,y+51,560,364);
    ctx.fillStyle='#542f1d';
    ctx.font='bold 20px Georgia';
    ctx.fillText(title,x+22,y+33);
  }
  for(const [index,name,native] of [[0,'fish',fish],[1,'barbell',bar]]) {
    const report=result.tests[name]={native};
    try {
      run(native).draw();
      report.direct='rendered';
    } catch(e) {report.direct=String(e);}
    const rows=native.map(([tag,...coords])=>[alias[tag]||tag,...coords]);
    report.rows=rows;
    const art=run(rows), opt=art.settings;
    const pose=()=>art.draw().subjects[0].skeleton;
    const first=pose(), image=capture();
    cardView(0,415*index,index?'Barbell   /   light from upper left':'Nine segments   /   light from upper left');
    opt.sun=45;
    const opposite=pose();
    report.poseFixed=same(first,opposite);
    report.lampPixels=delta(image,capture());
    cardView(560,415*index,'Light from lower right');
    opt.sun=225;
    for(const cut of ['weight','value','texture']) {
      opt.cut=cut;
      pose();
      report[cut]=delta(image,capture());
    }
    opt.cut='';
    pose();
    report.restorePixels=delta(image,capture());
    // Departures from the requested horizontal rest geometry, in local units.
    report.motion=[0,.5,1.5,2.5].map(time=>{
      opt.time=time;
      const frame=pose();
      const p=frame.filter(r=>r[0]==='plate').at(-1);
      const q=frame.find(r=>r[0]==='skull');
      return {time,endY:p[2],degrees:p[5]*180/Math.PI,referenceY:q[2]};
    });
    opt.time=0;
    opt.pair=true;
    report.spacing=[false,true].map(feedback=>{
      art.reset(300);
      opt.feedback=feedback;
      return Array.from({length:10},()=>art.draw().gap);
    });
    // Isolate the head requirement after the two-plate condition is met.
    if(index) {
      try {run([native[0],...rows.slice(1)]).draw();report.unknownShaft='rendered';}
      catch(e) {report.unknownShaft=String(e);}
      try {run(rows.slice(1)).draw();report.noSkull='rendered';}
      catch(e) {report.noSkull=String(e);}
      // Both weights are disjoint. Only reverse their order in the input.
      report.order=[rows,[rows[0],rows[2],rows[1]]].map(input=>{
        const probe=run(input);
        probe.settings.time=1.5;
        const parts=probe.draw().subjects[0].skeleton;
        const [left,right]=parts.slice(1).sort((a,b)=>a[1]-b[1]);
        return {left:left[2],right:right[2],shaft:parts[0][2]};
      });
      if(report.order[0].right!==0 || report.order[1].left!==0 ||
         Math.abs(report.order[0].left+report.order[1].right)>1e-8 ||
         Math.abs(report.order[0].left)<1) throw Error('order effect changed');
    }
    if(!report.poseFixed || report.restorePixels || !report.lampPixels)
      throw Error('unstable comparison');
  }
  if(JSON.stringify(apprentice)!==fingerprints) throw Error('asset drift');
  return {result,png:sheet.toDataURL()};
}
