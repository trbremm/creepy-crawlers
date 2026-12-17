() => {
  const expect=(ok,n)=>{if(!ok) throw Error(n);};
  const capture=g=>new Uint32Array(g.getImageData(0,0,1200,780).data.buffer);
  const delta=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
  const tests=[
    ['Draw a moon moth under glass with light from the upper left.',{subject:'moth',count:1,mode:'glass',sun:225}],
    ['Show two ripples over the fish and cancel them',{subject:'fish',count:1,mode:'water',waves:2,cancel:'them'}],
    ['Please sketch two moths under polished silver.',{subject:'moth',count:2,mode:'silver'}],
    ['Put a lens over the barbell lit from below',{subject:'barbell',count:1,mode:'glass',sun:90}],
    ['Illustrate the winged creature and move the wings to segment five',{subject:'insect',count:1,mount:5}],
    ['Draw a barbell and release the right weight',{subject:'barbell',count:1,release:'right'}],
    ['Show the fish behind glass and shine light from the lower right',{subject:'fish',count:1,mode:'glass',sun:45}],
    ['Draw a fish with two ripples',{subject:'fish',count:1,mode:'water',waves:2}],
    ['Show me an insect in water with light from the top left',{subject:'insect',count:1,mode:'water',sun:225}],
    ['Draw a fish beneath a magnifying glass',{subject:'fish',count:1,mode:'glass'}],
    ['Paint a moth with light from above',{subject:'moth',count:1,sun:270}]];
  for(const [text,plan] of tests) {
    const got=readRequest(text);
    expect(JSON.stringify(got)===JSON.stringify(plan),text+JSON.stringify(got));
  }
  const rejected=['Release the weight','Draw a winged creature and move the wings to segment 50',
    'Show two ripples and cancel it','Draw a moth under glass over the fish',
    'Release the left weight and draw a fish','Draw two fish and draw one moth',
    'Paint a barbell and erase the page','Draw a fish and','Draw a fish behind glass under water','Draw a fish with three ripples'];
  const snapshot=()=>JSON.stringify([state,medium,subject.value]);
  const start=snapshot(), paperBefore=capture(ctx);
  for(const text of rejected) {
    byId('request').value=text;
    byId('say').requestSubmit();
    let failed=false;
    try{readRequest(text);}catch{failed=true;}
    expect(failed && snapshot()===start && delta(paperBefore,capture(ctx))===0,text);
  }
  const g=surface(1200,780), studioArt=studio(g.canvas,liveAssets);
  studioArt.useRig(rigs.moth);
  const {scene,apply}=materialStudy(g);
  const sheet=surface(1200,870);
  function show(i,title) {
    const x=i%2*600,y=Math.floor(i/2)*435;
    sheet.fillStyle='#f7eaca';sheet.fillRect(x,y,600,435);
    sheet.fillStyle='#542f1d';sheet.font='bold 20px Georgia';
    sheet.fillText(title,x+22,y+29);
    sheet.drawImage(g.canvas,x,y+45,600,390);
  }
  const dark=studioArt.draw().dark,base=g.getImageData(0,0,1200,780),original=capture(g);
  function draw(mode,cut='',time=0) {
    scene.mode=mode;g.putImageData(base,0,0);apply(time,dark,cut);return capture(g);
  }
  const stats={accepted:tests.length,rejected:rejected.length};
  show(0,'Bare paper');
  const glass=draw('glass');
  show(1,'Glass');
  const still=draw('glass','noBend');
  stats.bendCut=delta(glass,still);
  stats.bendOnly=delta(original,draw('glass','bendOnly'));
  stats.glass=delta(original,glass);
  stats.outside=glass.reduce((n,v,i)=>n+(v!==original[i]&&Math.hypot(i%1200-scene.x,Math.floor(i/1200)-scene.y)>1.35*scene.radius),0);
  stats.silver=delta(original,draw('silver'));
  show(2,'Polished silver');
  scene.x=600;scene.y=380;
  const water=draw('water');
  stats.water=delta(original,water);
  show(3,'Two ripples');
  const waves=surface(1200,870);
  function panel(i,name) {
    const x=i%2*600,y=Math.floor(i/2)*435;
    waves.fillStyle='#f7eaca';waves.fillRect(x,y,600,435);
    waves.fillStyle='#542f1d';waves.font='bold 20px Georgia';waves.fillText(name,x+22,y+29);
    waves.drawImage(g.canvas,x,y+45,600,390);
  }
  panel(0,'Two sources');
  scene.reverse=true;
  stats.reversed=delta(water,draw('water'));
  panel(1,'Second source reversed');
  scene.gap=0;scene.reverse=false;
  stats.together=delta(original,draw('water'));
  panel(2,'Same place, same phase');
  scene.reverse=true;
  stats.cancel=[0,.67,1.9].map(t=>delta(original,draw('water','',t)));
  panel(3,'Same place, opposite phases');
  stats.one=delta(original,draw('water','one'));
  g.fillStyle='#e6d6ad';g.fillRect(0,0,1200,780);
  const uniform=capture(g);
  scene.mode='glass';apply(0,dark,'bendOnly');
  stats.uniform=delta(uniform,capture(g));
  expect(stats.cancel.every(n=>n===0)&&!stats.outside&&!stats.uniform,'null controls '+JSON.stringify(stats));
  for(const key of ['bendCut','bendOnly','glass','silver','water','one','together','reversed'])
    expect(stats[key]>0,key);
  return {stats,images:{materials:sheet.canvas.toDataURL(),interference:waves.canvas.toDataURL()}};
}
