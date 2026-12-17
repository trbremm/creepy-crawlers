/** Matched packets after room six. Erasures act only on disposable copies. */
import {packet} from './dreamscape_health.mjs';
import {isDeepStrictEqual as same} from 'node:util';
import assert from 'node:assert/strict';

function probe(grow,id,board,prior){
  const fresh=grow(id,board).save();
  const saved=prior.memory;
  const packets=Array.from({length:16},(_,i)=>{
    const a=1.6*i;
    const stop=board.delay&&i>=12;
    const velocity=stop?[0,0]:[.012*Math.cos(a),.012*Math.sin(a)];
    const p=packet({velocity,acceleration:[.12*Math.sin(a),.08*Math.cos(a)]},
      (prior.tick+i)/10,20+i%3*15,stop?[0,-.018]:[.018,0],.036,prior.tx);
    if(board.voice&&i===2)p.ports.message=[5];
    return p;
  });
  const paths=['familiar','bend','activity','seams.sign','seams.load','seams.resistance','rings'];
  if(board.aster)paths.push('aster.even','aster.odd','aster.fast','aster.slow','cloud.history','cloud.stretch');
  if(board.caps)paths.push('glands');
  if(board.timing)paths.push('timing.weights');
  if(board.resonance)paths.push((saved.survival?'survival':'resonance')+'.history');
  if(board.resonance?.summary)paths.push((saved.survival?'survival':'resonance')+'.summary');
  if(board.reader)paths.push('trees');
  if(board.delay)paths.push('adaptive.sheet.mass','adaptive.sheet.joint','adaptive.sheet.loss',
    'adaptive.strain','motionAtlas.sites','voice','recoil.trace','inquiry.sites','inquiry.load',
    'thump','alignment.anchors','alignment.centre','archive');
  function replay(path){
    const state=structuredClone(saved);
    if(path){
      const parts=path.split('.'),key=parts.pop();
      const host=obj=>parts.reduce((s,k)=>s[k],obj);
      host(state)[key]=structuredClone(host(fresh)[key]);
    }
    const brain=grow(id,board,state);
    const rows=packets.map(p=>{
      const o=brain.sense(structuredClone(p));
      return {roll:[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)],
        raw:[o.speed,o.heading],read:[o.aster?.error,o.timing?.phase,o.wakes,o.nested?.pressure,
          o.atlas?.error,o.forecast,o.effort?.gain,o.inquiry?.prior,o.inquiry?.gain,o.voice,o.thump?.score,o.inquiry?.eye,o.inquiry?.shift]};
    });
    // The episode bank is only queried at rest. Do not mix it into action scores.
    if(board.delay)rows[0].rest=brain.dream('lifetime');
    return rows;
  }
  if(board.delay){
    // Separate fixture. A level platform oscillates vertically at 1 Hz, 3 mm peak.
    const level=grow(id,board,saved),moving=grow(id,board,structuredClone(saved));
    packets.forEach((p,i)=>{
      level.sense(structuredClone(p));
      const q=structuredClone(p);
      q.ports.accelerometer[2]-=.003*(2*Math.PI)**2*Math.sin(2*Math.PI*i/10)/9.80665;
      moving.sense(q);
    });
    assert(!same(level.save().inquiry.sites,moving.save().inquiry.sites),'vertical motion unseen');
  }
  const live=replay();
  assert.deepEqual(live,replay());
  return Object.fromEntries(paths.map(path=>{
    const fork=replay(path);
    const count=k=>fork.filter((v,i)=>!same(v[k],live[i][k])).length;
    return [path,{read:count('read'),raw:count('raw'),roll:count('roll'),
      ...(board.delay?{replayChanged:!same(live[0].rest,fork[0].rest)}:{})}];
  }));
}

export function round(grow,{boards,states}){
  return Object.fromEntries(Object.entries(boards).map(([id,b])=>[id,probe(grow,id,b,states[id])]));
}
