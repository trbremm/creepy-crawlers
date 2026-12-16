/* Run matched loads through the actual adapters, independently of the displays. */
'use strict';
const assert = require('node:assert/strict');
global.window = global;
require('../docs/style/hyper-slice');
require('../docs/style/hyper-places');
require('../docs/style/hyper-bench');
const live = HyperBench;
require('../docs/arena/parts');
const T = require('../docs/catalog/twist');
const M = require('../docs/decide/brain');
require('../docs/decide/decide_parts');
const {Adder} = require('../docs/fly/adder');
require('../docs/fly/fly_parts');
const S = require('../docs/spider/engine');
const spider = require('../docs/spider/parts.json');
S.load(spider.consts);
const tests = {
  clock: () => {
    const clock = new LIBBUG.Ring('wave_invert_s2',7);
    return () => [clock.step()];
  },
  twist: () => {
    const cell = new T.NAngle('nangle_s1');
    return t => cell.step(t<40 ? .8 : -.8);
  },
  eye: () => {
    const p = DECIDE_PARTS;
    const eye = new M.Eye(p.seeds[1].eye,p.consts.N,p.consts.ALPHA);
    return t => eye.step(Array.from({length:p.consts.N},(_,i)=>i===t%4 ? .8 : .05));
  },
  flight: () => {
    const cell = new Adder(FLY_PARTS.seeds[1].adder[1],FLY_PARTS.consts.ALPHA);
    cell.materialSlots = [null,HyperPlaces.sum,null];
    return t => cell.step([.2,.3],[0,t<40 ? .1 : -.3]);
  },
  spider: () => {
    const cell = new S.Seer(spider.parts,'bearing_s1','steer_s1',12);
    return t => [cell.step(Array.from({length:12},(_,i)=>i===3 ? .8 : .05))];
  }
};
for (const name of ['habit','neurons']) {
  const {Ring} = require('../docs/'+name+'/engine');
  const data = require('../docs/'+name+'/ring');
  tests[name] = () => {
    const ring = new Ring(data.rings[0],data.meta.rule);
    return t => ring.step(Array.from({length:data.meta.N},(_,i)=>{
      const x = +(i===2 && t%8<3);
      return name==='habit' ? [x,0] : x;
    }));
  };
}
for (const [name,make] of Object.entries(tests)) {
  function run(enabled) {
    global.HyperBench = enabled ? live : undefined;
    const step = make();
    return Array.from({length:80},(_,t)=>Array.from(step(t))).flat();
  }
  const original = run(false), after = run(true);
  const delta = Math.max(...after.map((v,i)=>Math.abs(v-original[i])));
  assert.ok(Number.isFinite(delta) && delta>1e-8,name);
  assert.deepEqual(run(true),after);
  console.log(name,delta.toPrecision(5));
}
// One holder per state. A fresh copy cannot inherit its neighbour's deformation.
const a = new Float64Array(16).fill(.9), b = a.slice();
const slots = [HyperPlaces.sum];
const first = live.volume(a,a,slots).slice();
for (let i=0;i<60;i++) live.volume(a,a,slots);
assert.deepEqual(live.volume(b,b,slots),first);
assert.notDeepEqual(live.volume(a,a,slots),first);
live.clear();
assert.deepEqual(live.volume(a,a,slots),first);
assert.equal(a[0],.9);
// Preserve the failed stronger arm as a control, outside the toy.
for (const seed of [2,3]) {
  for (const [label,clock] of [['original',null],['strong',live.strip],['live',live.clock]]) {
    global.HyperBench = clock ? {clock} : undefined;
    const ring = new LIBBUG.Ring('wave_invert_s'+seed,7);
    const tail = Array.from({length:3000},()=>ring.step()).slice(-400);
    const crossings = tail.filter((v,i)=>v*tail[i-1]<0).length;
    const span = Math.max(...tail)-Math.min(...tail);
    console.log(seed,label,crossings,span.toPrecision(5));
    if (label!=='strong') assert.ok(crossings>=49 && crossings<=51 && span>1.9);
  }
}
