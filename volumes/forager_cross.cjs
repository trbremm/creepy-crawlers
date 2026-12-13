/* Post hoc diagnostic. Never changes the selected population. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {random,genome,worlds,assess}=require('./genome_foragers.cjs');
const {testSeed,lines}=require('./results/genome_foragers.json');
const ws=worlds(testSeed,128,true);
function summary(g) {
  const {food,n,both,good,meanContrast}=assess(g,ws);
  return {food,n,both,good,meanContrast};
}
const rows=lines.map(l=>{
  const r=random(l.seed);
  const founders=Array.from({length:48},()=>genome(r));
  const a=founders[l.best.id], b=l.best.g;
  assert.deepEqual(a,l.ancestor.g);
  const join=(plan,motor)=>plan.map((gene,i)=>({...gene,weight:motor[i].weight}));
  const pairs=[join(a,a),join(b,a),join(a,b),join(b,b)];
  assert.deepEqual(assess(pairs[0],ws),l.scores.ancestor);
  assert.deepEqual(assess(pairs[3],ws),l.scores.best);
  const factorial=pairs.map(summary), base=founders.map(summary);
  const strong=base.filter(p=>p.good>=.75*p.n).length;
  const opposite=base.filter(p=>p.both>=.75*p.n).length;
  console.log(l.seed,'founders passing contrast and opposite tests respectively',strong,opposite);
  console.table(factorial);
  return {seed:l.seed,strong,opposite,base,factorial};
});
if(process.argv[2]) fs.writeFileSync(process.argv[2],JSON.stringify({
  order:['ancestor','new development','new motor','both'],rows})+'\n',{flag:'wx'});
