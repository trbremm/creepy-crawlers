() => {
  const g=surface(1200,780), toy=studio(g.canvas,apprentice);
  const proof=surface(1200,856);
  const w=1200,h=780, result={};
  function cell(i,name) {
    const x=(i%2)*600,y=Math.floor(i/2)*428;
    proof.fillStyle='#f6e5c4';
    proof.fillRect(x,y,600,428);
    proof.drawImage(g.canvas,x,y+38,600,390);
    proof.fillStyle='#4b2a1c';
    proof.font='bold 19px Georgia';
    proof.fillText(name,x+24,y+25);
  }
  const pixels=()=>new Uint32Array(g.getImageData(0,0,w,h).data.buffer);
  const delta=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
  function check(condition,message) { if(!condition) throw Error(message); }
  const opts=toy.settings;
  const first=toy.draw(), before=pixels();
  const [x,y]=first.subjects[0].head.map(Math.round);
  const eyes=first.subjects[0].skeleton.filter(row=>row[0]==='eye');
  const skull=first.subjects[0].skeleton.find(row=>row[0]==='skull');
  const scale=first.subjects[0].scale;
  function darkness() {
    const side=[0,0];
    const p=pixels();
    for(let i=-54;i<=54;i++) for(let j=-54;j<=54;j++)
      if(i*i+j*j<54*54 && i+j!==0 && eyes.every(e=>
          Math.hypot(Math.abs(i)/scale-e[1]+skull[1],j/scale-e[2]+skull[2])>7.5))
        side[+(i+j>0)]+=255-(p[(j+y)*w+i+x]&255);
    return side;
  }
  result.skull=[darkness()];
  cell(0,'Sun above left');
  opts.sun=45;
  const other=toy.draw();
  result.skull.push(darkness());
  result.lightDelta=delta(before,pixels());
  check(result.skull[0][0]<result.skull[0][1] && result.skull[1][0]>result.skull[1][1],
        'cheek shadows '+JSON.stringify(result.skull));
  check(JSON.stringify(first.subjects[0].skeleton)===JSON.stringify(other.subjects[0].skeleton),'pose drift');
  cell(1,'Sun below right');
  opts.sun=225;
  result.cuts={};
  for(const key of ['weight','value','texture','accent','detail']) {
    opts.cut=key;toy.draw();
    result.cuts[key]=delta(before,pixels());
    check(result.cuts[key]>0,key);
  }
  opts.cut='';
  toy.draw();
  check(!delta(before,pixels()),'restore');
  opts.mount=5;opts.bend=-3;opts.bones=true;opts.time=.8;
  toy.draw();cell(2,'Joint five · spine bent');
  opts.bones=false;
  result.bounds=[];
  for(const mount of [1,6]) for(const bend of [-4,4]) for(const time of [.38,1.15,3.8]) {
    Object.assign(opts,{mount,bend,time});
    const {left,right,top,bottom}=toy.draw().subjects[0];
    result.bounds.push([left,right,top,bottom]);
    check(left>150 && right<1049 && top>10 && bottom<769,'ink cropped');
  }
  Object.assign(opts,{pair:true,mount:1,bend:0,time:0});
  result.gaps=[];
  for(const separation of [215,640]) for(const feedback of [false,true]) {
    toy.reset(separation,40);
    opts.feedback=feedback;
    const run=[];
    for(let i=0;i<8;i++){
      const {gap,offset}=toy.draw();
      run.push([gap,offset]);
    }
    const [gap,offset]=run.at(-1);
    result.gaps.push(run);
    check(feedback?Math.abs(gap-24)<=5 && Math.abs(offset)<=5:gap===run[0][0],'gap '+JSON.stringify(run));
  }
  cell(3,'Two silhouettes · gap restored');
  const pair=pixels();
  opts.feedback=false;
  opts.cut='distance';toy.draw();
  result.cuts.distance=delta(pair,pixels());
  check(result.cuts.distance>0,'distance');
  opts.cut='';
  result.depth=[0,15].map(depth=>{
    opts.depth=depth;
    const friend=toy.draw().subjects[1];
    return friend.right-friend.left;
  });
  check(result.depth[0]>result.depth[1],'perspective');
  // A move of the attachment changes both wings, leaving other frames alone.
  opts.pair=false;
  opts.mount=5;
  const rear=toy.draw().subjects[0].skeleton;
  const moved=rear.filter((row,i)=>JSON.stringify(row)!==JSON.stringify(first.subjects[0].skeleton[i]));
  check(moved.length===2 && moved.every(p=>p[0]==='wing'),'mount drift');
  opts.bend=4;
  const bent=toy.draw().subjects[0].skeleton;
  const stem=bent.filter(p=>p[0]==='plate')[4];
  result.anchors=bent.filter(p=>p[0]==='wing').map(p=>Math.hypot(p[1]-stem[1],p[2]-stem[2]));
  check(result.anchors.every(r=>Math.abs(r-9.24)<1e-8),'detached wing');
  return {result,proof:proof.canvas.toDataURL()};
}
