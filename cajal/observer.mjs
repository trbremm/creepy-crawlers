import assert from 'node:assert/strict';
import {develop} from '../volumes/cajal.mjs';
const address=bits=>bits.reduce((x,b)=>2*x+b.probe(),0);
const credit=(bits,span,reward)=>bits.forEach(b=>{b.report(span); b.finish(reward);});
export function observer({seed,boards},lessons=180){
  let r=seed;
  const draw=n=>Math.floor(n*((r=(Math.imul(1664525,r)+1013904223)>>>0)/4294967296));
  const map=Array.from({length:256},(_,i)=>i);
  for(let i=255;i>0;i--){const j=draw(i+1);[map[i],map[j]]=[map[j],map[i]];}
  let live=boards.map(b=>develop(b)), frozen=boards.map(b=>develop(b));
  const rows=[];
  let picks;
  return {seed,map,rows,
    choose(){picks=[map[address(live)],map[address(frozen)],draw(256)];},
    observe(spans,t){
      const x=spans[picks[0]], y=spans[picks[1]];
      credit(live,x,Number(t<lessons&&x>.25));
      credit(frozen,y,0);
      rows.push(picks.map(i=>[i,spans[i]]));
      if(t===lessons-1){
        const saved=live.map(b=>b.save());
        live=boards.map((b,i)=>develop(b,structuredClone(saved[i])));
        assert.deepEqual(live.map(b=>b.save()),saved);
      }
    }};
}
