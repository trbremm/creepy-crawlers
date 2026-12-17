import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex,angles} from '../docs/kraken/free.js';
import mendel from '../mendel/kraken_colony.cjs';
const json = file=>JSON.parse(readFileSync(new URL('../docs/'+file+'.json',import.meta.url)));
const nodes=json('kraken/birth').nodes;
assert.deepEqual(nodes,mendel.read(mendel.founder).nodes);
assert.throws(()=>mendel.read({...mendel.founder,actions:[]}));
const mj=await load(), sea=new Sea(mj,json('tentacle/tent').xml[8],nodes);
const run=(n,silent=false)=>{for(let i=0;i<n;i++) sea.step(silent);};
const norm=()=>Math.hypot(...sea.center);
const report={};
run(50,true);
assert.equal(norm(),0);
sea.hand={i:3,k:7,p:[1.6,1],load:0};
run(40,true);
report.pull={travel:norm(),turn:sea.d.qpos[2],bend:Math.max(...Array.from(sea.d.qpos.slice(3,67),Math.abs))};
for(const x of Object.values(report.pull))assert(x>.001);
sea.arms.forEach((arm,i)=>{
  const a=angles[i]+sea.d.qpos[2];
  const [x,y]=sea.center;
  assert(Math.hypot(arm[0][0]-x-.22*Math.cos(a),arm[0][1]-y-.22*Math.sin(a))<1e-8);
  for(let k=1;k<9;k++)assert(Math.abs(Math.hypot(...arm[k].map((x,j)=>x-arm[k-1][j]))-.2)<1e-8);
});
sea.reset();
const sample=sea.sense();
function trace(s) {
  const b=new Cortex(nodes);
  return Array.from({length:12},()=>{
    const c=b.step(s);
    return [...c.torque.flat(),...c.suck.flat(),c.jet,c.steer];
  }).flat();
}
const base=trace(sample);
report.motorDelta={};
for(const name of ['hunger','depletion','effort','curiosity','pressure','shadow','eye','touch']){
  const s=structuredClone(sample);
  if(name==='touch')s.touch[0][3]=1;
  else if(Array.isArray(s[name]))s[name][0]=1;
  else s[name]=1;
  const delta=Math.max(...trace(s).map((x,i)=>Math.abs(x-base[i])));
  report.motorDelta[name]=delta;
  assert(delta>1e-6,name);
}
sea.place(0,sea.arms[2][6]);
run(2);
assert(sea.last.touch[2].some(Boolean));
sea.reset();
run(100);
const checkpoint=sea.save();
// Erase only the expected inputs. Keep the same delayed activity and body.
const altered=structuredClone(checkpoint);
for(const l of altered.lobes)l.expected.fill(0);
sea.restore(altered);
run(5);
const erased=[...sea.d.ctrl];
sea.restore(checkpoint);
run(5);
report.memoryDelta=Math.max(...erased.map((v,i)=>Math.abs(v-sea.d.ctrl[i])));
assert(report.memoryDelta>1e-6);
sea.restore(checkpoint);
run(50);
const after=sea.save();
sea.restore(JSON.parse(JSON.stringify(checkpoint)));
run(50);
assert.deepEqual(sea.save(),after);
report.restart=true;
run(350);
report.tenSeconds={travel:norm(),turn:sea.d.qpos[2],energy:sea.energy,meals:sea.meals};
assert(norm()>.01 && sea.energy>0);
sea.energy=0;
run(1);
assert(sea.d.ctrl.every(x=>x===0));
sea.close();
console.log(JSON.stringify(report,null,2));
