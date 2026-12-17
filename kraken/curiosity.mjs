import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_curiosity.cjs';
import {Sea} from '../docs/kraken/free.js';
import {effective} from '../docs/kraken/reward.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const genome=json(process.argv[2]),angle=Number(process.argv[3]);
const {nodes,plasticity:g}=mendel.read(genome);
const {curiosity:c,...parent}=g;
assert.deepEqual(nodes,json('docs/kraken/birth.json').nodes);
assert.deepEqual(c,json('docs/kraken/curiosity.json'));
assert.deepEqual(parent,{...json('docs/kraken/plasticity.json'),glands:json('docs/kraken/glands.json'),
  reward:json('docs/kraken/reward.json'),satisfaction:json('docs/kraken/satisfaction.json')});
for(const patch of [{turn:1},{fast:0},{gain:11}]){
  assert.throws(()=>mendel.read({...genome,curiosity:{...c,...patch}}));
}
const survey=process.argv[4]==='survey';
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
sea.drive='arms';
const sum=a=>a.reduce((x,y)=>x+y,0);
const samples=[];
function run(mode,constant){
  sea.plasticity=mode==='parent'?parent:g;
  sea.reset();
  sea.brain.cut.noInterest=mode==='bypass';
  sea.brain.cut.interest=constant;
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const origin=sea.massCenter,doses=[],trace=[],poses=[],windows=[];
  let work=0,mid,saved;
  const levels=Array(8).fill(0);
  for(let t=0;t<800;t++){
    const brain=sea.brain;
    brain.lobes.forEach((l,i)=>levels[i]+=(l.interest?.level??0)/800);
    doses.push(brain.cut.dose??effective(brain.reward,sea.plasticity.satisfaction,brain.cut.bypass));
    sea.step();
    assert.equal(sea.cmd.jet,0);
    work+=sea.effort;
    if(mode==='live'||mode==='parent'){
      const v=brain.lobes[4].history[0];
      windows.push(survey?[v[9],...brain.lobes.map(l=>l.history[0][11])]:[v[9],v[11]]);
    }
    if(t%10===9)poses.push([...sea.d.qpos.slice(3,67)]);
    if(t===399)mid=sea.massCenter;
    if(t===759&&mode==='live')saved=sea.save();
    if(t%50===49){
      const weights=brain.lobes.flatMap(l=>l.contacts.flat().map(c=>Math.abs(c.change)));
      trace.push({interest:brain.lobes.map(l=>l.interest?.level??0),pos:sea.massCenter,raw:brain.reward.level,slow:brain.reward.satisfaction??0,
        dose:doses[t],bound:weights.filter(x=>x>=g.reward.limit).length});
    }
  }
  if(windows.length)samples.push(windows);
  const dist=p=>Math.hypot(...sea.massCenter.map((v,k)=>v-p[k]));
  // Each late posture against the closest early posture, RMS radians per hinge.
  const early=poses.slice(0,40);
  const novelty=sum(poses.slice(40).map(x=>Math.min(...early.map(y=>
    Math.sqrt(sum(y.map((z,k)=>(z-x[k])**2))/64)))))/40;
  const result={levels,trace,net:dist(origin),late:dist(mid),novelty,work,dose:sum(doses),bound:trace.at(-1).bound};
  if(saved){
    const end=sea.save();
    sea.restore(saved);
    for(let i=0;i<40;i++)sea.step();
    assert.deepEqual(sea.save(),end);
  }
  return {result,doses};
}
const base=run('parent'),live=run('live');
if(survey){
  sea.close();
  assert.equal(attempts,0);
  console.log(JSON.stringify(samples));
}else{
  const matched=run('matched',live.result.levels);
  assert(live.result.levels.some(x=>x>0));
  if(angle===0){
    const bypass=run('bypass');
    assert.deepEqual(bypass.doses,base.doses);
    assert.deepEqual(bypass.result.trace.map(x=>x.pos),base.result.trace.map(x=>x.pos));
  }
  sea.close();
  assert.equal(attempts,0);
  console.log(JSON.stringify({angle,base:base.result,live:live.result,matched:matched.result,samples}));
}
