import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
import reader from '../mendel/probe.cjs';
import {growStep,effect,recruit,issue,receive,taps} from '../volumes/probe.mjs';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const {genome,body,steps,wire,challenge,block,delays}=JSON.parse(readFileSync(0));
assert.throws(()=>reader.read({...genome,weights:[]}));
const {nodes,plasticity,organ}=delays?reader.temporal(genome):reader.read(genome);
if(delays)assert.throws(()=>reader.temporal({...genome,delays}));
const mj=await load(),xml=JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8];
const moving=body==='swim';
assert.ok(moving||body==='ink');
const sea=moving?new Sea(mj,xml,nodes,plasticity):null;
const m=moving?sea.m:mj.MjModel.from_xml_string(xml);
const d=moving?sea.d:new mj.MjData(m);
if(moving){
  sea.drive='arms';
  const a=(delays?genome.parent.seed:genome.seed)*.173;
  sea.food.forEach(([x,z],i)=>sea.place(i,[Math.cos(a)*x-Math.sin(a)*z,Math.sin(a)*x+Math.cos(a)*z]));
}else mj.mj_resetData(m,d);
mj.mj_forward(m,d);
const slots=Array.from({length:8},(_,i)=>moving?3+8*i:i);
const v=()=>slots.map(i=>d.qvel[i]);
const blank=()=>Array(8).fill(0);
assert.deepEqual(wire.map(Math.abs).sort(),[1,2,3,4,5,6,7,8]);
const actions=[];
let disabled=[],late=block?structuredClone(organ):null,cut=block?structuredClone(organ):null;
function intent(kind,goal){
  const tissue=kind==='late'?late:kind==='cut'?cut:o;
  return recruit(tissue,goal.need,goal.open);
}
let o=organ,exam=null,requested,delivered,clips=0,line=[];
function transport(u){
  const out=blank();
  wire.forEach((code,i)=>out[Math.abs(code)-1]=Math.sign(code)*u[i]);
  return out;
}
function motor(base=blank()){
  if(exam?.timed){
    requested=recruit(o,exam.need,exam.open,exam.shared===null?taps(o):blank().fill(exam.shared));
  }else if(exam?.kind)requested=intent(exam.kind,exam);
  else if(exam)requested=exam;
  else if(delays){
    requested=issue(o,v());
    line.unshift(requested);
    if(line.length>3)line.pop();
    receive(o,delays.map((delta,j)=>line[delta]?.[j]??0));
  }
  else {
    const x=v();
    requested=growStep(o,x,base);
    if(block){
      assert.deepEqual(growStep(late,x,base,'late'),requested);
      assert.deepEqual(growStep(cut,x,base,'cut'),requested);
    }
  }
  return transport(requested);
}
function attach(){
  if(!moving)return;
  const brain=sea.brain,step=brain.step.bind(brain);
  brain.step=s=>{
    const cmd=step(s),probe=motor(cmd.torque.map(r=>r[0]));
    cmd.torque.forEach((row,i)=>row[0]+=probe[i]);
    for(const i of disabled)cmd.torque[i][0]=0;
    return cmd;
  };
}
attach();
function advance(){
  if(moving){
    sea.step();
    assert.equal(sea.cmd.jet,0);
    delivered=Array.from({length:8},(_,i)=>d.ctrl[16*i]);
    assert.equal(sea.power,1);
  }else{
    d.ctrl.set(motor());
    delivered=Array.from(d.ctrl.slice(0,8));
    for(let i=0;i<10;i++)mj.mj_step(m,d);
    mj.mj_forward(m,d);
  }
  for(const i of disabled)assert.equal(Math.abs(delivered[i]),0);
  if(delivered.some(x=>Math.abs(x)>1))clips++;
}
function save(){
  return {o:structuredClone(o),...(delays?{line:structuredClone(line)}:{}),late:structuredClone(late),cut:structuredClone(cut),world:moving?sea.save():{
    q:[...d.qpos],v:[...d.qvel],ctrl:[...d.ctrl],warm:[...d.qacc_warmstart],time:d.time}};
}
function restore({world,o:copy,late:L,cut:C,line:past}){
  if(delays)line=structuredClone(past);
  late=structuredClone(L);cut=structuredClone(C);
  o=structuredClone(copy);
  if(moving){sea.restore(world);attach();}
  else {
    mj.mj_resetData(m,d);d.qpos.set(world.q);d.qvel.set(world.v);
    d.ctrl.set(world.ctrl);d.time=world.time;mj.mj_forward(m,d);d.qacc_warmstart.set(world.warm);
  }
}
const digest=()=>createHash('sha256').update(JSON.stringify(save())).digest('hex');
const rows=[],state=[],examples=[],record=[];
const horizons=[1,2,4];
function fork(snapshot,pulse){
  restore(snapshot);
  const x=[];
  for(let k=0;k<4;k++){
    exam=k===0?pulse:blank();
    advance();
    if(horizons.includes(k+1))x.push(v());
  }
  return x;
}
function goals(snapshot,sham,age){
  for(let a=0;a<8;a++)for(let b=a+1;b<8;b++)for(const direction of [-1,1]){
    const need=blank();need[a]=direction;need[b]=-direction;
    const open=wire.map(x=>!need[Math.abs(x)-1]);
    const avail=open.map((v,i)=>v?i:-1).filter(i=>i>=0);
    const command=recruit(o,need,open);
    assert.ok(Math.abs(Math.hypot(...command)-o.budget)<1e-10);
    assert.deepEqual(recruit(o,blank(),open),blank());
    const rotate=blank();
    avail.forEach((j,k)=>rotate[j]=command[avail[(k+1)%avail.length]]);
    const readings=[];
    let omitted=sham;
    const commands=[command,rotate,command.map(x=>-x)];
    if(block){
      disabled=[a,b];
      restore(snapshot);exam=blank();advance();omitted=v();
      commands.push(recruit(late,need,open),recruit(cut,need,open));
      assert.ok(Math.abs(Math.hypot(...commands[3])-o.budget)<1e-10);
      assert.ok(commands[4].every(x=>x===0));
    }
    for(const [index,u] of commands.entries()){
      const physical=transport(u);
      assert.ok(physical[a]===0&&physical[b]===0);
      restore(snapshot);
      const kind=['now',null,null,'late','cut'][index];
      exam=kind?{kind,need,open}:u;
      advance();
      assert.deepEqual(requested,u);
      assert.deepEqual(o,snapshot.o);
      const s=v();
      readings.push(direction*(s[a]-s[b]));
    }
    disabled=[];
    const omit=direction*(omitted[a]-omitted[b]);
    if(block)assert.equal(readings[4],omit);
    actions.push({a,b,direction,age,command,late:commands[3],omit,readings});
  }
}
function assess(){
  const snapshot=save(),age=o.age;
  const sham=fork(snapshot,blank());
  assert.deepEqual(sham,fork(snapshot,blank()));
  const banks={};
  for(const key of ['weight','correlation','direct','combined']){
    banks[key]=horizons.map(h=>blank().map((_,j)=>effect(o,blank().map((_,i)=>Number(i===j)),h,key)));
  }
  state.push({age,banks,late:late?.cells.map(c=>c.contacts.slice(0,8).map(w=>w.weight))});
  for(let source=0;source<8;source++)for(const u of [-.13,.13]){
    const pulse=blank();pulse[source]=u;
    const guess=horizons.map(h=>effect(o,pulse,h));
    const actual=fork(snapshot,pulse);
    assert.deepEqual(o,snapshot.o);
    rows.push({age,source,u,guess,y:actual.map((r,k)=>r.map((v,j)=>v-sham[k][j]))});
  }
  if(challenge)goals(snapshot,sham[0],age);
  restore(snapshot);exam=null;
}
function timedExam(){
  const snapshot=save(),age=o.age;
  state.push({age,taps:taps(o),cells:o.cells.map(c=>c.contacts.slice(0,24).map(w=>[w.direct,w.weight]))});
  for(let a=0;a<8;a++)for(let b=a+1;b<8;b++){
    disabled=[a,b];
    restore(snapshot);exam=blank();advance();
    const ref=v();
    for(const direction of [-1,1]){
      const need=blank();need[a]=direction;need[b]=-direction;
      const open=wire.map(x=>!need[Math.abs(x)-1]);
      const readings=[],commands=[];
      for(const shared of [null,0,1,2]){
        restore(snapshot);
        exam={timed:true,shared,open,need};
        advance();
        assert.ok(Math.abs(Math.hypot(...requested)-o.budget)<1e-10);
        assert.ok(requested.every((x,j)=>open[j]||x===0));
        commands.push(requested);
        const s=v();
        readings.push(direction*(s[a]-s[b]));
      }
      actions.push({a,b,direction,age,commands,readings,omit:direction*(ref[a]-ref[b])});
    }
  }
  disabled=[];restore(snapshot);exam=null;
}
let snapshot,expected;
for(let i=1;i<=steps;i++){
  advance();
  if(i<=1200)record.push(requested.map(u=>u>0?1:-1));
  if(i===1||i%200===0)examples.push({i,requested,delivered});
  if(i===100)snapshot=save();
  if(i===115){
    expected=digest();restore(snapshot);
    for(let k=0;k<15;k++)advance();
    assert.equal(digest(),expected);
  }
  if(delays){
    if(i===steps)timedExam();
  }else if([200,steps-67,steps-31,steps].includes(i))assess();
}
assert.equal(clips,0);assert.equal(attempts,0);
console.log(JSON.stringify({record,actions,wire,delays,body,steps,seed:delays?genome.parent.seed:genome.seed,rows,state,examples,clips,expected}));
if(moving)sea.close();else{d.delete();m.delete();}
