'use strict';
const assert = require('node:assert/strict');
const prospective = require('./next_event.cjs');
const band = x => x <= .2 ? 'quiet' : x >= .8 ? 'strong' : 'middle';
const range = (a,b) => Array.from({length:b-a+1}, (_,i) => i+a);
const legal = [...range(48,83), ...range(113,158)];
const reader = seed => require('../fly/rhythm_handoff/school/s'+seed+'.cjs');

// Full independent history, as in when_imagined.cjs.
function replay(make, gaps, ticks) {
  const read = make();
  let x;
  for (const ms of [0,...gaps]) {
    if (ticks) for (let i=1;i<ms;i++) read({pulse:false,dt:.001});
    x = read({pulse:true,dt:ticks ? .001 : ms/1000});
  }
  return x;
}
function advance(p, ms, pulse=true) {
  for (let i=1;i<ms;i++) p.tick(false);
  return p.tick(pulse);
}
function grid(make) {
  const counts = {quiet:0,middle:0,strong:0};
  for (const b of legal) for (const c of legal) {
    const p = prospective(make);
    p.tick(true);
    for (const ms of [71,127,b,c]) advance(p,ms);
    for (const delay of legal) {
      const expected = replay(make,[71,127,b,c,delay],false);
      const x = p.ask(delay);
      assert.equal(x,expected);
      counts[band(x)]++;
    }
  }
  return counts;
}
function check(seed) {
  const make = reader(seed);
  let queries=0, realTicks=0, maxError=0;
  function trial(gaps, age, delay) {
    const p = prospective(make), twin = make();
    let now;
    function tick(pulse) {
      now = p.tick(pulse);
      assert.equal(now,twin({pulse,dt:.001}));
      realTicks++;
    }
    function flash(ms) {
      for(let i=1;i<ms;i++) tick(false);
      tick(true);
    }
    assert.equal(p.ask(99),replay(make,[],true));
    tick(true);
    gaps.forEach(flash);
    for(let i=0;i<age;i++) tick(false);
    const current = now;
    const answer = p.ask(delay);
    const ref = replay(make,[...gaps,age+delay],true);
    maxError = Math.max(maxError,Math.abs(answer-ref));
    assert.equal(band(answer),band(ref));
    queries++;
    [37,142,58,139].forEach(flash);
    return {current,answer};
  }
  const phase = [20,100].map(age => {
    const pair = [[60,140,60],[140,60,140]].map(g => {
      const row = trial(g,age,40);
      assert.equal(row.answer,trial(g,0,age+40).answer);
      assert.equal(row.answer,trial([73,...g.slice(1)],age,40).answer);
      return row;
    });
    assert.equal(pair[0].current,pair[1].current);
    return {age,current:pair[0].current,answers:pair.map(r=>r.answer)};
  });
  const oneGap = [phase[1].answers[0],trial([60,60,60],100,40).answer];
  const equal = range(84,112).map(ms=>[ms,trial([ms,ms,ms],0,ms).answer]);
  const restart = [1250,60,140,60].map((gap,i) =>
    trial([60,140,60,...[1250,60,140].slice(0,i)],i?0:1200,i?gap:50).answer);
  trial([],0,60);
  trial([60],0,140);
  return {seed,phase,oneGap,equal,restart,queries,realTicks,maxError,grid:process.argv.includes("--quick") ? undefined : grid(make)};
}
if (process.argv[2]==='--probe') {
  const [age,delay,...gaps] = process.argv.slice(3).map(Number);
  assert(Number.isSafeInteger(age) && age>=0 && gaps.every(x=>Number.isSafeInteger(x)&&x>0));
  for (const seed of [1,2,3]) {
    const p = prospective(reader(seed));
    let now = p.tick(true);
    for(const gap of gaps) now = advance(p,gap);
    if(age) now = advance(p,age,false);
    console.log({seed,now,ifFlash:p.ask(delay),decision:band(p.ask(delay))});
  }
} else console.log(JSON.stringify([1,2,3].map(check),null,2));
