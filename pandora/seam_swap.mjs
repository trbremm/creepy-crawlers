// Selected diagnostic at the same three sites, no changes to the genome.
const {board}=JSON.parse(await new Promise(resolve=>{
  let s=''; process.stdin.on('data',d=>s+=d).on('end',()=>resolve(s));
}));
const port=board.body.ports.attitude;
if(port.sites[1]!==24||port.sites[3]!==98)throw Error('port');
function frame(t,x,y,v){
  return {t:t/10,velocity:[v,0],light:100,ports:{attitude:[x*port.scale[0],0,y*port.scale[2]]}};
}
function train(pattern){
  const tissue=grow(board);
  for(let i=1;i<=480;i++){
    const n=Math.floor((i-21)/20), on=n>=0&&n<8;
    const x=on?(-1)**n:0;
    tissue.sense(frame(i,x,on?pattern[n]:0,.05*x));
  }
  return tissue.save();
}
function probe(state,donor=state,freeze=false){
  const [q,u,w,h]=[[0,0],[1,0],[0,1],[1,1]].map(([x,y])=>{
    const seed=structuredClone(state);
    seed.seams.sign=donor.seams.sign.slice();
    const tissue=grow(board,seed);
    for(let i=1;i<=20;i++)tissue.sense(frame(480+i,x,y,-.05),{freeze});
    return tissue.save().bend[21];
  });
  return [u-q,w-q,h-w-(u-q)];
}
const signs=[1,-1,1,-1,1,-1,1,-1], inverse=signs.map(x=>-x);
const same=train(signs),opposite=train(inverse);
const singles=[];
for(const state of [same,opposite])for(const site of [92,98]){
  const donor=structuredClone(state);
  donor.seams.sign[site]*=-1;
  singles.push({matched:state===same,site,local:probe(state,donor)});
}
if(singleOnly){
  if(attempts)throw Error('network');
  console.log(JSON.stringify(singles));
}else{
const variants=[];
for(const pattern of [signs,inverse])for(let i=0;i<8;i+=2)for(let j=1;j<8;j+=2){
  const p=pattern.slice();
  [p[i],p[j]]=[p[j],p[i]];
  variants.push({matched:pattern===signs,i,j,local:probe(train(p))});
}
if(attempts)throw Error('network');
console.log(JSON.stringify({same:probe(same),opposite:probe(opposite),
  changed:same.seams.sign.flatMap((s,i)=>s===opposite.seams.sign[i]?[]:[i]),
  sameWithOpposite:probe(same,opposite),oppositeWithSame:probe(opposite,same),
  fixed:probe(same,same,true),variants}));
}
