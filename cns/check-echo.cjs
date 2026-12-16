'use strict';
const assert = require('node:assert/strict');
const {Memory, Brain} = require('../docs/bolt/echo.js');
const {rng} = require('../docs/bolt/tapear.js');
const trace = require('./trace-raw.json');
const arms = {
  neutral: () => ({step:()=>[0,0]}),
  direct: () => ({step:p=>[+p,0]}),
  exact: () => {
    let age = Infinity;
    return {step(p) {age = p ? 0 : age+1; return [Number(age<12),0];}};
  },
  learned: seed => new Memory(seed),
  history: seed => new Memory(seed)
};
const modes = {fed:[0,0],hungry:[1,0],tired:[0,1]};
function run(seed,arm,need,start,gap,options={}) {
  const brain = new Brain(seed,{...options,memory:arms[arm](seed),history:arm==='history'});
  return Array.from({length:start+gap+22},(_,t)=>
    brain.step(t===start || t===start+gap, modes[need]));
}
for (const seed of [1,2,3]) {
  const random = rng(70001), memory = new Memory(seed), past = [];
  let errors = [0,0], parity = 0;
  for (let t=0;t<20000;t++) {
    past.unshift(random.uniform()<.04);
    past.length=Math.min(64,past.length);
    const y = memory.step(past[0]);
    const targets = [past.slice(0,12).some(Boolean),past.slice(12,50).some(Boolean)];
    targets.forEach((v,i)=>errors[i]+=Number(+v!==y[i]));
  }
  for (const need of Object.keys(modes)) {
    const r = run(seed,'direct',need,36,40,{isolate:false,settle:false,shareHunger:true,salience:[.55,.35]});
    for(let i=-10;i<=20;i++) {
      const row = r[i+36];
      const ref = trace.runs.direct1[seed-1][i][need];
      parity = Math.max(parity,...[row.flee,row.rest,row.drive].map((v,j)=>Math.abs(v-ref[j+1])));
    }
  }
  console.log({seed,errors,parity});
  assert(parity<.001);
  assert.deepEqual(errors,[0,0]);
  for (const arm of Object.keys(arms)) {
    const report = [];
    for(const gap of [24,36,59]) {
      const start = 40+gap%13;
      const rows = Object.keys(modes).map(need=>run(seed,arm,need,start,gap));
      const pairs = [start,start+gap].map(t=>rows.map(r=>r[t+5].motor));
      const release = rows.every(r=>[start,start+gap].every(t=>r[t+20].motor===0 && r[t+20].drive>0));
      const sum = rows.map(r=>r.slice(start,start+20).reduce((s,v)=>s+v.motor,0));
      if (['learned','history','exact'].includes(arm)) {
        assert(pairs[0][0]<0 && pairs[0][1]>0);
        assert(pairs[1][0]<0);
        assert.equal(Math.sign(pairs[1][1]),arm==='history' && gap<50 ? -1 : 1);
        assert(rows.every(r=>[start,start+gap].every(t=>!r[t+20].motor)));
      }
      report.push({gap,pairs,release,sum});
      assert(rows.every(r=>r.slice(0,start).every(x=>x.motor===0 && x.drive>=0)));
    }
    console.log(arm,JSON.stringify(report));
  }
}
