const {develop}=require('../../volumes/genome_colonies.cjs');
const prior=require('../../volumes/hive_ca/brains.json');
require('./brain.js');
const bits=i=>Array.from({length:9},(_,j)=>(i>>j)&1);
function grow(seed){
  const g=prior.find(r=>r.seed===seed && r.rule==='highlife').brain.g;
  const {grammar}=require('../../volumes/results/genome_colonies.json');
  const assert=require('node:assert/strict');
  assert.deepEqual(Object.keys(g).sort(),Object.keys(grammar).sort());
  for(const [op,ranges] of Object.entries(grammar)){
    assert.deepEqual(Object.keys(g[op]).sort(),Object.keys(ranges).sort());
    for(const [key,r] of Object.entries(ranges)){
      const [lo,hi]=Array.isArray(r)?r:[-r,r],v=g[op][key];
      assert(Number.isFinite(v) && lo<=v && v<=hi);
    }
  }
  const {nodes,owners}=develop(g);
  return {nodes,owners};
}
if(process.argv[2]==='grow'){
  const model=grow(+process.argv[3]);
  const brain=HighBrain.create(null,model);
  const x=Array.from({length:512},(_,i)=>Array.from(brain.trace(bits(i)).history));
  console.log(JSON.stringify({model,x}));
} else {
  const assert=require('node:assert/strict');
  const {signal}=require('../../volumes/genome_colonies.cjs');
  const mode=process.argv[2];
  const single=mode==='swaps'||mode==='erasure';
  let models;
  if(mode==='erasure'){
    require('../../erasure/player.js');
    models={11:ErasurePlayer};
  } else {
    require('./frozen.js');
    models=HighFreeze;
    if(mode==='swaps'){
      require('./reader.js');
      models[11].weights=SwapReader;
    }
  }
  const rows=[];
  const raw=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
  for(const seed of (single?[11]:[11,29,47])){
    const model=grow(seed), brain=HighBrain.create(seed,models[seed]);
    assert.deepEqual(model.nodes,brain.nodes);
    assert.deepEqual(model.owners,brain.owners);
    const bitsOut=[],cut=[],sever=[];
    const none=HighBrain.create(seed,{...models[seed],
      nodes:model.nodes.map(c=>({...c,inputs:[]}))});
    for(let i=0;i<512;i++){
      const b=bits(i), ref={};
      // In the reference interpreter distance only gates the initial flash.
      // Route each receptor onto or away from its source after growth.
      const probe={...model,nodes:model.nodes.map(c=>({...c,p:[b[c.id%9]?0:5,0,0]}))};
      signal(probe,[1,1],{points:[[0,0,0],[0,0,0]],amp:[1,0]},{record:ref});
      assert.deepEqual(brain.trace(b).history,ref.history);
      bitsOut.push(brain.predict(b));
      cut.push(brain.predict(b,true));
      sever.push(none.predict(b));
    }
    let grid=raw;
    const steps=[];
    for(let t=0;t<200;t++){
      grid=grid.map((row,y)=>row.map((_,x)=>{
        const b=[];
        for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)
          b.push(grid[(y+dy+16)%16][(x+dx+16)%16]);
        return brain.predict(b);
      }));
      steps.push(grid);
    }
    rows.push({seed,bitsOut,cut,sever,steps});
  }
  console.log(JSON.stringify(rows));
}
