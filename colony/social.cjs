"use strict";
const C=require("../docs/colony/colony.js"), I=require("../docs/colony/inquiry.js");
const {rows,trial,cast,develop}=require("./inquiry.cjs");
const assert=require("node:assert/strict");
// Two clones inherit the same novelty prior. Preserve unseen entries.
// Equal practice slots. The restricted nursery repeats exposed examples.
const {episodes}=develop();
function grow(masked){
  const prior=["00000101","x","y","z"], ledger=Array(8).fill(0);
  const lessons=episodes.filter(e=>masked||e.pins[1]);
  const slots=masked?lessons:lessons.concat(lessons);
  for(const e of slots) ledger[parseInt(e.pins.join(""),2)]+=e.net;
  return {calls:slots.reduce((n,e)=>n+e.calls,0),ledger,
    tree:[ledger.map((n,i)=>n===0?prior[0][i]:+(n>0)).join(""),"x","y","z"]};
}
const menu=rows.slice().reverse(),providers=cast.slice(2,4);
function clients(tree,help=false){
  return [menu,menu.slice().reverse()].map(order=>{
    const t=trial({providers,menu:order,tree,help,initial:null});
    return [t.vector,t.calls,t.overhead];
  });
}
const populations=[[false,false],[true,false],[false,true],[true,true]].map(training=>{
  const peers=training.map(grow);
  const local=peers.map(p=>clients(p.tree));
  const remote=peers.map(p=>clients(p.tree,true));
  return {training,peers,local,remote};
});
assert.deepEqual(populations[1].local.slice().reverse(),populations[2].local);
assert.deepEqual(populations[0].local[0],populations[0].local[1]);
assert.equal(populations[1].local[0][0][0],"11010111");
assert.equal(populations[1].local[1][0][0],null);
// Complementary fragments of the same gate. A knows novelty and
// sensitivity. B knows permission. The middle bit is their only message.
const fragments=[["0001","x","y"],["0001","x","z"]];
const joined=["0001",fragments[0],"z"];
const communication=rows.map(pins=>{
  const a=C.session([{id:"a",gene:fragments[0]}],{width:3});
  const b=C.session([{id:"b",gene:fragments[1]}],{width:3});
  const message=a.ask("a",[pins[0],pins[1],0]).output;
  const output=b.ask("b",[message,0,pins[2]]).output;
  assert.equal(output,C.read(I.gene,pins));
  assert.equal(output,C.read(joined,pins));
  return {pins,message,output,cost:a.cost+b.cost};
});
// Collective-only evidence. Each observer can query just one wire.
// A common table is reconstructed by a school-supplied export template.
const observations=C.rows(2).map(pair=>{
  const offers=[{id:"blackbox",gene:pair.join("")}];
  const replies=[0,1].map(x=>C.session(offers).ask("blackbox",[x]).output);
  const compatible=positions=>C.rows(2).filter(g=>positions.every(i=>g[i]===replies[i]));
  const alone=[compatible([0]),compatible([1])],joint=compatible([0,1]);
  assert.equal(joint.length,1);
  assert(alone.every(pool=>pool.length===2));
  return {replies,alone,joint,child:[joint[0].join(""),"x"]};
});
console.log(JSON.stringify({populations,fragments,joined,communication,observations}));
