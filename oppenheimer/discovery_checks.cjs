"use strict";
// This evaluator generates worlds. Only observed integer pairs cross to the worker.
const assert=require("node:assert/strict");
const {spawnSync}=require("node:child_process");
const {createHash}=require("node:crypto");
const H=require("../docs/recursive-hive/core.js");
const tools=require("../docs/recursive-hive/tools.js");
const runtime=H.engine(tools.adapters);
const path=require.resolve("../docs/recursive-hive/discover.js");
const worker=`const fs=require('node:fs');const D=require(process.argv[1]);const input=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(input.map(r=>{if(!Array.isArray(r)||r.length!==2)throw Error("Bad request");return D.infer(...r)})));`;
const all=Array.from({length:12},(_,i)=>i);
const test=[5,7,9,11],probes=all.filter(x=>!test.includes(x));
function batch(requests,restore=false){
  const job=spawnSync(process.execPath,["--permission","--allow-fs-read="+path,"-e",restore?worker.replace("D.infer","D.resume"):worker,path],{
    input:JSON.stringify(requests),encoding:"utf8",maxBuffer:32*1024*1024});
  assert.equal(job.status,0,job.stderr);
  return JSON.parse(job.stdout);
}
const evaluate=pairs=>batch([[pairs,probes]])[0];
function independentWorlds(){
  // Independent test construction: all distinct cubic tables, no learner access.
  const worlds=new Map();
  for(let a=0;a<12;a++)for(let b=0;b<12;b++)for(let c=0;c<12;c++)for(let d=0;d<12;d++){
    const ys=all.map(x=>(((a*x+b)*x+c)*x+d)%12);
    worlds.set(ys.join(","),ys);
  }
  return [...worlds.values()];
}
const worlds=independentWorlds();
const anchor=[[0,2],[6,8]],initial=anchor.concat([[3,11]]);
const history=[],questions=[];
function verify(pairs,r){
  const possible=worlds.filter(ys=>pairs.every(([x,y])=>ys[x]===y));
  assert.equal(r.count,possible.length);
  for(const x of all){
    const choices=[...new Set(possible.map(ys=>ys[x]))].sort((a,b)=>a-b);
    assert.deepEqual(r.options[x],choices);
  }
  const scores=probes.map(x=>{
    const bins=Array(12).fill(0);
    for(const ys of possible)bins[ys[x]]++;
    return Math.max(...bins);
  });
  assert.equal(r.worst,Math.min(...scores));
  if(r.ask!==null){
    assert.ok(r.worst<r.count);
    assert.equal(r.ask,probes[scores.indexOf(r.worst)]);
    assert.ok(!test.includes(r.ask));
  }
}
function freezeTrial(){
  const pairs=initial.slice();
  let r;
  const target=[2,1,0,11,10,9,8,7,6,5,4,3];
  for(let round=0;round<=probes.length;round++){
    r=evaluate(pairs);
    verify(pairs,r);
    history.push({pairs:pairs.slice(),count:r.count,query:r.ask,worst:r.worst});
    if(r.status!=="ask")break;
    questions.push(r.ask);
    pairs.push([r.ask,target[r.ask]]);
  }
  assert.equal(r.status,"resolved");
  const frozen=Object.freeze(r.program);
  const rec=H.edit(H.example(),"use","shield/east/eye",{mode:"expression",value:frozen});
  const outputs=[];
  for(const x of all.filter(x=>!pairs.some(p=>p[0]===x))){
    const row={parent:x,actual:target[x]};
    for(const key of tools.keys){
      const record=runtime.run(rec,H.mod(x-2),key,[key]);
      const replay=runtime.replay(JSON.parse(JSON.stringify(record)),[key]);
      const child=replay.output.find(o=>o.path==="shield/east/eye");
      row[key]=runtime.read(key,child.data,[key]);
      assert.equal(row[key],target[x]);
      assert.equal(runtime.read(key,replay.output[4].data,[key]),H.mod(x-5));
    }
    outputs.push(row);
  }
  assert.ok(test.every(x=>outputs.some(r=>r.parent===x)));
  assert.equal(H.infer(initial.map(([parent,child])=>({parent,child,sign:1}))).status,"conflict");
  assert.equal(evaluate(pairs.slice(0,-1)).status,"ask");
  return {history,questions,frozen,outputs};
}
assert.throws(()=>batch([[initial,probes,"extra"]]),/Bad request/);
const main=freezeTrial();
const before=evaluate(main.history[1].pairs),after=evaluate(main.history[2].pairs);
const [restarted,continued,swapped]=batch([[before.state,[]],[before.state,main.history[2].pairs.slice(-1)],
  [[before.state[0],before.state.slice(1).find(id=>id!==after.state[1])],[]]],true);
