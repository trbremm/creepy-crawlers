'use strict';
const assert = require('node:assert/strict');
const {Pilot,orient} = require('../docs/bolt/echo-pilot.js');
const {arena} = require('../docs/bolt/echo-arena.js');
const {trial} = require('../docs/bolt/echo-roll.js');
const {test} = require('./planar.cjs');
const {exam} = require('./live-echo.cjs');
const swap = ([l,r])=>[r,l];
for (const pair of [[90,5],[-33,70],[101,-101],[-49,-180]]) {
  const [l,r] = pair;
  assert.deepEqual(orient(pair,1),pair);
  const [a,b] = orient(pair,-1);
  assert(a+b===-(l+r));
  assert.equal(a-b,l-r);
  assert.deepEqual(orient([a,b],-1),pair);
  assert.deepEqual(orient(swap(pair),-1),swap([a,b]));
}
const packet = tick=>({tick,acc:[tick===105?.24:0,0],
  pose:{pos:[0,0],velocity:[0,0],th:0,yawRate:0}});
for(const invalid of [null,packet(110),packet(112),{...packet(111),acc:[NaN,0]},
  {...packet(111),pose:null},{...packet(111),work:1.1}]) {
  const pilot=new Pilot();
  let row;
  for(let t=0;t<=110;t++) row=pilot.step(packet(t));
  assert(row.wheels.some(Boolean));
  for (const input of [invalid,packet(111)]) assert.deepEqual(pilot.step(input),{fault:true,wheels:[0,0]});
}
for (const seed of [1,2,3]) {
  const opts={seed,world:83951,taps:[105,141],angle:0};
  const aware=arena(opts),clear=arena({...opts,history:false});
  for(let k=0;k<=141;k++) {
    assert.deepEqual(aware[k].acc,clear[k].acc);
    assert.equal(aware[k].hunger,clear[k].hunger);
    assert.equal(aware[k].fatigue,clear[k].fatigue);
  }
  assert(aware[146].motor<0 && clear[146].motor>0);
  const mirror=arena({...opts,angle:Math.PI});
  assert(aware[140].pos[0]>0 && mirror[140].pos[0]<0);
  // Opposite source and opposite coupling give indistinguishable sensory histories.
  const inverse=arena({...opts,strength:-.24,angle:Math.PI});
  assert.deepEqual(aware.map(r=>r.wheels),inverse.map(r=>r.wheels));
}
console.log('End join, physical swap, matched history, polarity alias and six packet faults passed');
if(process.argv.includes('--moving')) {
  for(const seed of [1,2,3]) for(const strength of [.1,.12,.14,.17]) {
    let n=0,c=0,extra=0;
    for(let world=66000;world<66040;world++) {
      const side=world%2?1:-1;
      const rows=trial({seed,strength,world,side,taps:[41,66],
        schedule:t=>t<20?0:t<55?205:-220,length:77,rock:[-.93,0,.93][world%3],
        floor:world%4<2?'nominal':'slick'});
      for(const e of rows.filter(x=>x.detected)) {
        if([41,66].some(t=>e.t>=t&&e.t<=t+2)) { n++; c+=+(e.side===side); }
        else extra++;
      }
    }
    console.log(seed,strength,n,c,extra);
    assert.equal(n,c);
    assert.equal(extra,0);
  }
}
if(process.argv.includes('--full')) {
  assert.deepEqual(exam(95431),require('./echo-live-v2.json'));
  const fresh=test(57000,.81);
  assert.deepEqual(JSON.parse(JSON.stringify(fresh)),require('./echo-fresh.json'));
  for(const {stats} of fresh) {
    for(const arm of ['fed','hungry','repeated','clear']) assert.equal(stats[arm].correct,12);
    for(const arm of ['quiet','neutral']) assert.equal(stats[arm].still,12);
    assert(stats.tired.mm.every(d=>Math.abs(d)<5));
    for(const s of Object.values(stats)) {
      assert.equal(s.clean,12);
      assert.equal(s.expired,12);
      assert.equal(s.wall,0);
    }
  }
  console.log('Frozen axial and planar reruns match archived results');
}
