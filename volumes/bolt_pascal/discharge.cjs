'use strict';
// Single diagnostic stop edge. Compare with the existing matched rolling fixtures.
const fs=require('node:fs'), assert=require('node:assert/strict');
const {RollingBall,floors,dt}=require('./snapshot/docs/bolt/twin.js');
const prior=require('./results/rolling.json');
function trial({task,dir,floor},arm,perturb){
  const ball=new RollingBall(floors[floor]);
  ball.th=0;
  const reverse=task==='reverse',blocked=['glitch','blocked'].includes(task);
  const onset=reverse?55:35;
  let prev=Math.round(1000*ball.pos[0]),charge=0,force=0,path=0,wrong=0;
  const trace=[];
  for(let t=0;t<onset+30;t++){
    if(t%5===0){
      const err=t!==onset?0:task==='glitch'?4*dir:perturb?20*dir:0;
      const pos=Math.round(1000*ball.pos[0])+err;
      const v=(pos-prev)/(1000*5*dt);
      prev=pos;
      const sign=Math.abs(v)>.015?Math.sign(v):0;
      const edge=t===onset;
      // Bounded recurrence from ec340eed:volumes/examples/capacitor.json
      // retain=1, release_fraction=1. The threshold and the stop edge are designed.
      if(edge&&arm==='empty')charge=0;
      const bounded=Math.max(0,Math.min(3,charge+(sign?1:-1)));
      const release=edge?bounded:0;
      charge=bounded-release;
      const drive=t<30||blocked?dir*100:reverse?-dir*100:0;
      const fire=arm==='direct'||(edge&&(arm==='pulse'||release>=2));
      force=t<onset?drive:fire?-100*sign:0;
      trace.push({t,v,charge,release,force,actual:ball.velocity[0]});
    }
    const before=ball.pos[0];
    if(t>=onset&&force*ball.velocity[0]>0)wrong++;
    if(!blocked)ball.step(force,force);
    assert(!ball.hitWall);
    if(t>=onset)path+=Math.abs(ball.pos[0]-before);
  }
  return {path,wrong,edge:trace.find(s=>s.t===onset),trace};
}
const out=[];
for(const r of prior.filter(r=>r.opts.stride===5)){
  for(const perturb of r.opts.task==='reverse'?[false,true]:[false]){
    const row={opts:r.opts,perturb};
    for(const arm of ['direct','pulse','cap','empty'])row[arm]=trial(r.opts,arm,perturb);
    if(!perturb){
      assert.equal(row.direct.path,r.direct.path);
      assert.equal(row.direct.wrong,r.direct.wrong);
      assert.equal(row.empty.path,r.off.path);
    }
    if(r.opts.dir===1)console.log(r.opts.floor,r.opts.task,perturb,
      ...['direct','pulse','cap','empty'].map(a=>[row[a].edge.force,Math.round(1000*row[a].path*10)/10,row[a].wrong]));
    out.push(row);
  }
}
fs.writeFileSync(process.argv[2],JSON.stringify(out),{flag:'wx'});
