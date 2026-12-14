"use strict";
// Node colony_drift/intervene.cjs. Independent of a provider's initial bits.
const assert=require("node:assert/strict");
const {pair,genomes,rows,scientist,C}=require("./witnesses.cjs");
const letters = [0,1].flatMap(i=>[...rows.map((_,j)=>[i,j]),[i,-1]]);
const cases = {shared:[[0,0],[1,1]], independent:C.rows(2)};
const xor = (a,b)=>C.read(genomes.compare,[a,b]);

// Search a supplied hypothesis language. Each word predicts a set of
// transcripts because the initial state is unknown. No real store is queried.
function forecast(word,shared,initial,channel) {
  const bits=initial.slice();
  let result="";
  for(const [side,index] of word){
    if(index===-1){
      for(const j of [0,1]) if(shared || j===side)
        bits[j]=C.read(genomes.toggle,[bits[j]]);
    } else {
      const t=C.world(1).sense(rows[index]);
      const raw=C.read([bits[side]?"00":"10","x"],t.wire);
      result+=channel==="raw"?raw:t.consume(raw);
    }
  }
  return result;
}
function predictions(word,channel){
  return Object.entries(cases).map(([name,starts])=>
    [...new Set(starts.map(init=>forecast(word,name==="shared",init,channel)))]);
}
function* words(alphabet,n) {
  if(!n){yield [];return;}
  for(const w of words(alphabet,n-1)) for(const a of alphabet) yield [...w,a];
}
function search(alphabet,channel) {
  const counts=[];
  let chosen=null;
  for(let n=1;n<=3;n++){
    let tested=0, splits=0;
    for(const word of words(alphabet,n)){
      const [s,d]=predictions(word,channel);
      tested++;
      if(C.read(scientist,[1,+s.every(x=>!d.includes(x)),1])){
        splits++;
        chosen??={word,shared:s,separate:d};
      }
    }
    counts.push({tested,splits});
  }
  return {counts,chosen};
}
// Real sessions include both provider names. Journal writes are experimental
// host actions. Budget one tick and three price units per action including undo.
function perform(chosen,kind,init,channel) {
  const p=pair(kind,...init);
  let transcript="",writes=0;
  const journal=[];
  for(const [side,index] of chosen.word){
    if(index===-1){
      p.pulse(side);
      journal.push(side);
      writes++;
    } else {
      transcript+=p.read(side,rows[index])[channel==="raw"?0:1];
    }
  }
  for(const side of journal.reverse()){p.pulse(side);writes++;}
  const cost=p.cost+3*writes;
  assert.equal(cost,12);
  const same=chosen.shared.includes(transcript);
  assert.notEqual(same,chosen.separate.includes(transcript));
  assert.equal(same,Boolean(xor(...[...transcript].map(Number))));
  // External verification on both stores, outside the socket's bill.
  const baseline=pair(kind,...init);
  for(const side of [0,1]) assert.deepEqual(p.read(side,rows[0]),baseline.read(side,rows[0]));
  return {kind,init,transcript,coupled:same,cost};
}
const covered=letters.filter(([,j])=>j===-1||rows[j][2]);
const ordinary=letters.filter(([,j])=>j!==-1);
const result={};
for(const [name,alphabet,channel] of [
  ["ordinary",ordinary,"out"],["open",letters,"out"],
  ["reverse",letters.slice().reverse(),"out"],["covered",covered,"out"],
  ["raw",covered,"raw"],["wireOne",letters.filter(([,j])=>j===-1||rows[j][0]!==rows[j][1]),"raw"]
]){
  const trial=search(alphabet,channel);
  result[name]=trial;
  assert(trial.counts.slice(0,2).every(c=>!c.splits));
  assert.equal(!!trial.chosen,["open","reverse","raw"].includes(name));
  if(!trial.chosen) continue;
  trial.actual=[];
  for(const kind of ["shared","sync","independent","linked"])
    for(const init of (kind==="independent"?cases.independent:cases.shared)){
      const record=perform(trial.chosen,kind,init,channel);
      assert.equal(record.coupled,["shared","linked"].includes(kind));
      trial.actual.push(record);
    }
}
// Bisimulation over the complete alphabet. Identical replies and related
// successor states suffice even when future actions depend on earlier replies.
const edges=[];
for(const bit of [0,1]) for(const [i,j] of letters){
  const next=bit^+(j===-1);
  const observations=["shared","linked"].map(kind=>{
    const p=pair(kind,bit,bit);
    const out=j===-1?(p.pulse(i),null):p.read(i,rows[j]);
    const after=[0,1].map(side=>1-p.read(side,rows[0])[0]);
    assert.deepEqual(after,[next,next]);
    return out;
  });
  assert.deepEqual(observations[0],observations[1]);
  edges.push({bit,i,j,next,output:observations[0]});
}
console.log(JSON.stringify({result,edges}));
