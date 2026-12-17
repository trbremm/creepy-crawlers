import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_forecast.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const genome=json(process.argv[2]);
const {nodes,plasticity:g}=mendel.read(genome);
assert.deepEqual(nodes,json('docs/kraken/birth.json').nodes);
assert.deepEqual(g,json('docs/kraken/plasticity.json'));
assert.throws(()=>mendel.read({...genome,actions:[]}));
assert.throws(()=>mendel.read({...genome,plasticity:{...g,rate:2}}));
const mj=await load(),xml=json('docs/tentacle/tent.json').xml[8];
const sea=new Sea(mj,xml,nodes,g),old=new Sea(mj,xml,nodes);
const score=()=>({learned:0,hold:0,linear:0,slow:0});
function measure(c,s,e){
  c.lobes.forEach((l,i)=>s.angle[i].forEach((v,j)=>{
    const p=l.learn[8+j];
    e.learned+=(p.forecast-v)**2;
    e.hold+=(p.last-v)**2;
    e.linear+=(p.last+p.delta-v)**2;
    e.slow+=(l.expected[8+j]-v)**2;
  }));
}
function evaluate(tape,freeze=false){
  const c=new Cortex(nodes,g),e=score();
  for(let t=0;t<tape.length;t++){
    if(t>=300){
      measure(c,tape[t],e);
      c.cut.freeze=freeze;
    }
    c.step(tape[t]);
  }
  return e;
}
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const rows=[];
for(const rotation of [0,.117,-.331,.508]){
  const row={rotation};
  for(const body of [old,sea]){
    body.reset();
    const a=Math.cos(rotation),b=Math.sin(rotation);
    body.food.forEach(([x,z],i)=>body.place(i,[x*a-z*b,z*a+x*b]));
    const tape=[],jet=[];
    let checkpoint,restart;
    for(let t=0;t<500;t++){
      if(t===300)checkpoint=JSON.parse(JSON.stringify(body.save()));
      if(t===320)restart=digest(body.save());
      body.step();
      tape.push(body.last);jet.push(body.cmd.jet);
      assert.equal(body.d.ctrl[0],body.power*body.cmd.torque[0][0]);
    }
    const result={travel:Math.hypot(...body.center),energy:body.energy,meals:body.meals,
      jetRange:Math.max(...jet.slice(300))-Math.min(...jet.slice(300)),
      online:evaluate(tape),frozen:evaluate(tape,true)};
    if(body===old){
      row.original=result;
      const mute=new Cortex(nodes,g),base=new Cortex(nodes),zero=new Cortex(nodes,g);
      mute.cut.mute=true;zero.cut.freeze=true;
      for(const s of tape){
        const cmd=base.step(s);
        assert.deepEqual(mute.step(s),cmd);
        assert.deepEqual(zero.step(s),cmd);
      }
    }else{
      row.candidate=result;
      assert.throws(()=>old.restore(checkpoint));
      const outputs=[];
      for(const mute of [false,true]){
        sea.restore(checkpoint);sea.brain.cut.mute=mute;
        for(let t=300;t<320;t++){
          sea.step();
          if(t===300)outputs.push({requested:sea.cmd.torque.flat(),delivered:[...sea.d.ctrl]});
        }
        if(!mute)assert.equal(digest(sea.save()),restart);
      }
      const delta=k=>Math.max(...outputs[0][k].map((x,i)=>Math.abs(x-outputs[1][k][i])));
      row.intervention={requested:delta('requested'),delivered:delta('delivered'),restart};
      assert(row.intervention.requested>0&&row.intervention.delivered>0);
    }
  }
  rows.push(row);
}
sea.close();old.close();
assert.equal(attempts,0);
process.stdout.write(JSON.stringify({version:1,attempts,rows}));
