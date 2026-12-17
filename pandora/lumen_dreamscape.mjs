import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');

export function visit(grow,roll,{board,prior,index,seed,sleep,level}){
  const b=grow(board,prior?.memory);
  const commands=[];
  const observed={save:b.save,sense(p){
    if(level){
      // Upright flat-floor fixture. Horizontal acceleration in m/s², static z in g.
      const [x,y]=p.ports.acceleration;
      assert(Number.isFinite(x)&&Number.isFinite(y));
      p.ports.accelerometer=[x/9.80665,y/9.80665,1];
    }
    const o=b.sense(p);
    commands.push([Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)]);
    return o;
  }};
  const {state,stats}=roll(observed,prior,seed+index,index);
  const before=state.memory.adaptive.sheet;
  assert.equal(before.ticks,state.tick);
  assert.equal(state.memory.inquiry.ticks,state.tick);
  const replayed=sleep?b.dream('lifetime'):[];
  const memory=b.save(),after=memory.adaptive.sheet;
  const lightSamples=Object.values(memory.inquiry.sites).reduce((s,c)=>s+c.count[0],0);
  if(level){
    assert(memory.inquiry.base&&lightSamples>0,'Missing place observations');
    if(sleep)assert.equal(memory.alignment.rests,state.memory.alignment.rests+1);
  }
  assert.equal(after.ticks,state.tick);
  assert.deepEqual(memory.recoil,state.memory.recoil);
  if(sleep)assert.equal(after.rests,before.rests+1);
  const row={...stats,tick:state.tick,replayed,rests:after.rests,lightSamples,
    accelerometer:level?'modelled level, z=1 g':'absent, place learning unavailable',
    mapRests:memory.alignment.rests,lossChanged:hash(before.loss)!==hash(after.loss),
    commands,checkpoint:hash({...state,memory})};
  return {row,state:{...state,memory}};
}
