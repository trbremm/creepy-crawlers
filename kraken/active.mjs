import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_active.cjs';
import {Sea,angles} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const folder=process.argv[2],job=process.argv[3];
const seed=Number(process.argv[4]);
let rng=seed;
const random=()=>((rng=(Math.imul(1664525,rng)+1013904223)>>>0)/4294967296);
const {nodes}=mendel.read(mendel.breed(random));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
sea.drive='arms';
function start(g,cut={}){
  const {mantle,...parent}=mendel.read(g).plasticity;
  sea.plasticity=cut.parent?parent:{...parent,mantle};
  sea.reset();
  sea.foodCount=1;
  for(let i=1;i<8;i++)sea.place(i,[20+i,20]);
  Object.assign(sea.brain.cut,cut);
}
function present([i,delta,r]){
  const a=angles[i]+delta;
  sea.place(0,[r*Math.cos(a),r*Math.sin(a)]);
}
function sequence(g,cut,scenes,duration,film=false){
  const frames=[],live=[];
  start(g,cut);
  let saved,after;
  for(const [index,scene] of scenes.entries()){
    const [i,offset,r]=scene;
    const a=angles[i]+offset+sea.d.qpos[2],[x,z]=sea.center;
    sea.place(0,[x+r*Math.cos(a),z+r*Math.sin(a)]);
    sea.mj.mj_forward(sea.m,sea.d);
    const touches=[];
    let best=0,streak=0;
    for(let t=0;t<duration;t++){
      sea.step();
      const arm=sea.last.touch.findIndex(row=>row.some(Boolean));
      touches.push(arm);
      if(arm>=0)best=Math.max(best,++streak);else streak=0;
      assert.equal(sea.cmd.jet,0);
      if(film){
        if(index===1&&t===40)saved=sea.save();
        if(index===1&&t===70)after=sea.save();
        if(t%2===1)frames.push({arms:sea.arms,center:sea.center,angle:sea.d.qpos[2],food:sea.food[0],arm,contacts:sea.last.touch.map(row=>row.some(Boolean))});
      }
    }
    const first=touches.findIndex(k=>k>=0);
    live.push({first,arm:touches[first]??-1,best,meals:sea.meals});
  }
  if(film){
    sea.restore(saved);
    Object.assign(sea.brain.cut,cut);
    for(let i=0;i<30;i++)sea.step();
    assert.deepEqual(sea.save(),after);
    writeFileSync(folder+(cut.blind?'/blind-frames.json':'/frames.json'),JSON.stringify(frames)+'\n');
  }
  return live;
}
function trial(g,scene,cut={},ticks=55){
  start(g,cut);
  present(scene);
  sea.mj.mj_forward(sea.m,sea.d);
  let first=-1,hits=0,longest=0,streak=0,closest=Infinity,arm=-1;
  for(let t=0;t<ticks;t++){
    sea.step();
    assert.equal(sea.cmd.jet,0);
    const touch=sea.last.touch.findIndex(row=>row.some(Boolean));
    if(t===0)assert.equal(touch,-1);
    if(touch>=0){
      if(first===-1){first=t;arm=touch;}
      hits++;
      longest=Math.max(longest,++streak);
    }else streak=0;
    const [x,z]=sea.food[0];
    closest=Math.min(closest,...sea.arms.flat().map(([u,v])=>Math.hypot(u-x,v-z)));
  }
  return {first,hits,longest,arm,closest,meals:sea.meals};
}
const train=[[2,-.18,1.42],[5,.18,1.42]];
function evaluate(g,scenes){
  const tests=scenes.map(x=>trial(g,x));
  const score=tests.reduce((v,r)=>v+r.hits+r.longest-40*r.closest,0);
  return {score,tests,genes:g.mantle};
}
if(job==='evolve'){
  let best=null,high=-Infinity;
  const history=[];
  for(let i=0;i<24;i++){
    const g=mendel.breed(random,i<10||i%5===0?null:best);
    const result=evaluate(g,train);
    history.push(result);
    if(result.score>high){best=g;high=result.score;}
  }
  writeFileSync(folder+'/line-'+seed+'.json',JSON.stringify({seed,train,best,high,history},null,2)+'\n');
  console.log(seed,high,best.mantle);
}
const held=[[1,.14,1.34],[2,.20,1.49],[3,-.16,1.51],[4,.16,1.51],[5,-.20,1.49],[6,-.14,1.34],
  [1,-.15,1.56],[2,-.21,1.37],[3,.19,1.44],[4,-.19,1.44],[5,.21,1.37],[6,.15,1.56]];
