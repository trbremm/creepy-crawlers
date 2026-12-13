'use strict';
// Rebuild the offline morning notebook with node rationality/stranger.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const fly = '../fly/rhythm_handoff/';
const make = require(fly+'bearing/sensor.cjs').sensor(
  require(fly+'bearing/b1.json'),require(fly+'vision_check/tied.cjs')(1));
const pilot = require(fly+'results/20261212/worker-01/pilot.cjs');
const retina = [-1,0,1].map(side=>Array.from({length:12},(_,i)=>
  .05 + (side && i===(side<0?10:2) ? .65 : 0)));
const ages = Array.from({length:201},(_,i)=>40+i);
const driveInput = {hunger:1, flow:[0,0],height:.2,dt:.001};
function trial(makeCadence,gap,age,side) {
  const read = make({makeCadence}), steer = pilot();
  let cue, drive;
  for(let t=-420;t<=age;t++) {
    const phase=(t+400)%200;
    const lit=gap && t>=-400 && t<14 && (phase<14 || (phase>=gap && phase<gap+14));
    cue=read(retina[1+(t===age ? side : lit ? -1 : 0)],.001);
    drive=steer({...driveInput,cue});
  }
  return [Math.hypot(...cue),drive[1]];
}
const data = [1,2,3].map(seed=>{
  const reader=require(fly+'school/s'+seed+'.cjs');
  const rows = [65,135,0].map(gap=>ages.map(age=>
    [0,-1,1].map(side=>trial(reader,gap,age,side))));
  let error=0;
  for(const [i,age] of ages.entries()){
    assert.deepEqual(rows[0][i][0],rows[1][i][0]);
    for(const [j,row] of rows.entries()){
      const [,left,right]=row[i];
      error=Math.max(error,Math.abs(left[0]-right[0]),Math.abs(left[1]+right[1]));
      if(age===65 || age===135) {
        const match = age===[65,135,0][j];
        assert.ok(match ? right[0]>.8 && right[1]>0 : right[0]<.2);
      }
    }
  }
  assert.ok(error<1e-12);
  console.log(seed,error,JSON.stringify(rows.map(row=>[row[25][2],row[95][2]])));
  return rows;
});
const file = name=>path.join(__dirname,name);
const template=fs.readFileSync(file('morning.template.html'),'utf8');
const page=template.replace('/*TRACES*/',JSON.stringify(data));
const local=page.replaceAll('../style/', '../docs/style/').replace('href="../"', 'href="../docs/index.html"')
  .replace('href="rhythm.html"', 'href="morning.html"');
fs.writeFileSync(file('morning-lab.html'),local);
const repo='https://github.com/trbremm/creepy-crawlers/blob/main/';
const site=page.replaceAll('../log/',repo+'log/').replaceAll('../fly/rhythm_handoff/',repo+'fly/rhythm_handoff/')
  .replaceAll('../rationality/',repo+'rationality/').replace('href="stranger.cjs"', 'href="'+repo+'rationality/stranger.cjs"')
  .replace('href="return.mjs"', 'href="'+repo+'rationality/return.mjs"');
fs.writeFileSync(file('../docs/fly/rhythm-lab.html'),site);
