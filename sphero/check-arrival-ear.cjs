'use strict';
const assert = require('node:assert/strict');
const {inspect,demo} = require('./arrival.cjs');

const fixture = demo();
const baseline = inspect(fixture);
assert.deepEqual(baseline.taps.candidateEvents.map(e=>e.goal),['follow','stop']);
assert.equal(baseline.carrier.axis,'x');
assert(Math.abs(baseline.carrier.estimatedHz-10.05)<.005);
const samples = () => fixture.split('\n').map(s=>JSON.parse(s));
const pack = rows=>rows.map(r=>JSON.stringify(r)).join('\n');
const silent = samples().map(row=>({...row,raw:{accelerometer:{x:0,y:0,z:1}}}));

function withheld(name,rows) {
  const {carrier}=inspect(pack(rows));
  assert.equal(carrier.status,'withheld');
  assert(!('estimatedHz' in carrier));
  console.log(name,carrier.reasons.join(', '));
}
withheld('silence',silent);
const pulse=silent.slice();
pulse[260]={...samples()[60],host_t:5.2};
withheld('single pulse',pulse);
withheld('taps only',samples().slice(0,200));
withheld('short',samples().slice(0,70));
withheld('10 Hz packets',samples().filter((_,k)=>k%5===0));
withheld('one missing packet',samples().filter((_,k)=>k!==284));
withheld('jitter',samples().map((r,k)=>({...r,host_t:r.host_t+(k%2)*.007})));
withheld('wrong tone',silent.map((r,k)=>({...r,raw:{accelerometer:{x:0,y:0,z:1+.2*Math.cos(k*2*Math.PI*12/50)}}})));
assert.throws(()=>inspect(pack(samples().reverse())),/increasing/);
assert.throws(()=>inspect('{"event":"sample"}'),/accelerometer/);
for(const axis of ['x','y','z']) {
  for(const pitch of [9.95,10,10.05]) {
    const rows=silent.map((r,k)=>{
      const a={...r.raw.accelerometer};
      if(k>=150) a[axis]+=.06*Math.cos(k*2*Math.PI*pitch/50+.77);
      return {...r,raw:{accelerometer:a}};
    });
    const {carrier}=inspect(pack(rows));
    assert.equal(carrier.axis,axis);
    assert(Math.abs(carrier.estimatedHz-pitch)<.005);
  }
}
console.log('Nine signed-axis tone replays and demo passed.');