assert.deepEqual(restarted,before);
assert.deepEqual(continued,after);
assert.notDeepEqual(swapped.options,after.options);
assert.throws(()=>batch([[[1,2047],[]]],true),/Invalid bank/);
main.addresses={before:before.state,after:after.state,swapped:swapped.state};
const even=all.filter(x=>x%2===0).map(x=>[x,0]);
const cases=[
  [anchor,probes],[initial,probes],[initial.slice().reverse(),probes.slice().reverse()],
  [anchor.concat([[1,1]]),probes],[even,probes],[even,even.map(r=>r[0])],
  [[[0,0],[2,1]],probes],[[[0,2],[0,3]],probes],[initial.concat(initial),probes],
  [anchor,[0,6]],[initial,[1]],[initial.concat([[1,1]]),[1]]
];
const first=batch(cases),again=batch(cases);
assert.deepEqual(first,again);
assert.deepEqual(first[1],first[2]);
assert.deepEqual(first[1],first[8]);
assert.equal(first[0].status,"ask");
assert.ok(first[0].options[3].includes(5)&&first[0].options[3].includes(11));
assert.ok(first[1].options[5].includes(9)&&first[1].options[5].includes(5));
assert.ok(first[3].options[11].includes(3)&&first[3].options[11].includes(7));
assert.equal(first[4].ask%2,1);
for(const i of [5,9,11])assert.equal(first[i].status,"ambiguous");
for(const i of [6,7])assert.equal(first[i].status,"conflict");
assert.equal(first[10].ask,1);
assert.equal(first[11].program,null);
assert.throws(()=>H.compile({...H.example(),overrides:[{path:"shield",binding:{mode:"expression",value:[2]}}]}));
assert.throws(()=>H.pos({mode:"expression",value:["x","eval"]},2));
const hash=createHash("sha256").update(JSON.stringify(first)).digest("hex");
// Strip all source identities. Equivalent histories are sent only once.
const tracks=worlds.map(ys=>({ys,pairs:[0,6,3].map(x=>[x,ys[x]])}));
let pending=tracks,misses=0,correct=0;
const histogram={};
for(let round=0;pending.length&&round<=probes.length;round++){
  const unique=new Map();
  for(const t of pending)unique.set(JSON.stringify(t.pairs),t.pairs);
  const inputs=[...unique.values()];
  const answers=batch(inputs.map(p=>[p,probes]));
  inputs.forEach((p,i)=>verify(p,answers[i]));
  const byInput=new Map(inputs.map((p,i)=>[JSON.stringify(p),answers[i]]));
  const next=[];
  for(const t of pending){
    const r=byInput.get(JSON.stringify(t.pairs));
    if(r.status==="ask"){
      assert.ok(probes.includes(r.ask)&&!t.pairs.some(([x])=>x===r.ask));
      t.pairs.push([r.ask,t.ys[r.ask]]);
      next.push(t);
    }else if(r.status==="resolved"){
      t.id=r.state[1];
      histogram[round]=(histogram[round]||0)+1;
      const rule={mode:"expression",value:r.program};
      for(const x of test){
        assert.equal(H.pos(rule,x),t.ys[x]);
        correct++;
      }
    }else misses++;
  }
  pending=next;
}
assert.equal(pending.length,0);
assert.equal(correct,worlds.length*test.length);
assert.equal(new Set(tracks.map(t=>t.id)).size,worlds.length);
function compose(){
  const code=row=>row.reduce((a,b)=>a*12+b,0);
  const known=new Set(worlds.map(code)),results=new Set();
  let sameOrder=0,selfIdentity=0;
  for(const a of worlds){
    if(all.every(x=>a[a[x]]===x))selfIdentity++;
    for(const b of worlds){
      let key=0,same=true;
      for(const x of all){
        key=12*key+b[a[x]];
        if(b[a[x]]!==a[b[x]])same=false;
      }
      assert.ok(known.has(key));
      results.add(key);
      if(same)sameOrder++;
    }
  }
  return {ordered:worlds.length**2,distinct:results.size,sameOrder,selfIdentity};
}
if(process.argv.includes("--bank")){
  console.log(JSON.stringify(tracks.sort((a,b)=>a.id-b.id).map(t=>t.ys)));
  process.exitCode=0;
}else console.log(JSON.stringify({main,composition:compose(),worlds:worlds.length,correct,misses,histogram,test,transcript:hash},null,2));
