import twin from '../docs/bolt/twin.js';
import taps from '../docs/bolt/taps.js';
import {duet,starts} from '../docs/bolt/duet.js';
import assert from 'node:assert/strict';

function play(options){
  const w=duet(twin,taps,options);
  while(w.status==='active'){
    w.step();
    assert(w.separation>=2*twin.arena.radius-1e-8);
  }
  const ok=w.status==='rest'&&w.separation<=.20;
  return {ok,status:w.status,cm:Math.round(w.separation*100),moves:w.moves,
    time:+w.seconds.toFixed(2),heard:w.pair.map(p=>p.heard),
    energy:w.pair.reduce((s,p)=>s+p.energy.driveJoules,0),
    supply:w.pair.reduce((s,p)=>s+p.energy.supplyJoules,0)};
}
const seeds=Array.from({length:24},(_,i)=>91+7919*i);
const median=xs=>{xs.sort((a,b)=>a-b);return (xs[11]+xs[12])/2;};
for(const protocol of ['hold','trade'])for(const surface of ['smooth','flat','uneven','silent']){
  const rows=seeds.map(seed=>{
    const opts={seed,protocol,surface};
    const r=play(opts);
    if(surface==='silent')assert.deepEqual(r.heard,[0,0]);
    if(surface==='smooth'){
      const swap=play({...opts,poses:starts(seed).reverse(),first:1});
      assert.deepEqual({...swap,heard:swap.heard.reverse()},r);
      assert.equal(play({...opts,mute:0}).moves,0);
      assert.deepEqual(play({...opts,mute:1}).heard,[0,protocol==='hold'?2:1]);
    }
    return r;
  });
  const stat=k=>+median(rows.map(r=>r[k])).toFixed(2);
  console.log(protocol,surface,{met:rows.filter(r=>r.ok).length,
    falseMeet:rows.filter(r=>!r.ok&&r.status==='rest').length,
    cm:stat('cm'),moves:stat('moves'),seconds:stat('time'),driveJ:stat('energy'),supplyJ:stat('supply')});
  if(surface==='smooth')assert(rows.every(r=>r.ok));
  if(surface==='flat')assert(rows.every(r=>!r.ok));
  if(surface==='silent')assert(rows.every(r=>!r.ok&&!r.moves));
}
const odd=play({seed:14,protocol:'hold',surface:'uneven'});
assert(!odd.ok&&odd.status==='rest'&&odd.cm===33);
