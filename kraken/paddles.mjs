import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,crossflow} from '../docs/kraken/free.js';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],json('docs/kraken/birth.json').nodes);
const damping=Number(process.argv[2]||.25),gear=Number(process.argv[3]||1);
const linear=sea.extraResistance=Number(process.argv[4]||0);

for(let i=0;i<8;i++)for(let j=0;j<8;j++)sea.m.actuator_gear[6*(16*i+j)]*=gear;
for(let id=65;id<73;id++){
  sea.m.geom_contype[id]=0;
  sea.m.geom_conaffinity[id]=0;
}
Object.defineProperty(sea,'food',{get:()=>[]});
const film=[];
function run(drive,source=null,mode='live'){
  sea.drive=drive;
  for(let j=3;j<67;j++)sea.m.dof_damping[j]=sea.originalDamping[j-3]*damping;
  sea.reset();
  const start=sea.massCenter, tape=[], trace=[];
  const measure=()=>Math.hypot(...sea.massCenter.map((v,i)=>v-start[i]));
  let work=0,loss=0;
  for(let t=0;t<800;t++){
    if(source)sea.brain.step=()=>source[t];
    sea.step(mode==='quiet');
    if(process.env.PADDLE_FILM&&(mode==='film'||(!source&&mode==='live'&&drive==='arms'))&&t%2===1){
      film.push({arms:sea.arms,center:sea.center,angle:sea.d.qpos[2],mass:sea.massCenter,net:measure()});
    }
    assert.equal(sea.d.ncon,0);
    if(drive!=='jet'){
      assert.equal(sea.cmd?.jet??0,0);
      assert(sea.d.xfrc_applied.slice(6,12).every(v=>v===0));
    }
    work+=sea.effort;
    loss+=sea.waterLoss;
    tape.push(sea.cmd);
    if(t%50===49)trace.push(measure());
  }
  const net=measure(), delta=sea.massCenter.map((v,i)=>v-start[i]);
  assert(Number.isFinite(net));
  const power=sea.power;
  for(let i=0;i<300;i++)sea.step(true);
  return {tape,summary:{power,trace,net,delta,relaxed:measure(),work,loss}};
}
const arms=run('arms');
const result={linear,damping,gear,arms:arms.summary,off:run('off').summary,quiet:run('arms',null,'quiet').summary,
  replay:run('off',arms.tape).summary};
if(!process.argv[2]){
  // Bench-only external torque fixture. No access from the live animal.
  function wave(phase){
    return Array.from({length:800},(_,t)=>({
      torque:sea.ids.map((row,i)=>row.map((_,k)=>Math.sign(i-3.5)*.2*Math.sin(t*.075+phase*k))),
      suck:sea.ids.map(row=>row.map(()=>0)),jet:0,steer:0
    }));
  }
  result.wave=run('arms',wave(.7)).summary;
  result.reverse=run('arms',wave(-.7),'film').summary;
  result.inPhase=run('arms',wave(0)).summary;
  result.bareWave=run('off',wave(.7)).summary;
}
console.log(JSON.stringify(result,null,2));
if(process.env.PADDLE_FILM)writeFileSync(process.env.PADDLE_FILM,JSON.stringify(film));
sea.close();
