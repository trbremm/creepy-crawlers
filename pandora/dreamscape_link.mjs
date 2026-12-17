import {round as run} from './dreamscape.mjs';
import {isDeepStrictEqual as same} from 'node:util';
import assert from 'node:assert/strict';

// Disposable one-step forks from the same Lumen state and input.
export function round(grow,q){
  const sends={},heard={},cuts={};
  const command=o=>[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)];
  function track(id,board,saved){
    const live=grow(id,board,saved),sense=live.sense.bind(live);
    const mute=id==='lumen'?grow(id,board,structuredClone(saved)):null;
    sends[id]=[q.states[id]?.tx??null];
    heard[id]=[];
    live.sense=input=>{
      const {ports}=input;
      assert(!('position' in ports));
      heard[id].push([ports.message,ports.ir]);
      const probe=id==='lumen'&&(heard[id].length<=16||ports.collision&&!cuts.collision);
      const old=probe?live.save():null;
      const out=sense(input);
      if(mute){
        const copy=structuredClone(input);
        delete copy.ports.message;
        const alt=mute.sense(copy);
        const counts=cuts.sustainedMute??={voice:0,raw:0,command:0,firstVoice:null};
        if(!same(out.voice,alt.voice)){
          counts.voice++;
          counts.firstVoice??=heard[id].length;
        }
        if(out.speed!==alt.speed||out.heading!==alt.heading)counts.raw++;
        if(!same(command(out),command(alt)))counts.command++;
      }
      if(board.voice){
        const [byte,...bits]=out.actions.ir;
        sends[id].push(bits.some(Boolean)?[byte>>5,...bits]:null);
      }
      if(probe){
        for(const key of ['control','message','ir','attitude','quaternion','north','voltage','battery','charger','accel_one','collision']){
          if(key!=='control'&&!ports[key])continue;
          const p=structuredClone(input);
          if(key==='ir')p.ports.ir=[0,0,0,0];
          else delete p.ports[key];
          const o=grow(id,board,structuredClone(old)).sense(p);
          const c=cuts[key]??={tested:0,voice:0,raw:0,command:0};
          c.tested++;
          if(!same(out.voice,o.voice))c.voice++;
          if(out.speed!==o.speed||out.heading!==o.heading)c.raw++;
          if(!same(command(out),command(o)))c.command++;
          if(key==='control')assert.deepEqual(o,out);
        }
      }
      return out;
    };
    return live;
  }
  const result=run(track,q);
  for(const [id,rows] of Object.entries(heard)){
    const peer=sends[id==='lumen'?'lumen_peer':'lumen'];
    assert.equal(rows.length,180);
    rows.forEach(([msg,ir],i)=>{
      assert.deepEqual(msg,peer[i]?[peer[i][0]]:undefined);
      assert.deepEqual(ir,peer[i]?.slice(1)??[0,0,0,0]);
    });
  }
  return {...result,cuts};
}
