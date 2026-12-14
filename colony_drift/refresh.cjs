"use strict";
// Disposable sessions. The experimenter cannot control or observe the redraw.
// Condition on a fresh disturbance between the two reads. The redraw of
// the read store is independent of the old disturbance and erases its value.
const {pair,rows}=require("./witnesses.cjs");
const {word}=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const assert=require("node:assert/strict");
const [[read,index],[other,j],last]=word;
assert.notEqual(read,other);
assert.equal(j,-1);
assert.deepEqual(last,word[0]);
const traces=[];
for(const kind of ["shared","independent"]) for(const pulse of [false,true])
  for(const redraw of [false,true]) for(const old of [0,1]) for(const fresh of [0,1]){
    let p=pair(kind,old,old);
    const before=p.read(read,rows[index])[1];
    if(pulse) p.pulse(other);
    // Conditional on the first bit, the other private store cannot affect
    // either observation. Rebuild a round only at the redraw boundary.
    if(redraw) p=pair(kind,fresh,fresh);
    const after=p.read(read,rows[index])[1];
    traces.push({kind,pulse,redraw,old,fresh,before,after,changed:before!==after,
                 weight:(old?1:7)*(fresh?1:7)});
  }
console.log(JSON.stringify(traces));
