'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {arena} = require('./snapshot/docs/bolt/echo-arena.js');
const {Memory} = require('./snapshot/docs/bolt/echo.js');
const {test} = require('./snapshot/cns/planar.cjs');
const original = Memory.prototype.step;
const bin = [1,3,3,1];
function elevate(p) {
  const [a,b,c,d] = p;
  return [a,(a+3*b)/4,(b+c)/2,(3*c+d)/4,d];
}
function vote(q) {
  return (q[0]+4*q[1]+6*q[2]+4*q[3]+q[4])/16;
}
function run(opts,arm='baseline',modify=null) {
  let drift=0;
  if (arm!=='baseline') Memory.prototype.step = function(pulse) {
    const out=original.call(this,pulse);
    if(arm==='direct') {
      if(pulse) this.late=Number(out[1] && this.line.subarray(40,50).some(Boolean));
      return out;
    }
    const w=this.weights[1];
    // Group the actual older-channel logit by delay, undo the cubic weights.
    const p=bin.map((b,k)=>{
      let z=0;
      for(let i=k*16;i<(k+1)*16;i++) z+=w[i]*this.line[i];
      return w[64]+z*8/b;
    });
    const q=elevate(p);
    let z=w[64];
    for(let i=0;i<64;i++) z+=w[i]*this.line[i];
    drift=Math.max(drift,Math.abs(z-vote(q)));
    assert.equal(Number(vote(q)>0),out[1]);
    out[1]=Number((modify?modify(this,pulse,p,q,z,arm):vote(q))>0);
    return out;
  };
  try {
    const rows=arena(opts);
    return {rows,drift};
  } finally { Memory.prototype.step=original; }
}
function stats(rows,opts) {
  const t=opts.taps.at(-1)??105;
  return {events:rows.filter(r=>r.pulse).map(r=>r.tick),
    motor:rows[t+5].motor,atTap:rows[t].projection,final:rows[t+80].projection,
    wall:rows.some(r=>r.wall),expired:rows.slice(t+75).every(r=>!r.wheels.some(Boolean))};
}
function* worlds(base,count,offset) {
  for(const seed of [1,2,3]) for(const floor of ['nominal','slick']) for(let i=0;i<count;i++)
    yield {seed,floor,world:base+i,angle:(i+offset)*Math.PI/6,length:245};
}
function develop() {
  const old=test(46000,.37);
  console.log('gap36',old.map(r=>r.stats.repeated.correct));
  const records=[];
  let maxDrift=0, first=null;
  for(const [gap,strength] of [[36,.24],[45,.24],[49,.24],[55,.24],[36,.105],[36,.115]]) {
    const group=[];
    for(const fixture of worlds(78100,6,.19)) {
      const opts={...fixture,strength,taps:[105,105+gap]};
      const {rows}=run(opts);
      const neutral=run(opts,'neutral');
      assert.deepEqual(neutral.rows,rows);
      maxDrift=Math.max(maxDrift,neutral.drift);
      const result=stats(rows,opts);
      if(!first && gap<=49 && result.final>=0) first={opts,rows};
      group.push({opts,result});
    }
    records.push(...group);
    console.log(gap,strength,'retreat',group.filter(x=>x.result.final<0).length,'negative motor',
      group.filter(x=>x.result.motor<0).length,'clean',group.filter(x=>String(x.result.events)===String(x.opts.taps)).length);
  }
  console.log('drift',maxDrift,'first',first?.opts);
  return {old,records,maxDrift,first};
}
if(require.main===module) fs.writeFileSync(process.argv[2],JSON.stringify(develop()),{flag:'wx'});
module.exports={run,stats,worlds,vote};
