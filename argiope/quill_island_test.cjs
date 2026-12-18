// An isolated sensory probe. The separate browser trial supplies real legs.
const assert=require('node:assert/strict');
global.window=global;
require('../docs/style/effortcell_parts.js');
global.EffortCell=require('../docs/style/effortcell.js').EffortCell;
for(const name of ['quill_genome','quill','fork','fork_pupil','island_quill'])
  require('../docs/critters/'+name+'.js');
const west=[0,0,100,0,0],east=[10,0,0,10,0];
const patches=quillGroves([west,east],()=>true,0);
const {nodes}=patches[0];
assert.deepEqual(patches[0].bushes,[[west],[east]]);
for(const flip of [0,1]){
  const q=new IslandQuill();
  const visit=(p,t)=>q.target(p,.3,t,patches,flip);
  assert.equal(q.target([5,0],0,0,patches,flip),null);
  assert.equal(visit([5,0],1),nodes[4]);
  assert.equal(visit(nodes[4],2),nodes[2+flip]);
  assert.equal(visit(nodes[2+flip],3),nodes[1]);
  assert.equal(q.meals,0);
  q.pull=q.trip.strength;
  const x=Array(22).fill(0);
  const skills=new Set(['seek','flee','avoid']);
  const step=()=>q.step(x,{hunger:.3,cold:0},skills);
  for(let i=0;i<30;i++)step();
  assert.equal(q.last,'seek');
  x[5]=.9;
  for(let i=0;i<20;i++)step();
  assert.equal(q.last,'flee');
  q.ate(east);
  assert.equal(q.meals,1);
  assert.equal(q.trip,null);
}
assert.equal(new IslandQuill().meals,0);
console.log('Both wind directions, sensory contacts, independent memory and escape passed');
