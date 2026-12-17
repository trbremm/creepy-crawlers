// Appended to the unmodified grow() in Pandora's offline seam worker.
const {board}=JSON.parse(await new Promise(resolve=>{
  let s=''; process.stdin.on('data',d=>s+=d).on('end',()=>resolve(s));
}));
const {bonds,body:{ports}}=board;
const sites=['position','velocity','acceleration','accelerometer','attitude','gyroscope']
  .flatMap(name=>ports[name].scale.map((unit,i)=>({name,i,unit,k:ports[name].sites[i+1]})));
const adj=(i,j)=>i!==j && bonds[i].slice(0,2).some(v=>bonds[j].slice(0,2).includes(v));
const records=[];
for(const a of sites)for(const c of sites){
  if(!adj(a.k,c.k))continue;
  const bs=bonds.map((_,k)=>k).filter(k=>adj(k,a.k)&&k!==c.k);
  function frame(t,x,y,v){
    const p={};
    for(const [s,value] of [[a,x],[c,y]]){
      p[s.name]??=ports[s.name].scale.map(()=>0);
      p[s.name][s.i]=value*s.unit;
    }
    return {t:t/10,velocity:[v,0],light:100,ports:p};
  }
  const arms={};
  for(const [name,pattern] of Object.entries({
      same:[1,-1,1,-1,1,-1,1,-1],opposite:[-1,1,-1,1,-1,1,-1,1],
      shuffle:[1,1,-1,-1,-1,1,1,-1],locked:[1,-1,1,-1,1,-1,1,-1]})){
    let tissue=grow(board);
    for(let i=1;i<=480;i++){
      const n=Math.floor((i-21)/20), on=n>=0&&n<8;
      const x=on?(-1)**n:0;
      tissue.sense(frame(i,x,on?pattern[n]:0,.05*x),{freeze:name==='locked'});
      if(i===94&&name==='same'){
        const twin=grow(board,JSON.parse(JSON.stringify(tissue.save())));
        for(let t=95;t<=100;t++){
          const sample=frame(t,-1,-1,-.05);
          tissue.sense(sample); twin.sense(sample);
        }
        if(JSON.stringify(tissue.save())!==JSON.stringify(twin.save()))throw Error('restart');
        i=100;
      }
    }
    const saved=tissue.save(), {sign,load,count}=saved.seams;
    const tests={};
    for(const [key,v,freeze] of [['still',0,false],['moving',.05,false],['fixed',.05,true],['reverse',-.05,false]]){
      const forks=[];
      for(const [x,y] of [[0,0],[1,0],[0,1],[1,1]]){
        const copy=grow(board,structuredClone(saved)), trace=[];
        for(let j=1;j<=20;j++){
          const intent=copy.sense(frame(480+j,x,y,v),{freeze});
          if(j%10===0){
            const s=copy.save();
            trace.push({bend:bs.map(b=>s.bend[b]),input:intent.input,flips:s.seams.count-count});
          }
        }
        forks.push(trace);
      }
      tests[key]=[0,1].map(t=>{
        const [q,u,w,h]=forks.map(f=>f[t]);
        const diff=(k,i)=>h[k][i]-w[k][i]-(u[k][i]-q[k][i]);
        return {flips:forks.map(f=>f[t].flips),
          field:Math.hypot(diff('input',0),diff('input',1)),
          local:bs.map((_,i)=>[u.bend[i]-q.bend[i],w.bend[i]-q.bend[i],diff('bend',i)])};
      });
    }
    arms[name]={sign:sign.map(x=>x<0?1:0).join(''),count,load:Math.max(...load.map(Math.abs)),tests};
  }
  records.push({a:a.k,c:c.k,bs,arms});
}
if(attempts)throw Error('network');
console.log(JSON.stringify({sites,records,restart:true,attempts}));
