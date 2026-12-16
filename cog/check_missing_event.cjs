'use strict';
const assert = require('node:assert/strict');
const {expected,watch} = require('./missing_event.cjs');
const prospective = require('./next_event.cjs');
const range = (a,b) => Array.from({length:b-a+1},(_,i)=>a+i);

function replay(window, pulse=null, hole=null, until=321) {
  const tick = watch(window);
  let first = null, last;
  for(let t=1;t<=until;t++) {
    last = tick(t===pulse,t!==hole);
    if(last.before==='missed') first ??= t;
  }
  return {first,last};
}

function compare(window,lo,hi) {
  const first = replay(window).first;
  const falseAlarms = range(lo,hi).filter(t=>replay(window,t).first!==null).length;
  return {first,offset:first===null ? null : first-hi-1,falseAlarms};
}

function run(seed,s,l,short) {
  const make = require('../fly/rhythm_handoff/school/s'+seed+'.cjs');
  const p = prospective(make);
  p.tick(true);
  for(const gap of short?[s,l,s,l]:[l,s,l,s]) {
    for(let i=1;i<=gap;i++) p.tick(i===gap);
  }
  const [lo,hi] = short?[48,83]:[113,158];
  const window = expected(p);
  assert.deepEqual(window,[lo,hi]);
  const scores = [null,...range(1,320).map(t=>p.ask(t))];
  let left = short?60:140, right = left;
  while(left>1 && scores[left-1]>=.8) left--;
  while(right<320 && scores[right+1]>=.8) right++;
  assert(right<320,'right censored');
  const legal = compare(window,lo,hi);
  const swapped = compare(window[0]===48 ? [113,158] : [48,83],lo,hi);
  assert.equal(swapped.first,short ? 159 : 84);
  assert.equal(replay(window,null,null,hi).last.verdict,'missed');
  assert.equal(replay(window,null,hi,hi).last.verdict,'unknown');
  assert.deepEqual(legal,{first:hi+1,offset:0,falseAlarms:0});
  let unknown = 0;
  for(const hole of range(1,hi+1)) {
    const hidden = replay(window,hole,hole);
    assert.deepEqual(hidden,replay(window,null,hole));
    const inside = hole>=lo && hole<=hi;
    assert.equal(hidden.last.state,inside?'unknown':'missed');
    assert.equal(hidden.first,inside?null:hi+1);
    if(inside) unknown++;
  }
  const onTime = replay(window,hi).last;
  assert.equal(onTime.verdict,null);
  assert.equal(onTime.received,hi);
  for(const delay of [1,17]) {
    const recovery = replay(window,hi+delay,null,hi+delay);
    assert.equal(recovery.first,hi+1);
    assert.equal(recovery.last.verdict,'missed');
    assert.equal(recovery.last.state,'pending');
    assert.equal(recovery.last.armed,false);
    assert.equal(recovery.last.received,hi+delay);
    assert.equal(recovery.last.before,'missed');
  }
  assert.equal(replay(window,hi+1,hi).last.verdict,'unknown');
  const weakest = range(lo,hi).reduce((a,b)=>scores[a]<scores[b]?a:b);
  return {seed,s,l,window,legal,swapped,unknown,holes:hi+1,
    fixed84:compare([48,83],lo,hi),fixed159:compare([48,158],lo,hi),
    strong:[left,right],broad:compare([left,right],lo,hi),
    weakest:[weakest,scores[weakest]],overdue:[hi+1,scores[hi+1]],
    at95:replay(window,null,null,95).last.state};
}

if(process.argv[2]==='--show') {
  for(const window of [[48,83],[113,158]]) {
    const hi = window[1];
    for(const [label,pulse,hole] of [['silence',null,null],['blind',null,hi],
        ['on time',hi,null],['late',hi+1,null]]) {
      const tick = watch(window);
      console.log(window,label);
      for(let t=1;t<=hi+1;t++) {
        const row = tick(t===pulse,t!==hole);
        if(t>=hi) console.log(row);
      }
    }
  }
} else {
  for(const value of [0,.5,1]) {
    const ambiguous = expected({ask:()=>value});
    assert.equal(ambiguous,null);
    assert.equal(replay(ambiguous).last.state,'unknown');
  }
  const rows = [];
  for(const seed of [1,2,3]) for(const [s,l] of [[52,119],[69,143],[79,154]])
    for(const short of [true,false]) rows.push(run(seed,s,l,short));
  console.log(JSON.stringify(rows,null,2));
}
