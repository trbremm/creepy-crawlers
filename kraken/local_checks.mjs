import assert from 'node:assert/strict';
import {genome,read} from '../mendel/kraken_local.mjs';
import '../docs/style/inward-arbor.js';
import {Cortex} from '../docs/kraken/free.js';
import {apply,site} from '../docs/kraken/local-returns.js';

const {nodes,plasticity:g}=read(genome);
for(const key of Object.keys(g.local.ports)){
  const copy=structuredClone(genome);
  delete copy.local.ports[key];
  assert.throws(()=>read(copy));
}
assert.throws(()=>read({...genome,local:{...g.local,rate:0}}));
const brain=new Cortex(nodes,g);
const zero=()=>Array(8).fill(0);
const input={touch:zero().map(zero),angle:zero().map(zero),speed:zero().map(zero),
  eye:zero(),turn:0,hunger:.5,effort:0,depletion:.1,curiosity:.5,pressure:zero(),shadow:zero()};
for(let t=0;t<150;t++)brain.step(input);
brain.local.check(brain);
const [,i,j]=brain.arbor.state.births[0];
delete brain.local.state.arms[i].branches[j];
assert.throws(()=>brain.local.check(brain));
const motor=new Cortex(nodes,g);
motor.local.state.arms[1].torque[0]=motor.local.state.arms[0].torque[0];
assert.throws(()=>motor.local.check(motor));
// Identical alternating cues. Only one terminal reverses consequence.
function trial(cut,swap){
  const pair=[site(),site()];
  const report=[];
  for(let t=0;t<160;t++){
    const x=t%2?.2:-.2;
    if(swap&&t===80)[pair[0].trace,pair[1].trace]=[pair[1].trace,pair[0].trace];
    const y=pair.map((p,i)=>{
      const u=i?-x:x;
      return apply(p,u,i===0&&t>=80?u:-u,g.local,cut&&i===0&&t>=80);
    });
    if([79,80,159].includes(t))report.push({weights:pair.map(p=>p.weight),y});
  }
  return report;
}
const a=trial(false,false),b=trial(true,false),c=trial(false,true);
assert.ok(a[2].weights[0]<0&&a[2].weights[1]>0&&b[2].weights[0]>0);
assert.equal(a[2].weights[1],b[2].weights[1]);
assert.ok(c[1].weights[0]>a[1].weights[0]&&c[1].weights[1]<a[1].weights[1]);
// Exercise otherwise silent sucker ports with local contact in a fixed probe.
// Neither this synthetic test nor its motor requests enters the water trials.
const test=new Cortex(nodes,g), siteState=test.local.state;
function excite(touch){
  const cmd={torque:zero().map(zero),suck:zero().map(()=>zero().fill(.25)),jet:0,steer:0};
  return test.local.motor(cmd,{...input,touch},false);
}
excite(input.touch);
const touch=zero().map(zero);
touch[3][5]=1;
const response=excite(touch);
assert.ok(response.suck[3][5]>.25);
assert.equal(siteState.arms.flatMap(a=>a.suck).filter(p=>p.writes>0).length,1);
assert.equal(response.suck[2][5],.25);
const freeze=trial(true,false);
assert.deepEqual(freeze,b);
console.log(JSON.stringify({live:a,frozen:b,swap:c,contact:response.suck[3][5]}));
