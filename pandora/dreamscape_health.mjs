import assert from 'node:assert/strict';
import {isDeepStrictEqual as same} from 'node:util';

function vector(v,n,key){
  if(!Array.isArray(v)||v.length!==n||!v.every(Number.isFinite))throw Error('Missing or invalid '+key);
}
function numbers(obj,keys){
  for(const key of keys)if(!Number.isFinite(obj[key]))throw Error('Missing or invalid '+key);
}

export function landInput(s,b){
  numbers(s,['scent','cover','contact']);
  numbers(b,['energy','need','curl','moved','speed','tilt','turned']);
  assert.equal(typeof b.rolling,'boolean');
  vector(b.accel,2,'accel');
  vector(s.whiskers,4,'whiskers');
  for(const key of ['gradient','tips'])vector(s[key],2,key);
}

export function waterInput(s,arms,eyes){
  numbers(s,['statocyst','energy']);
  vector(s.eye,eyes,'eye');
  vector(s.held,arms.length,'held');
  assert.equal(s.skin?.length,arms.length,'skin');
  arms.forEach(({n},i)=>{
    vector(s.skin[i],n,'skin '+i);
    assert(Number.isInteger(s.held[i])&&s.held[i]>=0&&s.held[i]<=n,'bad grip');
  });
}

// Peer reception is supplied separately by the synchronized relay.
// Level fallback uses no-slip rotation. Terrain supplies both instruments in world axes.
export function packet(sample,t,light,applied,radius,tx){
  const {velocity,acceleration}=sample;
  vector(velocity,2,'velocity');
  vector(acceleration,2,'acceleration');
  const rate=180/(Math.PI*radius);
  const ports={velocity,acceleration,speed:[Math.hypot(...velocity)],applied_roll:applied,
    accelerometer:[acceleration[0]/9.80665,acceleration[1]/9.80665,1],
    gyroscope:[-velocity[1]*rate,velocity[0]*rate,0],ir:[0,0,0,0]};
  if(sample.imu){
    vector(sample.imu.accelerometer,3,'terrain accelerometer');
    vector(sample.imu.gyroscope,3,'terrain gyroscope');
    ports.accelerometer=sample.imu.accelerometer.slice();
    ports.gyroscope=sample.imu.gyroscope.slice();
  }
  if(sample.telemetry){
    for(const [key,n] of Object.entries({attitude:3,quaternion:4,north:1,voltage:1,
        battery:3,charger:3,accel_one:1,collision:9})){
      if(key==='collision'&&!sample.telemetry[key])continue;
      vector(sample.telemetry[key],n,key);
      ports[key]=sample.telemetry[key].slice();
    }
  }
  if(tx)ports.applied_ir=tx;
  return {t,light,velocity,ports};
}

export function rollInput(p,board){
  numbers(p,['t','light']);
  vector(p.velocity,2,'velocity');
  for(const [name,n] of Object.entries({velocity:2,acceleration:2,speed:1,applied_roll:2,
      accelerometer:3,gyroscope:3,ir:4})){
    vector(p.ports[name],n,name);
    assert.equal(board.body.ports[name].scale.length,n,name);
  }
  for(const [name,scale] of board.delay?.ports??[]){
    vector(name==='light'?[p.light]:p.ports[name],scale.length,name);
  }
  for(const [key,value] of Object.entries(p.ports))vector(value,board.body.ports[key].scale.length,key);
  if(p.ports.applied_ir)vector(p.ports.applied_ir,5,'applied_ir');
}

export function changes(a,b,paths){
  const read=(obj,path)=>path.split('.').reduce((o,k)=>o?.[k],obj);
  return Object.fromEntries(paths.map(key=>{
    const v=read(b,key);
    assert(v!==undefined,'Missing memory '+key);
    return [key,!same(read(a,key),v)];
  }));
}

export function rollingMemory(board,before,m,tick){
  const paths=['familiar','bend','activity','seams.load','seams.resistance','seams.sign','rings'];
  if(board.cloud)paths.push('cloud.stretch','cloud.history');
  if(board.aster)paths.push('aster.even','aster.odd','aster.fast','aster.slow');
  if(board.caps)paths.push('glands.0.fluid','glands.1.fluid','glands.0.gain','glands.1.gain');
  if(board.timing)paths.push('timing.weights','timing.shadow','timing.tag');
  if(board.reader)paths.push('trees');
  const details={};
  if(board.resonance){
    const name=m.survival?'survival':'resonance',bank=m[name];
    paths.push(name+'.sleep',name+'.history');
    details.pending=bank.sleep.length;
    details.returned=bank.history.length+(bank.summary?.count??0);
    details.evictions=bank.evictions??0;
    details.expired=m.aster.writes-details.pending-details.returned;
    assert(details.expired>=0,'extra delayed records');
  }
  if(board.aster)assert.equal(m.aster.writes,tick-1,'forecast writes');
  if(board.delay){
    paths.push('adaptive.sheet.mass','adaptive.sheet.joint','adaptive.sheet.loss','adaptive.strain',
      'archive.bins','archive.rare','motionAtlas.sites','thump.h','voice.load','alignment.centre',
      'alignment.anchors','inquiry.sites','inquiry.load','recoil.trace');
    const sheet=m.adaptive.sheet;
    assert.equal(sheet.ticks,tick);
    assert.equal(m.inquiry.ticks,tick);
    assert.equal(m.alignment.ticks,tick);
    assert(sheet.prev.every(Number.isFinite),'unobserved delay input');
    assert(sheet.count.every(n=>n===tick-1),'delay observations missing');
    assert(m.motionAtlas.sites.every(c=>c.old.support===tick-1),'atlas writes missing');
    assert(m.thump.h&&m.archive.bins.length&&sheet.joint.length,'ear, archive or delay inactive');
    assert(m.inquiry.base,'place calibration missing');
    assert(Object.values(m.inquiry.sites).every(c=>c.count[0]===c.count[1]),'unpaired map counts');
    details.placeSamples=Object.values(m.inquiry.sites).reduce((n,c)=>n+c.count[0],0);
    assert(details.placeSamples>0&&m.alignment.pending.length===180,'missing place writes');
    details.bins=m.archive.bins.length;
    details.delaySamples=sheet.count[0];
    details.motionWrites=m.motionAtlas.sites[0].old.support;
  }
  if(board.trail){
    assert.equal(m.trail.ticks,tick);
    assert(Object.values(m.trail.sites).some(c=>c.tick===tick),'missing recent trail');
    paths.push('trail.sites','trail.wave');
  }
  const changed=changes(before,m,paths);
  return {changed,...details};
}

export function rest(brain,memory){
  const replayed=brain.dream('lifetime');
  const after=brain.save();
  assert(replayed.length>0,'empty dream');
  assert.equal(after.alignment.rests,memory.alignment.rests+1,'map rest');
  assert.equal(after.adaptive.sheet.rests,memory.adaptive.sheet.rests+1,'forecast rest');
  assert.equal(after.alignment.pending.length,0);
  assert.deepEqual(after.recoil,memory.recoil);
  if(memory.trail)assert.deepEqual(after.trail,memory.trail);
  return {after,stats:{replayed,lossChanged:!same(after.adaptive.sheet.loss,memory.adaptive.sheet.loss),
    mapChanged:!same(after.inquiry.sites,memory.inquiry.sites)}};
}
