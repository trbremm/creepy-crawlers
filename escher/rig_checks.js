old=>{
  const check=(v,m)=>{if(!v) throw Error(m);};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const close=(a,b)=>a.length===b.length && a.every((v,i)=>Math.abs(v-b[i])<1e-8);
  const grow=c=>DrawingRig.grow(c,drawingForms);
  const clone=structuredClone;
  const {fish,barbell,matched}=drawingCards;
  const result={images:{},invalid:[]};
  const g=surface(1200,780),sheet=surface(1200,975),releases=surface(1200,860);
  const pixels=()=>new Uint32Array(g.getImageData(0,0,1200,780).data.buffer);
  const delta=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
  function show(target,x,y,title,full=false) {
    const top=full?0:105, height=full?780:570;
    target.fillStyle='#f8eaca';target.fillRect(x,y,600,height/2+40);
    target.fillStyle='#532916';target.font='bold 20px Georgia';
    target.fillText(title,x+18,y+28);
    target.drawImage(g.canvas,0,top,1200,height,x,y+40,600,height/2);
  }
  function reverse(card) {
    const copy=clone(card);
    copy.parts.reverse();copy.joints.reverse();
    return copy;
  }
  function invalid(label,card,change) {
    const input=clone(card);change(input);
    try {grow(input);} catch(e) {result.invalid.push(label);return;}
    throw Error('accepted '+label);
  }
  invalid('duplicate',fish,c=>c.parts[1].id=c.parts[0].id);
  invalid('bad form',fish,c=>c.parts[0].form='nowhere');
  invalid('nonfinite',fish,c=>c.parts[0].scale[0]=NaN);
  invalid('orphan',fish,c=>c.joints.pop());
  invalid('tail parent',fish,c=>c.joints.at(-1).between[0]='s7');
  invalid('swapped seat',barbell,c=>c.joints[0].ports[0]='out_l');
  invalid('cycle',fish,c=>{
    c.joints[0].between[0]='s1';
    const p=c.parts.find(p=>p.id==='s1');
    p.sockets.out_j0=[c.parts[0].rest[0]+c.parts[0].sockets.in_j0[0]-p.rest[0],0];
  });
  const rig=grow(fish), copy=grow(JSON.parse(JSON.stringify(rig.save())));
  const renamed=clone(fish);
  const change=id=>'new_'+id;
  renamed.root=change(renamed.root);
  for(const p of renamed.parts) {
    p.id=change(p.id);p.role='arbitrary';
    p.form=p.form==='rib'?'oval':'rib';
  }
  for(const j of renamed.joints) {j.id=change(j.id);j.between=j.between.map(change);}
  const altered=grow(reverse(renamed));
  const rerouted=clone(fish);
  const link=rerouted.joints.find(j=>j.between[1]==='s6');
  const upstream=rerouted.parts.find(p=>p.id==='s4'), prior=rerouted.parts.find(p=>p.id==='s5');
  upstream.sockets[link.ports[0]]=[prior.rest[0]+prior.sockets[link.ports[0]][0]-upstream.rest[0],0];
  link.between[0]='s4';
  const branch=grow(rerouted);
  let worst=0,fanMin=Infinity,fanMax=-Infinity;
  for(let i=0;i<25;i++) {
    const args={time:i/6,bend:4*Math.cos(i/4)};
    const a=rig.pose(args), b=altered.pose(args);
    check(equal(a,copy.pose(args)),'restart');
    for(const [id,p] of Object.entries(a.frames))
      check(close(p,b.frames[change(id)]),'identity drift');
    for(const j of a.anchors) worst=Math.max(worst,Math.hypot(j.anchor[0]-j.tip[0],j.anchor[1]-j.tip[1]));
    const fan=a.frames.fan[2]-a.frames.s8[2];
    fanMin=Math.min(fanMin,fan);fanMax=Math.max(fanMax,fan);
  }
  const opts={time:1.5}, f=rig.pose(opts).frames,h=branch.pose(opts).frames;
  const changed=Object.keys(f).filter(k=>!close(f[k],h[k])).sort();
  check(equal(changed,['fan','s6','s7','s8'])&&worst<1e-8&&fanMax-fanMin>.3,'attachment');
  result.joints={worst,fanMin,fanMax,changed,replay:true,renamed:true};
  const engine=studio(g.canvas,apprentice), s=engine.settings;
  function draw() {return engine.draw().subjects[0];}
  // A single arbitrary root without any skull or spine must also work.
  const part=clone(fish.parts.at(-1));
  engine.useRig(grow({format:fish.format,root:part.id,drive:[0,0,0],parts:[part],joints:[]}));
  check(draw().skeleton.length===1,'old skull dependence');
  for(const [name,card] of Object.entries({fish,matched,barbell})) {
    const a=result[name]={};
    engine.useRig(grow(card));
    Object.assign(s,{time:0,bend:0,sun:225,pair:false});
    const first=draw(),pic=pixels();
    const row=name==='fish'?0:name==='matched'?1:2;
    show(sheet,0,325*row,['Fin on its own hinge','Nine original pieces','Both weights locked'][row]);
    s.sun=45;
    check(equal(first.skeleton,draw().skeleton),'lamp moved pose');
    a.lamp=delta(pic,pixels());
    show(sheet,600,325*row,'Light from lower right');
    s.sun=225;
    for(const cut of ['weight','value','texture']) {
      s.cut=cut;draw();a[cut]=delta(pic,pixels());
      check(a[cut]>0,'inactive '+cut);
    }
    s.cut='';
    a.visible={};
    for(const p of card.parts) {
      s.omit=p.id;draw();
      a.visible[p.id]=delta(pic,pixels());
      check(a.visible[p.id]>0,'hidden '+p.id);
    }
    delete s.omit;draw();
    check(!delta(pic,pixels()),'restore');
    engine.useRig(grow(reverse(card)));draw();
    a.orderPixels=delta(pic,pixels());
    check(a.orderPixels===0,'paint order');
    if(name!=='fish') {
      s.still=true;
      const rest=draw().skeleton;
      const rows=old[name==='matched'?'fish':name].rows;
      check(rest.length===rows.length&&rest.every(([form,x,y,sx,sy],i)=>
        form===rows[i][0]&&close([x,y,sx,sy],rows[i].slice(1,5))),'changed input geometry');
      s.still=false;
    }
    a.motion=[0,.5,1.5,2.5].map(time=>{
      s.time=time;
      const r=draw().rigPose.frames[name==='barbell'?'left':'s8'];
      return [time,r[1],r[2]];
    });
    s.time=0;s.pair=true;
    a.spacing=[false,true].map(feedback=>{
      s.feedback=feedback;engine.reset(300);
      return Array.from({length:10},()=>engine.draw().gap);
    });
    check(a.spacing[0].every(v=>v===a.spacing[0][0]) && Math.abs(a.spacing[1].at(-1)-24)<=5,'gap');
  }
  s.pair=false;
  const thin=clone(barbell);
  thin.parts[1].material='thin';
  engine.useRig(grow(barbell));const solidFrame=draw(), solidImage=pixels();
  engine.useRig(grow(thin));
  check(equal(solidFrame.rigPose.frames,draw().rigPose.frames),'material moved joint');
  result.materialPixels=delta(solidImage,pixels());
  check(result.materialPixels>0,'material invisible');
  const reordered=clone(barbell);
  reordered.parts[1].layer=2;reordered.parts[2].layer=1;
  engine.useRig(grow(reordered));draw();
  check(!delta(solidImage,pixels()),'disjoint layer swap');
  result.releases=[];
  for(const card of [barbell,reverse(barbell)]) {
    engine.useRig(grow(card));
    for(const release of [null,'left','right']) {
      s.release=release;
      const max={left:0,right:0},angle={left:0,right:0};
      for(let i=0;i<=24;i++) {
        s.travel=i/24;
        const {rod,left,right}=draw().rigPose.frames;
        for(const [id,[x,y,a]] of Object.entries({left,right})) {
          const X=x-rod[0],Y=y-rod[1],c=Math.cos(rod[2]),sn=Math.sin(rod[2]);
          max[id]=Math.max(max[id],Math.hypot(c*X+sn*Y-(id==='left'?-55:55),-sn*X+c*Y));
          angle[id]=Math.max(angle[id],Math.abs(a-rod[2]));
        }
      }
      for(const id of ['left','right'])
        check(id===release?max[id]>9 && angle[id]>.5:max[id]<1e-8 && angle[id]<1e-8,'lock failed');
      result.releases.push({release,max,angle});
    }
  }
  engine.useRig(grow(barbell));
  for(const [i,release] of [null,'left','right',null].entries()) {
    s.release=release;s.travel=i===3?0:1.25;s.bones=true;
    draw();
    show(releases,i%2*600,Math.floor(i/2)*430,
      ['Both locks engaged','Left released','Right released','Rest pose'][i],true);
  }
  result.images.releases=releases.canvas.toDataURL();
  result.images.lamps=sheet.canvas.toDataURL();
  return result;
}
