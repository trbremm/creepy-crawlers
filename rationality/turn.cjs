'use strict';
const assert=require('node:assert/strict');
const {weights,wrap,rad}=require('./viewpoint.cjs');
const {reader}=require('../fly/rhythm_handoff/bearing/sensor.cjs');
const {Fly,heading}=window.RhythmFlight;
function trace(command, duration=46){
  const f=new Fly([0,0,.2],0);
  const rates=[];
  for(let t=0;t<duration;t++){
    const u={...f.u,yaw:command};
    f.step(u); f.step(u);
    rates.push(f.w[2]);
  }
  return {rates,exact:heading(f.R)[1]};
}
const sum=rates=>rates.reduce((a,b)=>a+.001*b,0);
const predict=(bearing,delta)=>wrap(bearing-delta);
const matches=(a,b)=>Math.abs(wrap(a-b))<15*rad;
function angle(w,column){
  const blank=Array(12).fill(.05), pulse=blank.slice();
  pulse[(column+12)%12]+=.65;
  const [x,y]=reader(w)(blank,pulse);
  return Math.atan2(y,x);
}
function experiment(){
  const probe=trace(.01);
  const command=.01*30*rad/probe.exact;
  assert.ok(Math.abs(command)<=1, String(command));
  const result=[];
  for(const sign of [-1,1]){
    const {exact,rates}=trace(-sign*command);
    const sensed=sum(rates);
    assert.ok(Math.abs(exact+sign*30*rad)<1e-8);
    for(const w of weights){
      const start=angle(w,0), now=angle(w,sign);
      const score=(a,b)=>Number(matches(predict(start,a),now))+Number(!matches(predict(start,b),now));
      assert.deepEqual([score(sensed,0),score(exact,0),score(0,0),score(0,sensed)],[2,2,1,0]);
      for(const seams of [0,1,2]){
        const parity=(-1)**seams;
        const actual=predict(start*parity,sensed*parity);
        assert.ok(Math.abs(wrap(actual-angle(w,sign*parity)))<15*rad);
        assert.ok(Math.abs(Math.cos(actual)-Math.cos(predict(start,sensed)))<1e-12);
        assert.ok(Math.abs(Math.sin(actual)-parity*Math.sin(predict(start,sensed)))<1e-12);
      }
    }
    result.push({command:-sign*command,exact:exact/rad,sensed:sensed/rad,
                 error:Math.abs(wrap(exact-sensed))/rad});
  }
  const drift=Array.from({length:400},(_,i)=>i+1).find(n=>!matches(predict(0,n*.001),0));
  return {result,drift,translationAt10cm:.1*Math.tan(15*rad)};
}
module.exports={trace,sum,matches,predict,experiment};
if(require.main===module) console.log(JSON.stringify(experiment(),null,2));
