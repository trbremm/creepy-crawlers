import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
globalThis.window = globalThis;
await import('../docs/style/effortcell_parts.js');
globalThis.EffortCell = (await import('../docs/style/effortcell.js')).default.EffortCell;
await import('../docs/critters/quill.js');
const genome = JSON.parse(readFileSync(0,'utf8').trim().slice('window.QUILL_GENOME = '.length,-1));
const fresh = () => new Quill(genome);
const skills = new Set(Object.keys(genome.ports));
function probe(q, threat, wall=0, near=0, feedback=true) {
  const x = Array(22).fill(0);
  x[2]=near; x[5]=threat; x[8]=wall;
  return q.step(x,{hunger:.5,cold:0},skills,feedback);
}
const a = fresh(), b = fresh();
assert.equal(probe(a,.8),'flee');
assert.equal(probe(b,0),'seek');
for(let i=0;i<45;i++) probe(b,0,.8);
assert.equal(b.last,'avoid');
const clone=fresh().restore(JSON.parse(JSON.stringify(b.save())));
const trace=[];
for(let i=0;i<70;i++){
  const threat=i<28 ? .8 : 0;
  trace.push(probe(b,threat));
  assert.equal(probe(clone,threat),b.last);
  assert.deepEqual(clone.save(),b.save());
}
assert.ok(trace.indexOf('flee')>=0 && trace.indexOf('flee')<15);
assert.equal(b.last,'seek');
const live=fresh(), cut=fresh();
let differences=0;
for(let i=0;i<60;i++){
  const wall=i<20 ? 0 : .46, near=Math.min(1,i/40);
  if(probe(live,0,wall,near)!==probe(cut,0,wall,near,false)) differences++;
}
assert.ok(differences>0, 'feedback never changed a decision');
const silent=fresh();
for(const c of silent.channels) c.drive.step=()=>0;
assert.equal(probe(silent,1),'none');
console.log(JSON.stringify({restartTicks:trace.length,threatLatency:trace.indexOf('flee'),differences}));
