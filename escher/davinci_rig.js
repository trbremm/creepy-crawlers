// Translate BodyGen rest geometry once, never ask the illustrator for anatomy.
({card,shape})=>{
  const plan=DaVinci.build(DaVinci.fish({card,shape},{
    segments:9,head:{length:.65,width:.68},spine:{piece_length:.21,tail_fin:6}
  }));
  function part(id,role,form,layer,x,y,width,height,material='solid') {
    const [w,h]={oval:[34,36],rib:[20,39],dot:[10,10]}[form];
    return {id,role,form,layer,rest:[x,y,0],scale:[width/w,height/h],material,sockets:{}};
  }
  function body(root,parts,drive=[0,0,0]) {
    const dna={format:'drawing-rig-v2',root,parts,drive,joints:[]};
    function join(id,between,[x,y],wave) {
      const ports=['out_'+id,'in_'+id];
      between.forEach((key,i)=>{
        const p=parts.find(p=>p.id===key);
        p.sockets[ports[i]]=[x-p.rest[0],y-p.rest[1]];
      });
      dna.joints.push({id,between,ports,...(wave?{kind:'hinge',wave}:{kind:'lock'})});
    }
    return {dna,join};
  }
  const [head,...spine]=plan.pieces, unit=70, shift=unit*spine.length*spine[0].length/2;
  const X=x=>shift+unit*x;
  function fish(withFin) {
    const parts=spine.map((p,i)=>part(p.id,'spine','rib',i,X(p.at[0]),0,
      p.length*unit,unit*(withFin?p.width:Math.max(p.width,.72*p.drag*p.length))));
    parts.push(part(head.id,'head','oval',20,shift,0,head.length*unit,head.width*unit));
    const {dna,join}=body(head.id,parts);
    plan.joints.forEach((j,i)=>join(j.id,j.between,[X(j.at[0]),unit*j.at[1]],
      [.083*j.axis,1.65,-i*.58]));
    for(const side of [-1,1]) {
      const key=side<0?'near':'far';
      const x=X(head.length*.28),y=side*head.width*.4*unit;
      parts.push(part(key,'eye','dot',22+side,x,y,10,10));
      join('eye_'+key,[head.id,key],[x,y]);
    }
    if(withFin) {
      const end=spine.at(-1),tip=X(end.at[0]-end.length/2);
      const width=.72*end.drag*end.length*unit;
      parts.push(part('fan','fin','rib',-1,tip-6,0,16,width,'thin'));
      join('tail',[end.id,'fan'],[tip,0],[.28,1.65,-5.22]);
    }
    return dna;
  }
  const bar=body('rod',[part('rod','shaft','oval',0,0,0,164,10),
    part('right','weight','rib',1,55,0,24,82),part('left','weight','rib',2,-55,0,24,82)],
    [20,-8,.6]);
  // The rod extends through the plates. Its seats meet the two inner faces.
  bar.join('r',['rod','right'],[43,0]);
  bar.join('l',['rod','left'],[-43,0]);
  return {fish:fish(true),matched:fish(false),barbell:bar.dna};
}
