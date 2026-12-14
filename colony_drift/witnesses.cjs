"use strict";
const assert = require("node:assert/strict");
const C = require("../docs/colony/colony.js");
const I = require("../docs/colony/inquiry.js");
const scientist = require("../colony/scientist.json").tree;
const alarm = require("./recalibrate.json").board.table;
const world = C.world(1), rows = C.rows(3);
const genomes = {relay:["01","x"], toggle:["10","x"], compare:["0110","x","y"]};

// The receiver sees two ordinary offers. Both can ask one store, or each
// can ask its own store. A disturbance fixes the two bits for this round.
function pair(kind, a, b, fault="none") {
  let paused=0;
  // A test fixture. With bypass, replication also has an unmonitored path.
  function transmit(signal) {
    return C.read(["0001","z",["0111",["10","x"],"y"]],[paused,+(fault==="sham"),signal]);
  }
  function store(bit) {
    return {get gene() { return [bit ? "00" : "10","x"]; },
            flip() { bit = C.read(genomes.toggle,[bit]); }};
  }
  const left = store(a);
  const stores = [left,kind==="shared" ? left : store(["sync","linked"].includes(kind) ? a : b)];
  const offers = stores.map((cell,i)=>({id:["A","B"][i],offer:true,
    get gene(){return [genomes.relay[0],cell.gene];}}));
  const s = C.session(offers,{price:3,budget:32});
  return {
    read(i,row) {
      const t = world.sense(row);
      const r = s.ask(s.offers[i].id,t.wire);
      assert(s.valid(r));
      return [r.output,t.consume(r.output),+t.accept(r.output)];
    },
    isolate(bit) {paused=bit;},
    canary() {return transmit(1);},
    pulse(i) {
      if(paused && fault==="frozen") return;
      stores[i].flip();
      if(kind==="linked" && (transmit(1) || fault==="bypass")) stores[1-i].flip();
    },
    get cost(){return s.cost;}
  };
}

function observe(kind,a,b,row) {
  const p = pair(kind,a,b);
  return [p.read(0,row),p.read(1,row)];
}

function passive() {
  const rare = observe("shared",1,0,rows[0]);
  const votes = rare.map(r=>1-r[2]);
  const advance = xs=>xs.reduce((state,m)=>alarm[state][m][0],"00");
  const first = {rare,votes,two:advance(votes),one:advance(votes.slice(0,1))};
  assert.equal(first.two,"10");
  assert.equal(first.one,"01");
  const outputs = {};
  for(const kind of ["shared","sync","independent"]) {
    outputs[kind] = C.rows(2).map(([a,b])=>rows.map(row=>observe(kind,a,b,row)));
  }
  assert.deepEqual(outputs.shared,outputs.sync);
  const hist = {};
  for (const [kind,table] of Object.entries(outputs)) {
    const counts = {"00":0,"01":0,"10":0,"11":0};
    for(let i=0;i<8;i++) for(let j=0;j<8;j++){
      const replies = table[2*Number(!i)+Number(!j)][0];
      counts[replies.map(r=>1-r[2]).join("")]++;
    }
    hist[kind]=counts;
    assert.equal(counts["10"]+counts["11"],8);
    assert.equal(counts["01"]+counts["11"],8);
  }
  return {first,hist,outputs};
}

if (require.main===module) console.log(JSON.stringify(passive(),null,2));
module.exports = {passive,pair,genomes,rows,scientist,I,C};
