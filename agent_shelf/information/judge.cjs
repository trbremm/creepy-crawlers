'use strict';
// Each row shares its world placements across the reference and the alternatives.
const fs=require('node:fs');
const {edit}=require('./diagnose.cjs');
const {moves,run,scenes}=require('../../volumes/sex_predator.cjs');
const {parents,diagnoses,seed,phase,count}=JSON.parse(fs.readFileSync(0,'utf8'));
if(phase==='pair'){
  const ws=scenes(seed,count,false);
  const meals=parents.map(g=>{
    const m=moves(g);
    return ws.map(s=>run(m,s,true).n);
  });
  fs.writeFileSync(1,JSON.stringify(meals));
  return;
}
const trials=[];
for(const [i,g] of parents.entries()){
  const base=moves(g);
  for(let j=0;j<8;j++){
    const index=i*8+j,k=diagnoses[index],b=edit(g,j),changed=moves(b);
    const candidates=[base,changed,moves(edit(b,k^1)),moves(edit(b,k))];
    function score(stage,n,count=4){
      const ws=scenes(seed*10000+index*10+stage,n,false);
      return candidates.slice(0,count).map(m=>ws.map(s=>run(m,s,true).n));
    }
    if(phase==='test')trials.push(score(2,64));
    else trials.push({first:score(0,1,2).flat(),pilot:score(1,6).slice(1),
                      outcome:phase==='train'?score(2,24):null});
  }
}
process.stdout.write(JSON.stringify(trials));

