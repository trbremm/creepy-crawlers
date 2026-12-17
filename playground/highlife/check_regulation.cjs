// Run from the repository root. Add --full to repeat all screens and live trials.
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const load=id=>require('./'+id+'.json');
const runs=[
  ['regulation'],['regulation_phase'],['regulation_cluster'],['regulation_cluster3','regulation_cluster','3'],
  ['lineage-reference','lineage'],['lineage-live','lineage','live'],['selection']
];
for(const [id,module=id,...args] of runs) {
  if(process.argv.includes('--full')||id==='selection') {
    const actual=execFileSync(process.execPath,[module+'.cjs',...args],{cwd:__dirname});
    assert.deepEqual(JSON.parse(actual),load(id),id);
  }
}
const live=load('lineage-live');
assert.equal(live.checks.errors,0);
assert.deepEqual(live.result,load('lineage-reference').result);
const {test,stress,neutral}=live.result;
assert.deepEqual(test[7].intact.children,[7,7]);
assert.equal(test[7].intact.natural,false);
assert(!test[7].toggle.children.includes(7));
for(const w of [5,13]) {
  assert(test[w].intact.natural);
  assert.deepEqual(test[w].toggle.children,[w,w]);
}
assert.deepEqual([stress[2][5],stress[2][7],neutral[2][5],neutral[2][7]],[1,4,4,4]);
const arms=load('selection');
for(const rows of Object.values(arms)) assert.deepEqual(rows[0],arms.exposed[0]);
assert.deepEqual(['exposed','sham','earlier','forced','blocked'].map(arm=>{
  const r=arms[arm][5];
  return [r[5],r[7]||0];
}),[[91,64],[2912,64],[91,0],[91,0],[2912,64]]);
console.log('Regulation checks passed');
