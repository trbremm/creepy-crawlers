import {recall} from '../volumes/spark_episodic.mjs';
import {recall as original} from '../volumes/spark_adaptive.mjs';
import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
function packet(k,delay,offset,v=[0,0],roll=[0,0]){
  const phase=(k+offset)%32;
  return {t:k/10,light:phase<12?20:28,velocity:v,ports:{velocity:v,applied_roll:roll,
    speed:[Math.hypot(...v)],accelerometer:[0,0,1+(phase===delay?.25:0)]}};
}
function probe(board,state,mode,offset){
  const b=recall(board,state),ids=b.dream(mode),after=b.save();
  assert.equal(after.ticks,state.ticks);
  assert.deepEqual(after.joint,state.joint);
  assert.deepEqual(after.mass,state.mass);
  if(mode!=='none')assert.equal(new Set(ids).size,board.recall.budget);
  if(mode==='lifetime'){
    const again=recall(board,JSON.parse(JSON.stringify(after))).dream(mode);
    assert(!again.some(t=>ids.includes(t)));
  }
  function error(delay){
    const test=recall(board,after);
    let loss=0,count=0,prev;
    for(let k=36000;k<36320;k++){
      const out=test.sense(packet(k,delay,offset),{freeze:true});
      if(prev)for(const i of [6,7]){
        loss+=(prev[i]-out.target[i])**2;count++;
      }
      prev=out.forecast;
    }
    return loss/count;
  }
  return {ids,early:error(6),recent:error(15),unseen:error(10)};
}
export function school(board,seed){
  const offset=seed%31,old=original(board);
  let b=recall(board),first,tilt;
  for(let k=0;k<36000;k++){
    const p=packet(k,k<384?6:15,offset);
    if(k===99+offset)p.ports.accelerometer[0]=.31;
    const out=b.sense(p);
    if(k<256)assert.deepEqual(out,old.sense(p));
    if(k===383){const a=b.save().archive;first=a.bins.map(x=>x.peak);tilt=a.rare[2];}
    if(k===17281)b=recall(board,JSON.parse(JSON.stringify(b.save())));
  }
  const state=b.save(),bins=state.archive.bins;
  assert(bins.length<=board.archive.blocks&&state.archive.span>board.recall.history);
  const survived=first.filter(e=>bins.some(x=>hash(x.peak)===hash(e))).map(e=>e.tick);
  assert.equal(tilt.tick,100+offset);
  assert.deepEqual(state.archive.rare[2],tilt);
  assert.equal(tilt.target[2],1);
  assert.equal(tilt.cues.length,board.archive.context);
  assert(!state.episodes.some(e=>e.tick===tilt.tick));
  const tests={};
  for(const mode of ['none','uniform','priority','lifetime'])tests[mode]=probe(board,state,mode,offset);
  assert(tests.uniform.ids.every(t=>t>35936));
  assert(tests.lifetime.ids.includes(tilt.tick));
  const blank=recall(board);
  for(let k=0;k<128;k++)blank.sense(packet(k,6,offset),{noWrite:true});
  assert.equal(blank.save().archive.bins.length,0);
  return {seed,tilt:tilt.tick,survived,bins:bins.length,span:state.archive.span,tests};
}
export function life(grow,board,seed){
  const offset=seed%31,b=grow(board);
  let v=[0,0],roll=[0,0];
  for(let k=0;k<384;k++){
    const out=b.sense(packet(k,k<128?6:15,offset,v,roll));
    const {speed,heading}=out;
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    for(let j=0;j<20;j++)v=freeRollVelocity(v,{speed,heading},DEFAULT,k>=128&&k<192?7:0);
  }
  const state=b.save();
  return {state,probe:resume(grow,board,state,seed)};
}
export function resume(grow,board,state,seed){
  const probe={};
  for(const mode of ['none','uniform','lifetime']){
    const b=grow(board,structuredClone(state)),ids=b.dream(mode),rows=[];
    for(let k=384;k<416;k++){
      const o=b.sense(packet(k,6,seed%31),{freeze:true});
      rows.push({forecast:o.forecast,command:[Math.round(o.speed*936),Math.round(o.heading*180/Math.PI)]});
    }
    probe[mode]={ids,hash:hash(rows),commands:rows.map(r=>r.command)};
  }
  const changed=probe.lifetime.commands.filter((c,i)=>hash(c)!==hash(probe.none.commands[i])).length;
  for(const p of Object.values(probe))delete p.commands;
  return {probe,changed};
}
