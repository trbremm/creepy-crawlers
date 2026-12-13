const {N,at,start,step,field,decide}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');
const diff=(a,b,mask)=>a.reduce((n,x,i)=>n+Number(x!==b[i] && (!mask||mask[i])),0);
for(const seed of [11,29,47]){
  let s=start(seed),frozen=start(seed),first=0;
  for(let t=1;t<=12;t++){
    const base=step(s,0,false),live=step(s);
    frozen=step(frozen,0,false);
    if(!first && diff(live.cells,frozen.cells)) first=t;
    assert.deepEqual(live.cells,base.cells);
    if(t===12){
      const c=live.cells, written=c.map((x,i)=>x!==s.cells[i]);
      const old=field(base.phase),now=field(live.phase);
      assert.deepEqual(now,field(live.phase,0,13));
      const fate=(n,r)=>decide(c,n.near,r.extra);
      const ref=fate(old,old), actual=fate(now,now);
      const offsets=[[24,0],[-24,0],[0,24],[0,-24]];
      const translated=offsets.map(([dx,dy])=>{
        const alt=field(base.phase.map((v,i)=>v+0.85*written[at(i%N+dx,(i/N|0)+dy)]));
        const shifted=fate(alt,alt);
        return {all:diff(ref,shifted),onWriters:diff(ref,shifted,written)};
      });
      const result={seed,first,changedAt12:diff(c,frozen.cells),writes:diff(c,s.cells),
        nearOnly:diff(ref,fate(now,old)),ruleOnly:diff(ref,fate(old,now)),
        both:diff(ref,actual),onWriters:diff(ref,actual,written),translated};
      const i=actual.findIndex((v,i)=>v!==ref[i] && written[i]);
      if(i>=0) result.example={x:i%N,y:i/N|0,from:s.cells[i],at12:c[i],withWrite:actual[i],without:ref[i]};
      console.log(JSON.stringify(result));
    }
    s=live;
  }
  // An arbitrary cut on a torus, with both cells and phase visible there.
  const twin={...s,cells:s.cells.slice()};
  twin.cells[at(48,48)]^=1;
  let different=0;
  for(let t=0;t<=8;t++){
    for(let i=0;i<N;i++) for(const j of [at(i,0),at(i,N-1),at(0,i),at(N-1,i)]){
      assert.equal(s.cells[j],twin.cells[j]); assert.equal(s.phase[j],twin.phase[j]);
    }
    different+=diff(s.cells,twin.cells);
    if(t<8){s=step(s);Object.assign(twin,step(twin));}
  }
  console.log('same border 9 frames, cumulative interior differences',different);
}
