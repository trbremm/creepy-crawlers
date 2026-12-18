"use strict";
const assert=require("node:assert/strict");
const H=require("../docs/recursive-hive/core.js");
const tools=require("../docs/recursive-hive/tools.js");
const runner=H.engine(tools.adapters),allow=tools.keys;
const {follow:F,fixed:W,edge:E,mod}=H;
const clone=x=>JSON.parse(JSON.stringify(x));
const pair=(a,mirror=false)=>({version:1,revision:0,unit:"turn/12",root:"p",overrides:[],defs:[
  {name:"p",binding:F(0),children:[E("a","unit",mirror),E("b","unit",mirror)]},
  {name:"unit",binding:a,children:[]}
]}); // Both children share a definition.
function twins(a,b,m=false){return H.edit(pair(a,m),"use","p/b",b);}
const positions=(d,p)=>H.expand(d,p).slice(1).map(r=>r.position);
function read(record){
  const key=record.receipt.key;
  return record.output.slice(1).map(o=>runner.read(key,o.data,allow));
}
const observed=(d,p,k)=>read(runner.run(d,p,k,allow));
const train=(p,c,q,v,s=1)=>H.infer([{parent:p,child:c,sign:s},{parent:q,child:v,sign:s}]);
const result={teams:[],checks:{}};
function tag(name,run){run();result.teams.push(name);}
if(process.argv[2]==="restart"){
  const records=JSON.parse(require("fs").readFileSync(0,"utf8"));
  for(const {record,kind} of records){
    const key=record.receipt.key;
    if(kind!=="ordinary"){
      const d=runner.replay(record,allow).receipt.description;
      const before=JSON.stringify(d.defs);
      if(kind==="inherit"){
        assert.deepEqual(observed(d,7,key),[9,8]);
        const reflected=clone(d);
        reflected.defs[0].children.forEach(e=>e.mirror=true);
        reflected.revision++;
        assert.deepEqual(observed(reflected,7,key),[5,8]);
        assert.deepEqual(observed(d,7,key),[9,8]);
      }else{
        assert.deepEqual(observed(d,5,key),[3,4]);
        const edited=H.edit(d,"use","p/a",F(1));
        assert.deepEqual(observed(edited,5,key),[4,4]);
        assert.equal(JSON.stringify(edited.defs),before);
      }
      assert.equal(JSON.stringify(d.defs),before);
      continue;
    }
    const fresh=runner.replay(record,allow);
    assert.deepEqual(read(fresh),[3,3]);
    const d=fresh.receipt.description;
    assert.deepEqual(observed(d,3,fresh.receipt.key),[4,3]);
    assert.deepEqual(observed(H.edit(d,"use","p/a",F(5)),3,fresh.receipt.key),[8,3]);
  }
  process.stdout.write("ok");
  process.exit(0);
}
tag("Escher + DaVinci",()=>{
  for(const sign of [1,-1]){
    const move=train(10,1,9,0,sign);
    assert.equal(move.status,"resolved");
    assert.equal(H.pos(move.candidates[0],11,sign),2);
  }
  const once=H.example(),twice=clone(once);
  twice.defs[1].children[0].mirror=true;
  const r=H.expand(twice,0);
  assert.equal(r.at(-1).sign,1);
  assert.equal(r.at(-1).position,11);
  const local=H.edit(once,"use","shield/west/eye",F(4));
  assert.deepEqual(positions(once,0),[2,3,10,9]);
  assert.deepEqual(positions(local,0),[2,3,10,6]);
  assert.deepEqual(positions(H.edit(once,"source","mark",F(4)),0),[2,6,10,6]);
});
tag("Turing + BrownianMotion",()=>{
  const base=H.example(),cyclic=clone(base);
  cyclic.defs[2].children=[E("loop","shield")];
  assert.throws(()=>H.compile(cyclic),/Cycle/);
  const wide=clone(base);
  for(const g of wide.defs.slice(0,2))g.children=Array.from({length:16},(_,i)=>E("x"+i,g.children[0].ref));
  assert.throws(()=>H.compile(wide),/budget/);
  const duplicates=clone(base);duplicates.defs[0].children[1].id="east";
  assert.throws(()=>H.compile(duplicates),/Ambiguous/);
  assert.throws(()=>H.engine([{key:"test@1",emit:()=>"x".repeat(4097),read:()=>0}])
    .run(base,0,"test@1",["test@1"]),/budget/);
  let emitted=0,committed=false;
  const stream=H.engine([{key:"test@1",stream:(n,write)=>{
    for(let i=0;i<4097;i++){write("x");emitted++;}
  },read:()=>0}]);
  assert.throws(()=>{stream.run(base,0,"test@1",["test@1"]);committed=true;},/budget/);
  assert.equal(emitted,4096);assert.equal(committed,false);
  assert.equal(H.compile(base).length,5);
});
tag("Mendel + Brain",()=>{
  const d=twins(F(2),W(8)),next=H.edit(d,"source","unit",F(5));
  assert.deepEqual(positions(clone(d),3),[5,8]);
  assert.deepEqual(positions(d,7),[9,8]);
  assert.deepEqual(positions(next,7),[0,8]);
  assert.deepEqual(positions(twins(F(2),W(8),true),7),[5,8]);
  assert.equal(next.revision,d.revision+1);
});
tag("Einstein + Chorus",()=>{
  const nested=H.example(),detach={tick:4,op:"detach",path:"shield/east/eye"},move={tick:4,op:"move",delta:3};
  for(const [events,expected] of [[[detach,move],5],[[move,detach],8]]){
    const history=H.timeline(nested,2,clone(events));
    assert.deepEqual(history,H.timeline(clone(nested),2,events));
    assert.equal(history.at(-1).rows[2].position,expected);
    assert.equal(history.at(-1).rows[0].position,5);
    assert.equal(history.length,3);
  }
  assert.throws(()=>H.timeline(nested,2,[move,{...detach,tick:3}]),/Unordered/);
});
tag("Cajal + Two touches",()=>{
  const d=twins(F(2),W(1)),rev=clone(d);rev.defs[0].children.reverse();
  for(const doc of [d,rev]) for(const [p,a] of [[11,1],[1,3]]){
    const rows=H.expand(doc,p).slice(1);
    assert.deepEqual(Object.fromEntries(rows.map(r=>[r.path,r.position])),{"p/a":a,"p/b":1});
  }
  const m=clone(twins(F(2),W(1),true));
  m.defs[0].children.reverse();
  assert.deepEqual(Object.fromEntries(H.expand(m,11).slice(1).map(r=>[r.path,r.position])),{"p/a":9,"p/b":1});
});
tag("Chomsky + Live parsing",()=>{
  const d=clone(twins(F(2),F(4)));
  d.defs[0].children.unshift(E("c","unit"));
  assert.deepEqual(positions(d,0),[2,2,4]);
  d.defs[0].children.pop();
  assert.throws(()=>H.compile(d),/Unknown override/);
});
tag("Mozart + Gauss",()=>{
  const d=twins(F(3),W(3));
  assert.deepEqual(H.timeline(d,0,[12,1].map((delta,tick)=>({op:"move",delta,tick})))
    .map(x=>x.rows.slice(1).map(y=>y.position)),[[3,3],[3,3],[4,3]]);
  assert.equal(train(0,3,0,3).status,"ask");
  assert.deepEqual(observed(twins(F(1),W(1)),2,"interval@1"),[3,1]);
  assert.deepEqual(observed(twins(F(1),W(1),true),2,"interval@1"),[1,1]);
});
tag("Darwin + Volume tuning",()=>{
  let inferenceCalls=0;
  const inferOnce=(...args)=>{inferenceCalls++;return train(...args).candidates[0];};
  const f=inferOnce(10,11,1,2),w=inferOnce(10,11,1,11);
  assert.ok(Object.isFrozen(f)&&Object.isFrozen(w));
  for(const key of allow)for(const m of [false,true]){
    const d=twins(f,w,m);
    const evaluate=sign=>{const out=runner.run(d,8,key,allow);return {out,score:sign*read(out)[0]};};
    const positive=evaluate(1),negative=evaluate(-1);
    assert.deepEqual(positive.out,negative.out);
    assert.notEqual(positive.score,negative.score);
    assert.deepEqual(observed(d,8,key),[m?7:9,11]);
    assert.deepEqual(observed(d,8,key),observed(clone(d),8,key));
  }
  assert.equal(inferenceCalls,2);
});
tag("Dreamscape + Four-slice memory",()=>{
  const records=allow.map(k=>runner.run(twins(F(1),W(3)),2,k,allow));
  const batch=records.map(record=>({record,kind:"ordinary"}));
  for(const key of allow){
    batch.push({record:runner.run(twins(F(2),W(4),true),2,key,allow),kind:"mirror"});
    batch.push({record:runner.run(twins(F(2),W(8)),3,key,allow),kind:"inherit"});
  }
  const child=require("node:child_process").spawnSync(process.execPath,[__filename,"restart"],
    {input:JSON.stringify(batch),encoding:"utf8"});
  assert.equal(child.stdout,"ok",child.stderr);
  const bad=clone(records[0]);bad.output[0].data="forged";
  assert.throws(()=>runner.replay(bad,allow),/differs/);
});
tag("Bot assembly + Pandora",()=>{
  let calls=0;
  const r=H.engine([{key:"draw@1",emit:()=>{calls++;return "x";},read:()=>0}]);
  const d=H.example(),orig=r.run(d,0,"draw@1",["draw@1"]);
  calls=0;
  const changed=clone(orig);changed.receipt.key="actuate@1";
  assert.throws(()=>r.replay(changed,["draw@1"]),/denied/);
  assert.throws(()=>r.replay(orig,[]),/denied/);
  d.defs.at(-1).action="actuate";
  assert.throws(()=>r.run(d,1,"draw@1",["draw@1"]),/fields/);
  assert.equal(calls,0);
  assert.equal(orig.receipt.description.defs.at(-1).action,undefined);
});
tag("Kraken + Seams",()=>{
  const d=twins(F(2),W(1),true);
  const composite=([ink,erase])=>ink===erase?[]:[ink];
  assert.deepEqual([positions(d,3),positions(d,4),positions(H.edit(d,"use","p/b",W(2)),4)].map(composite),[[],[2],[]]);
  assert.deepEqual(positions(clone(twins(F(2),W(10),true)),3),[1,10]);
});
tag("Fork calibration + Spark",()=>{
  const d=clone(twins(F(2),W(2)));
  d.unit="mm";assert.throws(()=>H.compile(d),/unit/);
  assert.deepEqual(positions(twins(F(2),W(2),true),7),[5,2]);
  assert.equal(H.pos(train(0,2,3,5).candidates[0],7),9);
});
const trial={};
for(const key of allow){
  for(let n=0;n<12;n++){
    const raw=runner.run(H.example(),n,key,allow).output[0].data;
    assert.equal(runner.read(key,raw,allow),n);
    assert.throws(()=>runner.read(key,raw+"!",allow));
  }
  trial[key]=0;
}
const draw=tools.adapters[0];
let resolved=0,constant=0,ambiguous=0;
for(const rule of [F,W])for(const sign of [1,-1])for(let x=0;x<12;x++)for(let p=0;p<12;p++){
  const secret=rule(x);
  const expectedAt=parent=>{
    if(rule===W)return x;
    let n=parent;
    for(let k=0;k<x;k++)n=sign===1?(n===11?0:n+1):(n===0?11:n-1);
    return n;
  };
  const obs=parent=>runner.read("draw@1",draw.emit(expectedAt(parent)),allow);
  const a=obs(p);
  assert.equal(train(p,a,p,a,sign).status,"ask");ambiguous++;
  for(let step=1;step<12;step++){
    const q=mod(p+step),u=mod(q+1+(step===11?1:0));
    const lesson=train(p,a,q,obs(q),sign);
    assert.deepEqual(lesson.candidates,[secret]);resolved++;
    const expected=expectedAt(u);
    constant+=Number(expected===a);
    for(const key of allow){
      const built=twins(lesson.candidates[0],W(a),sign<0);
      assert.deepEqual(observed(built,u,key),[expected,a]);
      trial[key]++;
    }
  }
}
assert.equal(train(0,2,3,7).status,"conflict");
assert.equal(train(0,2,0,2).evidence.length,1);
assert.equal(H.infer([]).candidates.length,24);
const nonnumeric=H.investigate({models:["first","last"],examples:[{input:["reed","shell"],observed:"shell"}],
  probes:[],predict:(m,a)=>m==="first"?a[0]:a.at(-1)});
assert.deepEqual(nonnumeric.candidates,["last"]);
const reverse=[0,6,3].map(parent=>({parent,child:(14-parent)%12,sign:1}));
const wrong=H.infer(reverse.slice(0,2));
assert.deepEqual(wrong.candidates,[F(2)]);
assert.equal(H.pos(wrong.candidates[0],3),5);
assert.equal(reverse[2].child,11);
assert.equal(H.infer(reverse).status,"conflict");
const larger=H.investigate({models:[-1,0,1],examples:reverse.map(r=>({input:r.parent,observed:r.child})),
  probes:[1,2],predict:(slope,turn)=>mod(2+slope*turn)});
assert.deepEqual(larger.candidates,[-1]);
result.checks={resolved,ambiguous,constant,trial,reverse:{predicted:5,observed:11,status:"conflict",expandedSlope:-1}};
console.log(JSON.stringify(result,null,2));
