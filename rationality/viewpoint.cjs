'use strict';
// Run from root with node rationality/viewpoint.cjs. No change to the live controller.
const assert = require('node:assert/strict');
global.window = {};
Object.assign(global,require('../docs/fly/adder.js'));
for (const name of ['fly_parts', 'fly_calib', 'rhythm-board']) require('../docs/fly/'+name+'.js');
const {Fly, Brain, DT, heading, ommatidia} = window.RhythmFlight;
const {reader} = require('../fly/rhythm_handoff/bearing/sensor.cjs');
const weights = [1,2,3].map(n=>require('../fly/rhythm_handoff/bearing/b'+n+'.json'));
const dark = Array(12).fill(.05);
const start = [-.105,0,.2];
const rad = Math.PI/180;
const wrap = a=>Math.atan2(Math.sin(a),Math.cos(a));
assert.equal(DT*2,.001);

function flight(side, onset=0, duration=135) {
  const fly = new Fly(start,0), brain = new Brain(1,'part','1',false,'off');
  brain.eH = brain.eV = {step:()=>[0,0]};
  const poses = [];
  for(let t=0;t<=duration+onset;t++){
    assert.ok(Math.abs(fly.p[2]-.2)<.05 && fly.R[2][2]>Math.cos(80*rad));
    poses.push({p:fly.p.slice(),R:fly.R.map(r=>r.slice())});
    brain.eh=[0,t<onset ? 0 : side];
    brain.ev=[0,Math.max(-1,Math.min(1,10*(.2-fly.p[2])))];
    const command=brain.call(fly,[0,0,.2]);
    fly.step(command); fly.step(command);
  }
  return poses;
}

function read(f, phase, depth, w, decode=null, origin=start) {
  const point=[origin[0]+depth*Math.cos(phase),origin[1]+depth*Math.sin(phase),origin[2]];
  const d=point.map((x,i)=>x-f.p[i]);
  const axis=j=>d.reduce((s,x,i)=>s+x*f.R[i][j],0);
  const truth=Math.atan2(axis(1),axis(0));
  const ring=ommatidia(f,point,'h');
  const [x,y]=decode ? decode(ring) : reader(w)(dark,ring);
  assert.ok(Math.hypot(x,y)>.99);
  const value=Math.atan2(y,x);
  return {truth,value,ring,error:Math.abs(wrap(value-truth))};
}

function screen(f, near, far=.22){
  let worst=null, passed=0;
  for(let k=-6;k<6;k++) for(const [i,w] of weights.entries()){
    const a=read(f,k*2.5*rad,near,w), b=read(f,k*2.5*rad,far,w);
    const truth=wrap(b.truth-a.truth)/rad, measured=wrap(b.value-a.value)/rad;
    const error=(a.error+b.error)/rad;
    const margin=Math.min(Math.abs(truth),Math.sign(truth)*measured)-error;
    if(margin>1e-9) passed++;
    if(!worst || worst.margin>margin) worst={phase:k*2.5,seed:i+1,truth,measured,error,margin};
  }
  return {passed,worst};
}

function study(side,near){
  const poses=flight(side);
  const samples=poses.map((f,t)=>{
    const y=f.p[1], yaw=heading(f.R)[1];
    const translated=new Fly([start[0],y,.2],0);
    return {t,y,yaw,translation:screen(translated,near),body:screen(f,near)};
  });
  const first=key=>samples.find(r=>r[key].passed===36) || null;
  const controls=[48,65,135].map(t=>({
    t,yawOnly:screen(new Fly(start,samples[t].yaw),near).passed,
    equalDepth:screen(poses[t],near,near).passed
  }));
  return {side,near,firstTranslation:first('translation'),firstBody:first('body'),
          samples:[0,48,65,135].map(t=>samples[t]),controls};
}

module.exports={flight,read,weights,rad,wrap};
if(require.main===module){
const results=[.10,.18].flatMap(d=>[-1,1].map(side=>study(side,d)));
console.log(JSON.stringify(results,null,2));
}