function champion(){
  const bank=[11,29,47].map(n=>json(folder+'/repeat-'+n+'.json'));
  const choices=bank.flatMap(l=>l.history.map((r,j)=>({...r,seed:l.seed,j})));
  const selected=choices.filter(r=>r.rows.every((t,k)=>t.arm===bank[0].practice[k][0]))
    .sort((a,b)=>b.score-a.score)[0];
  const g={...bank[0].best,mantle:selected.genes};
  mendel.read(g);
  return g;
}
if(job==='test'){
  const g=champion();
  if(seed===0)writeFileSync(folder+'/genome.json',JSON.stringify(g,null,2)+'\n');
  assert.throws(()=>mendel.read({...g,target:3}));
  const modes=['normal','parent','blind','mirror','dry','sever','quiet'];
  const mode=modes[seed],cut={[mode]:true};
  const rows=held.map(scene=>trial(g,scene,cut,120));
  const live=sequence(g,cut,[held[0],held[5],held[2],held[3]],150,mode==='normal'||mode==='blind');
  const fresh=sequence(g,cut,[[2,.16,1.53],[5,-.17,1.46],[1,.19,1.4],[6,-.2,1.43]],110);
  const score=rows.filter(r=>r.longest>=25).length;
  writeFileSync(folder+'/'+mode+'.json',JSON.stringify({mode,held,rows,score,live,fresh},null,2)+'\n');
  console.log(mode,score,live.map(r=>r.best));
}
if(job==='fork'){
  const g=champion();
  assert.deepEqual(g.mantle,json(folder+'/genome.json').mantle);
  start(g);
  present(held[0]);
  for(let t=0;t<150;t++)sea.step();
  const saved=sea.save(),rows=[];
  for(const [arm,delta,r] of [[6,-.14,1.34],[5,-.17,1.46],[4,.20,1.54],[3,.22,1.57],[2,.19,1.54],[1,-.16,1.38]]){
    for(const mode of ['normal','blind','sever','freeze']){
      sea.restore(saved);
      sea.brain.cut[mode]=true;
      const [x,z]=sea.center,a=angles[arm]+delta+sea.d.qpos[2];
      sea.place(0,[x+r*Math.cos(a),z+r*Math.sin(a)]);
      sea.mj.mj_forward(sea.m,sea.d);
      let best=0,streak=0,first=-1,who=-1,trace;
      for(let t=0;t<150;t++){
        sea.step();
        const i=sea.last.touch.findIndex(row=>row.some(Boolean));
        if(i!==-1){
          if(first===-1){first=t;who=i;}
          best=Math.max(best,++streak);
        }else streak=0;
        if(t===6){
          const l=sea.brain.lobes[arm];
          trace={eye:sea.last.eye[arm],field:l.mantle[0],requested:sea.cmd.torque[arm][0],
            delivered:sea.d.ctrl[16*arm],offset:l.learn[8].weights.slice()};
        }
      }
      const changed=sea.brain.lobes.some((l,i)=>l.learn.some((p,j)=>p.weights.some((v,k)=>
        v!==saved.lobes[i].learn[j].weights[k])));
      assert.equal(changed,mode!=='freeze');
      rows.push({arm,delta,r,mode,first,who,best,trace,changed});
    }
  }
  writeFileSync(folder+'/fork.json',JSON.stringify(rows,null,2)+'\n');
}
if(job==='repeat'){
  const history=[];
  const practice=[[2,-.18,1.42],[5,.18,1.42],[3,.15,1.35]];
  let best=json(folder+'/line-'+seed+'.json').best, high=-Infinity;
  for(let i=0;i<12;i++){
    const g=i===0?best:mendel.breed(random,i%4===0?null:best);
    const rows=sequence(g,{},practice,86);
    const score=rows.reduce((s,r)=>s+(r.first>2?Math.min(r.best,45):0),0);
    history.push({rows,score,genes:g.mantle});
    if(score>high){best=g;high=score;}
  }
  writeFileSync(folder+'/repeat-'+seed+'.json',JSON.stringify({seed,practice,history,high,best},null,2)+'\n');
}
sea.close();
assert.equal(attempts,0);
